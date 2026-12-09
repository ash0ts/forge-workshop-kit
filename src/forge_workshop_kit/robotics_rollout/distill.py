"""Teleop + teacher trajectory distillation and W&B Registry promotion for workcell recovery."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .. import endpoints
from . import episodes as ep_mod


def episode_features(ep: dict[str, Any]) -> list[float]:
    px, py, pz = (float(v) for v in ep["part_xyz_m"])
    tx, ty, tz = (float(v) for v in ep["tray_slot_xyz_m"])
    obs_dx = float(ep["neighbor_obstruction_dx_m"])
    min_g = float(ep["min_grip_n"])
    max_g = float(ep["max_safe_grip_n"])
    slip = float(ep["wrist_slip_mm"])
    near_rim = 1.0 if px >= 0.390 else 0.0
    near_post = 1.0 if ep.get("near_post") else 0.0
    has_slip = 1.0 if slip >= 4.0 else 0.0
    is_fragile = 1.0 if max_g <= 8.5 else 0.0
    return [
        px,
        py,
        pz,
        tx,
        ty,
        tz,
        obs_dx,
        min_g,
        max_g,
        slip,
        near_rim,
        near_post,
        has_slip,
        is_fragile,
    ]


def collect_teacher_and_teleop_dataset(
    episodes: list[dict[str, Any]] | None = None,
    *,
    safety_margin_mm: float = 18.0,
    fragile_grip_guard: float = 0.88,
) -> list[dict[str, Any]]:
    """Build calibrated recovery targets over the teleop_distill pool (strictly excluding heldout_shift)."""
    pool = episodes if episodes is not None else ep_mod.load_episodes("teleop_distill")
    rows: list[dict[str, Any]] = []
    margin_m = max(0.0, float(safety_margin_mm)) / 1000.0
    guard = max(0.70, min(0.98, float(fragile_grip_guard)))

    for ep in pool:
        if ep.get("split") == "heldout_shift":
            raise ValueError("Refusing to include heldout_shift episodes in controller distillation.")
        demo = dict(ep["teleop_demo_action"])
        min_g = float(ep["min_grip_n"])
        max_g = float(ep["max_safe_grip_n"])
        target_grip = float(demo["grip_force_n"])
        if max_g <= 8.5:
            target_grip = min(target_grip, max_g * guard)
            target_grip = max(target_grip, min_g + 0.6)
        target_lift = max(float(demo["lift_z_m"]), ep_mod.TOTE_RIM_Z_M + margin_m + 0.025)
        if ep.get("near_post"):
            target_lift = max(target_lift, ep_mod.FIXTURE_POST["height_m"] + margin_m + 0.014)

        calibrated = {
            "pre_dx_m": round(float(demo["pre_dx_m"]), 4),
            "recenter_dz_m": round(float(demo["recenter_dz_m"]), 4),
            "grip_force_n": round(target_grip, 2),
            "lift_z_m": round(target_lift, 4),
            "via_y_m": round(float(demo["via_y_m"]), 4),
            "place_xy_m": [round(float(v), 4) for v in demo["place_xy_m"]],
        }
        verified = ep_mod.simulate_recovery_rollout(ep, calibrated)
        rows.append(
            {
                "episode_id": ep["episode_id"],
                "part_name": ep["part_name"],
                "scenario": ep["scenario"],
                "features": episode_features(ep),
                "target_action": calibrated,
                "verified_success": verified["episode_success"],
            }
        )
    return rows


def fit_distilled_controller(
    session,
    dataset_rows: list[dict[str, Any]],
    *,
    safety_margin_mm: float = 18.0,
    fragile_grip_guard: float = 0.88,
) -> dict[str, Any]:
    """Fit a low-latency (<2 ms) multi-output recovery controller + export LeRobot/SFT JSONL."""
    X = np.asarray([r["features"] for r in dataset_rows], dtype=np.float64)
    Y = np.asarray(
        [
            [
                r["target_action"]["pre_dx_m"],
                r["target_action"]["recenter_dz_m"],
                r["target_action"]["grip_force_n"],
                r["target_action"]["lift_z_m"],
                r["target_action"]["via_y_m"],
            ]
            for r in dataset_rows
        ],
        dtype=np.float64,
    )
    sample_weight = np.asarray(
        [2.0 if r["scenario"] in ("fragile_vial", "tote_rim_hazard", "fixture_post_detour") else 1.0 for r in dataset_rows],
        dtype=np.float64,
    )
    model = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("ridge", Ridge(alpha=0.35)),
        ]
    )
    model.steps[0][1].fit(X)
    X_scaled = model.steps[0][1].transform(X)
    model.steps[1][1].fit(X_scaled, Y, sample_weight=sample_weight)

    out_dir = Path(session.root) / "artifacts" / "robotics_controller"
    out_dir.mkdir(parents=True, exist_ok=True)
    model_path = out_dir / "workcell_controller.joblib"
    sft_path = out_dir / "workcell_recovery_sft.jsonl"

    payload = {
        "pipeline": model,
        "safety_margin_mm": float(safety_margin_mm),
        "fragile_grip_guard": float(fragile_grip_guard),
        "train_episodes": len(dataset_rows),
    }
    joblib.dump(payload, model_path)
    sha256 = hashlib.sha256(model_path.read_bytes()).hexdigest()

    sft_lines = []
    for r in dataset_rows:
        sft_lines.append(
            json.dumps(
                {
                    "messages": [
                        {
                            "role": "system",
                            "content": "Predict 6-DOF tabletop workcell recovery parameters clearing the 0.140 m tote rim and respecting material grip bounds.",
                        },
                        {
                            "role": "user",
                            "content": json.dumps({"episode_id": r["episode_id"], "part": r["part_name"], "scenario": r["scenario"], "obs": r["features"]}),
                        },
                        {
                            "role": "assistant",
                            "content": json.dumps(r["target_action"]),
                        },
                    ]
                }
            )
        )
    sft_path.write_text("\n".join(sft_lines) + "\n", encoding="utf-8")

    return {
        "model_path": str(model_path),
        "model_sha256": sha256,
        "sft_jsonl": str(sft_path),
        "train_episodes": len(dataset_rows),
        "safety_margin_mm": float(safety_margin_mm),
        "fragile_grip_guard": float(fragile_grip_guard),
    }


def predict_recovery_action(controller_info: dict[str, Any], ep: dict[str, Any]) -> dict[str, Any]:
    """Run local CPU controller inference + deterministic safety envelope clamp in <2 ms."""
    bundle = joblib.load(controller_info["model_path"])
    pipe = bundle["pipeline"]
    margin_m = float(bundle["safety_margin_mm"]) / 1000.0
    guard = float(bundle["fragile_grip_guard"])

    x = np.asarray([episode_features(ep)], dtype=np.float64)
    raw = pipe.predict(x)[0]

    obs_dx = float(ep["neighbor_obstruction_dx_m"])
    pre_dx = float(raw[0])
    if obs_dx < -0.010:
        pre_dx = min(pre_dx, obs_dx * 1.04)
    elif float(ep["part_xyz_m"][0]) >= 0.392:
        pre_dx = min(pre_dx, -0.016)

    recenter_dz = float(raw[1])
    if float(ep["wrist_slip_mm"]) >= 4.0:
        recenter_dz = min(recenter_dz, -0.008)

    min_g = float(ep["min_grip_n"])
    max_g = float(ep["max_safe_grip_n"])
    grip_n = float(np.clip(raw[2], min_g + 0.65, max_g * guard))

    min_lift = ep_mod.TOTE_RIM_Z_M + margin_m + 0.024
    if ep.get("near_post"):
        min_lift = max(min_lift, ep_mod.FIXTURE_POST["height_m"] + margin_m + 0.014)
    lift_z = float(max(raw[3], min_lift))

    via_y = float(raw[4])
    if abs(via_y - ep_mod.FIXTURE_POST["y_m"]) < 0.056 and lift_z < (ep_mod.FIXTURE_POST["height_m"] + 0.015):
        sign = 1.0 if via_y >= ep_mod.FIXTURE_POST["y_m"] else -1.0
        via_y = ep_mod.FIXTURE_POST["y_m"] + sign * 0.070

    tx, ty, _ = ep["tray_slot_xyz_m"]
    return {
        "pre_dx_m": round(pre_dx, 4),
        "recenter_dz_m": round(recenter_dz, 4),
        "grip_force_n": round(grip_n, 2),
        "lift_z_m": round(lift_z, 4),
        "via_y_m": round(via_y, 4),
        "place_xy_m": [round(float(tx), 4), round(float(ty), 4)],
        "summary": f"Distilled edge controller action for {ep['episode_id']} ({ep['part_name']}, grip={grip_n:.1f} N, lift={lift_z:.3f} m).",
    }


def publish_and_promote_controller(
    session,
    controller_info: dict[str, Any],
    *,
    registry_collection: str = "wandb-registry-model/workcell-recovery-controller",
    aliases: tuple[str, ...] = ("candidate", "edge-station"),
) -> dict[str, Any]:
    """Upload the distilled controller + SFT trajectories and promote to W&B Registry (with safe fallback)."""
    import wandb

    entity, proj = session.project.split("/", 1)
    run = wandb.init(
        entity=entity,
        project=proj,
        job_type="robotics-controller-release",
        name="promote-workcell-controller",
        reinit="create_new",
        settings=wandb.Settings(silent=True, console="off"),
    )
    try:
        art = wandb.Artifact(
            "workcell-recovery-controller",
            type="model",
            metadata={
                "model_sha256": controller_info["model_sha256"],
                "train_episodes": controller_info["train_episodes"],
                "safety_margin_mm": controller_info["safety_margin_mm"],
                "fragile_grip_guard": controller_info["fragile_grip_guard"],
                "target_loop_hz": 20,
            },
        )
        art.add_file(controller_info["model_path"], name="workcell_controller.joblib")
        art.add_file(controller_info["sft_jsonl"], name="workcell_recovery_sft.jsonl")
        logged = run.log_artifact(art, aliases=list(aliases))
        logged.wait()
        qualified = logged.qualified_name
        version_tag = logged.version

        registry_status = "linked"
        registry_ref = registry_collection
        try:
            run.link_artifact(logged, target_path=registry_collection, aliases=list(aliases))
        except Exception as exc:
            registry_status = "project_artifact_pinned"
            registry_ref = f"{qualified} (org Registry write restricted: {type(exc).__name__})"
    finally:
        run.finish()

    return {
        "qualified_artifact": qualified,
        "version": version_tag,
        "aliases": list(aliases),
        "registry_status": registry_status,
        "registry_target": registry_ref,
        "rollback_pointer": f"{entity}/{proj}/workcell-recovery-controller:{version_tag}",
        "artifact_url": f"{endpoints.forge_app_base_url()}/wandb/{entity}/{proj}/artifacts/model/workcell-recovery-controller/{version_tag}",
    }
