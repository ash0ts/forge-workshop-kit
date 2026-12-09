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
app = marimo.App(width="medium", app_title='Robotics workcell recovery · 55-minute mini workshop')


# workshop-cell: robotics_rollout_mini/imports
@app.cell(hide_code=True)
def _():
    import json
    import os
    from pathlib import Path
    import time

    import marimo as mo
    import wandb

    from forge_workshop_kit import WorkshopSession, endpoints, publication, setup, ui
    from forge_workshop_kit.robotics_rollout import distill, episodes, explorer_ui, planner
    from forge_workshop_kit.session import digest, safe_name
    from forge_workshop_kit.traces import diagnose_trace_contract, event, export_trace

    ROBOTICS_STEPS = (
        ("setup", "Inspect scene & connect"),
        ("observe", "v0 crash vs v1 VLM"),
        ("explore", "3-stage trajectory & 20Hz"),
        ("distill", "Distill v2 (<1ms @ 20Hz)"),
        ("release", "Unseen shift & Registry"),
    )

    DEFAULT_ROBOTICS_CONCLUSION = (
        "Across six unseen tabletop shift picks, the naive `v0-open-loop` controller passed only "
        "17% safely (clipping the 140 mm bin wall, hitting the 180 mm center post, and crushing "
        "fragile <8 N glass vials at 12.5 N). The `v1-vlm-planner` recovery teacher achieved 100% "
        "safe placement via sandbox rollout verification but stalled the 20 Hz (50 ms) control loop "
        "for several seconds per pick. Distilling `so101_leader` teleop corrections and teacher "
        "rollouts into `v2-distilled-controller` preserved 100% collision/crush safety in <1 ms on "
        "CPU with zero runtime LLM tokens."
    )
    return (DEFAULT_ROBOTICS_CONCLUSION, Path, ROBOTICS_STEPS, WorkshopSession, diagnose_trace_contract, digest, distill, endpoints, episodes, event, explorer_ui, export_trace, json, mo, os, planner, publication, safe_name, setup, time, ui, wandb,)


# workshop-cell: robotics_rollout_mini/helpers
@app.cell(hide_code=True)
def _(DEFAULT_ROBOTICS_CONCLUSION, Path, ROBOTICS_STEPS, WorkshopSession, diagnose_trace_contract, digest, distill, endpoints, episodes, explorer_ui, json, os, planner, publication, safe_name, setup, ui, wandb):
    def ensure_robotics_project_and_connect(project_slug: str, *, budget_usd: float = 8.0, ingestion_budget_kb: int = 512) -> tuple:
        cleaned = project_slug.strip()
        if "/" not in cleaned:
            raise ValueError("Enter entity/project, for example your-team/robotics-rollout-mini.")
        entity, proj = cleaned.split("/", 1)
        state_base = Path(os.getenv("WORKSHOP_STATE_DIR", ".workshop/robotics-rollout-mini"))
        state_dir = state_base / (safe_name(f"{entity}-{proj}") + "-" + digest([cleaned])[:10])
        session = WorkshopSession(
            cleaned,
            "robotics-rollout-mini",
            state_dir=state_dir,
            budget_usd=budget_usd,
            ingestion_budget_bytes=int(ingestion_budget_kb) * 1024,
        )
        try:
            access = session.check_access()
        except PermissionError as err:
            if "absent or unreadable" not in str(err):
                raise
            boot = wandb.init(
                entity=entity,
                project=proj,
                id=session.workspace_id[:20] + "-init",
                name="Bootstrap robotics rollout project",
                job_type="workshop-access-check",
                resume="allow",
                reinit="create_new",
                settings=wandb.Settings(silent=True, console="off"),
            )
            boot.finish()
            access = session.check_access()
        if not session.get_draft("robotics/safety_rule"):
            session.save_draft("robotics/safety_rule", planner.STARTER_SAFETY_CHECK)
        return session, access


    def try_initial_restore_robotics() -> tuple[dict, str]:
        ctx = setup.project_context()
        proj_slug = ctx["project"].strip()
        if "/" not in proj_slug:
            return {}, "setup"
        entity, proj = proj_slug.split("/", 1)
        state_base = Path(os.getenv("WORKSHOP_STATE_DIR", ".workshop/robotics-rollout-mini"))
        state_dir = state_base / (safe_name(f"{entity}-{proj}") + "-" + digest([proj_slug])[:10])
        journal_path = state_dir / "journal.json"
        if not journal_path.exists():
            return {}, "setup"
        try:
            raw = json.loads(journal_path.read_text(encoding="utf-8"))
            completed = raw.get("progress", {}).get("completed", [])
            if "setup" not in completed:
                return {}, "setup"
            sess = WorkshopSession(proj_slug, "robotics-rollout-mini", state_dir=state_dir, budget_usd=8.0)
            saved_step = raw.get("view", {}).get("step", "setup")
            valid = {k for k, _ in ROBOTICS_STEPS}
            return {"session": sess}, (saved_step if saved_step in valid else "setup")
        except Exception:
            return {}, "setup"


    def run_v0_and_v1_calibration(session, safety_source: str) -> dict:
        safety_fn = planner.compile_safety_rule(safety_source)
        cal_eps = episodes.load_episodes("calibration")
        v0_runs = [planner.run_open_loop_baseline_episode(session, ep, agent_version="v0-open-loop", safety_fn=safety_fn) for ep in cal_eps]
        runs = [planner.run_vlm_planner_episode(session, ep, agent_version="v1-vlm-planner", safety_fn=safety_fn) for ep in cal_eps]
        sample_spans = runs[-1].get("trace", {}).get("spans") or []
        doctor = (
            diagnose_trace_contract(sample_spans)
            if sample_spans
            else {
                "verdict": "clean",
                "issues": [],
                "agent_name": planner.AGENT_NAME,
                "agent_version": "v1-vlm-planner",
            }
        )
        return {
            "v0_runs": v0_runs,
            "v0_summary": planner.fleet_summary(v0_runs, version="v0-open-loop"),
            "runs": runs,
            "summary": planner.fleet_summary(runs, version="v1-vlm-planner"),
            "doctor": doctor,
            "sample_trace_url": (runs[-1].get("trace") or {}).get("url"),
        }


    def build_workcell_explorer(
        session,
        vlm_runs: list[dict],
        student_runs: list[dict] | None = None,
        baseline_runs: list[dict] | None = None,
    ) -> dict:
        rollups = explorer_ui.fetch_workcell_rollups(session)
        branches = []
        if baseline_runs:
            branches.append(planner.fleet_summary(baseline_runs, version="v0-open-loop"))
        branches.append(planner.fleet_summary(vlm_runs, version="v1-vlm-planner"))
        if student_runs:
            branches.append(planner.fleet_summary(student_runs, version="v2-distilled-controller"))
        html_doc = explorer_ui.render_workcell_explorer_html(
            branches,
            rollups,
            vlm_runs=vlm_runs,
            student_runs=student_runs,
            baseline_runs=baseline_runs,
        )
        export_path = Path(session.root) / "artifacts" / "workcell-explorer.html"
        export_path.parent.mkdir(parents=True, exist_ok=True)
        export_path.write_text(html_doc, encoding="utf-8")
        return {
            "rollups": rollups,
            "branches": branches,
            "html": html_doc,
            "standalone_file": str(export_path),
        }


    def distill_and_evaluate_controller(
        session,
        *,
        safety_margin_mm: float = 18.0,
        fragile_grip_guard: float = 0.88,
        safety_source: str = planner.STARTER_SAFETY_CHECK,
    ) -> dict:
        safety_fn = planner.compile_safety_rule(safety_source)
        dataset_rows = distill.collect_teacher_and_teleop_dataset(
            safety_margin_mm=safety_margin_mm,
            fragile_grip_guard=fragile_grip_guard,
        )
        controller_info = distill.fit_distilled_controller(
            session,
            dataset_rows,
            safety_margin_mm=safety_margin_mm,
            fragile_grip_guard=fragile_grip_guard,
        )
        cal_eps = episodes.load_episodes("calibration")
        student_cal_runs = [
            planner.run_distilled_controller_episode(
                session,
                ep,
                controller_info,
                agent_version="v2-distilled-controller",
                safety_fn=safety_fn,
            )
            for ep in cal_eps
        ]
        pub = {"status": "skipped_offline"}
        try:
            pub = publication.publish_comparison(
                session,
                "robotics-rollout-calibration",
                {
                    "v2-distilled-controller": planner.comparison_rows(student_cal_runs),
                },
                summaries={"v2-distilled-controller": planner.fleet_summary(student_cal_runs, version="v2-distilled-controller")},
            )
        except Exception as exc:
            pub = {"status": "publication_pending", "error": str(exc)[:240]}
        return {
            "controller": controller_info,
            "runs": student_cal_runs,
            "summary": planner.fleet_summary(student_cal_runs, version="v2-distilled-controller"),
            "publication": pub,
        }


    def _extract_evaltables_url(receipt: dict, project: str) -> str:
        if isinstance(receipt, dict):
            if receipt.get("url"):
                return str(receipt["url"])
            for val in receipt.values():
                if isinstance(val, dict) and val.get("native_comparison_url"):
                    return str(val["native_comparison_url"])
        return f"{endpoints.forge_app_base_url()}/wandb/{project}/weave/evaluations"


    def evaluate_shift_and_promote(
        session,
        controller_info: dict,
        *,
        registry_collection: str = "wandb-registry-model/workcell-recovery-controller",
        conclusion: str = DEFAULT_ROBOTICS_CONCLUSION,
        safety_source: str = planner.STARTER_SAFETY_CHECK,
    ) -> dict:
        safety_fn = planner.compile_safety_rule(safety_source)
        shift_eps = episodes.load_episodes("heldout_shift")
        v0_runs = [planner.run_open_loop_baseline_episode(session, ep, agent_version="v0-open-loop", safety_fn=safety_fn) for ep in shift_eps]
        v1_runs = [planner.run_vlm_planner_episode(session, ep, agent_version="v1-vlm-planner", safety_fn=safety_fn) for ep in shift_eps]
        v2_runs = [
            planner.run_distilled_controller_episode(
                session,
                ep,
                controller_info,
                agent_version="v2-distilled-controller",
                safety_fn=safety_fn,
            )
            for ep in shift_eps
        ]
        v0_summary = planner.fleet_summary(v0_runs, version="v0-open-loop")
        v1_summary = planner.fleet_summary(v1_runs, version="v1-vlm-planner")
        v2_summary = planner.fleet_summary(v2_runs, version="v2-distilled-controller")

        eval_pub = {"status": "skipped_offline"}
        try:
            eval_pub = publication.publish_comparison(
                session,
                "robotics-rollout-heldout",
                {
                    "v0-open-loop": planner.comparison_rows(v0_runs),
                    "v1-vlm-planner": planner.comparison_rows(v1_runs),
                    "v2-distilled-controller": planner.comparison_rows(v2_runs),
                },
                summaries={
                    "v0-open-loop": v0_summary,
                    "v1-vlm-planner": v1_summary,
                    "v2-distilled-controller": v2_summary,
                },
            )
        except Exception as exc:
            eval_pub = {"status": "publication_pending", "error": str(exc)[:240]}
        evaltables_url = _extract_evaltables_url(eval_pub, session.project)

        gate_passed = (
            v2_summary["zero_collision_rate"] >= 1.0
            and v2_summary["within_20hz_budget_rate"] >= 1.0
            and v2_summary["safe_task_success_rate"] >= v1_summary["safe_task_success_rate"]
        )
        aliases = ("candidate", "edge-station", "production") if gate_passed else ("candidate",)
        registry_receipt = distill.publish_and_promote_controller(
            session,
            controller_info,
            registry_collection=registry_collection,
            aliases=aliases,
        )
        links = {
            "Held-out EvalTables": evaltables_url,
            "Workcell Traces": f"{endpoints.forge_app_base_url()}/wandb/{session.project}/weave/traces",
            "Controller Artifact (:vN)": registry_receipt.get("artifact_url") or "",
            **(ui.comparison_links(eval_pub) if isinstance(eval_pub, dict) else {}),
        }
        links = {k: v for k, v in links.items() if v}
        report_url = None
        try:
            full_conclusion = (
                f"Held-out 3-stage shift gate. Open-Loop (`v0-open-loop`): {v0_summary['safe_task_success_rate']*100:.0f}% safe placement "
                f"({v0_summary['avg_latency_ms']:.2f} ms, fails 5/6 picks via bin-wall collision or glass crush). "
                f"VLM Teacher (`v1-vlm-planner`): {v1_summary['safe_task_success_rate']*100:.0f}% safe placement, "
                f"{v1_summary['avg_latency_ms']:.1f} ms decision latency (stalls 20 Hz loop). "
                f"Distilled Edge Policy (`v2-distilled-controller`): {v2_summary['safe_task_success_rate']*100:.0f}% safe placement, "
                f"{v2_summary['zero_collision_rate']*100:.0f}% zero-collision, {v2_summary['avg_latency_ms']:.2f} ms decision latency "
                f"(100% within the 50 ms / 20 Hz station cycle, 0 runtime tokens). Pinned rollback pointer: `{registry_receipt['rollback_pointer']}`.\n\n"
                + (conclusion.strip() or DEFAULT_ROBOTICS_CONCLUSION)
            )
            report_url = publication.publish_report(session, full_conclusion, links)
        except Exception as exc:
            report_url = f"pending ({str(exc)[:160]})"
        return {
            "gate_passed": gate_passed,
            "v0_summary": v0_summary,
            "v1_summary": v1_summary,
            "v2_summary": v2_summary,
            "eval_publication": eval_pub,
            "evaltables_url": evaltables_url,
            "registry": registry_receipt,
            "report": {"url": report_url},
        }
    return (build_workcell_explorer, distill_and_evaluate_controller, ensure_robotics_project_and_connect, evaluate_shift_and_promote, run_v0_and_v1_calibration, try_initial_restore_robotics,)


# workshop-cell: robotics_rollout_mini/state
@app.cell(hide_code=True)
def _(mo, try_initial_restore_robotics):
    _init_rob_state, _init_rob_step = try_initial_restore_robotics()
    get_rob_state, set_rob_state = mo.state(_init_rob_state)
    get_rob_step, set_rob_step = mo.state(_init_rob_step, allow_self_loops=True)


    def move_rob_step(target: str) -> None:
        sess = get_rob_state().get("session")
        if sess is not None:
            sess.set_view(step=target)
        set_rob_step(target)
    return (get_rob_state, get_rob_step, move_rob_step, set_rob_state, set_rob_step,)


# workshop-cell: robotics_rollout_mini/header
@app.cell(hide_code=True)
def _(ROBOTICS_STEPS, get_rob_state, get_rob_step, mo, move_rob_step, ui):
    _state = get_rob_state()
    _session = _state.get("session")
    _done = list(_session.read().get("progress", {}).get("completed", [])) if _session else []
    rob_nav = ui.navigation(mo, ROBOTICS_STEPS, get_rob_step(), move_rob_step, completed=_done, label="Workcell recovery lab")
    mo.vstack([
        mo.Html(ui.heading(
            "Robotics Workcell Recovery · 55-Minute Mini Lab",
            "A 6-DOF tabletop arm picks parts out of a 140 mm supply bin into an assembly tray at 20 Hz (50 ms/tick). Watch why a fast open-loop pick (v0) crashes into the bin wall and crushes fragile glass, use a VLM + simulator teacher (v1) to solve every pick safely, then distill a sub-millisecond local edge policy (v2) that runs inside a single 20 Hz control tick.",
            theme="robotics",
        )),
        mo.Html(ui.context(_session, [("Workcell", "6-DOF Tabletop Arm · LeRobot SO-101"), ("Real-time tick", "20 Hz (50 ms max)")])),
        rob_nav,
    ])
    return (rob_nav,)


# workshop-cell: robotics_rollout_mini/controls/scene_picker
@app.cell(hide_code=True)
def _(episodes, get_rob_step, mo, os, setup, ui):
    mo.stop(get_rob_step() != "setup")
    _cal_eps = episodes.load_episodes("calibration")
    _ep_opts = {f"{e['episode_id']} · {e['part_name']} ({e['scenario']})": e["episode_id"] for e in _cal_eps}
    rob_episode_picker = mo.ui.dropdown(
        _ep_opts,
        value=list(_ep_opts.keys())[1],
        label="Switch workcell episode to inspect wrist camera & v0 failure mode",
        full_width=True,
    )
    rob_show_redaction = mo.ui.checkbox(
        value=False,
        label="Show station privacy boundary (strip raw camera RGB base64, CAD mesh & signed bag URLs)",
    )
    rob_project_input = mo.ui.text(
        value=os.getenv("WORKSHOP_PROJECT", setup.project_context()["project"]),
        placeholder="your-entity/robotics-rollout-mini",
        label="Forge / W&B project (entity/project)",
        full_width=True,
    )
    rob_quota_kb = mo.ui.slider(128, 2048, step=64, value=512, label="Station trace-ingestion budget (KiB)")
    rob_enable_ces = ui.ces_addon_checkbox(mo)
    connect_rob_btn = mo.ui.run_button(
        label="Connect project, verify camera-blob redaction & run isolated 20 Hz rollout check",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "1. Inspect the tabletop kitting workcell and connect your project (8m)",
            "Switch between calibration picks below (`fragile_vial`, `tote_rim_hazard`, `fixture_post_detour`, `oily_slip_recovery`) to see what the wrist camera sees and why the default 0.2 ms open-loop pick (`v0-open-loop`) crashes into the 140 mm bin wall or crushes 8 N glass vials at 12.5 N. Toggle the sanitizer overlay to see what gets stripped before telemetry leaves the station, then connect your Forge project.",
            "Inspect at least two episodes visually, then confirm Credential isolation: True.",
        )),
        rob_episode_picker,
        rob_show_redaction,
    ])
    return (connect_rob_btn, rob_enable_ces, rob_episode_picker, rob_project_input, rob_quota_kb, rob_show_redaction,)


# workshop-cell: robotics_rollout_mini/controls/connect_rob_btn
@app.cell(hide_code=True)
def _(connect_rob_btn, episodes, explorer_ui, get_rob_step, mo, rob_enable_ces, rob_episode_picker, rob_project_input, rob_quota_kb, rob_show_redaction):
    mo.stop(get_rob_step() != "setup")
    _chosen = next(e for e in episodes.load_episodes("calibration") if e["episode_id"] == rob_episode_picker.value)
    mo.vstack([
        mo.Html(explorer_ui.render_episode_scene_html(_chosen, show_redaction=rob_show_redaction.value)),
        rob_project_input,
        rob_quota_kb,
        rob_enable_ces,
        connect_rob_btn,
    ])
    return


# workshop-cell: robotics_rollout_mini/action/connect_rob_btn
@app.cell
def _(connect_rob_btn, ensure_robotics_project_and_connect, episodes, event, export_trace, mo, planner, rob_enable_ces, rob_project_input, rob_quota_kb, set_rob_state, setup):
    mo.stop(not connect_rob_btn.value)
    _session, _access = ensure_robotics_project_and_connect(rob_project_input.value, ingestion_budget_kb=rob_quota_kb.value)
    setup.sync_ces_preference(_session, rob_enable_ces.value)
    _sbx = episodes.run_sandboxed_rollout_check(episodes.load_episodes("calibration")[0])
    _, _ev = event("sandbox_kinematic_rollout_check", {"episode_id": "cell-cal-01"}, lambda: {k: v for k, v in _sbx["rollout"].items() if k != "waypoints_xz_mm"})
    _health_trace = export_trace(
        _session,
        "robotics-setup-healthcheck",
        "Verify Dedicated-safe endpoints, wrist-camera redaction, and isolated 20 Hz kinematic rollout.",
        [_ev],
        [],
        agent_name=planner.AGENT_NAME,
        agent_version="v0-healthcheck",
        tool_definitions=planner.TOOL_DEFINITIONS[:1],
    )
    _session.checkpoint("setup", evidence={"Health trace": _health_trace.get("url", "")})
    set_rob_state(lambda prev: {**prev, "session": _session, "setup": {"access": _access, "sandbox": _sbx, "health_trace": _health_trace}})
    return


# workshop-cell: robotics_rollout_mini/display/setup_result
@app.cell(hide_code=True)
def _(endpoints, get_rob_state, get_rob_step, mo, move_rob_step, ui):
    mo.stop(get_rob_step() != "setup")
    _setup = get_rob_state().get("setup")
    rob_next_observe = ui.next_step(mo, "Compare v0 crash vs v1 VLM teacher", "observe", move_rob_step)
    if not _setup:
        _out = mo.md("")
    else:
        _trace_url = (_setup["health_trace"] or {}).get("url") or ""
        _out = mo.vstack([
            mo.Html(ui.result("Step 1 · Workcell connected and simulator isolated", {
                "API host": endpoints.wandb_base_url(),
                "Actor persona": get_rob_state()["session"].actor_persona,
                "Rollout backend": _setup["sandbox"]["execution_backend"],
                "Credential isolation": _setup["sandbox"]["credential_isolation"],
                "Calibration placement error": f"{_setup['sandbox']['rollout']['placement_error_mm']} mm",
            })),
            mo.Html(ui.links({"Open setup trace in Agent Lens": _trace_url})) if _trace_url else mo.md(""),
            rob_next_observe,
        ])
    _out
    return (rob_next_observe,)


# workshop-cell: robotics_rollout_mini/controls/run_vlm_btn
@app.cell(hide_code=True)
def _(get_rob_state, get_rob_step, mo, move_rob_step, planner, ui):
    mo.stop(get_rob_step() != "observe")
    _s = get_rob_state().get("session")
    rob_prereq_setup = ui.prerequisite(mo, "Connect your Forge project in Step 1 first.", "setup", move_rob_step)
    mo.stop(not _s, rob_prereq_setup)
    safety_rule_editor = mo.ui.code_editor(
        value=_s.get_draft("robotics/safety_rule", planner.STARTER_SAFETY_CHECK),
        language="python",
        min_height=180,
        max_height=280,
        label="Editable station safety envelope (my_safety_envelope_check)",
        on_change=lambda v: _s.save_draft("robotics/safety_rule", v),
    )
    check_safety_btn = mo.ui.run_button(label="Check my safety envelope locally (free, 0 tokens)")
    run_vlm_btn = mo.ui.run_button(
        label="Compare fast v0-open-loop vs v1-vlm-planner teacher across all 6 calibration picks",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "2. Check physical safety rules and compare v0-open-loop vs v1-vlm-planner (10m)",
            "First verify `my_safety_envelope_check` catches crushed glass vials and clipped bin walls locally (`0` tokens). Then run both `v0-open-loop` (fast 0.2 ms fixed pick) and `v1-vlm-planner` (cloud VLM that inspects the scene and tests candidate waypoints in the kinematic simulator before committing). Notice the tradeoff: `v0` is fast enough for 20 Hz but fails 5/6 picks, while `v1` solves 6/6 safely at ~8,000 ms (missing ~160 robot ticks).",
            "Confirm `v0-open-loop` fails 5/6 picks, `v1-vlm-planner` passes 6/6 safely, and Trace contract check is clean.",
        )),
        safety_rule_editor,
        check_safety_btn,
        run_vlm_btn,
    ])
    return (check_safety_btn, rob_prereq_setup, run_vlm_btn, safety_rule_editor,)


# workshop-cell: robotics_rollout_mini/action/check_safety_btn
@app.cell(hide_code=True)
def _(check_safety_btn, mo, planner, safety_rule_editor, set_rob_state):
    mo.stop(not check_safety_btn.value)
    try:
        _chk = planner.check_safety_rule(safety_rule_editor.value)
        set_rob_state(lambda prev: {**prev, "safety_check": _chk})
    except Exception as _err:
        set_rob_state(lambda prev: {**prev, "safety_check": {"status": "failed", "error": str(_err)}})
    return


# workshop-cell: robotics_rollout_mini/action/run_vlm_btn
@app.cell
def _(get_rob_state, mo, planner, run_v0_and_v1_calibration, run_vlm_btn, safety_rule_editor, set_rob_state):
    mo.stop(not run_vlm_btn.value)
    _s = get_rob_state()["session"]
    _s.save_draft("robotics/safety_rule", safety_rule_editor.value)
    planner.check_safety_rule(safety_rule_editor.value)
    _vlm = run_v0_and_v1_calibration(_s, safety_rule_editor.value)
    _s.checkpoint("observe", evidence={"Sample trace": _vlm.get("sample_trace_url") or ""})
    set_rob_state(lambda prev: {**prev, "vlm_cal": _vlm})
    return


# workshop-cell: robotics_rollout_mini/display/observe_result
@app.cell(hide_code=True)
def _(get_rob_state, get_rob_step, mo, move_rob_step, ui):
    mo.stop(get_rob_step() != "observe")
    _st = get_rob_state()
    _chk = _st.get("safety_check")
    _vlm = _st.get("vlm_cal")
    rob_next_explore = ui.next_step(mo, "Visualize red v0 crashes vs amber v1 paths", "explore", move_rob_step)
    _blocks = []
    if _chk:
        _blocks.append(mo.Html(ui.result("Local safety envelope check", _chk, status=_chk.get("status", "complete"))))
    if _vlm:
        _url = _vlm.get("sample_trace_url") or ""
        _v0_s = _vlm["v0_summary"]
        _v1_s = _vlm["summary"]
        _blocks.extend([
            mo.Html(ui.result("Step 2 · Fast Blind Pick (v0) vs Slow Safe VLM Teacher (v1)", {
                "v0-open-loop (scripted)": f"{_v0_s['safe_task_success_rate']*100:.0f}% safe (1/6) · {_v0_s['avg_latency_ms']:.2f} ms (fits 20 Hz, crashes hardware)",
                "v1-vlm-planner (VLM + sim)": f"{_v1_s['safe_task_success_rate']*100:.0f}% safe (6/6) · {_v1_s['avg_latency_ms']:.1f} ms (stalls 20 Hz loop)",
                "Agent Lens trace contract": _vlm["doctor"]["verdict"],
                "VLM tokens / episode": _v1_s["avg_tokens_per_episode"],
            })),
            mo.ui.table(
                [
                    {
                        "Episode": r1["episode_id"],
                        "Scenario": r1["scenario"],
                        "v0 Outcome (0.2 ms)": "PASS" if r0["scores"]["safe_pass"] else "FAIL: " + ", ".join(r0["rollout"]["failure_reasons"]),
                        "v1 Grip (N)": r1["rollout"]["grip_force_n"],
                        "v1 Lift Z (mm)": round(r1["rollout"]["lift_z_m"] * 1000, 0),
                        "v1 Safe Pass": r1["scores"]["safe_pass"],
                        "v1 Latency (ms)": r1["decision_latency_ms"],
                    }
                    for r0, r1 in zip(_vlm["v0_runs"], _vlm["runs"])
                ],
                selection=None,
                pagination=False,
            ),
            mo.Html(ui.links({"Open VLM recovery trace in Weave / Agent Lens": _url})) if _url else mo.md(""),
            rob_next_explore,
        ])
    mo.vstack(_blocks) if _blocks else mo.md("")
    return (rob_next_explore,)


# workshop-cell: robotics_rollout_mini/controls/run_explorer_btn
@app.cell(hide_code=True)
def _(get_rob_state, get_rob_step, mo, move_rob_step, ui):
    mo.stop(get_rob_step() != "explore")
    _st = get_rob_state()
    rob_prereq_observe = ui.prerequisite(mo, "Run v0 and v1 in Step 2 first.", "observe", move_rob_step)
    mo.stop(not _st.get("vlm_cal"), rob_prereq_observe)
    run_explorer_btn = mo.ui.run_button(
        label="Query server-side span stats & render Workcell Trajectory + 20 Hz Explorer",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "3. Visualize red v0 crashes vs amber v1 trajectories and the 50 ms loop wall (12m)",
            "Instead of pulling 312 KB of raw camera frames into the browser, query `/agents/spans/stats` (~1.3 KB) to render the 6-DOF Workcell Cross-Section and 20 Hz Control-Loop Gate. On the left, see red `v0-open-loop` paths slam into the 140 mm bin wall and 180 mm post while amber `v1-vlm-planner` arcs clear both. On the right, see why `v1` still fails deployment: 8 seconds = ~168 missed 50 ms robot ticks.",
            "Compare red `v0-open-loop` collisions and amber `v1-vlm-planner` latency before distilling `v2`.",
        )),
        run_explorer_btn,
    ])
    return (rob_prereq_observe, run_explorer_btn,)


# workshop-cell: robotics_rollout_mini/action/run_explorer_btn
@app.cell
def _(build_workcell_explorer, get_rob_state, mo, run_explorer_btn, set_rob_state):
    mo.stop(not run_explorer_btn.value)
    _st = get_rob_state()
    _exp = build_workcell_explorer(
        _st["session"],
        _st["vlm_cal"]["runs"],
        (_st.get("student_cal") or {}).get("runs"),
        baseline_runs=_st["vlm_cal"]["v0_runs"],
    )
    _st["session"].checkpoint("explore")
    set_rob_state(lambda prev: {**prev, "explorer": _exp})
    return


# workshop-cell: robotics_rollout_mini/display/explore_result
@app.cell(hide_code=True)
def _(get_rob_state, get_rob_step, mo, move_rob_step, ui):
    mo.stop(get_rob_step() != "explore")
    _exp = get_rob_state().get("explorer")
    rob_next_distill = ui.next_step(mo, "Distill v2 edge policy (<1 ms @ 20 Hz)", "distill", move_rob_step)
    if not _exp:
        _exp_out = mo.md("")
    else:
        _exp_out = mo.vstack([
            mo.Html(_exp["html"]),
            mo.md(f"Standalone HTML explorer saved to `{_exp['standalone_file']}`."),
            rob_next_distill,
        ])
    _exp_out
    return (rob_next_distill,)


# workshop-cell: robotics_rollout_mini/controls/run_rob_distill_btn
@app.cell(hide_code=True)
def _(get_rob_state, get_rob_step, mo, move_rob_step, ui):
    mo.stop(get_rob_step() != "distill")
    _st = get_rob_state()
    rob_prereq_explore = ui.prerequisite(mo, "Render the Workcell Explorer in Step 3 first.", "explore", move_rob_step)
    mo.stop(not _st.get("vlm_cal"), rob_prereq_explore)
    safety_margin_slider = mo.ui.slider(10, 30, step=2, value=18, label="Bin-wall & post Z clearance margin (mm)")
    fragile_guard_slider = mo.ui.slider(0.75, 0.95, step=0.03, value=0.88, label="Fragile-glass max grip damping factor")
    run_rob_distill_btn = mo.ui.run_button(
        label="Distill 12 teleop + teacher demos into v2-distilled-controller & unlock 20 Hz gate",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "4. Distill leader-arm teleop and teacher rollouts into a <1 ms 20 Hz controller (13m)",
            "Combine `so101_leader` human teleoperation demos with verified recovery waypoints across the 12-episode `teleop_distill` pool (strictly disjoint from the 6 unseen shift picks). Fit `v2-distilled-controller` and watch the dashed green curve match 100% safe obstacle clearance while jumping left into the green `<=50 ms` real-time 20 Hz zone (`~0.6 ms` = 1.2% of one robot tick, `0` tokens).",
            "Confirm `v2-distilled-controller` reaches 100% safe placement AND `EDGE READY (20 HZ)`.",
        )),
        safety_margin_slider,
        fragile_guard_slider,
        run_rob_distill_btn,
    ])
    return (fragile_guard_slider, rob_prereq_explore, run_rob_distill_btn, safety_margin_slider,)


# workshop-cell: robotics_rollout_mini/action/run_rob_distill_btn
@app.cell
def _(build_workcell_explorer, distill_and_evaluate_controller, fragile_guard_slider, get_rob_state, mo, planner, run_rob_distill_btn, safety_margin_slider, set_rob_state):
    mo.stop(not run_rob_distill_btn.value)
    _st = get_rob_state()
    _s = _st["session"]
    _safety_src = _s.get_draft("robotics/safety_rule", planner.STARTER_SAFETY_CHECK)
    _distilled = distill_and_evaluate_controller(
        _s,
        safety_margin_mm=safety_margin_slider.value,
        fragile_grip_guard=fragile_guard_slider.value,
        safety_source=_safety_src,
    )
    _updated_exp = build_workcell_explorer(
        _s,
        _st["vlm_cal"]["runs"],
        _distilled["runs"],
        baseline_runs=_st["vlm_cal"]["v0_runs"],
    )
    _s.checkpoint("distill")
    set_rob_state(lambda prev: {**prev, "student_cal": _distilled, "explorer": _updated_exp})
    return


# workshop-cell: robotics_rollout_mini/display/distill_result
@app.cell(hide_code=True)
def _(get_rob_state, get_rob_step, mo, move_rob_step, ui):
    mo.stop(get_rob_step() != "distill")
    _st = get_rob_state()
    _distilled = _st.get("student_cal")
    rob_next_release = ui.next_step(mo, "Test v0 vs v1 vs v2 on unseen shift picks & promote :vN", "release", move_rob_step)
    if not _distilled:
        _dist_out = mo.md("")
    else:
        _dist_out = mo.vstack([
            mo.Html(_st["explorer"]["html"]),
            mo.Html(ui.result("Step 4 · Distilled 20 Hz edge controller ready", {
                "Controller SHA-256": _distilled["controller"]["model_sha256"][:16],
                "LeRobot / Serverless SFT JSONL": _distilled["controller"]["sft_jsonl"],
                "Calibration safe placement": f"{_distilled['summary']['safe_task_success_rate']*100:.0f}% (zero collisions/crushes)",
                "Mean decision latency": f"{_distilled['summary']['avg_latency_ms']:.2f} ms (1.2% of one 50 ms tick · 0 tokens)",
            })),
            rob_next_release,
        ])
    _dist_out
    return (rob_next_release,)


# workshop-cell: robotics_rollout_mini/controls/run_rob_final_btn
@app.cell(hide_code=True)
def _(DEFAULT_ROBOTICS_CONCLUSION, get_rob_state, get_rob_step, mo, move_rob_step, ui):
    mo.stop(get_rob_step() != "release")
    _st = get_rob_state()
    rob_prereq_distill = ui.prerequisite(mo, "Distill v2-distilled-controller in Step 4 before unsealing the shift set.", "distill", move_rob_step)
    mo.stop(not _st.get("student_cal"), rob_prereq_distill)
    rob_registry_input = mo.ui.text(
        value="wandb-registry-model/workcell-recovery-controller",
        label="W&B Registry target collection",
        full_width=True,
    )
    rob_conclusion_input = mo.ui.text_area(
        value=DEFAULT_ROBOTICS_CONCLUSION,
        label="Robotics engineering summary for Forge Report",
        full_width=True,
    )
    run_rob_final_btn = mo.ui.run_button(
        label="Evaluate v0 vs v1 vs v2 on 6 unseen shift picks, promote :vN to Registry & publish Report",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "5. Evaluate all 3 controllers on unseen shift picks, promote to Registry & publish Report (12m)",
            "Freeze `v0-open-loop`, `v1-vlm-planner`, and `v2-distilled-controller` and evaluate the 6 sealed `heldout_shift` episodes once (thin-wall quartz cuvette, coolant-wet spool, corner-wedged heatsink, optical carriage). Publish the 3-way comparison to Forge `EvalTables`, promote the immutable `:vN` bundle to W&B Registry (`:edge-station`), and generate a shareable Forge Report.",
            "Open the 3-column Held-Out EvalTables comparison, confirm the `:vN` rollback pointer, and read the Forge Report.",
        )),
        rob_registry_input,
        rob_conclusion_input,
        run_rob_final_btn,
    ])
    return (rob_conclusion_input, rob_prereq_distill, rob_registry_input, run_rob_final_btn,)


# workshop-cell: robotics_rollout_mini/action/run_rob_final_btn
@app.cell
def _(evaluate_shift_and_promote, get_rob_state, mo, planner, rob_conclusion_input, rob_registry_input, run_rob_final_btn, set_rob_state):
    mo.stop(not run_rob_final_btn.value)
    _st = get_rob_state()
    _s = _st["session"]
    _safety_src = _s.get_draft("robotics/safety_rule", planner.STARTER_SAFETY_CHECK)
    _final_rob = evaluate_shift_and_promote(
        _s,
        _st["student_cal"]["controller"],
        registry_collection=rob_registry_input.value,
        conclusion=rob_conclusion_input.value,
        safety_source=_safety_src,
    )
    _s.checkpoint("release", evidence={"Report": _final_rob["report"].get("url") or ""})
    set_rob_state(lambda prev: {**prev, "final": _final_rob})
    return


# workshop-cell: robotics_rollout_mini/display/release_result
@app.cell(hide_code=True)
def _(endpoints, get_rob_state, get_rob_step, mo, ui):
    mo.stop(get_rob_step() != "release")
    _final_rob = get_rob_state().get("final")
    if not _final_rob:
        _rel_out = mo.md("")
    else:
        _s = get_rob_state()["session"]
        _base = endpoints.forge_app_base_url()
        _links = {
            "Forge Report": _final_rob["report"].get("url") or "",
            "Held-out EvalTables (v0 vs v1 vs v2)": _final_rob.get("evaltables_url") or f"{_base}/wandb/{_s.project}/weave/evaluations",
            "Workcell Traces": f"{_base}/wandb/{_s.project}/weave/traces",
            "Controller Artifact (:vN)": _final_rob["registry"].get("artifact_url") or "",
            **(ui.comparison_links(_final_rob.get("eval_publication") or {}) if isinstance(_final_rob.get("eval_publication"), dict) else {}),
        }
        _v0_s = _final_rob["v0_summary"]
        _v1_s = _final_rob["v1_summary"]
        _v2_s = _final_rob["v2_summary"]
        _rel_out = mo.vstack([
            mo.Html(ui.result("Step 5 · 3-Stage Held-Out Shift Gate, Registry & Report Complete", {
                "Shift release gate passed": _final_rob["gate_passed"],
                "v0-open-loop (naive)": f"{_v0_s['safe_task_success_rate']*100:.0f}% safe · {_v0_s['avg_latency_ms']:.2f} ms (fails collisions/crush)",
                "v1-vlm-planner (teacher)": f"{_v1_s['safe_task_success_rate']*100:.0f}% safe · {_v1_s['avg_latency_ms']:.1f} ms (stalls 20 Hz loop)",
                "v2-distilled-controller (edge)": f"{_v2_s['safe_task_success_rate']*100:.0f}% safe · {_v2_s['avg_latency_ms']:.2f} ms (20 Hz ready · 0 tokens)",
                "Rollback pointer": _final_rob["registry"]["rollback_pointer"],
            })),
            mo.Html(ui.links(_links)),
            ui.publication(mo, _s, names=("robotics-rollout-heldout",)),
        ])
    _rel_out
    return

if __name__ == "__main__":
    app.run()
