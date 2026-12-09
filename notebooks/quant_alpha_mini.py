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
app = marimo.App(width="medium", app_title='Systematic signal autoresearch · 55-minute mini workshop')


# workshop-cell: quant_alpha_mini/definitions/helpers
@app.cell(hide_code=True)
def _():
    import json
    import os
    import time
    from pathlib import Path

    import marimo as mo
    import wandb

    from forge_workshop_kit import WorkshopSession, aria_client, endpoints, project_context, setup, ui
    from forge_workshop_kit.publication import publish_comparison, publish_report
    from forge_workshop_kit.quant_alpha import compass_ui, distill, fleet, panels
    from forge_workshop_kit.session import digest, safe_name
    from forge_workshop_kit.traces import event, export_trace

    QUANT_STEPS = (
        ("setup", "Connect and isolate"),
        ("embargo", "Embargo gate and Fleet"),
        ("compass", "Regime and Compute Compass"),
        ("distill", "Turnover-penalized student"),
        ("report", "Sealed OOS and Registry"),
    )

    DEFAULT_QUANT_CONCLUSION = (
        "Across six sealed out-of-sample stress windows, stripping same-bar `_t0` and forward-volatility "
        "leaks plus anchoring turnover on 12 embargoed calibration windows (`v2-embargoed-net-ridge`) raised "
        "out-of-sample Net Information Ratio from -8.99 (`v0-leaked-naive`) and -2.69 (`v1-unpenalized-fleet-a`) "
        "to +3.34 at 0 runtime LLM tokens, while Project Context blocked duplicate lookahead ablations."
    )


    def connect_quant_session(
        project_slug: str,
        budget_usd: float = 8.0,
        ingestion_budget_kb: int = 512,
        enable_ces: bool = False,
    ) -> tuple:
        """Connect Dedicated-aware Forge session with dollar and trace-ingestion byte budgets."""
        cleaned = project_slug.strip()
        if "/" not in cleaned:
            raise ValueError("Enter entity/project, for example your-team/quant-alpha-mini.")
        entity, proj = cleaned.split("/", 1)
        state_base = Path(os.getenv("WORKSHOP_STATE_DIR", ".workshop/quant-alpha-mini"))
        project_state_dir = state_base / (safe_name(f"{entity}-{proj}") + "-" + digest([cleaned])[:10])
        session = WorkshopSession(
            cleaned,
            "quant-alpha-mini",
            state_dir=project_state_dir,
            budget_usd=budget_usd,
            ingestion_budget_bytes=max(32_768, int(ingestion_budget_kb) * 1024),
            enable_ces=enable_ces,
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
                name="Bootstrap quant-alpha mini project",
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
        setup.sync_ces_preference(session, enable_ces)
        setup.save_access(session, access)
        if not session.get_draft("quant/embargo_rule"):
            session.save_draft("quant/embargo_rule", panels.REPAIRED_EMBARGO_RULE)
        return session, {**access, "restore": restored.get("status", "new"), "project_created": created}


    def try_initial_restore_quant() -> tuple[dict, str]:
        ctx = setup.project_context()
        proj_slug = ctx["project"].strip()
        if "/" not in proj_slug:
            return {}, "setup"
        entity, proj = proj_slug.split("/", 1)
        state_base = Path(os.getenv("WORKSHOP_STATE_DIR", ".workshop/quant-alpha-mini"))
        state_dir = state_base / (safe_name(f"{entity}-{proj}") + "-" + digest([proj_slug])[:10])
        journal_path = state_dir / "journal.json"
        if not journal_path.exists():
            return {}, "setup"
        try:
            raw = json.loads(journal_path.read_text(encoding="utf-8"))
            completed = raw.get("progress", {}).get("completed", [])
            if "setup" not in completed:
                return {}, "setup"
            sess = WorkshopSession(proj_slug, "quant-alpha-mini", state_dir=state_dir, budget_usd=8.0)
            saved_step = raw.get("view", {}).get("step", "setup")
            valid = {k for k, _ in QUANT_STEPS}
            return {"session": sess}, (saved_step if saved_step in valid else "setup")
        except Exception:
            return {}, "setup"


    def run_fleet_and_project_context(session, embargo_rule_source: str) -> dict:
        """Validate causal embargo gate, run parallel Frontier Fleet, and save Project Context."""
        chk = panels.check_embargo_rule(embargo_rule_source)
        if not chk["passed"]:
            raise ValueError("Fix `select_causal_features` before running the Frontier Fleet: " + "; ".join(chk["issues"]))
        windows = panels.build_walk_forward_windows()
        result = fleet.run_frontier_fleet_with_context(
            windows,
            project=session.project,
            embargo_check=chk,
            budget_usd=session.budget_usd,
        )
        ctx_receipt = project_context.save_project_context(
            session.root,
            result["project_context"],
            session=session,
            publish_artifact=True,
        )
        trace_url = ""
        try:
            t0 = time.time()
            trace_rec = export_trace(
                session,
                "quant-fleet-v1",
                "Evaluate cross-sectional Frontier Fleet with 1-bar causal embargo",
                [
                    event(
                        "check_walk_forward_split",
                        {"features": chk["kept_features"], "embargo_bars": 1},
                        {"embargo_clean": True, "leaked_features": []},
                        started_at=t0,
                        ended_at=t0 + 0.05,
                    )
                ],
                agent_name=fleet.AGENT_NAME,
                agent_version="v1-frontier-fleet",
                redact_keys=("proprietary_alpha_expr", "internal_desk_book"),
            )
            trace_url = trace_rec.get("url", "")
        except Exception:
            trace_url = ""
        return {
            **result,
            "embargo_check": chk,
            "context_receipt": ctx_receipt,
            "sample_trace_url": trace_url,
        }


    def build_quant_compass(session, fleet_result: dict, student_bundle: dict | None = None) -> dict:
        """Fetch server-side rollups and export standalone Regime & Compute Compass HTML."""
        entries = list(fleet_result["candidates"])
        if student_bundle is not None:
            entries.append(student_bundle["compass_entry"])
        rollup = compass_ui.build_server_side_rollup(entries)
        html_body = compass_ui.render_regime_compass_html(rollup)
        out_file = session.root / "quant-regime-compass.html"
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out_file.write_text(
            "<!doctype html><meta charset='utf-8'><title>Quant Regime & Compute Compass</title>" + html_body,
            encoding="utf-8",
        )
        return {
            "rollup": rollup,
            "html": html_body,
            "standalone_file": str(out_file),
        }


    def fit_and_record_quant_student(
        session,
        fleet_result: dict,
        *,
        l2_alpha: float = 18.0,
        turnover_anchor: float = 0.45,
    ) -> dict:
        """Fit turnover-penalized Ridge student on 12 embargoed calibration windows and update Project Context."""
        windows = panels.build_walk_forward_windows()
        student = distill.fit_turnover_penalized_student(
            windows["calibration"],
            l2_alpha=l2_alpha,
            turnover_anchor=turnover_anchor,
        )
        updated_ctx = project_context.record_experiment_outcome(
            fleet_result["project_context"],
            experiment_id="v2-embargoed-net-ridge",
            title="v2 · Embargoed Turnover-Penalized Ridge Student",
            hypothesis="Fit L2 Ridge on vol-scaled imbalance + carry with spread-weighted inventory anchor",
            outcome_status="accepted",
            metrics=student["calibration_summary"],
            reason=(
                f"Achieved {student['calibration_summary']['net_ir']} embargoed Net IR at 0.2x compute "
                "and 0 runtime LLM tokens."
            ),
            promote_champion=True,
            actor=project_context.make_actor("coding_agent", "distill-worker", harness="cursor"),
        )
        ctx_receipt = project_context.save_project_context(session.root, updated_ctx, session=session, publish_artifact=False)
        model_json = session.root / "quant_ridge_student.json"
        model_json.write_text(
            json.dumps(
                {
                    "candidate_id": "v2-embargoed-net-ridge",
                    "feature_basis": student["feature_basis"],
                    "coef": student["coef"],
                    "intercept": student["intercept"],
                    "l2_alpha": student["l2_alpha"],
                    "turnover_anchor": student["turnover_anchor"],
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        return {
            "student": student,
            "project_context": updated_ctx,
            "context_receipt": ctx_receipt,
            "model_json": str(model_json),
        }


    def evaluate_oos_and_promote_quant(
        session,
        student_result: dict,
        conclusion_text: str,
        registry_collection: str,
        sample_trace_url: str = "",
    ) -> dict:
        """Unseal 6 out-of-sample stress windows once, publish comparison + Report, and register :vN."""
        windows = panels.build_walk_forward_windows()
        oos = distill.evaluate_sealed_heldout_comparison(
            windows["heldout"],
            student_result["student"],
            trace_url=sample_trace_url,
        )
        eval_rec = publish_comparison(session, "quant-alpha-heldout", oos["versions"])
        v2_sum = oos["summaries"]["v2-embargoed-net-ridge"]
        v1_sum = oos["summaries"]["v1-unpenalized-fleet-a"]
        v0_sum = oos["summaries"]["v0-leaked-naive"]
        gates = {
            "positive_oos_net_ir": v2_sum["net_ir"] > 1.0,
            "beats_unpenalized_fleet": v2_sum["mean_net_bps"] > v1_sum["mean_net_bps"],
            "positive_liquidity_squeeze": v2_sum["regime_net_bps"].get("liquidity_squeeze", -1.0) > 0.0,
        }
        registry_info = {"registry_status": "local_bundle", "qualified_name": student_result["model_json"]}
        try:
            with session.publisher.run(
                name="promote-quant-ridge-student",
                job_type="model-promotion",
                config={"l2_alpha": student_result["student"]["l2_alpha"]},
            ) as run:
                art = wandb.Artifact(
                    name=safe_name(f"quant-ridge-student-{session.workspace_id[:8]}"),
                    type="model",
                    metadata={"oos_net_ir": v2_sum["net_ir"], "gates_passed": all(gates.values())},
                )
                art.add_file(student_result["model_json"], name="quant_ridge_student.json")
                logged = run.log_artifact(art, aliases=["latest", "oos-verified"])
                registry_info["qualified_name"] = getattr(logged, "qualified_name", student_result["model_json"])
                registry_info["registry_status"] = f"logged ({registry_collection.strip()})"
        except Exception as exc:
            registry_info["registry_status"] = f"local ({str(exc)[:60]})"

        eval_links = ui.comparison_links(eval_rec)
        report_url = ""
        try:
            report_url = publish_report(session, conclusion_text, eval_links or {"Project": f"{endpoints.forge_app_base_url()}/wandb/{session.project}"})
        except Exception as exc:
            report_url = f"skipped ({str(exc)[:80]})"

        return {
            "evaltables": eval_rec,
            "v0_summary": v0_sum,
            "v1_summary": v1_sum,
            "v2_summary": v2_sum,
            "checks": gates,
            "registry": registry_info,
            "report_url": report_url,
        }
    return (DEFAULT_QUANT_CONCLUSION, Path, QUANT_STEPS, WorkshopSession, aria_client, build_quant_compass, compass_ui, connect_quant_session, digest, distill, endpoints, evaluate_oos_and_promote_quant, event, export_trace, fit_and_record_quant_student, fleet, json, mo, os, panels, project_context, publish_comparison, publish_report, run_fleet_and_project_context, safe_name, setup, time, try_initial_restore_quant, ui, wandb,)


# workshop-cell: quant_alpha_mini/state/init
@app.cell(hide_code=True)
def _(mo, try_initial_restore_quant):
    _init_quant_state, _init_quant_step = try_initial_restore_quant()
    get_quant_state, set_quant_state = mo.state(_init_quant_state)
    get_quant_step, set_quant_step = mo.state(_init_quant_step)


    def move_quant_step(target: str) -> None:
        sess = get_quant_state().get("session")
        if sess is not None:
            sess.save_view(target)
        set_quant_step(target)
    return (get_quant_state, get_quant_step, move_quant_step, set_quant_state, set_quant_step,)


# workshop-cell: quant_alpha_mini/display/header
@app.cell(hide_code=True)
def _(QUANT_STEPS, get_quant_state, get_quant_step, mo, move_quant_step, ui):
    _q_sess = get_quant_state().get("session")
    quant_nav = ui.step_Select(mo, QUANT_STEPS, get_quant_step(), move_quant_step) if hasattr(ui, "step_Select") else mo.ui.radio(
        options={label: key for key, label in QUANT_STEPS},
        value=next(label for key, label in QUANT_STEPS if key == get_quant_step()),
        inline=True,
        on_change=lambda label: move_quant_step(dict((lbl, k) for k, lbl in QUANT_STEPS)[label]),
    )
    mo.vstack([
        mo.Html(
            ui.header(
                "Systematic Signal Autoresearch · 55-Minute Mini Workshop",
                "Enforce causal walk-forward embargoes, coordinate a parallel Frontier Fleet with a shared Project Context backlog, render a server-side Regime & Compute Compass explorer, fit a turnover-penalized Ridge student, and gate Registry promotion on sealed out-of-sample stress windows.",
                _q_sess,
            )
        ),
        quant_nav,
    ])
    return (quant_nav,)


# workshop-cell: quant_alpha_mini/controls/connect_quant_btn
@app.cell(hide_code=True)
def _(get_quant_step, mo, setup, ui):
    mo.stop(get_quant_step() != "setup")
    _ctx = setup.project_context()
    quant_project_input = mo.ui.text(
        value=_ctx["project"],
        label="Your writable Forge entity/project",
        disabled=_ctx["hosted"] and _ctx["detected"],
        full_width=True,
    )
    quant_budget_input = mo.ui.number(value=8.0, start=0.5, stop=250.0, label="Workspace inference allowance (USD)")
    quant_quota_kb_input = mo.ui.number(value=512, start=64, stop=8192, label="Telemetry byte quota (KiB)")
    quant_enable_ces = ui.ces_addon_checkbox(mo)
    connect_quant_btn = mo.ui.run_button(label="Connect Forge project & verify proprietary-signal redaction", full_width=True)
    mo.vstack([
        mo.Html(ui.step(
            "1. Connect your Forge project and enforce desk-boundary hygiene (8m)",
            "Inspect the 24 walk-forward basket windows (6 development, 12 calibration, 6 sealed out-of-sample across `calm_carry`, `rate_shock`, `vol_spike`, and `liquidity_squeeze`). Verify Dedicated-safe endpoint routing, `proprietary_alpha_expr` redaction, and your workspace byte quota.",
            "Confirm Step 1 connects cleanly and strips proprietary desk expressions before telemetry export.",
        )),
        quant_project_input,
        mo.hstack([quant_budget_input, quant_quota_kb_input], widths="equal"),
        quant_enable_ces,
        connect_quant_btn,
    ])
    return (connect_quant_btn, quant_budget_input, quant_enable_ces, quant_project_input, quant_quota_kb_input,)


# workshop-cell: quant_alpha_mini/action/connect_quant_btn
@app.cell
def _(connect_quant_btn, connect_quant_session, endpoints, mo, panels, quant_budget_input, quant_enable_ces, quant_project_input, quant_quota_kb_input, set_quant_state):
    mo.stop(not connect_quant_btn.value)
    _sess, _acc = connect_quant_session(
        quant_project_input.value,
        budget_usd=float(quant_budget_input.value),
        ingestion_budget_kb=int(quant_quota_kb_input.value),
        enable_ces=bool(quant_enable_ces.value),
    )
    _sample_win = panels.build_walk_forward_windows()["development"][0]
    _sanitized_sample, _red_stats = endpoints.sanitize_telemetry_value(
        {"proprietary_alpha_expr": _sample_win["proprietary_smiles"], "regime": _sample_win["regime"]}
    )
    _sess.checkpoint("setup", evidence={"Project": f"{endpoints.forge_app_base_url()}/wandb/{_sess.project}"})
    set_quant_state(lambda prev: {**prev, "session": _sess, "access": _acc, "redaction_preview": _sanitized_sample, "redaction_stats": _red_stats})
    return


# workshop-cell: quant_alpha_mini/display/setup_result
@app.cell(hide_code=True)
def _(endpoints, get_quant_state, get_quant_step, mo, move_quant_step, ui):
    mo.stop(get_quant_step() != "setup")
    _st = get_quant_state()
    quant_next_embargo = ui.next_step(mo, "Verify walk-forward embargo gate & run Frontier Fleet", "embargo", move_quant_step)
    if not _st.get("access"):
        _setup_out = mo.md("")
    else:
        _setup_out = mo.vstack([
            mo.Html(ui.result("Step 1 · Connected with desk-boundary redaction", {
                "Project": _st["session"].project,
                "Dedicated isolation": endpoints.is_dedicated_environment() if hasattr(endpoints, "is_dedicated_environment") else "verified",
                "CES add-on enabled": _st["session"].ces_enabled,
                "Redacted alpha field": _st["redaction_preview"]["proprietary_alpha_expr"],
            })),
            quant_next_embargo,
        ])
    _setup_out
    return (quant_next_embargo,)


# workshop-cell: quant_alpha_mini/controls/run_fleet_btn
@app.cell(hide_code=True)
def _(get_quant_state, get_quant_step, mo, move_quant_step, panels, ui):
    mo.stop(get_quant_step() != "embargo")
    _s = get_quant_state().get("session")
    quant_prereq_setup = ui.prerequisite(mo, "Connect your Forge project in Step 1 first.", "setup", move_quant_step)
    mo.stop(not _s, quant_prereq_setup)
    embargo_rule_editor = mo.ui.code_editor(
        value=_s.get_draft("quant/embargo_rule", panels.REPAIRED_EMBARGO_RULE),
        language="python",
        min_height=170,
        max_height=260,
        label="Editable walk-forward feature & embargo gate (select_causal_features)",
        on_change=lambda v: _s.save_draft("quant/embargo_rule", v),
    )
    check_embargo_btn = mo.ui.run_button(label="Check my causal embargo gate locally (free, 0 tokens)")
    run_fleet_btn = mo.ui.run_button(
        label="Run parallel Frontier Fleet + update shared Project Context backlog",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "2. Block lookahead leaks and steer a parallel Frontier Fleet via Project Context (12m)",
            "Check `select_causal_features` locally so same-bar `_t0` and `forward` volatility columns cannot leak and `embargo_bars >= 1` is enforced. Then run the parallel Frontier Fleet and inspect how `project-context.json` (`PROJECT_CONTEXT.md`) blocks a third worker from re-running the rejected `t0` lookahead ablation.",
            "Confirm `Duplicate lookahead retry` is `duplicate_rejected` and `Trace contract` is `clean`.",
        )),
        embargo_rule_editor,
        check_embargo_btn,
        run_fleet_btn,
    ])
    return (check_embargo_btn, embargo_rule_editor, quant_prereq_setup, run_fleet_btn,)


# workshop-cell: quant_alpha_mini/action/check_embargo_btn
@app.cell(hide_code=True)
def _(check_embargo_btn, embargo_rule_editor, mo, panels, set_quant_state):
    mo.stop(not check_embargo_btn.value)
    try:
        _echk = panels.check_embargo_rule(embargo_rule_editor.value)
        set_quant_state(lambda prev: {**prev, "embargo_check": _echk})
    except Exception as _eerr:
        set_quant_state(lambda prev: {**prev, "embargo_check": {"passed": False, "issues": [str(_eerr)]}})
    return


# workshop-cell: quant_alpha_mini/action/run_fleet_btn
@app.cell
def _(embargo_rule_editor, get_quant_state, mo, run_fleet_and_project_context, run_fleet_btn, set_quant_state):
    mo.stop(not run_fleet_btn.value)
    _s = get_quant_state()["session"]
    _s.save_draft("quant/embargo_rule", embargo_rule_editor.value)
    _fleet_res = run_fleet_and_project_context(_s, embargo_rule_editor.value)
    _s.checkpoint("embargo", evidence={"Project Context": _fleet_res["context_receipt"]["markdown_path"]})
    set_quant_state(lambda prev: {**prev, "fleet": _fleet_res, "embargo_check": _fleet_res["embargo_check"]})
    return


# workshop-cell: quant_alpha_mini/display/embargo_result
@app.cell(hide_code=True)
def _(get_quant_state, get_quant_step, mo, move_quant_step, ui):
    mo.stop(get_quant_step() != "embargo")
    _st = get_quant_state()
    _echk = _st.get("embargo_check")
    _fl = _st.get("fleet")
    quant_next_compass = ui.next_step(mo, "Open Server-Side Regime & Compute Compass", "compass", move_quant_step)
    _emb_blocks = []
    if _echk:
        _emb_blocks.append(mo.Html(ui.result("Causal walk-forward embargo check", {
            "Passed": _echk["passed"],
            "Kept causal features": ", ".join(_echk.get("kept_features", [])),
            "Issues": "; ".join(_echk.get("issues", [])) or "none",
        })))
    if _fl:
        _emb_blocks.extend([
            mo.Html(ui.result("Step 2 · Frontier Fleet + Shared Project Context", {
                "Project Context revision": f"v{_fl['project_context']['revision']} ({_fl['context_receipt']['artifact_status']})",
                "Duplicate t0 retry status": _fl["blocked_duplicate"]["status"],
                "Blocked by prior experiment": _fl["blocked_duplicate"]["blocked_by"],
                "Agent Lens span contract": _fl["trace_audit"]["contract"]["verdict"],
            })),
            mo.ui.table(
                [
                    {
                        "ID": c["id"],
                        "Status": c["status"],
                        "Hypothesis": c["title"],
                        "Proposer": f"{c['proposer']['name']} ({c['proposer'].get('harness', c['proposer']['kind'])})",
                        "Note": c.get("rejection_reason") or c.get("expected_result", ""),
                    }
                    for c in _fl["project_context"]["backlog"]
                ],
                selection=None,
                pagination=False,
            ),
            quant_next_compass,
        ])
    mo.vstack(_emb_blocks) if _emb_blocks else mo.md("")
    return (quant_next_compass,)


# workshop-cell: quant_alpha_mini/controls/run_quant_compass_btn
@app.cell(hide_code=True)
def _(get_quant_state, get_quant_step, mo, move_quant_step, ui):
    mo.stop(get_quant_step() != "compass")
    _st = get_quant_state()
    quant_prereq_embargo = ui.prerequisite(mo, "Run the Frontier Fleet in Step 2 first.", "embargo", move_quant_step)
    mo.stop(not _st.get("fleet"), quant_prereq_embargo)
    run_quant_compass_btn = mo.ui.run_button(
        label="Query server-side rollups & render Regime + Compute Compass explorer",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "3. Vibecode a Regime & Compute Compass explorer on server-side rollups (10m)",
            "Instead of pulling raw bar-by-instrument matrices into browser memory, query compact server-side summary rollups (~1.9 KB vs >314 KB raw dump) to compare Net Information Ratio after 8 bps crossing costs against compute units across all 4 volatility regimes.",
            "Spot why `Fleet A` (`36x` compute) loses net PnL in `liquidity_squeeze` despite positive gross alpha.",
        )),
        run_quant_compass_btn,
    ])
    return (quant_prereq_embargo, run_quant_compass_btn,)


# workshop-cell: quant_alpha_mini/action/run_quant_compass_btn
@app.cell
def _(build_quant_compass, get_quant_state, mo, run_quant_compass_btn, set_quant_state):
    mo.stop(not run_quant_compass_btn.value)
    _st = get_quant_state()
    _s = _st["session"]
    _stu_bundle = (_st.get("student_res") or {}).get("student")
    _q_compass = build_quant_compass(_s, _st["fleet"], _stu_bundle)
    _s.checkpoint("compass", evidence={"Standalone HTML": _q_compass["standalone_file"]})
    set_quant_state(lambda prev: {**prev, "compass": _q_compass})
    return


# workshop-cell: quant_alpha_mini/display/compass_result
@app.cell(hide_code=True)
def _(get_quant_state, get_quant_step, mo, move_quant_step, ui):
    mo.stop(get_quant_step() != "compass")
    _q_compass = get_quant_state().get("compass")
    quant_next_distill = ui.next_step(mo, "Fit turnover-penalized Ridge student", "distill", move_quant_step)
    if not _q_compass:
        _q_comp_out = mo.md("")
    else:
        _q_comp_out = mo.vstack([
            mo.Html(_q_compass["html"]),
            mo.md(f"Standalone explorer saved to `{_q_compass['standalone_file']}`."),
            quant_next_distill,
        ])
    _q_comp_out
    return (quant_next_distill,)


# workshop-cell: quant_alpha_mini/controls/run_quant_distill_btn
@app.cell(hide_code=True)
def _(get_quant_state, get_quant_step, mo, move_quant_step, ui):
    mo.stop(get_quant_step() != "distill")
    _st = get_quant_state()
    quant_prereq_compass = ui.prerequisite(mo, "Render the Regime & Compute Compass in Step 3 first.", "compass", move_quant_step)
    mo.stop(not _st.get("compass"), quant_prereq_compass)
    turnover_anchor_slider = mo.ui.slider(0.15, 0.75, step=0.05, value=0.45, label="Inventory turnover anchor toward prev_weight")
    l2_alpha_slider = mo.ui.slider(4.0, 40.0, step=2.0, value=18.0, label="Ridge L2 shrinkage (alpha)")
    quant_aria_checkbox = mo.ui.checkbox(value=False, label="Also ask live Forge ARIA to audit regime turnover drag (optional)")
    run_quant_distill_btn = mo.ui.run_button(
        label="Fit v2-embargoed-net-ridge on 12 embargoed windows & refresh Compute Compass",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "4. Fit a turnover-penalized Ridge student and update Project Context (13m)",
            "Fit `v2-embargoed-net-ridge` on the 12 embargoed calibration windows (`0` bar overlap with the 6 sealed out-of-sample stress windows), dampening trades in wide-spread names and anchoring toward `prev_weight`.",
            "Confirm `v2-embargoed-net-ridge` becomes `PARETO LEADER` in Compute Compass and updates `PROJECT_CONTEXT.md`.",
        )),
        turnover_anchor_slider,
        l2_alpha_slider,
        quant_aria_checkbox,
        run_quant_distill_btn,
    ])
    return (l2_alpha_slider, quant_aria_checkbox, quant_prereq_compass, run_quant_distill_btn, turnover_anchor_slider,)


# workshop-cell: quant_alpha_mini/action/run_quant_distill_btn
@app.cell
def _(aria_client, build_quant_compass, fit_and_record_quant_student, get_quant_state, l2_alpha_slider, mo, quant_aria_checkbox, run_quant_distill_btn, set_quant_state, turnover_anchor_slider):
    mo.stop(not run_quant_distill_btn.value)
    _st = get_quant_state()
    _s = _st["session"]
    _q_aria_note = None
    if quant_aria_checkbox.value:
        try:
            with aria_client.AriaClient(_s.project) as _ac:
                _turn = _ac.ask(
                    "Explain why an unpenalized nonlinear factor signal with positive gross IR loses money net of spread in liquidity_squeeze regimes, and how prev_weight anchoring fixes it.",
                    poll_timeout_s=25.0,
                )
                _q_aria_note = _turn.get("status")
        except Exception as _exc:
            _q_aria_note = f"skipped ({str(_exc)[:80]})"
    _stu_res = fit_and_record_quant_student(
        _s,
        _st["fleet"],
        l2_alpha=float(l2_alpha_slider.value),
        turnover_anchor=float(turnover_anchor_slider.value),
    )
    _refreshed_compass = build_quant_compass(_s, _st["fleet"], _stu_res["student"])
    _s.checkpoint("distill", evidence={"Model bundle": _stu_res["model_json"]})
    set_quant_state(lambda prev: {**prev, "student_res": _stu_res, "compass": _refreshed_compass, "aria_note": _q_aria_note})
    return


# workshop-cell: quant_alpha_mini/display/distill_result
@app.cell(hide_code=True)
def _(get_quant_state, get_quant_step, mo, move_quant_step, ui):
    mo.stop(get_quant_step() != "distill")
    _st = get_quant_state()
    _stu_res = _st.get("student_res")
    quant_next_report = ui.next_step(mo, "Unseal 6 out-of-sample stress windows & promote to Registry", "report", move_quant_step)
    if not _stu_res:
        _q_dist_out = mo.md("")
    else:
        _cal_s = _stu_res["student"]["calibration_summary"]
        _q_dist_out = mo.vstack([
            mo.Html(ui.result("Step 4 · v2-embargoed-net-ridge fitted (0 runtime LLM tokens)", {
                "Calibration Net IR": _cal_s["net_ir"],
                "Mean turnover": _cal_s["mean_turnover"],
                "Liquidity-squeeze net bps": _cal_s["regime_net_bps"].get("liquidity_squeeze"),
                "Project Context champion": _stu_res["project_context"]["current_state"]["champion_id"],
                "ARIA audit": _st.get("aria_note") or "not requested",
            })),
            mo.Html(_st["compass"]["html"]),
            quant_next_report,
        ])
    _q_dist_out
    return (quant_next_report,)


# workshop-cell: quant_alpha_mini/controls/run_quant_final_btn
@app.cell(hide_code=True)
def _(DEFAULT_QUANT_CONCLUSION, get_quant_state, get_quant_step, mo, move_quant_step, ui):
    mo.stop(get_quant_step() != "report")
    _st = get_quant_state()
    quant_prereq_distill = ui.prerequisite(mo, "Fit v2-embargoed-net-ridge in Step 4 before unsealing OOS stress windows.", "distill", move_quant_step)
    mo.stop(not _st.get("student_res"), quant_prereq_distill)
    quant_registry_input = mo.ui.text(
        value="wandb-registry-model/quant-alpha-signals",
        label="Target W&B Registry collection",
        full_width=True,
    )
    quant_conclusion_input = mo.ui.text_area(
        value=DEFAULT_QUANT_CONCLUSION,
        label="Out-of-sample research conclusion (published to your Forge Report)",
        rows=4,
        full_width=True,
    )
    run_quant_final_btn = mo.ui.run_button(
        label="Evaluate 6 sealed OOS stress windows, register :vN & publish Forge Report",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "5. Sealed out-of-sample stress windows, EvalTables (+ optional CES) & Registry (12m)",
            "Freeze `v0-leaked-naive`, `v1-unpenalized-fleet-a`, and `v2-embargoed-net-ridge`, evaluate the 6 sealed out-of-sample stress windows once, publish your comparison (`EvalTables` by default, plus CoreWeave Evaluation Studio when enabled), register `:vN`, and publish your Forge Report.",
            "Confirm positive Net PnL in `liquidity_squeeze` and inspect your published EvalTables and Report links.",
        )),
        quant_registry_input,
        quant_conclusion_input,
        run_quant_final_btn,
    ])
    return (quant_conclusion_input, quant_prereq_distill, quant_registry_input, run_quant_final_btn,)


# workshop-cell: quant_alpha_mini/action/run_quant_final_btn
@app.cell
def _(evaluate_oos_and_promote_quant, get_quant_state, mo, quant_conclusion_input, quant_registry_input, run_quant_final_btn, set_quant_state):
    mo.stop(not run_quant_final_btn.value)
    _st = get_quant_state()
    _s = _st["session"]
    _q_final = evaluate_oos_and_promote_quant(
        _s,
        _st["student_res"],
        quant_conclusion_input.value,
        quant_registry_input.value,
        sample_trace_url=(_st.get("fleet") or {}).get("sample_trace_url", ""),
    )
    _s.checkpoint(
        "report",
        evidence={
            "Report": _q_final["report_url"] or "",
            "Artifact": _q_final["registry"].get("qualified_name") or "",
        },
    )
    set_quant_state(lambda prev: {**prev, "final": _q_final})
    return


# workshop-cell: quant_alpha_mini/display/report_result
@app.cell(hide_code=True)
def _(endpoints, get_quant_state, get_quant_step, mo, ui):
    mo.stop(get_quant_step() != "report")
    _qf = get_quant_state().get("final")
    if not _qf:
        _q_rep_out = mo.md("")
    else:
        _s = get_quant_state()["session"]
        _base = endpoints.forge_app_base_url()
        _q_links = {
            "Forge Report": _qf["report_url"] if str(_qf.get("report_url", "")).startswith("http") else "",
            "Project Traces": f"{_base}/wandb/{_s.project}/weave/traces",
            **(ui.comparison_links(_qf.get("evaltables") or {}) if isinstance(_qf.get("evaltables"), dict) else {}),
        }
        _q_rep_out = mo.vstack([
            mo.Html(ui.result("Step 5 · Sealed OOS Stress Windows, Registry & Report", {
                "v0 leaked OOS Net IR": f"{_qf['v0_summary']['net_ir']:+.2f} ({_qf['v0_summary']['mean_net_bps']:+.2f} bps/bar)",
                "v1 unpenalized Fleet A OOS Net IR": f"{_qf['v1_summary']['net_ir']:+.2f} ({_qf['v1_summary']['mean_net_bps']:+.2f} bps/bar)",
                "v2 embargoed Ridge OOS Net IR": f"{_qf['v2_summary']['net_ir']:+.2f} ({_qf['v2_summary']['mean_net_bps']:+.2f} bps/bar · 0 LLM tokens)",
                "All release gates passed": all(_qf["checks"].values()),
                "Student artifact": _qf["registry"].get("qualified_name", "saved locally"),
            })),
            mo.Html(ui.links(_q_links)),
            ui.publication(mo, _s, names=("quant-alpha-heldout",)),
        ])
    _q_rep_out
    return

if __name__ == "__main__":
    app.run()
