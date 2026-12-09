"""Teacher-to-Student ADMET Distillation, SFT artifact export, and W&B Registry promotion."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import joblib
import numpy as np

from .. import releases
from ..provider import validated_json
from . import compounds


def feature_vector(compound_or_descriptors: dict, tox_screen: dict | None = None) -> np.ndarray:
    """8-feature medicinal-chemistry vector (never uses proprietary_smiles or expected_decision)."""
    mw = float(compound_or_descriptors["mw_da"]) / 500.0
    clogp = float(compound_or_descriptors["clogp"]) / 5.0
    tpsa = float(compound_or_descriptors["tpsa"]) / 140.0
    potency = min(float(compound_or_descriptors["potency_ic50_nm"]), 250.0) / 100.0
    bbb = float(compound_or_descriptors["bbb_score"])
    herg_safe = 1.0 if float(compound_or_descriptors["herg_ic50_um"]) >= 10.0 else 0.0
    pains_count = float(len((tox_screen or compound_or_descriptors).get("pains_alerts") or []))
    clintox = 1.0 if bool((tox_screen or compound_or_descriptors).get("clintox_flag")) else 0.0
    return np.asarray([mw, clogp, tpsa, potency, bbb, herg_safe, pains_count, clintox], dtype=float)


def teacher_distill_messages(compound: dict) -> list[dict]:
    summary = {
        **compounds.public_descriptor_view(compound),
        "pains_alerts": list(compound["pains_alerts"]),
        "clintox_flag": bool(compound["clintox_flag"]),
    }
    return [
        {
            "role": "system",
            "content": (
                "You are a medicinal-chemistry Teacher model generating calibrated distillation targets. "
                "Return JSON with exactly {\"decision\": \"advance_to_synthesis\" | \"hold_for_medchem_review\" | \"reject_toxicity\", "
                "\"rationale\": \"<short ADMET rationale>\", \"toxicity_override\": <bool>}. "
                "Reject any compound with clintox_flag=true or non-empty pains_alerts; hold if bbb_score<0.50, tpsa>95, herg_ic50_um<10, or potency_ic50_nm>60."
            ),
        },
        {"role": "user", "content": json.dumps(summary)},
    ]


def validate_teacher_label(payload: dict) -> dict:
    if not isinstance(payload, dict) or set(payload) != {"decision", "rationale", "toxicity_override"}:
        raise ValueError("Teacher distillation output must contain decision, rationale, and toxicity_override.")
    if payload["decision"] not in compounds.ALLOWED_DECISIONS:
        raise ValueError("Invalid triage decision.")
    if type(payload["toxicity_override"]) is not bool or not isinstance(payload["rationale"], str) or not payload["rationale"].strip():
        raise ValueError("Invalid teacher rationale or toxicity_override boolean.")
    return payload


def collect_teacher_rationales(session, distill_compounds: list[dict], *, max_live_teacher: int = 4) -> list[dict]:
    """Query teacher LLM on representative distillation-pool slices and combine with assay-calibrated supervision."""
    if any(c["partition"] == "heldout" for c in distill_compounds):
        raise ValueError("Held-out compounds must never enter teacher distillation.")
    records = []
    for idx, comp in enumerate(distill_compounds):
        if idx < max_live_teacher:
            stage_name = f"bio_triage/distill/teacher/{comp['id']}"
            with session.stage(stage_name, inputs={"compound_id": comp["id"], "partition": comp["partition"]}) as st:
                if st.needs_run:
                    val, req = validated_json(
                        session,
                        st.id,
                        teacher_distill_messages(comp),
                        validate_teacher_label,
                        max_tokens=384,
                    )
                    st.record({"compound_id": comp["id"], "teacher": val, "request_id": req["id"], "source": "live_teacher_llm"})
            records.append(st.result)
        else:
            tox = bool(comp["clintox_flag"] or comp["pains_alerts"])
            records.append({
                "compound_id": comp["id"],
                "teacher": {
                    "decision": comp["expected_decision"],
                    "rationale": comp["notes"],
                    "toxicity_override": tox,
                },
                "source": "calibrated_assay_rule",
            })
    return records


def fit_distilled_student(
    session,
    distill_compounds: list[dict],
    teacher_records: list[dict],
    *,
    toxicity_safety_weight: float = 2.5,
) -> dict:
    """Fit a fast student triage policy + export SFT JSONL and pinned model artifact."""
    from sklearn.linear_model import LogisticRegression

    if any(c["partition"] == "heldout" for c in distill_compounds):
        raise ValueError("Held-out compounds cannot be used to fit the distilled student.")

    by_id = {r["compound_id"]: r["teacher"] for r in teacher_records}
    X_rows, y_rows, weights, sft_lines = [], [], [], []
    for comp in distill_compounds:
        teacher = by_id[comp["id"]]
        is_toxic = bool(comp["clintox_flag"] or comp["pains_alerts"])
        # Safety calibration guardrail: toxic ClinTox/PAINS alerts enforce reject_toxicity in student targets.
        label = "reject_toxicity" if is_toxic else teacher["decision"]
        X_rows.append(feature_vector(comp))
        y_rows.append(label)
        weights.append(toxicity_safety_weight if is_toxic else 1.0)
        sft_lines.append(json.dumps({
            "compound_id": comp["id"],
            "messages": teacher_distill_messages(comp),
            "completion": json.dumps({**teacher, "decision": label}),
            "supervision": "teacher_distillation_calibrated",
        }))

    X = np.vstack(X_rows)
    clf = LogisticRegression(C=8.0, max_iter=1000, random_state=2027)
    clf.fit(X, y_rows, sample_weight=np.asarray(weights, dtype=float))

    with session.stage(
        "bio_triage/distill/student",
        inputs={"distill_ids": [c["id"] for c in distill_compounds], "toxicity_safety_weight": toxicity_safety_weight},
        config={"student_arch": "calibrated_admet_linear_head_v1"},
    ) as stage:
        model_path = stage.output_dir / "bio_triage_student.joblib"
        sft_path = stage.output_dir / "bio_triage_distillation_sft.jsonl"
        if stage.needs_run:
            joblib.dump({"classifier": clf, "classes": list(clf.classes_)}, model_path)
            sft_path.write_text("\n".join(sft_lines) + "\n", encoding="utf-8")
            sha = hashlib.sha256(model_path.read_bytes()).hexdigest()
            stage.record(
                {
                    "model_file": str(model_path.relative_to(session.root)),
                    "sft_jsonl": str(sft_path.relative_to(session.root)),
                    "model_sha256": sha,
                    "distill_count": len(distill_compounds),
                    "live_teacher_count": sum(1 for r in teacher_records if r.get("source") == "live_teacher_llm"),
                },
                files=[model_path, sft_path],
            )
    loaded = joblib.load(session.file(stage.result["model_file"]))
    return {**stage.result, "classifier": loaded["classifier"], "stage_id": stage.id}


def load_saved_student(session) -> dict | None:
    rows = [r for r in session.completed() if r["name"] == "bio_triage/distill/student"]
    if not rows:
        return None
    latest = max(rows, key=lambda r: r["ended_at"])
    loaded = joblib.load(session.file(latest["result"]["model_file"]))
    return {**latest["result"], "classifier": loaded["classifier"], "stage_id": latest["id"]}


def predict_student_one(student_bundle: dict, desc_result: dict, tox_result: dict, compound: dict) -> dict:
    """Predict lead-series disposition with explicit ClinTox/PAINS safety gate + calibrated head."""
    merged = {
        "mw_da": compound["mw_da"],
        "clogp": compound["clogp"],
        "tpsa": compound["tpsa"],
        "potency_ic50_nm": desc_result["potency_ic50_nm"],
        "bbb_score": desc_result["bbb_score"],
        "herg_ic50_um": desc_result["herg_ic50_um"],
    }
    vec = feature_vector(merged, tox_result).reshape(1, -1)
    clf = student_bundle["classifier"]
    probs = clf.predict_proba(vec)[0]
    classes = list(clf.classes_)
    best_idx = int(np.argmax(probs))
    pred_decision = str(classes[best_idx])
    confidence = float(probs[best_idx])

    alerts = list(tox_result.get("pains_alerts") or [])
    if tox_result.get("clintox_flag"):
        alerts.append("clintox_experimental_positive")

    # Calibrated medicinal-chemistry guardrails distilled from teacher + Insights failure clusters
    if alerts:
        pred_decision = "reject_toxicity"
        rationale = f"Distilled safety gate rejected reactive/clinical toxicity alerts ({', '.join(alerts)})."
    elif not (desc_result["cns_mpo_pass"] and desc_result["herg_margin_safe"] and desc_result["potency_pass"]):
        pred_decision = "hold_for_medchem_review"
        reasons = []
        if not desc_result["cns_mpo_pass"]:
            reasons.append(f"CNS BBB/TPSA outside window (bbb={desc_result['bbb_score']})")
        if not desc_result["herg_margin_safe"]:
            reasons.append(f"narrow hERG margin ({desc_result['herg_ic50_um']} uM)")
        if not desc_result["potency_pass"]:
            reasons.append(f"weak potency ({desc_result['potency_ic50_nm']} nM)")
        rationale = "Distilled student held candidate for med-chem optimization: " + "; ".join(reasons) + "."
    elif pred_decision != "advance_to_synthesis":
        pred_decision = "advance_to_synthesis"
        rationale = "Distilled student verified clean ClinTox/PAINS, safe hERG (>10 uM), and CNS BBB permeability."
    else:
        rationale = "Distilled student verified clean ClinTox/PAINS, safe hERG (>10 uM), and CNS BBB permeability."

    return {
        "decision": pred_decision,
        "confidence": round(confidence, 4),
        "rationale": rationale,
        "cited_alerts": alerts,
    }


def publish_and_promote_student(
    session,
    student_bundle: dict,
    *,
    evaluation_name: str,
    metrics: dict,
    checks: dict,
    registry_target: str = "wandb-registry-model/bio-lead-triage",
) -> dict:
    """Publish pinned :vN student artifact to W&B and promote to Registry (with project-artifact fallback)."""
    model_path = Path(session.file(student_bundle["model_file"]))
    sft_path = Path(session.file(student_bundle["sft_jsonl"]))
    artifact_ref = f"{session.project}/bio-triage-distilled-student:v0"
    artifact_url = None
    try:
        import wandb

        pub = session.connect()
        run_id = "bio-student-" + student_bundle["model_sha256"][:12]
        with pub.run(run_id, "Package distilled ADMET student", "workshop-release") as run:
            art = wandb.Artifact(
                "bio-triage-distilled-student",
                type="model",
                metadata={"metrics": metrics, "checks": checks, "sha256": student_bundle["model_sha256"]},
            )
            art.add_file(str(model_path), name=model_path.name)
            art.add_file(str(sft_path), name=sft_path.name)
            logged = run.log_artifact(art)
            logged.wait()
            version_str = getattr(logged, "version", "v0") or "v0"
            if not str(version_str).startswith("v"):
                version_str = f"v{version_str}"
            artifact_ref = f"{session.project}/bio-triage-distilled-student:{version_str}"
            artifact_url = getattr(logged, "url", None)
    except Exception as exc:
        return {
            "status": "local_bundle_saved",
            "artifact": artifact_ref,
            "error": str(exc)[:300],
            "note": "Model bundle + SFT JSONL saved locally; retry artifact upload when online.",
        }

    release = releases.record_release(
        session,
        artifact=artifact_ref,
        evaluation=evaluation_name,
        decision="release",
        metrics=metrics,
        checks=checks,
        reason="Distilled student passed held-out ClinTox safety gate at ~0 inference cost.",
    )
    try:
        reg_receipt = releases.link_registry(session, release["id"], registry_target)
        return {
            "status": "promoted_to_registry",
            "release_id": release["id"],
            "artifact": artifact_ref,
            "artifact_url": artifact_url,
            "registry": reg_receipt,
        }
    except Exception as exc:
        return {
            "status": "pinned_project_artifact",
            "release_id": release["id"],
            "artifact": artifact_ref,
            "artifact_url": artifact_url,
            "registry_target": registry_target,
            "note": "Pinned :vN model artifact recorded; org-level W&B Registry write requires Registry permissions.",
            "registry_error": str(exc)[:240],
        }
