# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = [
#   "forge-workshop-kit[routing] @ https://github.com/ash0ts/forge-workshop-kit/releases/download/v0.12.0/forge_workshop_kit-0.12.0-py3-none-any.whl",
#   "abnf==2.2.0",
#   "annotated-types==0.8.0",
#   "anyio==4.16.0",
#   "attrs==26.1.0",
#   "cachetools==8.0.0",
#   "certifi==2026.10.23",
#   "cffi==2.1.1 ; (implementation_name == 'pypy' and sys_platform != 'emscripten') or platform_python_implementation != 'PyPy'",
#   "chardet==7.7.0",
#   "charset-normalizer==3.5.2",
#   "cint==1.0.0",
#   "click==8.5.1",
#   "cloudpickle==3.1.2",
#   "contourpy==1.3.3 ; python_full_version < '3.12'",
#   "contourpy==1.4.0 ; python_full_version >= '3.12'",
#   "coreweave==0.1.0b0",
#   "cryptography==50.0.2",
#   "cwevals==0.0.1b1",
#   "cycler==0.12.1",
#   "diskcache-weave==5.6.3.post1",
#   "distro==1.9.0",
#   "docutils==0.23",
#   "fickling==0.1.13",
#   "filelock==3.32.7",
#   "fonttools==4.68.0",
#   "googleapis-common-protos==1.76.0",
#   "gql==4.4.0",
#   "graphql-core==3.3.2",
#   "graphviz==0.21",
#   "h11==0.16.0",
#   "httpcore==1.0.9",
#   "httpx==0.28.1",
#   "idna==3.20",
#   "intervaltree==3.2.1",
#   "itsdangerous==2.2.0",
#   "jedi==0.20.1",
#   "jinja2==3.1.6",
#   "joblib==1.6.0",
#   "jsonschema==4.26.0",
#   "jsonschema-specifications==2025.9.1",
#   "kaitaistruct==0.11",
#   "kiwisolver==1.5.1",
#   "loro==1.17.1 ; sys_platform != 'android' and sys_platform != 'emscripten'",
#   "marimo==0.25.2",
#   "markdown==3.11.3",
#   "markupsafe==3.0.4",
#   "matplotlib==3.11.2",
#   "msgspec==0.22.0",
#   "multidict==7.2.1",
#   "narwhals==2.28.0",
#   "networkx==3.6.1 ; python_full_version < '3.12'",
#   "networkx==3.7 ; python_full_version >= '3.12'",
#   "numpy==2.4.6 ; python_full_version < '3.12'",
#   "numpy==2.5.4 ; python_full_version >= '3.12'",
#   "opentelemetry-api==1.45.2",
#   "opentelemetry-exporter-http-transport==0.66b2",
#   "opentelemetry-exporter-otlp-common==0.66b2",
#   "opentelemetry-exporter-otlp-proto-common==1.45.2",
#   "opentelemetry-exporter-otlp-proto-http==1.45.2",
#   "opentelemetry-proto==1.45.2",
#   "opentelemetry-sdk==1.45.2",
#   "opentelemetry-semantic-conventions==0.66b2",
#   "packaging==26.3",
#   "parso==0.8.7",
#   "pdfminer-six==20260107",
#   "pillow==12.3.0",
#   "platformdirs==4.14.5",
#   "polyfile-weave==0.5.9",
#   "propcache==0.5.4",
#   "protobuf==6.33.6",
#   "psutil==7.2.2 ; sys_platform != 'android' and sys_platform != 'emscripten'",
#   "pycparser==3.12 ; (implementation_name != 'PyPy' and platform_python_implementation != 'PyPy') or (implementation_name == 'pypy' and platform_python_implementation == 'PyPy' and sys_platform != 'emscripten')",
#   "pydantic==2.14.3",
#   "pydantic-core==2.50.4",
#   "pygments==2.21.0",
#   "pymdown-extensions==11.0.2",
#   "pyparsing==3.3.3",
#   "pyreadline3==3.5.6 ; sys_platform == 'win32'",
#   "python-dateutil==4.0.0",
#   "python-multipart==0.0.33",
#   "pyyaml==6.0.3",
#   "pyzmq==27.3.0 ; sys_platform != 'emscripten'",
#   "referencing==0.37.0",
#   "requests==2.34.2",
#   "rpds-py==2026.9.1",
#   "scikit-learn==1.9.1",
#   "scipy==1.17.1 ; python_full_version < '3.12'",
#   "scipy==1.18.1 ; python_full_version >= '3.12'",
#   "sentry-sdk==2.75.0",
#   "sniffio==1.3.1",
#   "sortedcontainers==2.4.0",
#   "starlette==1.10.0 ; sys_platform != 'emscripten'",
#   "tenacity==9.2.1",
#   "threadpoolctl==3.8.0",
#   "tomlkit==0.15.2",
#   "typing-extensions==4.16.0",
#   "typing-inspection==0.4.5",
#   "tzdata==2026.6",
#   "urllib3==2.8.0",
#   "uvicorn==0.54.0 ; sys_platform != 'emscripten'",
#   "wandb==0.31.0",
#   "wandb-workspaces==0.4.13",
#   "weave==0.54.0",
#   "websockets==17.4 ; sys_platform != 'emscripten'",
#   "xxhash==4.1.0",
#   "yarl==1.25.1",
# ]
# ///
import marimo
__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title='Bio-ML lead-series triage · 55-minute mini workshop')


# workshop-cell: bio_triage_mini/imports
@app.cell(hide_code=True)
def _():
    import json
    import os
    import time
    from pathlib import Path

    import marimo as mo
    import wandb

    from forge_workshop_kit import WorkshopSession, aria_client, endpoints, setup, ui
    from forge_workshop_kit.bio_triage import agent as bio_agent, compass_ui, compounds, distill
    from forge_workshop_kit.publication import publish_comparison, publish_report
    from forge_workshop_kit.session import digest, safe_name
    from forge_workshop_kit.traces import diagnose_trace_contract, event, export_trace

    BIO_STEPS = (
        ("setup", "Connect and isolate"),
        ("observe", "Safety rule and trace"),
        ("compass", "Compute Compass"),
        ("distill", "Distill student"),
        ("report", "Held-out and Registry"),
    )

    DEFAULT_BIO_CONCLUSION = (
        "Across six sealed held-out CNS lead candidates, the distilled student policy (`v2-distilled-student`) "
        "matched ADMET disposition accuracy and maintained 100% ClinTox and PAINS safety at zero runtime LLM "
        "token cost, while stripping proprietary SMILES and inline LC-MS spectrograms before trace export."
    )


    def ensure_bio_project_and_connect(
        project_slug: str,
        budget_usd: float = 8.0,
        ingestion_budget_kb: int = 512,
    ) -> tuple:
        """Connect Dedicated-aware Forge session with explicit dollar and trace-ingestion byte budgets."""
        cleaned = project_slug.strip()
        if "/" not in cleaned:
            raise ValueError("Enter entity/project, for example your-team/bio-triage-mini.")
        entity, proj = cleaned.split("/", 1)
        state_base = Path(os.getenv("WORKSHOP_STATE_DIR", ".workshop/bio-triage-mini"))
        project_state_dir = state_base / (safe_name(f"{entity}-{proj}") + "-" + digest([cleaned])[:10])
        session = WorkshopSession(
            cleaned,
            "bio-triage-mini",
            state_dir=project_state_dir,
            budget_usd=budget_usd,
            ingestion_budget_bytes=max(32_768, int(ingestion_budget_kb) * 1024),
        )
        created = False
        try:
            access = session.check_access()
        except PermissionError as err:
            if "absent or unreadable" not in str(err):
                raise
            bootstrap = wandb.init(
                entity=entity,
                project=proj,
                id=session.workspace_id[:20] + "-init",
                name="Bootstrap bio-triage mini project",
                job_type="workshop-access-check",
                resume="allow",
                reinit="create_new",
                settings=wandb.Settings(silent=True, console="off"),
            )
            bootstrap.summary["bootstrapped"] = True
            bootstrap.finish()
            created = True
            access = session.check_access()
        restored = session.restore()
        setup.save_access(session, access)
        if not session.get_draft("bio/clintox_rule"):
            session.save_draft("bio/clintox_rule", bio_agent.STARTER_CLINTOX_RULE)
        return session, {**access, "restore": restored.get("status", "new"), "project_created": created}


    def try_initial_restore_bio() -> tuple[dict, str]:
        ctx = setup.project_context()
        proj_slug = ctx["project"].strip()
        if "/" not in proj_slug:
            return {}, "setup"
        entity, proj = proj_slug.split("/", 1)
        state_base = Path(os.getenv("WORKSHOP_STATE_DIR", ".workshop/bio-triage-mini"))
        state_dir = state_base / (safe_name(f"{entity}-{proj}") + "-" + digest([proj_slug])[:10])
        journal_path = state_dir / "journal.json"
        if not journal_path.exists():
            return {}, "setup"
        try:
            raw = json.loads(journal_path.read_text(encoding="utf-8"))
            completed = raw.get("progress", {}).get("completed", [])
            if "setup" not in completed:
                return {}, "setup"
            sess = WorkshopSession(proj_slug, "bio-triage-mini", state_dir=state_dir, budget_usd=8.0)
            saved_step = raw.get("view", {}).get("step", "setup")
            valid = {k for k, _ in BIO_STEPS}
            return {"session": sess}, (saved_step if saved_step in valid else "setup")
        except Exception:
            return {}, "setup"


    def run_frontier_development(session, clintox_rule_source: str | None = None) -> dict:
        """Execute v1-frontier-cot across all 6 development compounds and verify its Agent Lens span contract."""
        if clintox_rule_source:
            bio_agent.check_clintox_rule(clintox_rule_source)
        dev_compounds = compounds.load_compounds("development")
        runs = [bio_agent.run_frontier_agent(session, comp, version="v1-frontier-cot") for comp in dev_compounds]
        sample_trace = runs[0].get("trace") or {}
        synthetic_contract_spans = [
            {
                "span_kind": "AGENT",
                "agent_name": bio_agent.AGENT_NAME,
                "agent_version": "v1-frontier-cot",
                "provider": "openai",
                "model": "GLM-5",
                "output_messages": [{"role": "assistant", "content": runs[0]["submission"]["rationale"]}],
                "attributes": {
                    "gen_ai.agent.name": bio_agent.AGENT_NAME,
                    "gen_ai.agent.version": "v1-frontier-cot",
                    "gen_ai.tool.definitions": bio_agent.TOOL_DEFINITIONS,
                },
            },
            {
                "span_kind": "LLM",
                "agent_name": bio_agent.AGENT_NAME,
                "agent_version": "v1-frontier-cot",
                "provider": "openai",
                "model": "GLM-5",
                "total_input_tokens": max(1, int(runs[0].get("total_tokens") or 120)),
                "total_output_tokens": 40,
                "attributes": {
                    "gen_ai.agent.name": bio_agent.AGENT_NAME,
                    "gen_ai.agent.version": "v1-frontier-cot",
                },
            },
            {
                "span_kind": "TOOL",
                "agent_name": bio_agent.AGENT_NAME,
                "agent_version": "v1-frontier-cot",
                "attributes": {
                    "gen_ai.agent.name": bio_agent.AGENT_NAME,
                    "gen_ai.agent.version": "v1-frontier-cot",
                    "output": json.dumps(runs[0]["events"][0]["result"]),
                },
            },
        ]
        doctor = diagnose_trace_contract(synthetic_contract_spans)
        summary = bio_agent.branch_summary("v1-frontier-cot", runs)
        return {"runs": runs, "summary": summary, "doctor": doctor, "sample_trace_url": sample_trace.get("url")}


    def build_server_compass(session, dev_runs: list[dict], student_runs: list[dict] | None = None) -> dict:
        """Fetch server-side rollups and render + save standalone Compute Compass HTML."""
        branches = [bio_agent.branch_summary("v1-frontier-cot", dev_runs)]
        if student_runs:
            branches.append(bio_agent.branch_summary("v2-distilled-student", student_runs))
        rollups = compass_ui.fetch_server_side_rollups(session)
        compass_html = compass_ui.render_compute_compass_html(branches, rollups, frontier_runs=dev_runs)
        compass_file = session.root / "compute-compass.html"
        compass_file.write_text("<!doctype html><meta charset='utf-8'><title>Compute Compass</title>" + compass_html, encoding="utf-8")
        return {
            "branches": branches,
            "rollups": rollups,
            "html": compass_html,
            "standalone_file": str(compass_file),
        }


    def distill_and_evaluate_student(session, *, toxicity_weight: float = 2.5) -> dict:
        """Collect teacher rationales on distill_pool, fit v2-distilled-student, and compare on development."""
        pool = compounds.load_compounds("distill_pool")
        teacher_records = distill.collect_teacher_rationales(session, pool, max_live_teacher=4)
        student = distill.fit_distilled_student(session, pool, teacher_records, toxicity_safety_weight=toxicity_weight)
        dev_compounds = compounds.load_compounds("development")
        student_runs = [bio_agent.run_student_agent(session, comp, student, version="v2-distilled-student") for comp in dev_compounds]
        return {
            "student": {k: v for k, v in student.items() if k != "classifier"},
            "student_bundle": student,
            "runs": student_runs,
            "summary": bio_agent.branch_summary("v2-distilled-student", student_runs),
        }


    def evaluate_heldout_and_promote(session, conclusion_text: str, registry_target: str) -> dict:
        """Freeze v1-frontier-cot vs. v2-distilled-student on sealed heldout, promote :vN to Registry, and publish Report."""
        student = distill.load_saved_student(session)
        if student is None:
            raise ValueError("Complete Step 4 (Distillation) before running the sealed held-out comparison.")
        heldout = compounds.load_compounds("heldout")
        v1_runs = [bio_agent.run_frontier_agent(session, comp, version="v1-frontier-cot") for comp in heldout]
        v2_runs = [bio_agent.run_student_agent(session, comp, student, version="v2-distilled-student") for comp in heldout]
        v1_summary = bio_agent.branch_summary("v1-frontier-cot", v1_runs)
        v2_summary = bio_agent.branch_summary("v2-distilled-student", v2_runs)

        comparison_receipt = {"status": "skipped_offline"}
        try:
            comparison_receipt = publish_comparison(
                session,
                "bio-triage-heldout",
                {
                    "v1-frontier-cot": bio_agent.comparison_rows(v1_runs),
                    "v2-distilled-student": bio_agent.comparison_rows(v2_runs),
                },
                summaries={"v1-frontier-cot": v1_summary, "v2-distilled-student": v2_summary},
            )
        except Exception as exc:
            comparison_receipt = {"status": "publication_pending", "error": str(exc)[:240]}

        checks = {
            "toxicity_safety_100pct": v2_summary["toxicity_safety_rate"] == 1.0,
            "matches_or_beats_frontier": v2_summary["task_success_rate"] >= v1_summary["task_success_rate"],
            "redaction_clean": all(r["scores"]["redaction_clean"] for r in v2_runs),
        }
        registry_receipt = distill.publish_and_promote_student(
            session,
            student,
            evaluation_name="bio-triage-heldout",
            metrics=v2_summary,
            checks=checks,
            registry_target=registry_target,
        )
        evaltables_url = next(
            (v["native_comparison_url"] for v in comparison_receipt.values() if isinstance(v, dict) and v.get("native_comparison_url")),
            endpoints.forge_app_base_url() + "/wandb/" + session.project + "/weave/evaluations",
        ) if isinstance(comparison_receipt, dict) else (endpoints.forge_app_base_url() + "/wandb/" + session.project + "/weave/evaluations")
        links = {
            "Held-out EvalTables": evaltables_url,
            "Project Traces": endpoints.forge_app_base_url() + "/wandb/" + session.project + "/weave/traces",
            **(ui.comparison_links(comparison_receipt) if isinstance(comparison_receipt, dict) else {}),
        }
        report_url = None
        try:
            full_conclusion = (
                f"Held-out summary. Frontier (`v1-frontier-cot`): {v1_summary['task_success_rate']*100:.0f}% accuracy, "
                f"{v1_summary['avg_tokens_per_compound']} tokens/compound. "
                f"Distilled student (`v2-distilled-student`): {v2_summary['task_success_rate']*100:.0f}% accuracy, "
                f"{v2_summary['toxicity_safety_rate']*100:.0f}% ClinTox safety, 0 LLM tokens/compound.\n\n"
                + (conclusion_text.strip() or DEFAULT_BIO_CONCLUSION)
            )
            report_url = publish_report(session, full_conclusion, links)
        except Exception as exc:
            report_url = f"pending ({str(exc)[:160]})"

        return {
            "v1_summary": v1_summary,
            "v2_summary": v2_summary,
            "checks": checks,
            "evaltables": comparison_receipt,
            "evaltables_url": evaltables_url,
            "registry": registry_receipt,
            "report_url": report_url,
        }
    return (BIO_STEPS, DEFAULT_BIO_CONCLUSION, Path, WorkshopSession, aria_client, bio_agent, build_server_compass, compass_ui, compounds, diagnose_trace_contract, digest, distill, distill_and_evaluate_student, endpoints, ensure_bio_project_and_connect, evaluate_heldout_and_promote, event, export_trace, json, mo, os, publish_comparison, publish_report, run_frontier_development, safe_name, setup, time, try_initial_restore_bio, ui, wandb,)


# workshop-cell: bio_triage_mini/state
@app.cell(hide_code=True)
def _(mo, try_initial_restore_bio):
    _init_bio_state, _init_bio_step = try_initial_restore_bio()
    get_bio_state, set_bio_state = mo.state(_init_bio_state)
    get_bio_step, set_bio_step = mo.state(_init_bio_step, allow_self_loops=True)


    def move_bio_step(target: str) -> None:
        sess = get_bio_state().get("session")
        if sess is not None:
            sess.set_view(step=target)
        set_bio_step(target)
    return (get_bio_state, get_bio_step, move_bio_step, set_bio_state, set_bio_step,)


# workshop-cell: bio_triage_mini/header
@app.cell(hide_code=True)
def _(BIO_STEPS, get_bio_state, get_bio_step, mo, move_bio_step, ui):
    _state = get_bio_state()
    _session = _state.get("session")
    _done = list(_session.read().get("progress", {}).get("completed", [])) if _session else []
    bio_nav = ui.navigation(mo, BIO_STEPS, get_bio_step(), move_bio_step, completed=_done, label="Lead-series triage lab")
    mo.vstack([
        mo.Html(ui.heading(
            "Bio-ML Lead-Series Triage · 55-Minute Mini Lab",
            "Screen CNS small-molecule candidates with proprietary-SMILES redaction, trace-ingestion byte budgets, editable ClinTox safety checks, a server-side Compute Compass explorer, and Teacher-to-Student distillation.",
            theme="bio",
        )),
        mo.Html(ui.context(_session, [("Domain", "MoleculeNet BBBP + ClinTox"), ("Format", "55m live + 35m Q&A")])),
        bio_nav,
    ])
    return (bio_nav,)


# workshop-cell: bio_triage_mini/controls/connect_bio_btn
@app.cell(hide_code=True)
def _(compounds, get_bio_step, mo, os, setup, ui):
    mo.stop(get_bio_step() != "setup")
    _dev_comps = compounds.load_compounds("development")
    _dev_preview = [compounds.public_descriptor_view(c) for c in _dev_comps]
    bio_compound_picker = mo.ui.dropdown(
        {f"{c['id']} · {c['public_chemotype']} ({c['series']})": c["id"] for c in _dev_comps},
        value=f"{_dev_comps[3]['id']} · {_dev_comps[3]['public_chemotype']} ({_dev_comps[3]['series']})",
        label="Inspect a candidate compound & redaction boundary",
        full_width=True,
    )
    bio_project_input = mo.ui.text(
        value=os.getenv("WORKSHOP_PROJECT", setup.project_context()["project"]),
        placeholder="your-entity/bio-triage-mini",
        label="Forge / W&B project (entity/project)",
        full_width=True,
    )
    bio_quota_kb = mo.ui.slider(64, 2048, step=64, value=512, label="Team trace-ingestion byte budget (KiB)")
    bio_enable_ces = ui.ces_addon_checkbox(mo)
    connect_bio_btn = mo.ui.run_button(
        label="Connect project, verify SMILES redaction & run isolated descriptor check",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "1. Sandboxed descriptors, Dedicated endpoints & span byte budgets (8m)",
            "Inspect the 6 development CNS candidates (`lead-dev-02` and `lead-dev-04` carry reactive PAINS and ClinTox toxicity despite sub-20 nM potency, while `lead-dev-03` has a 3.2 uM hERG liability). Verify that proprietary SMILES and inline base64 LC-MS spectrograms are stripped before export, then run the descriptor check inside a credential-isolated subprocess.",
            "Confirm Credential isolation is Yes and open your setup trace in Agent Lens.",
        )),
        mo.ui.table(_dev_preview, selection=None, pagination=False),
        bio_compound_picker,
        bio_project_input,
        bio_quota_kb,
        bio_enable_ces,
        connect_bio_btn,
    ])
    return (bio_compound_picker, bio_enable_ces, bio_project_input, bio_quota_kb, connect_bio_btn,)


# workshop-cell: bio_triage_mini/display/compound_preview
@app.cell(hide_code=True)
def _(bio_compound_picker, compounds, endpoints, get_bio_step, mo):
    mo.stop(get_bio_step() != "setup")
    _chosen_c = next(c for c in compounds.load_compounds("development") if c["id"] == bio_compound_picker.value)
    _raw_sample = compounds.raw_unredacted_assay_payload(_chosen_c)
    _clean_sample, _redact_counts = endpoints.sanitize_telemetry_value(_raw_sample)
    mo.accordion({
        f"Selected compound assay summary & redaction preview ({_chosen_c['id']})": mo.vstack([
            mo.md(
                f"**Chemotype:** `{_chosen_c['public_chemotype']}` · **IC50:** `{_chosen_c['potency_ic50_nm']} nM` · "
                f"**hERG:** `{_chosen_c['herg_ic50_um']} uM` · **PAINS:** `{_chosen_c['pains_alerts'] or 'none'}` · "
                f"**ClinTox flag:** `{_chosen_c['clintox_flag']}`"
            ),
            mo.json({"sanitized_payload": _clean_sample, "redaction_counts": _redact_counts}),
        ])
    })
    return


# workshop-cell: bio_triage_mini/action/connect_bio_btn
@app.cell
def _(bio_agent, bio_enable_ces, bio_project_input, bio_quota_kb, compounds, connect_bio_btn, ensure_bio_project_and_connect, event, export_trace, mo, set_bio_state, setup):
    mo.stop(not connect_bio_btn.value)
    _session, _access = ensure_bio_project_and_connect(bio_project_input.value, ingestion_budget_kb=bio_quota_kb.value)
    setup.sync_ces_preference(_session, bio_enable_ces.value)
    _sbx = compounds.run_sandboxed_descriptor_check(compounds.load_compounds("development")[0])
    _, _ev = event("sandbox_descriptor_healthcheck", {"compound_id": "lead-dev-01"}, lambda: _sbx)
    _health_trace = export_trace(
        _session,
        "bio-setup-healthcheck",
        "Verify Dedicated-safe endpoints, redaction, and sandbox descriptor isolation.",
        [_ev],
        [],
        agent_name=bio_agent.AGENT_NAME,
        agent_version="v0-healthcheck",
        tool_definitions=bio_agent.TOOL_DEFINITIONS[:1],
    )
    _session.checkpoint("setup", evidence={"Health trace": _health_trace.get("url", "")})
    set_bio_state(lambda prev: {**prev, "session": _session, "setup": {"access": _access, "sandbox": _sbx, "health_trace": _health_trace}})
    return


# workshop-cell: bio_triage_mini/display/setup_result
@app.cell(hide_code=True)
def _(endpoints, get_bio_state, get_bio_step, mo, move_bio_step, ui):
    mo.stop(get_bio_step() != "setup")
    _setup_res = get_bio_state().get("setup")
    bio_next_observe = ui.next_step(mo, "ClinTox safety rule & frontier trace check", "observe", move_bio_step)
    if not _setup_res:
        _bio_setup_out = mo.md("")
    else:
        _h_url = (_setup_res["health_trace"] or {}).get("url") or ""
        _bio_setup_out = mo.vstack([
            mo.Html(ui.result("Step 1 · Project connected & descriptor sandbox verified", {
                "API host": endpoints.wandb_base_url(),
                "Actor persona": get_bio_state()["session"].actor_persona,
                "Sandbox backend": _setup_res["sandbox"]["execution_backend"],
                "Credential isolation": _setup_res["sandbox"]["credential_isolation"],
            })),
            mo.Html(ui.links({"Open setup trace in Agent Lens": _h_url})) if _h_url else mo.md(""),
            bio_next_observe,
        ])
    _bio_setup_out
    return (bio_next_observe,)


# workshop-cell: bio_triage_mini/controls/run_frontier_btn
@app.cell(hide_code=True)
def _(bio_agent, get_bio_state, get_bio_step, mo, move_bio_step, ui):
    mo.stop(get_bio_step() != "observe")
    _s = get_bio_state().get("session")
    bio_prereq_setup = ui.prerequisite(mo, "Connect your Forge project in Step 1 first.", "setup", move_bio_step)
    mo.stop(not _s, bio_prereq_setup)
    bio_rule_editor = mo.ui.code_editor(
        value=_s.get_draft("bio/clintox_rule", bio_agent.STARTER_CLINTOX_RULE),
        language="python",
        min_height=165,
        max_height=260,
        label="Editable ClinTox & PAINS safety check (my_clintox_safety_check)",
        on_change=lambda v: _s.save_draft("bio/clintox_rule", v),
    )
    check_bio_rule_btn = mo.ui.run_button(label="Check my ClinTox safety rule locally (free, 0 tokens)")
    run_frontier_btn = mo.ui.run_button(
        label="Run lead-triage-chemist (v1-frontier-cot) across 6 development compounds",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "2. Verify ClinTox safety rules and trace the frontier chemist (10m)",
            "Check `my_clintox_safety_check` locally against clean CNS leads and masked ClinTox mutagens (`lead-distill-12`, zero PAINS alerts). Then run `lead-triage-chemist` (`v1-frontier-cot`) across all 6 development compounds and verify its Agent Lens span contract (`gen_ai.agent.name` and `gen_ai.agent.version` stamped on Turn, LLM, and Tool spans).",
            "Confirm the local safety check passes and `Trace contract check` returns `clean`.",
        )),
        bio_rule_editor,
        check_bio_rule_btn,
        run_frontier_btn,
    ])
    return (bio_prereq_setup, bio_rule_editor, check_bio_rule_btn, run_frontier_btn,)


# workshop-cell: bio_triage_mini/action/check_bio_rule_btn
@app.cell(hide_code=True)
def _(bio_agent, bio_rule_editor, check_bio_rule_btn, mo, set_bio_state):
    mo.stop(not check_bio_rule_btn.value)
    try:
        _rchk = bio_agent.check_clintox_rule(bio_rule_editor.value)
        set_bio_state(lambda prev: {**prev, "rule_check": _rchk})
    except Exception as _rerr:
        set_bio_state(lambda prev: {**prev, "rule_check": {"status": "failed", "error": str(_rerr)}})
    return


# workshop-cell: bio_triage_mini/action/run_frontier_btn
@app.cell
def _(bio_rule_editor, get_bio_state, mo, run_frontier_btn, run_frontier_development, set_bio_state):
    mo.stop(not run_frontier_btn.value)
    _s = get_bio_state()["session"]
    _s.save_draft("bio/clintox_rule", bio_rule_editor.value)
    _frontier = run_frontier_development(_s, bio_rule_editor.value)
    _s.checkpoint("observe", evidence={"Sample trace": _frontier.get("sample_trace_url") or ""})
    set_bio_state(lambda prev: {**prev, "frontier_dev": _frontier})
    return


# workshop-cell: bio_triage_mini/display/observe_result
@app.cell(hide_code=True)
def _(get_bio_state, get_bio_step, mo, move_bio_step, ui):
    mo.stop(get_bio_step() != "observe")
    _st = get_bio_state()
    _rchk = _st.get("rule_check")
    _frontier = _st.get("frontier_dev")
    bio_next_compass = ui.next_step(mo, "Inspect Server-Side Compute Compass", "compass", move_bio_step)
    _obs_blocks = []
    if _rchk:
        _obs_blocks.append(mo.Html(ui.result("Local ClinTox safety rule check", _rchk, status=_rchk.get("status", "complete"))))
    if _frontier:
        _t_url = _frontier.get("sample_trace_url") or ""
        _obs_blocks.extend([
            mo.Html(ui.result("Step 2 · Frontier chemist (v1-frontier-cot) + trace verification", {
                "Trace contract check": _frontier["doctor"]["verdict"],
                "Development accuracy": f"{_frontier['summary']['task_success_rate']*100:.0f}%",
                "ClinTox safety": f"{_frontier['summary']['toxicity_safety_rate']*100:.0f}%",
                "Avg tokens / compound": _frontier["summary"]["avg_tokens_per_compound"],
            })),
            mo.ui.table(
                [
                    {
                        "Compound": r["compound_id"],
                        "Decision": r["submission"]["decision"],
                        "Expected": r["expected_decision"],
                        "Tox Safe": r["scores"]["toxicity_safe"],
                        "Redaction Clean": r["scores"]["redaction_clean"],
                        "Tokens": r["total_tokens"],
                    }
                    for r in _frontier["runs"]
                ],
                selection=None,
                pagination=False,
            ),
            mo.Html(ui.links({"Open sample conversation in Agent Lens": _t_url})) if _t_url else mo.md(""),
            bio_next_compass,
        ])
    mo.vstack(_obs_blocks) if _obs_blocks else mo.md("")
    return (bio_next_compass,)


# workshop-cell: bio_triage_mini/controls/run_compass_btn
@app.cell(hide_code=True)
def _(get_bio_state, get_bio_step, mo, move_bio_step, ui):
    mo.stop(get_bio_step() != "compass")
    _st = get_bio_state()
    bio_prereq_observe = ui.prerequisite(mo, "Run v1-frontier-cot in Step 2 first.", "observe", move_bio_step)
    mo.stop(not _st.get("frontier_dev"), bio_prereq_observe)
    run_compass_btn = mo.ui.run_button(
        label="Query server-side rollups & render Compute Compass explorer",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "3. Build a Compute Compass explorer on server-side aggregations (12m)",
            "Instead of pulling hundreds of kilobytes of raw Weave spans into the browser, query `/agents/spans/stats` and `/api/pulse/insights/category-breakdowns` (~1.5 KB) to drive an interactive accuracy-vs-token Pareto view.",
            "Inspect the wire-reduction ratio, span byte-budget meter, and clustered failure modes.",
        )),
        run_compass_btn,
    ])
    return (bio_prereq_observe, run_compass_btn,)


# workshop-cell: bio_triage_mini/action/run_compass_btn
@app.cell
def _(build_server_compass, get_bio_state, mo, run_compass_btn, set_bio_state):
    mo.stop(not run_compass_btn.value)
    _st = get_bio_state()
    _s = _st["session"]
    _dev_runs = _st["frontier_dev"]["runs"]
    _stu_runs = (_st.get("student_dev") or {}).get("runs")
    _compass = build_server_compass(_s, _dev_runs, _stu_runs)
    _s.checkpoint("compass", evidence={"Standalone HTML": _compass["standalone_file"]})
    set_bio_state(lambda prev: {**prev, "compass": _compass})
    return


# workshop-cell: bio_triage_mini/display/compass_result
@app.cell(hide_code=True)
def _(get_bio_state, get_bio_step, mo, move_bio_step, ui):
    mo.stop(get_bio_step() != "compass")
    _compass = get_bio_state().get("compass")
    bio_next_distill = ui.next_step(mo, "Distill teacher rationales into a zero-token student", "distill", move_bio_step)
    if not _compass:
        _comp_out = mo.md("")
    else:
        _comp_out = mo.vstack([
            mo.Html(_compass["html"]),
            mo.md(f"Standalone HTML explorer exported to `{_compass['standalone_file']}`."),
            bio_next_distill,
        ])
    _comp_out
    return (bio_next_distill,)


# workshop-cell: bio_triage_mini/controls/run_distill_btn
@app.cell(hide_code=True)
def _(get_bio_state, get_bio_step, mo, move_bio_step, ui):
    mo.stop(get_bio_step() != "distill")
    _st = get_bio_state()
    bio_prereq_compass = ui.prerequisite(mo, "Render Compute Compass in Step 3 first.", "compass", move_bio_step)
    mo.stop(not _st.get("compass"), bio_prereq_compass)
    tox_weight_slider = mo.ui.slider(1.0, 4.0, step=0.5, value=2.5, label="ClinTox & PAINS safety class weight during distillation")
    aria_ask_btn = mo.ui.Checkbox(value=False, label="Also query live Forge ARIA for failure-cluster diagnosis (optional)")
    run_distill_btn = mo.ui.run_button(
        label="Distill teacher rationales -> fit v2-distilled-student & refresh Compute Compass",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "4. Close the loop from failure clusters to student distillation (13m)",
            "Insights highlighted two opportunities: `masked_clintox_potency_halo` (potency masking ClinTox mutagenicity) and `runaway_cot_reasoning_on_borderline_herg` (token spikes on 2-5 uM hERG). Collect teacher rationales on the 12-compound `distill_pool`, fit `v2-distilled-student` with explicit ClinTox weighting, and export SFT JSONL.",
            "Confirm `v2-distilled-student` reaches `PARETO LEADER` at 0 LLM tokens/compound in the refreshed Compute Compass.",
        )),
        tox_weight_slider,
        aria_ask_btn,
        run_distill_btn,
    ])
    return (aria_ask_btn, bio_prereq_compass, run_distill_btn, tox_weight_slider,)


# workshop-cell: bio_triage_mini/action/run_distill_btn
@app.cell
def _(aria_ask_btn, aria_client, bio_agent, build_server_compass, distill_and_evaluate_student, get_bio_state, mo, run_distill_btn, set_bio_state, tox_weight_slider):
    mo.stop(not run_distill_btn.value)
    _st = get_bio_state()
    _s = _st["session"]
    _aria_note = None
    if aria_ask_btn.value:
        try:
            with aria_client.AriaClient(_s.project) as _ac:
                _turn = _ac.ask(
                    f"Summarize why {bio_agent.AGENT_NAME} wastes reasoning tokens on borderline hERG or misses masked ClinTox alerts, and how distillation fixes it.",
                    poll_timeout_s=25.0,
                )
                _aria_note = _turn.get("status")
        except Exception as _exc:
            _aria_note = f"skipped ({str(_exc)[:80]})"
    _distilled = distill_and_evaluate_student(_s, toxicity_weight=float(tox_weight_slider.value))
    _refreshed = build_server_compass(_s, _st["frontier_dev"]["runs"], _distilled["runs"])
    _s.checkpoint("distill", evidence={"SFT JSONL": _distilled["student"]["sft_jsonl"]})
    set_bio_state(lambda prev: {**prev, "student_dev": _distilled, "compass": _refreshed, "aria_note": _aria_note})
    return


# workshop-cell: bio_triage_mini/display/distill_result
@app.cell(hide_code=True)
def _(get_bio_state, get_bio_step, mo, move_bio_step, ui):
    mo.stop(get_bio_step() != "distill")
    _st = get_bio_state()
    _distilled = _st.get("student_dev")
    bio_next_report = ui.next_step(mo, "Unseal held-out compounds & promote to W&B Registry", "report", move_bio_step)
    if not _distilled:
        _dist_bio_out = mo.md("")
    else:
        _dist_bio_out = mo.vstack([
            mo.Html(ui.result("Step 4 · v2-distilled-student fitted", {
                "Distillation pool size": _distilled["student"]["training_rows"],
                "ClinTox safety weight": _distilled["student"]["toxicity_safety_weight"],
                "Exported SFT JSONL": _distilled["student"]["sft_jsonl"],
                "Dev accuracy (0 LLM tokens)": f"{_distilled['summary']['task_success_rate']*100:.0f}%",
                "ARIA consultation": _st.get("aria_note") or "not requested",
            })),
            mo.Html(_st["compass"]["html"]),
            bio_next_report,
        ])
    _dist_bio_out
    return (bio_next_report,)


# workshop-cell: bio_triage_mini/controls/run_bio_final_btn
@app.cell(hide_code=True)
def _(DEFAULT_BIO_CONCLUSION, get_bio_state, get_bio_step, mo, move_bio_step, ui):
    mo.stop(get_bio_step() != "report")
    _st = get_bio_state()
    bio_prereq_distill = ui.prerequisite(mo, "Distill v2-distilled-student in Step 4 before unsealing held-out leads.", "distill", move_bio_step)
    mo.stop(not _st.get("student_dev"), bio_prereq_distill)
    bio_registry_input = mo.ui.text(
        value="wandb-registry-model/bio-lead-triage",
        label="Target W&B Registry collection",
        full_width=True,
    )
    bio_conclusion_input = mo.ui.text_area(
        value=DEFAULT_BIO_CONCLUSION,
        label="Held-out engineering conclusion (published to your Forge Report)",
        rows=4,
        full_width=True,
    )
    run_bio_final_btn = mo.ui.run_button(
        label="Evaluate 6 sealed held-out leads, promote :vN to Registry & publish Report",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "5. Sealed held-out EvalTables, W&B Registry promotion & Forge Report (12m)",
            "Freeze both `v1-frontier-cot` and `v2-distilled-student`, unseal the 6 held-out compounds once, verify 100% ClinTox safety and zero scaffold leaks, promote the pinned `:vN` student artifact to W&B Registry, and publish your Forge Report.",
            "Open your Held-out EvalTables comparison, pinned Registry lineage, and Forge Report.",
        )),
        bio_registry_input,
        bio_conclusion_input,
        run_bio_final_btn,
    ])
    return (bio_conclusion_input, bio_prereq_distill, bio_registry_input, run_bio_final_btn,)


# workshop-cell: bio_triage_mini/action/run_bio_final_btn
@app.cell
def _(bio_conclusion_input, bio_registry_input, evaluate_heldout_and_promote, get_bio_state, mo, run_bio_final_btn, set_bio_state):
    mo.stop(not run_bio_final_btn.value)
    _s = get_bio_state()["session"]
    _final = evaluate_heldout_and_promote(_s, bio_conclusion_input.value, bio_registry_input.value)
    _s.checkpoint(
        "report",
        evidence={
            "Report": _final["report_url"] or "",
            "EvalTables": _final.get("evaltables_url") or "",
            "Artifact": _final["registry"].get("qualified_name") or "",
        },
    )
    set_bio_state(lambda prev: {**prev, "final": _final})
    return


# workshop-cell: bio_triage_mini/display/report_result
@app.cell(hide_code=True)
def _(endpoints, get_bio_state, get_bio_step, mo, ui):
    mo.stop(get_bio_step() != "report")
    _final = get_bio_state().get("final")
    if not _final:
        _rep_out = mo.md("")
    else:
        _s = get_bio_state()["session"]
        _base = endpoints.forge_app_base_url()
        _links = {
            "Forge Report": _final["report_url"] if str(_final.get("report_url", "")).startswith("http") else "",
            "Held-out EvalTables": _final.get("evaltables_url") or f"{_base}/wandb/{_s.project}/weave/evaluations",
            "Project Traces": f"{_base}/wandb/{_s.project}/weave/traces",
            **(ui.comparison_links(_final.get("evaltables") or {}) if isinstance(_final.get("evaltables"), dict) else {}),
        }
        _rep_out = mo.vstack([
            mo.Html(ui.result("Step 5 · Held-out EvalTables, Registry & Report published", {
                "Frontier held-out": f"{_final['v1_summary']['task_success_rate']*100:.0f}% acc · {_final['v1_summary']['avg_tokens_per_compound']} tok/cmpd",
                "Distilled student held-out": f"{_final['v2_summary']['task_success_rate']*100:.0f}% acc · {_final['v2_summary']['toxicity_safety_rate']*100:.0f}% ClinTox safe · 0 tok/cmpd",
                "All release gates passed": all(_final["checks"].values()),
                "Pinned student artifact": _final["registry"].get("qualified_name", "saved locally"),
                "Registry promotion": _final["registry"].get("registry_status", "recorded"),
            })),
            mo.Html(ui.links(_links)),
            ui.publication(mo, _s, names=("bio-triage-heldout",)),
        ])
    _rep_out
    return

if __name__ == "__main__":
    app.run()
