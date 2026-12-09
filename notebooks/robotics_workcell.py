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
app = marimo.App(width="medium", app_title='Recover stalled robot picks and distill a 20 Hz edge policy')


# workshop-cell: robotics_workcell/imports
@app.cell(hide_code=True)
def _():
    import json
    import os
    from pathlib import Path
    import time

    import marimo as mo
    import wandb

    from forge_workshop_kit import WorkshopSession, aria, endpoints, publication, setup, ui
    from forge_workshop_kit.robotics_rollout import distill, episodes, explorer_ui, planner, teaching
    from forge_workshop_kit.session import digest, safe_name
    from forge_workshop_kit.traces import diagnose_trace_contract, event, export_trace

    ROBOTICS_WORKSHOP_STEPS = (
        ("setup", "Inspect scene & connect"),
        ("baseline", "Measure v0 open-loop"),
        ("safety", "Implement safety gate"),
        ("planner", "Wire VLM teacher loop"),
        ("explore", "Explore rollups & ARIA"),
        ("curate", "Curate teleop demos"),
        ("distill", "Distill 20 Hz policy"),
        ("release", "Shift gate, ARIA & Registry"),
    )

    DEFAULT_FULL_ROBOTICS_CONCLUSION = (
        "On the 6 unseen tabletop shift episodes, naive `v0-open-loop` ran in <0.5 ms at 20 Hz "
        "but succeeded safely on only 1/6 picks (17%), clipping the 140 mm bin wall, hitting the "
        "180 mm center post, and crushing thin-wall quartz/glass vials at 12.5 N. The tool-verified "
        "`v1-vlm-planner` teacher reached 100% safe placement (6/6) via kinematic rollout simulation "
        "but missed ~160+ real-time 50 ms robot ticks per pick (~4-8 s). After filtering 3 rushed "
        "operator collisions out of the `so101_leader` teleop pool, `v2-distilled-controller` "
        "preserved 100% collision/crush safety in <1 ms on CPU (100% within 20 Hz, 0 runtime LLM tokens)."
    )
    return (DEFAULT_FULL_ROBOTICS_CONCLUSION, Path, ROBOTICS_WORKSHOP_STEPS, WorkshopSession, aria, diagnose_trace_contract, digest, distill, endpoints, episodes, event, explorer_ui, export_trace, json, mo, os, planner, publication, safe_name, setup, teaching, time, ui, wandb,)


# workshop-cell: robotics_workcell/helpers
@app.cell(hide_code=True)
def _(Path, ROBOTICS_WORKSHOP_STEPS, WorkshopSession, digest, endpoints, json, os, planner, safe_name, setup, teaching, wandb):
    def connect_full_robotics_session(project_slug: str, *, budget_usd: float = 8.0, ingestion_budget_kb: int = 512) -> tuple:
        cleaned = project_slug.strip()
        if "/" not in cleaned:
            raise ValueError("Enter entity/project, for example your-team/robotics-workcell.")
        entity, proj = cleaned.split("/", 1)
        state_base = Path(os.getenv("WORKSHOP_STATE_DIR", ".workshop/robotics-workcell"))
        state_dir = state_base / (safe_name(f"{entity}-{proj}") + "-" + digest([cleaned])[:10])
        session = WorkshopSession(
            cleaned,
            "robotics-workcell",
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
                name="Bootstrap robotics workcell project",
                job_type="workshop-access-check",
                resume="allow",
                reinit="create_new",
                settings=wandb.Settings(silent=True, console="off"),
            )
            boot.finish()
            access = session.check_access()
        if not session.get_draft("robotics_full/safety_rule"):
            session.save_draft("robotics_full/safety_rule", planner.STARTER_SAFETY_CHECK)
        if not session.get_draft("robotics_full/planner_dispatch"):
            session.save_draft("robotics_full/planner_dispatch", teaching.STARTER_PLANNER_DISPATCH)
        if not session.get_draft("robotics_full/teleop_filter"):
            session.save_draft("robotics_full/teleop_filter", teaching.STARTER_TELEOP_FILTER)
        return session, access


    def try_restore_full_robotics() -> tuple[dict, str]:
        ctx = setup.project_context()
        proj_slug = ctx["project"].strip()
        if "/" not in proj_slug:
            return {}, "setup"
        entity, proj = proj_slug.split("/", 1)
        state_base = Path(os.getenv("WORKSHOP_STATE_DIR", ".workshop/robotics-workcell"))
        state_dir = state_base / (safe_name(f"{entity}-{proj}") + "-" + digest([proj_slug])[:10])
        journal_path = state_dir / "journal.json"
        if not journal_path.exists():
            return {}, "setup"
        try:
            raw = json.loads(journal_path.read_text(encoding="utf-8"))
            completed = raw.get("progress", {}).get("completed", [])
            if "setup" not in completed:
                return {}, "setup"
            sess = WorkshopSession(proj_slug, "robotics-workcell", state_dir=state_dir, budget_usd=8.0)
            saved_step = raw.get("view", {}).get("step", "setup")
            valid = {k for k, _ in ROBOTICS_WORKSHOP_STEPS}
            return {"session": sess}, (saved_step if saved_step in valid else "setup")
        except Exception:
            return {}, "setup"


    def _extract_evaltables_url(receipt: dict, project: str) -> str:
        if isinstance(receipt, dict):
            if receipt.get("url"):
                return str(receipt["url"])
            for val in receipt.values():
                if isinstance(val, dict) and val.get("native_comparison_url"):
                    return str(val["native_comparison_url"])
        return f"{endpoints.forge_app_base_url()}/wandb/{project}/weave/evaluations"
    return (connect_full_robotics_session, try_restore_full_robotics,)


# workshop-cell: robotics_workcell/state
@app.cell(hide_code=True)
def _(mo, try_restore_full_robotics):
    _init_fw_state, _init_fw_step = try_restore_full_robotics()
    get_fw_state, set_fw_state = mo.state(_init_fw_state)
    get_fw_step, set_fw_step = mo.state(_init_fw_step, allow_self_loops=True)


    def move_fw_step(target: str) -> None:
        sess = get_fw_state().get("session")
        if sess is not None:
            sess.set_view(step=target)
        set_fw_step(target)
    return (get_fw_state, get_fw_step, move_fw_step, set_fw_state, set_fw_step,)


# workshop-cell: robotics_workcell/header
@app.cell(hide_code=True)
def _(ROBOTICS_WORKSHOP_STEPS, get_fw_state, get_fw_step, mo, move_fw_step, ui):
    _fw = get_fw_state()
    _sess = _fw.get("session")
    _done = list(_sess.read().get("progress", {}).get("completed", [])) if _sess else []
    fw_nav = ui.navigation(mo, ROBOTICS_WORKSHOP_STEPS, get_fw_step(), move_fw_step, completed=_done, label="Robotics workcell workshop")
    mo.vstack([
        mo.Html(ui.heading(
            "Recover Stalled Robot Picks & Distill a 20 Hz Edge Policy",
            "Full 3½-hour hands-on Physical AI workshop: inspect wrist-camera scenes on a 6-DOF tabletop kitting station, diagnose why naive 0.2 ms open-loop picks crash into bin walls and crush fragile glass, wire a sim-verified VLM recovery teacher, curate noisy human teleoperation demos, distill a <1 ms 20 Hz edge policy, and gate W&B Registry promotion on unseen shift picks.",
            theme="robotics",
        )),
        mo.Html(ui.context(_sess, [("Workcell", "6-DOF Tabletop Arm · LeRobot SO-101"), ("Control loop", "20 Hz (50 ms/tick)")])),
        fw_nav,
    ])
    return (fw_nav,)


# workshop-cell: robotics_workcell/controls/scene_picker
@app.cell(hide_code=True)
def _(episodes, get_fw_step, mo, os, setup, ui):
    mo.stop(get_fw_step() != "setup")
    _cal_eps = episodes.load_episodes("calibration")
    _fw_ep_opts = {f"{e['episode_id']} · {e['part_name']} ({e['scenario']})": e["episode_id"] for e in _cal_eps}
    fw_episode_picker = mo.ui.dropdown(
        _fw_ep_opts,
        value=list(_fw_ep_opts.keys())[1],
        label="Choose a tabletop kitting episode to inspect before connecting",
        full_width=True,
    )
    fw_show_redaction = mo.ui.checkbox(
        value=False,
        label="Preview station telemetry sanitizer (strip wrist RGB base64, proprietary STEP mesh & signed MCAP URL)",
    )
    fw_project_input = mo.ui.text(
        value=os.getenv("WORKSHOP_PROJECT", setup.project_context()["project"]),
        placeholder="your-entity/robotics-workcell",
        label="Forge / W&B project (entity/project)",
        full_width=True,
    )
    fw_quota_kb = mo.ui.slider(128, 2048, step=64, value=512, label="Station trace-ingestion budget (KiB)")
    fw_enable_ces = ui.ces_addon_checkbox(mo)
    fw_connect_btn = mo.ui.run_button(
        label="Connect project, verify camera-blob redaction & run isolated 20 Hz rollout check",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "1. Inspect the 6-DOF tabletop kitting cell and connect your Forge project",
            "Start with the physical cell before running any model. Switch episodes below (`fragile_vial`, `tote_rim_hazard`, `fixture_post_detour`, `oily_slip_recovery`) to inspect the top-down wrist camera, jaw force window, and 6-DOF X-Z side view. Toggle the station sanitizer to verify raw camera bytes and CAD URIs stay inside the cell, then connect your Forge project.",
            "Inspect two failure modes visually, then confirm Credential isolation: True and open your setup trace.",
        )),
        fw_episode_picker,
        fw_show_redaction,
    ])
    return (fw_connect_btn, fw_enable_ces, fw_episode_picker, fw_project_input, fw_quota_kb, fw_show_redaction,)


# workshop-cell: robotics_workcell/controls/fw_connect_btn
@app.cell(hide_code=True)
def _(episodes, explorer_ui, fw_connect_btn, fw_enable_ces, fw_episode_picker, fw_project_input, fw_quota_kb, fw_show_redaction, get_fw_step, mo):
    mo.stop(get_fw_step() != "setup")
    _chosen = next(e for e in episodes.load_episodes("calibration") if e["episode_id"] == fw_episode_picker.value)
    mo.vstack([
        mo.Html(explorer_ui.render_episode_scene_html(_chosen, show_redaction=fw_show_redaction.value)),
        fw_project_input,
        fw_quota_kb,
        fw_enable_ces,
        fw_connect_btn,
    ])
    return


# workshop-cell: robotics_workcell/action/fw_connect_btn
@app.cell
def _(connect_full_robotics_session, episodes, event, export_trace, fw_connect_btn, fw_enable_ces, fw_project_input, fw_quota_kb, mo, planner, set_fw_state, setup):
    mo.stop(not fw_connect_btn.value)
    _sess, _access = connect_full_robotics_session(fw_project_input.value, ingestion_budget_kb=fw_quota_kb.value)
    setup.sync_ces_preference(_sess, fw_enable_ces.value)
    _sbx = episodes.run_sandboxed_rollout_check(episodes.load_episodes("calibration")[0])
    _, _ev = event("sandbox_kinematic_rollout_check", {"episode_id": "cell-cal-01"}, lambda: {k: v for k, v in _sbx["rollout"].items() if k != "waypoints_xz_mm"})
    _health = export_trace(
        _sess,
        "robotics-workcell-healthcheck",
        "Verify Dedicated-safe endpoints, wrist-camera redaction, and isolated 20 Hz kinematic rollout.",
        [_ev],
        [],
        agent_name=planner.AGENT_NAME,
        agent_version="v0-healthcheck",
        tool_definitions=planner.TOOL_DEFINITIONS[:1],
    )
    _sess.checkpoint("setup", evidence={"Health trace": _health.get("url", "")})
    set_fw_state(lambda prev: {**prev, "session": _sess, "setup": {"access": _access, "sandbox": _sbx, "health_trace": _health}})
    return


# workshop-cell: robotics_workcell/display/setup_result
@app.cell(hide_code=True)
def _(endpoints, get_fw_state, get_fw_step, mo, move_fw_step, ui):
    mo.stop(get_fw_step() != "setup")
    _setup = get_fw_state().get("setup")
    fw_next_baseline = ui.next_step(mo, "Measure fast v0-open-loop baseline", "baseline", move_fw_step)
    if not _setup:
        _out = mo.md("")
    else:
        _url = (_setup["health_trace"] or {}).get("url") or ""
        _out = mo.vstack([
            mo.Html(ui.result("Step 1 · Workcell connected and simulator isolated", {
                "API host": endpoints.wandb_base_url(),
                "Actor persona": get_fw_state()["session"].actor_persona,
                "Rollout backend": _setup["sandbox"]["execution_backend"],
                "Credential isolation": _setup["sandbox"]["credential_isolation"],
            })),
            mo.Html(ui.links({"Open setup trace in Agent Lens": _url})) if _url else mo.md(""),
            fw_next_baseline,
        ])
    _out
    return (fw_next_baseline,)


# workshop-cell: robotics_workcell/controls/run_v0_btn
@app.cell(hide_code=True)
def _(get_fw_state, get_fw_step, mo, move_fw_step, ui):
    mo.stop(get_fw_step() != "baseline")
    _s = get_fw_state().get("session")
    mo.stop(not _s, ui.prerequisite(mo, "Connect your Forge project in Step 1 first.", "setup", move_fw_step))
    run_v0_btn = mo.ui.run_button(
        label="Run naive v0-open-loop controller across all 6 calibration picks (<1 ms CPU, 0 tokens)",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "2. Measure the fast scripted v0-open-loop pick baseline",
            "Before reaching for a foundation model, measure what the station's default open-loop script (`v0-open-loop`: fixed 12.5 N metal clamp + shallow diagonal lift) actually does across the 6 calibration episodes. It easily meets the 20 Hz (`50 ms`) control loop in ~0.2 ms, but watch what happens to physical safety.",
            "Identify all five physical failure reasons recorded across the 6 calibration picks.",
        )),
        run_v0_btn,
    ])
    return (run_v0_btn,)


# workshop-cell: robotics_workcell/action/run_v0_btn
@app.cell
def _(episodes, get_fw_state, mo, planner, run_v0_btn, set_fw_state):
    mo.stop(not run_v0_btn.value)
    _s = get_fw_state()["session"]
    _v0_runs = [planner.run_open_loop_baseline_episode(_s, ep, agent_version="v0-open-loop") for ep in episodes.load_episodes("calibration")]
    _v0_sum = planner.fleet_summary(_v0_runs, version="v0-open-loop")
    _s.checkpoint("baseline")
    set_fw_state(lambda prev: {**prev, "v0_cal": {"runs": _v0_runs, "summary": _v0_sum}})
    return


# workshop-cell: robotics_workcell/display/baseline_result
@app.cell(hide_code=True)
def _(get_fw_state, get_fw_step, mo, move_fw_step, ui):
    mo.stop(get_fw_step() != "baseline")
    _v0 = get_fw_state().get("v0_cal")
    fw_next_safety = ui.next_step(mo, "Implement trajectory & force safety gate", "safety", move_fw_step)
    if not _v0:
        _b_out = mo.md("")
    else:
        _b_out = mo.vstack([
            mo.Html(ui.result("Step 2 · v0-open-loop calibration baseline", {
                "Safe task success": f"{_v0['summary']['safe_task_success_rate']*100:.0f}% (1/6 picks)",
                "Zero collision / crush": f"{_v0['summary']['zero_collision_rate']*100:.0f}%",
                "Decision latency": f"{_v0['summary']['avg_latency_ms']:.2f} ms (100% <= 50 ms 20 Hz tick)",
                "Runtime tokens": 0,
            })),
            mo.ui.table(
                [
                    {
                        "Episode": r["episode_id"],
                        "Part": r["part_name"],
                        "Scenario": r["scenario"],
                        "Grip (N)": r["rollout"]["grip_force_n"],
                        "Lift Z (mm)": round(r["rollout"]["lift_z_m"] * 1000, 0),
                        "Safe Pass": r["scores"]["safe_pass"],
                        "Failure Reasons": ", ".join(r["rollout"]["failure_reasons"]) or "none",
                    }
                    for r in _v0["runs"]
                ],
                selection=None,
                pagination=False,
            ),
            fw_next_safety,
        ])
    _b_out
    return (fw_next_safety,)


# workshop-cell: robotics_workcell/controls/fw_check_safety_btn
@app.cell(hide_code=True)
def _(get_fw_state, get_fw_step, mo, move_fw_step, planner, ui):
    mo.stop(get_fw_step() != "safety")
    _s = get_fw_state().get("session")
    mo.stop(not _s, ui.prerequisite(mo, "Run Step 2 first.", "baseline", move_fw_step))
    fw_safety_editor = mo.ui.code_editor(
        value=_s.get_draft("robotics_full/safety_rule", planner.STARTER_SAFETY_CHECK),
        language="python",
        min_height=190,
        max_height=280,
        label="Exercise 1 · my_safety_envelope_check(rollout, episode)",
        on_change=lambda v: _s.save_draft("robotics_full/safety_rule", v),
    )
    fw_check_safety_btn = mo.ui.run_button(
        label="Check my_safety_envelope_check against vial-crush & bin-wall fixtures (0 tokens)",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "3. Exercise 1 · Implement trajectory-wide collision and material-force scoring",
            "An endpoint-only metric (`placement_error_mm <= 15.0`) lets a robot clip the 140 mm tote wall or crack an 8.0 N borosilicate glass vial and still count as 'accurate'. Verify or customize `my_safety_envelope_check` so any rim collision, post hit, neighbor snag, slip, or over-force grasp fails `safe_pass`.",
            "Pass all three deterministic local safety fixtures with zero model calls.",
        )),
        fw_safety_editor,
        fw_check_safety_btn,
    ])
    return (fw_check_safety_btn, fw_safety_editor,)


# workshop-cell: robotics_workcell/action/fw_check_safety_btn
@app.cell
def _(fw_check_safety_btn, fw_safety_editor, get_fw_state, mo, planner, set_fw_state):
    mo.stop(not fw_check_safety_btn.value)
    _s = get_fw_state()["session"]
    _s.save_draft("robotics_full/safety_rule", fw_safety_editor.value)
    _chk = planner.check_safety_rule(fw_safety_editor.value)
    _s.checkpoint("safety")
    set_fw_state(lambda prev: {**prev, "safety_check": _chk})
    return


# workshop-cell: robotics_workcell/display/safety_result
@app.cell(hide_code=True)
def _(get_fw_state, get_fw_step, mo, move_fw_step, ui):
    mo.stop(get_fw_step() != "safety")
    _chk = get_fw_state().get("safety_check")
    fw_next_planner = ui.next_step(mo, "Wire VLM planner tool dispatch & trace v1", "planner", move_fw_step)
    mo.vstack([
        mo.Html(ui.result("Step 3 · Safety envelope verified", _chk)),
        fw_next_planner,
    ]) if _chk else mo.md("")
    return (fw_next_planner,)


# workshop-cell: robotics_workcell/controls/fw_run_v1_btn
@app.cell(hide_code=True)
def _(get_fw_state, get_fw_step, mo, move_fw_step, teaching, ui):
    mo.stop(get_fw_step() != "planner")
    _s = get_fw_state().get("session")
    mo.stop(not _s, ui.prerequisite(mo, "Verify your safety gate in Step 3 first.", "safety", move_fw_step))
    fw_dispatch_editor = mo.ui.code_editor(
        value=_s.get_draft("robotics_full/planner_dispatch", teaching.STARTER_PLANNER_DISPATCH),
        language="python",
        min_height=210,
        max_height=310,
        label="Exercise 2 · my_planner_dispatch(tool_name, arguments, episode, clean_pose)",
        on_change=lambda v: _s.save_draft("robotics_full/planner_dispatch", v),
    )
    fw_check_dispatch_btn = mo.ui.run_button(label="Check my_planner_dispatch locally (free, 0 tokens)")
    fw_run_v1_btn = mo.ui.run_button(
        label="Run v1-vlm-planner teacher across all 6 calibration picks & verify Agent Lens spans",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "4. Exercise 2 · Wire sim-in-the-loop tool dispatch and run v1-vlm-planner",
            "Complete `my_planner_dispatch` so the VLM teacher (`zai-org/GLM-5.3-Flash`) inspects the sanitized wrist pose (`inspect_wrist_scene`), tests candidate waypoints in `simulate_trajectory_chunk` without moving the real arm, and only commits via `commit_recovery_chunk`. Check locally for free, then run all 6 calibration picks.",
            "Confirm `v1-vlm-planner` reaches 100% safe placement (6/6) and inspect its ~4-8 s latency wall.",
        )),
        fw_dispatch_editor,
        fw_check_dispatch_btn,
        fw_run_v1_btn,
    ])
    return (fw_check_dispatch_btn, fw_dispatch_editor, fw_run_v1_btn,)


# workshop-cell: robotics_workcell/action/fw_check_dispatch_btn
@app.cell(hide_code=True)
def _(fw_check_dispatch_btn, fw_dispatch_editor, mo, set_fw_state, teaching):
    mo.stop(not fw_check_dispatch_btn.value)
    _dchk = teaching.check_planner_dispatch(fw_dispatch_editor.value)
    set_fw_state(lambda prev: {**prev, "dispatch_check": _dchk})
    return


# workshop-cell: robotics_workcell/action/fw_run_v1_btn
@app.cell
def _(diagnose_trace_contract, episodes, fw_dispatch_editor, fw_run_v1_btn, get_fw_state, mo, planner, set_fw_state, teaching):
    mo.stop(not fw_run_v1_btn.value)
    _s = get_fw_state()["session"]
    _s.save_draft("robotics_full/planner_dispatch", fw_dispatch_editor.value)
    teaching.check_planner_dispatch(fw_dispatch_editor.value)
    _disp_fn = teaching.compile_planner_dispatch(fw_dispatch_editor.value)
    _safe_fn = planner.compile_safety_rule(_s.get_draft("robotics_full/safety_rule", planner.STARTER_SAFETY_CHECK))
    _v1_runs = [
        planner.run_vlm_planner_episode(
            _s,
            ep,
            agent_version="v1-vlm-planner",
            safety_fn=_safe_fn,
            dispatch_fn=_disp_fn,
            dispatch_source=fw_dispatch_editor.value,
        )
        for ep in episodes.load_episodes("calibration")
    ]
    _v1_sum = planner.fleet_summary(_v1_runs, version="v1-vlm-planner")
    _doc = diagnose_trace_contract(_v1_runs[-1]["trace"]["spans"])
    _s.checkpoint("planner", evidence={"Sample VLM trace": (_v1_runs[-1].get("trace") or {}).get("url") or ""})
    set_fw_state(lambda prev: {**prev, "v1_cal": {"runs": _v1_runs, "summary": _v1_sum, "doctor": _doc, "sample_url": (_v1_runs[-1].get("trace") or {}).get("url")}})
    return


# workshop-cell: robotics_workcell/display/planner_result
@app.cell(hide_code=True)
def _(get_fw_state, get_fw_step, mo, move_fw_step, ui):
    mo.stop(get_fw_step() != "planner")
    _st = get_fw_state()
    _dchk = _st.get("dispatch_check")
    _v1 = _st.get("v1_cal")
    fw_next_explore = ui.next_step(mo, "Explore server rollups & check with ARIA", "explore", move_fw_step)
    _items = []
    if _dchk:
        _items.append(mo.Html(ui.result("Local planner dispatch check", _dchk)))
    if _v1:
        _items.extend([
            mo.Html(ui.result("Step 4 · v1-vlm-planner calibration teacher", {
                "Safe task success": f"{_v1['summary']['safe_task_success_rate']*100:.0f}% (6/6 picks)",
                "Mean decision latency": f"{_v1['summary']['avg_latency_ms']:.1f} ms (misses ~{max(1, int(round(_v1['summary']['avg_latency_ms']/50.0)))} ticks @ 20 Hz)",
                "Avg tokens / pick": _v1["summary"]["avg_tokens_per_episode"],
                "Agent Lens contract": _v1["doctor"]["verdict"],
            })),
            mo.Html(ui.links({"Open VLM recovery trace in Weave / Agent Lens": _v1["sample_url"]})) if _v1.get("sample_url") else mo.md(""),
            fw_next_explore,
        ])
    mo.vstack(_items) if _items else mo.md("")
    return (fw_next_explore,)


# workshop-cell: robotics_workcell/controls/fw_run_explorer_btn
@app.cell(hide_code=True)
def _(get_fw_state, get_fw_step, mo, move_fw_step, ui):
    mo.stop(get_fw_step() != "explore")
    _st = get_fw_state()
    mo.stop(not _st.get("v1_cal"), ui.prerequisite(mo, "Run v1-vlm-planner in Step 4 first.", "planner", move_fw_step))
    fw_explore_note = mo.ui.text_area(
        value="v0-open-loop fits 20 Hz (0.2 ms) but fails 5/6 picks on collisions and glass crush; v1-vlm-planner reaches 100% safe placement via sandbox simulation but takes several seconds per pick.",
        label="Your engineering diagnosis before checking with ARIA",
        full_width=True,
    )
    fw_run_explorer_btn = mo.ui.run_button(
        label="Query 1.3 KB server rollups & render Workcell Trajectory + 20 Hz Explorer",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "5. Render server-side trajectory rollups and verify your diagnosis with ARIA",
            "Query `/agents/spans/stats` (~1.3 KB vs ~312 KB raw camera dump) to compare red `v0-open-loop` crashes against amber `v1-vlm-planner` clearance arcs, then use ARIA Investigation Stop 1 (live or offline recorded transcript) to audit your calibration evidence before curating teleop data.",
            "Render the two-panel Explorer and record one source-checked ARIA investigation note.",
        )),
        fw_run_explorer_btn,
        fw_explore_note,
    ])
    return (fw_explore_note, fw_run_explorer_btn,)


# workshop-cell: robotics_workcell/action/fw_run_explorer_btn
@app.cell
def _(episodes, explorer_ui, fw_run_explorer_btn, get_fw_state, mo, planner, set_fw_state):
    mo.stop(not fw_run_explorer_btn.value)
    _st = get_fw_state()
    _s = _st["session"]
    _v0_runs = (_st.get("v0_cal") or {}).get("runs") or [
        planner.run_open_loop_baseline_episode(_s, ep, export=False) for ep in episodes.load_episodes("calibration")
    ]
    _rollups = explorer_ui.fetch_workcell_rollups(_s)
    _branches = [
        planner.fleet_summary(_v0_runs, version="v0-open-loop"),
        planner.fleet_summary(_st["v1_cal"]["runs"], version="v1-vlm-planner"),
    ]
    _html = explorer_ui.render_workcell_explorer_html(
        _branches,
        _rollups,
        vlm_runs=_st["v1_cal"]["runs"],
        baseline_runs=_v0_runs,
    )
    _s.checkpoint("explore")
    set_fw_state(lambda prev: {**prev, "explorer": {"html": _html, "rollups": _rollups}})
    return


# workshop-cell: robotics_workcell/aria/investigate
@app.cell(hide_code=True)
def _(aria, fw_explore_note, get_fw_state, get_fw_step, mo, teaching):
    mo.stop(get_fw_step() != "explore")
    _s = get_fw_state().get("session")
    _saved_v1 = teaching.saved_stage(_s, "robotics/v1-vlm-planner/")
    robotics_aria_investigate = aria.investigation(
        mo,
        _s,
        "investigate",
        record_ids=[_saved_v1["id"]] if _saved_v1 else [],
        interpretation=fw_explore_note.value,
        workshop="robotics-workcell",
    )
    _exp = get_fw_state().get("explorer")
    mo.vstack([
        mo.Html(_exp["html"]) if _exp else mo.md(""),
        robotics_aria_investigate,
    ])
    return (robotics_aria_investigate,)


# workshop-cell: robotics_workcell/aria_response/investigate
@app.cell(hide_code=True)
def _(aria, get_fw_step, mo, move_fw_step, robotics_aria_investigate, ui):
    mo.stop(get_fw_step() != "explore")
    mo.vstack([
        aria.response(mo, robotics_aria_investigate),
        ui.next_step(mo, "Curate noisy so101_leader teleop demos", "curate", move_fw_step),
    ])
    return


# workshop-cell: robotics_workcell/controls/fw_curate_btn
@app.cell(hide_code=True)
def _(get_fw_state, get_fw_step, mo, move_fw_step, teaching, ui):
    mo.stop(get_fw_step() != "curate")
    _s = get_fw_state().get("session")
    mo.stop(not _s, ui.prerequisite(mo, "Complete Step 5 first.", "explore", move_fw_step))
    fw_teleop_editor = mo.ui.code_editor(
        value=_s.get_draft("robotics_full/teleop_filter", teaching.STARTER_TELEOP_FILTER),
        language="python",
        min_height=200,
        max_height=290,
        label="Exercise 3 · my_curate_teleop_demos(raw_demos)",
        on_change=lambda v: _s.save_draft("robotics_full/teleop_filter", v),
    )
    fw_curate_btn = mo.ui.run_button(
        label="Check my_curate_teleop_demos & filter the 15-demo so101_leader shift pool (0 tokens)",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "6. Exercise 3 · Curate noisy human teleop demos before policy distillation",
            "Real `so101_leader` teleoperation logs include occasional rushed operator mistakes (an over-clamped 12.8 N quartz window, a 118 mm tote-rim clip, and an unrecovered oil slip). Implement `my_curate_teleop_demos` to simulate every candidate demo, reject unsafe trajectories, and block any `heldout_shift` split leakage.",
            "Keep all 12 clean verified demos while rejecting all 3 rushed operator mistakes and held-out leaks.",
        )),
        fw_teleop_editor,
        fw_curate_btn,
    ])
    return (fw_curate_btn, fw_teleop_editor,)


# workshop-cell: robotics_workcell/action/fw_curate_btn
@app.cell
def _(fw_curate_btn, fw_teleop_editor, get_fw_state, mo, set_fw_state, teaching):
    mo.stop(not fw_curate_btn.value)
    _s = get_fw_state()["session"]
    _s.save_draft("robotics_full/teleop_filter", fw_teleop_editor.value)
    _tchk = teaching.check_teleop_filter(fw_teleop_editor.value)
    _curated_eps = teaching.compile_teleop_filter(fw_teleop_editor.value)(teaching.noisy_teleop_pool())
    _s.checkpoint("curate")
    set_fw_state(lambda prev: {**prev, "curated": {"check": _tchk, "episodes": _curated_eps}})
    return


# workshop-cell: robotics_workcell/display/curate_result
@app.cell(hide_code=True)
def _(get_fw_state, get_fw_step, mo, move_fw_step, ui):
    mo.stop(get_fw_step() != "curate")
    _cur = get_fw_state().get("curated")
    fw_next_distill = ui.next_step(mo, "Distill <1 ms 20 Hz edge controller", "distill", move_fw_step)
    mo.vstack([
        mo.Html(ui.result("Step 6 · Leader-arm teleop dataset curated", _cur["check"])),
        fw_next_distill,
    ]) if _cur else mo.md("")
    return (fw_next_distill,)


# workshop-cell: robotics_workcell/controls/fw_distill_btn
@app.cell(hide_code=True)
def _(get_fw_state, get_fw_step, mo, move_fw_step, ui):
    mo.stop(get_fw_step() != "distill")
    _st = get_fw_state()
    mo.stop(not _st.get("curated"), ui.prerequisite(mo, "Curate teleop demos in Step 6 first.", "curate", move_fw_step))
    fw_margin_slider = mo.ui.slider(10, 30, step=2, value=18, label="Bin-wall & post Z clearance margin (mm)")
    fw_guard_slider = mo.ui.slider(0.75, 0.95, step=0.03, value=0.88, label="Fragile-glass max grip damping factor")
    fw_distill_btn = mo.ui.run_button(
        label="Fit v2-distilled-controller on 12 curated demos & refresh 3-stage Workcell Explorer",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "7. Distill curated teleop + teacher demos into a <1 ms 20 Hz edge policy",
            "Fit `v2-distilled-controller` over your 12 curated `teleop_distill` episodes, export `workcell_recovery_sft.jsonl` for Serverless SFT, and re-render the 3-Stage Workcell Explorer (`v0` red crashes -> `v1` amber slow teacher -> `v2` dashed green <1 ms 20 Hz policy).",
            "Confirm `v2-distilled-controller` reaches 100% safe placement and `EDGE READY (20 HZ)`.",
        )),
        fw_margin_slider,
        fw_guard_slider,
        fw_distill_btn,
    ])
    return (fw_distill_btn, fw_guard_slider, fw_margin_slider,)


# workshop-cell: robotics_workcell/action/fw_distill_btn
@app.cell
def _(distill, episodes, explorer_ui, fw_distill_btn, fw_guard_slider, fw_margin_slider, get_fw_state, mo, planner, set_fw_state):
    mo.stop(not fw_distill_btn.value)
    _st = get_fw_state()
    _s = _st["session"]
    _safe_fn = planner.compile_safety_rule(_s.get_draft("robotics_full/safety_rule", planner.STARTER_SAFETY_CHECK))
    _rows = distill.collect_teacher_and_teleop_dataset(
        _st["curated"]["episodes"],
        safety_margin_mm=fw_margin_slider.value,
        fragile_grip_guard=fw_guard_slider.value,
    )
    _ctrl = distill.fit_distilled_controller(
        _s,
        _rows,
        safety_margin_mm=fw_margin_slider.value,
        fragile_grip_guard=fw_guard_slider.value,
    )
    _v2_cal = [
        planner.run_distilled_controller_episode(_s, ep, _ctrl, agent_version="v2-distilled-controller", safety_fn=_safe_fn)
        for ep in episodes.load_episodes("calibration")
    ]
    _v0_runs = (_st.get("v0_cal") or {}).get("runs") or [
        planner.run_open_loop_baseline_episode(_s, ep, export=False) for ep in episodes.load_episodes("calibration")
    ]
    _rollups = explorer_ui.fetch_workcell_rollups(_s)
    _branches = [
        planner.fleet_summary(_v0_runs, version="v0-open-loop"),
        planner.fleet_summary(_st["v1_cal"]["runs"], version="v1-vlm-planner"),
        planner.fleet_summary(_v2_cal, version="v2-distilled-controller"),
    ]
    _html3 = explorer_ui.render_workcell_explorer_html(
        _branches,
        _rollups,
        vlm_runs=_st["v1_cal"]["runs"],
        student_runs=_v2_cal,
        baseline_runs=_v0_runs,
    )
    _s.checkpoint("distill")
    set_fw_state(lambda prev: {**prev, "distilled": {"controller": _ctrl, "runs": _v2_cal, "summary": _branches[-1], "html": _html3}})
    return


# workshop-cell: robotics_workcell/display/distill_result
@app.cell(hide_code=True)
def _(get_fw_state, get_fw_step, mo, move_fw_step, ui):
    mo.stop(get_fw_step() != "distill")
    _dist = get_fw_state().get("distilled")
    fw_next_release = ui.next_step(mo, "Unseen shift gate, ARIA conclusion & W&B Registry", "release", move_fw_step)
    if not _dist:
        _d_out = mo.md("")
    else:
        _d_out = mo.vstack([
            mo.Html(_dist["html"]),
            mo.Html(ui.result("Step 7 · v2-distilled-controller fitted", {
                "Controller SHA-256": _dist["controller"]["model_sha256"][:16],
                "SFT JSONL export": _dist["controller"]["sft_jsonl"],
                "Safe placement": f"{_dist['summary']['safe_task_success_rate']*100:.0f}%",
                "Decision latency": f"{_dist['summary']['avg_latency_ms']:.2f} ms (100% <= 50 ms · 0 tokens)",
            })),
            fw_next_release,
        ])
    _d_out
    return (fw_next_release,)


# workshop-cell: robotics_workcell/controls/fw_release_btn
@app.cell(hide_code=True)
def _(DEFAULT_FULL_ROBOTICS_CONCLUSION, get_fw_state, get_fw_step, mo, move_fw_step, ui):
    mo.stop(get_fw_step() != "release")
    _st = get_fw_state()
    mo.stop(not _st.get("distilled"), ui.prerequisite(mo, "Distill v2-distilled-controller in Step 7 first.", "distill", move_fw_step))
    fw_registry_input = mo.ui.text(
        value="wandb-registry-model/workcell-recovery-controller",
        label="W&B Registry target collection",
        full_width=True,
    )
    fw_conclusion_input = mo.ui.text_area(
        value=DEFAULT_FULL_ROBOTICS_CONCLUSION,
        label="Engineering release conclusion (checked by ARIA & published to Forge Report)",
        full_width=True,
    )
    fw_release_btn = mo.ui.run_button(
        label="Evaluate v0 vs v1 vs v2 on 6 unseen shift picks, promote :vN to Registry & publish Report",
        full_width=True,
    )
    mo.vstack([
        mo.Html(ui.step(
            "8. Run the 3-way unseen shift gate, check your conclusion with ARIA & promote :vN",
            "Evaluate frozen `v0-open-loop`, `v1-vlm-planner`, and `v2-distilled-controller` once on the 6 untouched `heldout_shift` episodes, publish the 3-column comparison to Forge `EvalTables`, verify your release conclusion in ARIA Stop 2, promote `:vN` to W&B Registry, and publish your Forge Report.",
            "Confirm 100% unseen shift safety at <1 ms, verify ARIA's citation check, and open your live Report.",
        )),
        fw_registry_input,
        fw_conclusion_input,
        fw_release_btn,
    ])
    return (fw_conclusion_input, fw_registry_input, fw_release_btn,)


# workshop-cell: robotics_workcell/action/fw_release_btn
@app.cell
def _(distill, endpoints, episodes, fw_conclusion_input, fw_registry_input, fw_release_btn, get_fw_state, mo, planner, publication, set_fw_state, teaching, ui):
    mo.stop(not fw_release_btn.value)
    _st = get_fw_state()
    _s = _st["session"]
    _safe_fn = planner.compile_safety_rule(_s.get_draft("robotics_full/safety_rule", planner.STARTER_SAFETY_CHECK))
    _disp_fn = teaching.compile_planner_dispatch(_s.get_draft("robotics_full/planner_dispatch", teaching.STARTER_PLANNER_DISPATCH))
    _shift = episodes.load_episodes("heldout_shift")
    _v0_r = [planner.run_open_loop_baseline_episode(_s, ep, agent_version="v0-open-loop", safety_fn=_safe_fn) for ep in _shift]
    _v1_r = [planner.run_vlm_planner_episode(_s, ep, agent_version="v1-vlm-planner", safety_fn=_safe_fn, dispatch_fn=_disp_fn) for ep in _shift]
    _v2_r = [planner.run_distilled_controller_episode(_s, ep, _st["distilled"]["controller"], agent_version="v2-distilled-controller", safety_fn=_safe_fn) for ep in _shift]
    _s0 = planner.fleet_summary(_v0_r, version="v0-open-loop")
    _s1 = planner.fleet_summary(_v1_r, version="v1-vlm-planner")
    _s2 = planner.fleet_summary(_v2_r, version="v2-distilled-controller")
    try:
        _epub = publication.publish_comparison(
            _s,
            "robotics-workcell-heldout",
            {
                "v0-open-loop": planner.comparison_rows(_v0_r),
                "v1-vlm-planner": planner.comparison_rows(_v1_r),
                "v2-distilled-controller": planner.comparison_rows(_v2_r),
            },
            summaries={"v0-open-loop": _s0, "v1-vlm-planner": _s1, "v2-distilled-controller": _s2},
        )
    except Exception as _exc:
        _epub = {"status": "publication_pending", "error": str(_exc)[:240]}
    _et_url = _extract_evaltables_url(_epub, _s.project)
    _gate = _s2["zero_collision_rate"] >= 1.0 and _s2["within_20hz_budget_rate"] >= 1.0 and _s2["safe_task_success_rate"] >= _s1["safe_task_success_rate"]
    _reg = distill.publish_and_promote_controller(
        _s,
        _st["distilled"]["controller"],
        registry_collection=fw_registry_input.value,
        aliases=("candidate", "edge-station", "production") if _gate else ("candidate",),
    )
    _links = {
        "Held-out EvalTables (v0 vs v1 vs v2)": _et_url,
        "Workcell Traces": f"{endpoints.forge_app_base_url()}/wandb/{_s.project}/weave/traces",
        "Controller Artifact (:vN)": _reg.get("artifact_url") or "",
        **(ui.comparison_links(_epub) if isinstance(_epub, dict) else {}),
    }
    try:
        _rep_url = publication.publish_report(_s, fw_conclusion_input.value, {k: v for k, v in _links.items() if v})
    except Exception as _exc:
        _rep_url = f"pending ({str(_exc)[:160]})"
    with _s.stage("robotics/final/shift-comparison", config={"episodes": len(_shift)}) as _fin_st:
        if _fin_st.needs_run:
            _fin_st.record({"v0": _s0, "v1": _s1, "v2": _s2, "gate_passed": _gate, "rollback_pointer": _reg["rollback_pointer"]})
    _s.checkpoint("release", evidence={"Report": _rep_url or ""})
    set_fw_state(lambda prev: {**prev, "final": {"gate_passed": _gate, "v0": _s0, "v1": _s1, "v2": _s2, "eval_publication": _epub, "evaltables_url": _et_url, "registry": _reg, "report_url": _rep_url}})
    return


# workshop-cell: robotics_workcell/aria/conclusion
@app.cell(hide_code=True)
def _(aria, fw_conclusion_input, get_fw_state, get_fw_step, mo, teaching):
    mo.stop(get_fw_step() != "release")
    _s = get_fw_state().get("session")
    _fin_stage = teaching.saved_stage(_s, "robotics/final/")
    robotics_aria_conclusion = aria.investigation(
        mo,
        _s,
        "conclusion",
        record_ids=[_fin_stage["id"]] if _fin_stage else [],
        interpretation=fw_conclusion_input.value,
        workshop="robotics-workcell",
    )
    robotics_aria_conclusion
    return (robotics_aria_conclusion,)


# workshop-cell: robotics_workcell/aria_response/conclusion
@app.cell(hide_code=True)
def _(aria, endpoints, get_fw_state, get_fw_step, mo, robotics_aria_conclusion, ui):
    mo.stop(get_fw_step() != "release")
    _fin = get_fw_state().get("final")
    _blocks = [aria.response(mo, robotics_aria_conclusion)]
    if _fin:
        _s = get_fw_state()["session"]
        _base = endpoints.forge_app_base_url()
        _blocks.extend([
            mo.Html(ui.result("Step 8 · Held-Out Shift Gate, Registry & Report Complete", {
                "Shift release gate passed": _fin["gate_passed"],
                "v0-open-loop": f"{_fin['v0']['safe_task_success_rate']*100:.0f}% safe · {_fin['v0']['avg_latency_ms']:.2f} ms",
                "v1-vlm-planner": f"{_fin['v1']['safe_task_success_rate']*100:.0f}% safe · {_fin['v1']['avg_latency_ms']:.1f} ms",
                "v2-distilled-controller": f"{_fin['v2']['safe_task_success_rate']*100:.0f}% safe · {_fin['v2']['avg_latency_ms']:.2f} ms (20 Hz ready)",
                "Rollback pointer": _fin["registry"]["rollback_pointer"],
            })),
            mo.Html(ui.links({
                "Forge Report": _fin.get("report_url") or "",
                "Held-out EvalTables (v0 vs v1 vs v2)": _fin.get("evaltables_url") or f"{_base}/wandb/{_s.project}/weave/evaluations",
                "Workcell Traces": f"{_base}/wandb/{_s.project}/weave/traces",
                "Controller Artifact (:vN)": _fin["registry"].get("artifact_url") or "",
                **(ui.comparison_links(_fin.get("eval_publication") or {}) if isinstance(_fin.get("eval_publication"), dict) else {}),
            })),
            ui.publication(mo, _s, names=("robotics-workcell-heldout",)),
        ])
    mo.vstack(_blocks)
    return

if __name__ == "__main__":
    app.run()
