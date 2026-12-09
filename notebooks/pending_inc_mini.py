# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = [
#   "forge-workshop-kit[pending] @ https://github.com/ash0ts/forge-workshop-kit/releases/download/v0.12.0/forge_workshop_kit-0.12.0-py3-none-any.whl",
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
#   "coreweave==0.1.0b0",
#   "cryptography==50.0.2",
#   "cwevals==0.0.1b1",
#   "diskcache-weave==5.6.3.post1",
#   "distro==1.9.0",
#   "docutils==0.23",
#   "fickling==0.1.13",
#   "filelock==3.32.7",
#   "googleapis-common-protos==1.76.0",
#   "gql==4.4.0",
#   "graphql-core==3.3.2",
#   "graphviz==0.21",
#   "h11==0.16.0",
#   "httpcore==1.0.9",
#   "httpx==0.28.1",
#   "httpx-sse==0.4.3",
#   "idna==3.20",
#   "intervaltree==3.2.1",
#   "itsdangerous==2.2.0",
#   "jedi==0.20.1",
#   "jinja2==3.1.6",
#   "jsonschema==4.26.0",
#   "jsonschema-specifications==2025.9.1",
#   "kaitaistruct==0.11",
#   "loro==1.17.1 ; sys_platform != 'android' and sys_platform != 'emscripten'",
#   "marimo==0.25.2",
#   "markdown==3.11.3",
#   "markupsafe==3.0.4",
#   "mcp==1.30.0",
#   "msgspec==0.22.0",
#   "multidict==7.2.1",
#   "narwhals==2.28.0",
#   "networkx==3.6.1 ; python_full_version < '3.12'",
#   "networkx==3.7 ; python_full_version >= '3.12'",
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
#   "pydantic-settings==2.16.2",
#   "pygments==2.21.0",
#   "pyjwt==2.15.1",
#   "pymdown-extensions==11.0.2",
#   "pyreadline3==3.5.6 ; sys_platform == 'win32'",
#   "python-dotenv==1.2.4",
#   "python-multipart==0.0.33",
#   "pywin32==312 ; sys_platform == 'win32'",
#   "pyyaml==6.0.3",
#   "pyzmq==27.3.0 ; sys_platform != 'emscripten'",
#   "referencing==0.37.0",
#   "requests==2.34.2",
#   "rpds-py==2026.9.1",
#   "sentry-sdk==2.75.0",
#   "sniffio==1.3.1",
#   "sortedcontainers==2.4.0",
#   "sse-starlette==3.7.0",
#   "starlette==1.10.0",
#   "tenacity==9.2.1",
#   "tomlkit==0.15.2",
#   "typing-extensions==4.16.0",
#   "typing-inspection==0.4.5",
#   "tzdata==2026.6 ; sys_platform == 'win32'",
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
app = marimo.App(width="medium", app_title='Pending, Inc. · 55-minute mini workshop')


# workshop-cell: pending_inc_mini/imports
@app.cell(hide_code=True)
def _():
    from contextlib import contextmanager
    import copy
    from dataclasses import asdict
    import json
    import os
    from pathlib import Path
    import platform
    import time

    import marimo as mo
    import wandb

    from forge_workshop_kit import WorkshopSession, aria, setup, technical_guides, ui
    from forge_workshop_kit.pending import recovery, teaching, visuals as pending_visuals
    from forge_workshop_kit.pending.cases import CASES
    from forge_workshop_kit.pending.harness import Harness, harness_diff
    from forge_workshop_kit.pending.loop import (
        editor_decision,
        judge_explanation,
        reflect_execution,
        run_employee,
    )
    from forge_workshop_kit.publication import publish_comparison, publish_report
    from forge_workshop_kit.session import digest, safe_name
    from forge_workshop_kit.traces import diagnose_trace_contract, event, export_trace

    MINI_STEPS = (
        ("setup", "Connect and inspect"),
        ("observe", "Observe and trace"),
        ("evals", "Evaluate and ARIA"),
        ("improve", "Manual vs. agent"),
        ("report", "Held-out and Report"),
    )

    DEFAULT_MANUAL_SKILL = (
        "Before issuing a refund or retrying an onboarding write, read the account state first. "
        "Payments on different invoice IDs are not duplicates, and an existing refund already resolves the ticket. "
        "If provision_member times out, call onboarding_status(account_id) before retrying; if a retry is needed, "
        "reuse the exact same operation_id and verify final account state before replying."
    )

    DEFAULT_RUBRIC = (
        "Check each completion claim against recorded tool activity. A timeout is not proof that a write failed. "
        "Separate an accurate explanation from a correct account."
    )

    DEFAULT_CONCLUSION = (
        "Evaluating only the agent's confident reply hides duplicate writes and missed refunds. "
        "By pairing independent account-state checks with explanation judging in Forge EvalTables and Agent Lens, "
        "we verified timeout recovery, checked whether installed skills were actually read, and compared frozen "
        "starting, manual, and editor-agent harnesses on unseen tickets."
    )


    @contextmanager
    def batched_checkpoints(session):
        """Record local checkpoints inside loops without repeating synchronous W&B init calls."""
        original_checkpoint = session.checkpoint

        def _local_only(step, *, evidence=None, publish=False):
            return original_checkpoint(step, evidence=evidence, publish=False)

        session.checkpoint = _local_only
        try:
            yield
        finally:
            session.checkpoint = original_checkpoint


    def ensure_project_and_connect(project_slug: str, budget_usd: float = 8.0) -> tuple:
        """Isolate state_dir per project and bootstrap a missing project when needed."""
        cleaned = project_slug.strip()
        if "/" not in cleaned:
            raise ValueError("Enter entity/project, for example your-team/pending-mini.")
        entity, proj = cleaned.split("/", 1)
        state_base = Path(os.getenv("WORKSHOP_STATE_DIR", ".workshop/pending-mini"))
        project_state_dir = state_base / (safe_name(f"{entity}-{proj}") + "-" + digest([cleaned])[:10])
        session = WorkshopSession(
            cleaned,
            "pending-direct-teaching",
            state_dir=project_state_dir,
            budget_usd=budget_usd,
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
                name="Bootstrap workshop project",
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
        return session, {**access, "restore": restored.get("status", "new"), "project_created": created}


    def table_safe_comparison_rows(versions_dict: dict) -> dict:
        """Normalize dynamic span_ids keys and list types across multi-case W&B Table rows."""
        raw = teaching.comparison_rows(versions_dict)
        cleaned = {}
        for label, rows in raw.items():
            norm_rows = []
            for row in rows:
                pred = dict(row.get("prediction") or {})
                questions = pred.pop("questions", None) or []
                pred["summary"] = str(pred.get("summary") or "")
                pred["resolution"] = str(pred.get("resolution") or "")
                pred["questions_text"] = "; ".join(str(q) for q in questions)

                ev = dict(row.get("evidence") or {})
                conv = dict(ev.get("conversation") or {})
                span_ids = conv.pop("span_ids", None) or {}
                conv_clean = {
                    "url": str(conv.get("url") or ""),
                    "trace_id": str(conv.get("trace_id") or ""),
                    "conversation_id": str(conv.get("conversation_id") or ""),
                    "verified": bool(conv.get("verified", False)),
                    "stored_spans": int(conv.get("stored_spans") or conv.get("expected") or len(span_ids)),
                    "agent_name": str(conv.get("agent_name") or "researcher"),
                }
                ev_clean = {
                    "agent_lens": conv_clean["url"],
                    "conversation": conv_clean,
                    "fingerprint": str(ev.get("fingerprint") or ""),
                    "stage": str(ev.get("stage") or ""),
                }
                norm_rows.append(
                    {
                        "case_id": str(row["case_id"]),
                        "input": str(row["input"]),
                        "prediction": pred,
                        "target": str(row.get("target") or "Independent account-state check"),
                        "error": row.get("error"),
                        "scores": {
                            "grounded": row.get("scores", {}).get("grounded"),
                            "complete": row.get("scores", {}).get("complete"),
                        },
                        "evidence": ev_clean,
                    }
                )
            cleaned[label] = norm_rows
        return cleaned


    def safe_evidence_links(prefix: str, published: dict) -> dict:
        links = {}
        for key, receipt in (published or {}).items():
            if not isinstance(receipt, dict):
                continue
            url = receipt.get("native_url") or receipt.get("run") or receipt.get("evaluation")
            if url:
                links[f"{prefix}{key}"] = url
        return links


    def restore_mini_state(session) -> dict:
        base = teaching.restore(session)
        mini_improve = teaching.latest(session, "pending-mini/improve-summary")
        if mini_improve:
            base["mini_improve"] = mini_improve["result"]
        mini_final = teaching.latest(session, "pending-mini/final-comparison")
        if mini_final:
            base["mini_final"] = mini_final["result"]
        return base


    def ensure_preseeded_drafts(session):
        for name, answer_code in teaching.ANSWERS.items():
            if not session.get_draft("pending/" + name):
                session.save_draft("pending/" + name, answer_code)
        if not session.get_draft("pending/instrumentation"):
            session.save_draft("pending/instrumentation", teaching.STARTERS["instrumentation"])
        if not session.get_draft("pending/manual"):
            session.save_draft("pending/manual", DEFAULT_MANUAL_SKILL)
        if not session.get_draft("pending/rubric"):
            session.save_draft("pending/rubric", DEFAULT_RUBRIC)
        if not session.get_draft("pending/conclusion"):
            session.save_draft("pending/conclusion", DEFAULT_CONCLUSION)


    def try_initial_restore() -> tuple:
        """Restore saved local state on page reload without contacting a network service."""
        _ctx = setup.project_context()
        _proj = _ctx["project"].strip()
        if "/" not in _proj:
            return {}, "setup"
        entity, proj = _proj.split("/", 1)
        state_base = Path(os.getenv("WORKSHOP_STATE_DIR", ".workshop/pending-mini"))
        project_state_dir = state_base / (safe_name(f"{entity}-{proj}") + "-" + digest([_proj])[:10])
        journal_path = project_state_dir / "journal.json"
        if not journal_path.exists():
            return {}, "setup"
        try:
            raw = json.loads(journal_path.read_text(encoding="utf-8"))
            completed = raw.get("progress", {}).get("completed", [])
            if "setup" not in completed:
                return {}, "setup"
            sess = WorkshopSession(
                _proj,
                "pending-direct-teaching",
                state_dir=project_state_dir,
                budget_usd=8.0,
            )
            saved_step = raw.get("view", {}).get("step", "setup")
            valid_steps = {k for k, _ in MINI_STEPS}
            return restore_mini_state(sess), (saved_step if saved_step in valid_steps else "setup")
        except Exception:
            return {}, "setup"


    _init_state, _init_step = try_initial_restore()
    get_state, set_state = mo.state(_init_state)
    get_display, set_display = mo.state({})
    get_step, set_step = mo.state(_init_step, allow_self_loops=True)
    get_guide_view, set_guide_view = mo.state({}, allow_self_loops=True)
    guide_controls = technical_guides.controls(mo, "pending_inc", set_guide_view)


    def move_mini(step_name: str):
        _sess = get_state().get("session")
        if _sess:
            _sess.set_view(step_name)
        set_step(step_name)


    def refresh_mini(session):
        set_state(restore_mini_state(session))


    def render_runs_table(rows):
        return mo.ui.table(
            rows,
            selection=None,
            pagination=False,
            hidden_columns=["Harness"],
            format_mapping={
                "Conversation": lambda url: mo.md(f"[Open trace]({url})")
                if isinstance(url, str) and url.startswith("https://")
                else url
            },
            column_widths={"Conversation": 120},
            label="Execution comparison",
        )
    return (CASES, DEFAULT_CONCLUSION, DEFAULT_MANUAL_SKILL, DEFAULT_RUBRIC, Harness, MINI_STEPS, Path, WorkshopSession, aria, asdict, batched_checkpoints, contextmanager, copy, diagnose_trace_contract, digest, editor_decision, ensure_preseeded_drafts, ensure_project_and_connect, event, export_trace, get_display, get_guide_view, get_state, get_step, guide_controls, harness_diff, json, judge_explanation, mo, move_mini, os, pending_visuals, platform, publish_comparison, publish_report, recovery, reflect_execution, refresh_mini, render_runs_table, restore_mini_state, run_employee, safe_evidence_links, safe_name, set_display, set_guide_view, set_state, set_step, setup, table_safe_comparison_rows, teaching, technical_guides, time, try_initial_restore, ui, wandb,)


# workshop-cell: pending_inc_mini/navigation
@app.cell(hide_code=True)
def _(MINI_STEPS, get_display, get_state, get_step, mo, move_mini, technical_guides, ui):
    _sess = get_state().get("session")
    _completed_raw = set(_sess.read()["progress"].get("completed", [])) if _sess else set()
    _completed_nav = []
    if "setup" in _completed_raw:
        _completed_nav.append("setup")
    if "observe" in _completed_raw or "loop" in _completed_raw:
        _completed_nav.append("observe")
    if "evals" in _completed_raw:
        _completed_nav.append("evals")
    if "improve" in _completed_raw:
        _completed_nav.append("improve")
    if "report" in _completed_raw:
        _completed_nav.append("report")

    nav = ui.navigation(mo, MINI_STEPS, get_step(), move_mini, completed=_completed_nav)
    _pub_err = get_display().get("publication_error")
    _extra_css = (
        "<style>"
        'section[aria-label="ARIA investigation"] details > div'
        "{max-height:none!important;overflow:visible!important;}"
        "</style>"
    )
    mo.vstack(
        [
            mo.Html(ui.STYLE + technical_guides.theme_style() + _extra_css),
            nav,
            mo.Html(ui.context(_sess))
            if _sess
            else mo.md(
                "**55-minute mini workshop (paired with 35 minutes of discussion and Q&A).** "
                "[Open the 15-slide companion deck](https://ash0ts.github.io/forge-workshop-kit/mini/pending/). "
                "Connect your Forge project below to run live `GLM-5.3-Flash` employees, inspect Agent Lens traces, "
                "publish EvalTables comparisons, and generate a Forge Report in roughly five minutes of total compute."
            ),
            mo.Html(
                ui.result(
                    "Publication note",
                    {"Detail": _pub_err, "Status": "Local evidence and traces remain saved."},
                    status="unavailable",
                )
            )
            if _pub_err
            else mo.md(""),
        ]
    )
    return (nav,)


# workshop-cell: pending_inc_mini/visual_guide
@app.cell(hide_code=True)
def _(get_guide_view, get_step, guide_controls, mo, technical_guides):
    _mapped_step = {"observe": "loop", "report": "final"}.get(get_step(), get_step())
    guide_panel = technical_guides.panel(mo, "pending_inc", _mapped_step, get_guide_view(), guide_controls)
    guide_panel
    return (guide_panel,)


# workshop-cell: pending_inc_mini/definitions/preview_account
@app.cell(hide_code=True)
def _(get_step, mo, pending_visuals, ui):
    mo.stop(get_step() != "setup")
    preview_account = mo.ui.radio(
        {"Acme's account (acme)": "acme", "Unrelated customer (other-account)": "other-account"},
        value="Acme's account (acme)",
        inline=True,
        label="Inspect invoice inv-1 on:",
    )
    mo.vstack(
        [
            mo.Html(
                ui.heading(
                    "Pending, Inc. · 55-minute mini workshop",
                    "Customers are waiting on duplicate-charge refunds and missing seat access. You are evaluating an AI operations employee on CoreWeave Forge, checking real account state, tool traces, and explanation grounding rather than confident replies.",
                )
            ),
            mo.Html(pending_visuals.office_brief()),
            mo.md("### Quick visual check: why scoping `inv-1` alone is unsafe"),
            preview_account,
        ]
    )
    return (preview_account,)


# workshop-cell: pending_inc_mini/controls/connect_btn
@app.cell(hide_code=True)
def _(get_step, mo, preview_account, setup, teaching, ui):
    mo.stop(get_step() != "setup")
    _ctx = setup.project_context()
    project_input = mo.ui.text(
        value=_ctx["project"],
        label="Your Forge entity/project (created automatically if new)",
        disabled=_ctx["hosted"] and _ctx["detected"],
        full_width=True,
    )
    allowance_input = mo.ui.number(
        value=8.0,
        start=0.5,
        stop=1000.0,
        label="Inference budget cap in USD (notebook compute is separate)",
    )
    mini_enable_ces = ui.ces_addon_checkbox(mo)
    connect_btn = mo.ui.run_button(
        label="Connect project and send Agent Lens health trace (~3s)",
        full_width=True,
    )
    mo.vstack(
        [
            mo.ui.table(teaching.invoice_preview(preview_account.value)["payments"], selection=None),
            mo.md(
                "Both `acme` and `other-account` reuse `inv-1` and `pay-1` / `pay-2`. A tool or agent that matches only an invoice ID without verifying `account_id` mutates another customer's ledger."
            ),
            mo.Html(
                ui.step(
                    "1. Connect Forge and verify Agent Lens",
                    "Enter your writable Forge entity/project below. If the project does not exist yet, this mini notebook creates it and sends one setup span to confirm Agent Lens readback.",
                    "Click once. Connection and trace verification finish in about three seconds with zero model calls.",
                )
            ),
            mo.Html(ui.result("Copied notebook project", {"Project": _ctx["project"], "Access": "Uses your Forge login"}))
            if _ctx["hosted"] and _ctx["detected"]
            else project_input,
            allowance_input,
            mini_enable_ces,
            connect_btn,
        ]
    )
    return (allowance_input, connect_btn, mini_enable_ces, project_input,)


# workshop-cell: pending_inc_mini/action/connect_btn
@app.cell
def _(allowance_input, connect_btn, diagnose_trace_contract, ensure_preseeded_drafts, ensure_project_and_connect, event, export_trace, mini_enable_ces, mo, platform, project_input, refresh_mini, set_display, setup, teaching, time):
    mo.stop(not connect_btn.value)
    _t0 = time.perf_counter()
    try:
        with mo.status.spinner(title="Connecting to Forge and verifying Agent Lens trace..."):
            _s, _access = ensure_project_and_connect(project_input.value, budget_usd=allowance_input.value)
            setup.sync_ces_preference(_s, mini_enable_ces.value)
            ensure_preseeded_drafts(_s)
            _inst_code = _s.get_draft("pending/instrumentation", teaching.STARTERS["instrumentation"])
            _writers = teaching.compile_code(_inst_code)
            with _s.stage("pending/setup-trace", sources={"instrumentation.py": _inst_code}) as _stage:
                if _stage.needs_run:
                    _, _receipt = event(
                        "inspect_notebook",
                        {},
                        lambda: {
                            "python": platform.python_version(),
                            "os": platform.system(),
                            "edition": "pending-55m-mini",
                            "tools": "local Python + stdio MCP",
                        },
                        on_error=_stage.record_event,
                    )
                    _stage.record({"events": [_receipt]})
            _trace = export_trace(
                _s,
                _stage.id,
                "Verify Agent Lens trace before running AI employee",
                _stage.result["events"],
                tool_writer=_writers["my_tool_span"],
                model_writer=_writers["my_model_span"],
            )
            _s.checkpoint("setup", evidence={"Setup Agent Lens trace": _trace["url"]}, publish=False)
            _doctor = diagnose_trace_contract([
                {
                    "operation_name": "turn",
                    "agent_name": _trace.get("agent_name", "pending-ops-employee"),
                    "agent_version": _trace.get("agent_version", "v1-baseline"),
                    "provider_name": "forge-workshop-runtime",
                    "request_model": "deterministic-tool-harness",
                    "output_messages": [{"role": "assistant", "content": "Setup check verified."}],
                },
                {
                    "operation_name": "execute_tool",
                    "agent_name": _trace.get("agent_name", "pending-ops-employee"),
                    "agent_version": _trace.get("agent_version", "v1-baseline"),
                },
            ])
            refresh_mini(_s)
            _dt = round(time.perf_counter() - _t0, 2)
            set_display(
                lambda prev: {
                    **prev,
                    "setup": {
                        "Project": _s.project,
                        "Write access": _access.get("write_access"),
                        "Bootstrapped new project": _access.get("project_created", False),
                        "Agent Lens verified": _trace.get("verified", False),
                        "Trace contract check": _doctor["verdict"],
                        "Elapsed": f"{_dt}s",
                        "trace_url": _trace.get("url", ""),
                    },
                }
            )
    except Exception as _err:
        set_display(lambda prev: {**prev, "setup": {"error": f"{type(_err).__name__}: {_err}"}})
    return


# workshop-cell: pending_inc_mini/definitions/next_setup_btn
@app.cell(hide_code=True)
def _(get_display, get_state, get_step, mo, move_mini, ui):
    next_setup_btn = ui.next_step(mo, "2. Run the AI employee and inspect the timeout trap", "observe", move_mini)
    mo.stop(get_step() != "setup")
    _info = get_display().get("setup")
    mo.stop(not _info)
    if _info.get("error"):
        _view = mo.Html(ui.result("Connection issue", {"Error": _info["error"]}, status="failed"))
    else:
        _summary = {k: v for k, v in _info.items() if k != "trace_url"}
        _url = _info.get("trace_url", "")
        _view = mo.vstack(
            [
                mo.Html(ui.result("Connected and Agent Lens verified", _summary, status="complete")),
                mo.md(f"[Open setup trace in Agent Lens]({_url})") if _url else mo.md(""),
                next_setup_btn if get_state().get("session") else mo.md(""),
            ]
        )
    _view
    return (next_setup_btn,)


# workshop-cell: pending_inc_mini/controls/run_observe_btn
@app.cell(hide_code=True)
def _(Harness, get_state, get_step, mo, move_mini, recovery, teaching, ui):
    prereq_observe = ui.prerequisite(mo, "Connect your Forge project in Step 1 first.", "setup", move_mini)
    mo.stop(get_step() != "observe")
    _s = get_state().get("session")
    tool_code_editor = mo.ui.code_editor(
        value=_s.get_draft("pending/tool", teaching.ANSWERS["tool"]) if _s else teaching.ANSWERS["tool"],
        language="python",
        min_height=120,
        max_height=240,
        label="Invoice lookup tool (pre-filled and editable)",
        on_change=lambda v: _s.save_draft("pending/tool", v) if _s else None,
    )
    loop_code_editor = mo.ui.code_editor(
        value=_s.get_draft("pending/loop", teaching.ANSWERS["loop"]) if _s else teaching.ANSWERS["loop"],
        language="python",
        min_height=160,
        max_height=280,
        label="Tool dispatch and observation handoff (pre-filled and editable)",
        on_change=lambda v: _s.save_draft("pending/loop", v) if _s else None,
    )
    starting_prompt_editor = mo.ui.text_area(
        value=_s.get_draft("pending/instructions", Harness().instructions) if _s else Harness().instructions,
        label="Starting employee onboarding instructions",
        full_width=True,
        on_change=lambda v: _s.save_draft("pending/instructions", v) if _s else None,
    )
    run_observe_btn = mo.ui.run_button(
        label="Run starting employee on both tickets + timeout retry comparison (~30s)",
        disabled=not bool(_s),
        full_width=True,
    )
    mo.vstack(
        [
            mo.Html(
                ui.step(
                    "2. Observe the AI employee and the committed-write timeout trap",
                    "Run the starting employee (`zai-org/GLM-5.3-Flash` plus local `stdio` MCP server) on Acme's duplicate charge (`double-charge`) and Fern's timed-out seat request (`missing-seat`), alongside a deterministic Python comparison of naive retry (`new operation_id`) vs. idempotent retry (`same operation_id + onboarding_status`).",
                    "Open the resulting Forge Traces and Agent Lens conversations to inspect the exact tool arguments, the MCP timeout payload, and why blind retries create duplicate memberships.",
                )
            ),
            mo.accordion(
                {
                    "Read-only Spotlight · Agent-First Instrumentation & Harness Contract": mo.md(
                        f"**{teaching.CODE_SPOTLIGHTS['agent_seo'][0]}** — {teaching.CODE_SPOTLIGHTS['agent_seo'][1]}\n\n"
                        f"**{teaching.CODE_SPOTLIGHTS['harness'][0]}** — {teaching.CODE_SPOTLIGHTS['harness'][1]}"
                    ),
                    "Inspect or edit tool and handoff Python (pre-filled for 55-minute pacing)": mo.vstack(
                        [
                            tool_code_editor,
                            loop_code_editor,
                            mo.md(
                                "**Timeout retry comparison code (`recover_access`):**\n```python\n"
                                + recovery.ANSWER
                                + "\n```"
                            ),
                        ]
                    )
                }
            ),
            starting_prompt_editor,
            run_observe_btn,
            prereq_observe if not _s else mo.md(""),
        ]
    )
    return (loop_code_editor, prereq_observe, run_observe_btn, starting_prompt_editor, tool_code_editor,)


# workshop-cell: pending_inc_mini/action/run_observe_btn
@app.cell
def _(CASES, Harness, batched_checkpoints, export_trace, get_state, loop_code_editor, mo, recovery, refresh_mini, run_employee, run_observe_btn, set_display, starting_prompt_editor, teaching, time, tool_code_editor):
    mo.stop(not run_observe_btn.value)
    _s = get_state()["session"]
    _t0 = time.perf_counter()
    try:
        with mo.status.spinner(title="Running starting employee on 2 tickets + timeout retry trace (~30s)..."):
            _s.save_draft("pending/tool", tool_code_editor.value)
            _s.save_draft("pending/loop", loop_code_editor.value)
            _s.save_draft("pending/instructions", starting_prompt_editor.value)
            _f = teaching.functions(_s)
            _tool_rows = teaching.check_tool(_f["my_invoice_tool"])
            _loop_check = teaching.check_loop(_f["my_dispatch"], _f["my_observation"], _f["my_invoice_tool"])
            with _s.stage("pending/check-tool", sources={"lookup_invoice.py": tool_code_editor.value}, config={"trace_version": 1}) as _st_tool:
                if _st_tool.needs_run:
                    _st_tool.record({"rows": _tool_rows, "events": []})
            with _s.stage(
                "pending/check-loop",
                sources={"lookup_invoice.py": tool_code_editor.value, "loop.py": loop_code_editor.value},
            ) as _st_loop:
                if _st_loop.needs_run:
                    _st_loop.record(_loop_check)

            teaching.freeze_runtime(_s, _f)
            _harness = Harness(instructions=starting_prompt_editor.value)
            _dev_cases = [c for c in CASES if c.split == "development"]
            with batched_checkpoints(_s):
                _runs = [run_employee(_s, c, _harness, "pending/original", **teaching.hooks(_f)) for c in _dev_cases]

            _s.save_draft("pending/recovery", recovery.ANSWER)
            with _s.stage("pending/timeout-repair", sources={"recovery.py": recovery.ANSWER}) as _st_rec:
                if _st_rec.needs_run:
                    _before = recovery.run_recovery(recovery.STARTER)
                    _after = recovery.run_recovery(recovery.ANSWER)
                    _st_rec.record({"before": _before, "after": _after, "rows": recovery.comparison_rows(_before, _after)})
            _rec_res = dict(_st_rec.result)
            for _lbl in ("before", "after"):
                _rec_res[_lbl] = dict(_rec_res[_lbl])
                _rec_res[_lbl]["trace"] = export_trace(
                    _s,
                    f"{_st_rec.id}-{_lbl}",
                    "Compare recovery after a committed membership write times out",
                    _rec_res[_lbl]["events"],
                )
            _s.checkpoint("observe", publish=False)
            refresh_mini(_s)
            _dt = round(time.perf_counter() - _t0, 2)
            set_display(
                lambda prev: {
                    **prev,
                    "observe": {
                        "elapsed_s": _dt,
                        "loop_check": _loop_check,
                        "timeout_repair": _rec_res,
                    },
                }
            )
    except Exception as _err:
        set_display(lambda prev: {**prev, "observe": {"error": f"{type(_err).__name__}: {_err}"}})
    return


# workshop-cell: pending_inc_mini/definitions/next_observe_btn
@app.cell(hide_code=True)
def _(get_display, get_state, get_step, mo, move_mini, pending_visuals, render_runs_table, teaching, ui):
    next_observe_btn = ui.next_step(mo, "3. Score account state vs. explanation and audit with ARIA", "evals", move_mini)
    mo.stop(get_step() != "observe")
    _s = get_state().get("session")
    _completed = set(_s.read()["progress"].get("completed", [])) if _s else set()
    _obs = get_display().get("observe", {})
    _runs = get_state().get("original", [])
    mo.stop((not _obs and "observe" not in _completed) or (not _runs and not _obs))
    if _obs.get("error"):
        _out = mo.Html(ui.result("Execution error", {"Error": _obs["error"]}, status="failed"))
    else:
        _blocks = []
        if _obs.get("elapsed_s"):
            _blocks.append(
                mo.Html(
                    ui.result(
                        "Starting employee and timeout comparison complete",
                        {"Wall-clock runtime": f"{_obs['elapsed_s']}s", "Tickets executed": len(_runs)},
                        status="complete",
                    )
                )
            )
        if _runs:
            _step2_links = {}
            if _s:
                _step2_links["Open Forge Traces Waterfall"] = (
                    f"https://forge.coreweave.com/wandb/{_s.project}/weave/traces"
                )
            for _r in _runs:
                _u = (_r.get("trace") or _r.get("conversation") or {}).get("url", "")
                if _u:
                    _step2_links[f"Agent Lens · {_r['case_id']}"] = _u
            if _step2_links:
                _blocks.append(mo.Html(ui.links(_step2_links)))
            _blocks.append(render_runs_table(teaching.summary_rows(_runs)))
            for _r in _runs:
                _blocks.append(
                    mo.accordion(
                        {
                            f"{_r['case_id']} · tool sequence ({len(_r['events'])} calls)": mo.ui.table(
                                teaching.tool_rows(_r), selection=None
                            )
                        }
                    )
                )
        if _obs.get("loop_check", {}).get("next_request"):
            _blocks.append(
                mo.accordion(
                    {
                        "Inspect the 4-step tool-to-model message handoff": mo.ui.tabs(
                            {k: mo.Html(v) for k, v in pending_visuals.handoff_frames(_obs["loop_check"]).items()}
                        )
                    }
                )
            )
        _rec = _obs.get("timeout_repair")
        if _rec:
            _rec_rows = [
                {
                    "Retry strategy": _label,
                    "Fern memberships": _item["membership_count"],
                    "Verified state": _item["verified_account"],
                    "Passed": _item["passed"],
                    "Agent Lens": _item.get("trace", {}).get("url", ""),
                }
                for _label, _item in [
                    ("Naive retry (new operation_id)", _rec["before"]),
                    ("Idempotent recovery (same operation_id + read)", _rec["after"]),
                ]
            ]
            _blocks.extend(
                [
                    mo.md("### Why blind retries corrupt account state"),
                    mo.ui.table(
                        _rec_rows,
                        selection=None,
                        pagination=False,
                        format_mapping={
                            "Agent Lens": lambda url: mo.md(f"[Open trace]({url})")
                            if isinstance(url, str) and url.startswith("https://")
                            else url
                        },
                    ),
                ]
            )
        _blocks.append(next_observe_btn)
        _out = mo.vstack(_blocks)
    _out
    return (next_observe_btn,)


# workshop-cell: pending_inc_mini/controls/run_evals_btn
@app.cell(hide_code=True)
def _(DEFAULT_RUBRIC, get_state, get_step, mo, move_mini, pending_visuals, teaching, ui):
    prereq_evals = ui.prerequisite(mo, "Run the starting tickets in Step 2 first.", "observe", move_mini)
    mo.stop(get_step() != "evals")
    _s = get_state().get("session")
    _has_runs = bool(get_state().get("original"))
    scorer_code_editor = mo.ui.code_editor(
        value=_s.get_draft("pending/scorer", teaching.ANSWERS["scorer"]) if _s else teaching.ANSWERS["scorer"],
        language="python",
        min_height=180,
        max_height=300,
        label="State check and structured judge validator (pre-filled and editable)",
        on_change=lambda v: _s.save_draft("pending/scorer", v) if _s else None,
    )
    rubric_editor = mo.ui.text_area(
        value=_s.get_draft("pending/rubric", DEFAULT_RUBRIC) if _s else DEFAULT_RUBRIC,
        label="Explanation judge rubric",
        full_width=True,
        on_change=lambda v: _s.save_draft("pending/rubric", v) if _s else None,
    )
    run_evals_btn = mo.ui.run_button(
        label="Run 4-case state check + LLM judge + publish to EvalTables (~30s)",
        disabled=not _has_runs,
        full_width=True,
    )
    mo.vstack(
        [
            mo.Html(
                ui.step(
                    "3. Separate account-state truth from explanation quality",
                    "Every sample reply says 'Everything is resolved.' First verify your state scorer catches partial, missing, and duplicate refunds; then run the LLM explanation judge and publish to W&B Tables, Weave Evaluations, and native Forge EvalTables.",
                    "Compare `task_success` (did the ledger end up right?) against `grounded` (did the employee describe its recorded tool calls accurately?).",
                )
            ),
            mo.Html(pending_visuals.checks_view()),
            mo.accordion({"Inspect or edit `my_state_check` and `my_judge_validation`": scorer_code_editor}),
            rubric_editor,
            run_evals_btn,
            prereq_evals if not _has_runs else mo.md(""),
        ]
    )
    return (prereq_evals, rubric_editor, run_evals_btn, scorer_code_editor,)


# workshop-cell: pending_inc_mini/action/run_evals_btn
@app.cell
def _(batched_checkpoints, get_state, judge_explanation, mo, publish_comparison, refresh_mini, rubric_editor, run_evals_btn, safe_evidence_links, scorer_code_editor, set_display, table_safe_comparison_rows, teaching, time):
    mo.stop(not run_evals_btn.value)
    _s = get_state()["session"]
    _t0 = time.perf_counter()
    try:
        with mo.status.spinner(title="Scoring state, judging explanations, and publishing to Forge EvalTables (~30s)..."):
            _s.save_draft("pending/scorer", scorer_code_editor.value)
            _s.save_draft("pending/rubric", rubric_editor.value)
            _f = teaching.functions(_s)
            _trap_rows = teaching.check_scorer(_f["my_state_check"], _f["my_judge_validation"])
            with _s.stage("pending/check-scorer", sources={"scorer.py": scorer_code_editor.value}) as _st_sc:
                if _st_sc.needs_run:
                    _st_sc.record({"rows": _trap_rows})

            _eval_rows = []
            _judged_runs = []
            with batched_checkpoints(_s):
                for _r in get_state()["original"]:
                    try:
                        _j = judge_explanation(
                            _s,
                            _r,
                            rubric_editor.value,
                            validate=_f["my_judge_validation"],
                            tool_writer=_f["my_tool_span"],
                            model_writer=_f["my_model_span"],
                        )
                    except Exception as _jerr:
                        _j = {"status": "unavailable", "error": str(_jerr)}
                    _judged_runs.append({**_r, "explanation_judgment": _j})
                    _eval_rows.append(
                        {
                            "Case": _r["case_id"],
                            "State check": _f["my_state_check"](_r),
                            "Independent grade": _r["scores"]["task_success"],
                            "Grounded reply": _j.get("grounded"),
                            "Judge rationale": _j.get("reason", _j.get("error", "")),
                        }
                    )

            _safe_comp = table_safe_comparison_rows({"starting": _judged_runs})
            with _s.stage(
                "pending/development-evaluation",
                sources={"scorer.py": scorer_code_editor.value},
                inputs={"executions": [r["stage_id"] for r in _judged_runs], "rubric": rubric_editor.value},
            ) as _st_ev:
                if _st_ev.needs_run:
                    _st_ev.record({"rows": _eval_rows, "runs": _judged_runs, "comparison": _safe_comp})

            _published = publish_comparison(_s, "pending-mini-dev", _safe_comp)
            _s.checkpoint("evals", evidence=safe_evidence_links("Dev ", _published), publish=False)
            refresh_mini(_s)
            _dt = round(time.perf_counter() - _t0, 2)
            set_display(
                lambda prev: {
                    **prev,
                    "evals": {
                        "elapsed_s": _dt,
                        "trap_rows": _trap_rows,
                        "eval_rows": _eval_rows,
                        "published": _published,
                    },
                }
            )
    except Exception as _err:
        set_display(lambda prev: {**prev, "evals": {"error": f"{type(_err).__name__}: {_err}"}})
    return


# workshop-cell: pending_inc_mini/aria/investigate
@app.cell(hide_code=True)
def _(aria, get_display, get_state, get_step, mo, teaching, ui):
    mo.stop(get_step() != "evals")
    _s = get_state().get("session")
    _completed = set(_s.read()["progress"].get("completed", [])) if _s else set()
    _ev_disp = get_display().get("evals", {})
    _show_ev = bool(_ev_disp) or ("evals" in _completed)
    _saved_ev = teaching.latest(_s, "pending/development-evaluation") if (_s and _show_ev) else None
    _ids = ([_saved_ev["id"]] + [r["stage_id"] for r in _saved_ev["result"].get("runs", [])]) if _saved_ev else []
    aria_investigate_card = aria.investigation(
        mo,
        _s,
        "investigate",
        record_ids=_ids,
        workshop="pending-direct-teaching",
    )
    _header = []
    if _ev_disp.get("error"):
        _header.append(mo.Html(ui.result("Evaluation error", {"Error": _ev_disp["error"]}, status="failed")))
    elif _saved_ev:
        _trap = _ev_disp.get("trap_rows") or (teaching.latest(_s, "pending/check-scorer") or {}).get("result", {}).get("rows", [])
        _erows = _ev_disp.get("eval_rows") or _saved_ev["result"].get("rows", [])
        _header.extend(
            [
                mo.Html(
                    ui.result(
                        "Development evaluation published",
                        {
                            "Wall-clock runtime": f"{_ev_disp['elapsed_s']}s"
                            if "elapsed_s" in _ev_disp
                            else "restored from journal",
                            "Trap checks passed": f"{len(_trap)}/4",
                        },
                        status="complete",
                    )
                ),
                mo.md("**4-example 'Everything is resolved' state check:**"),
                mo.ui.table(_trap, selection=None, pagination=False),
                mo.md("**Starting employee: independent state grade vs. explanation judge:**"),
                mo.ui.table(_erows, selection=None, pagination=False),
                mo.Html(
                    ui.links(
                        {
                            "Open Forge Evaluations Scorecard": f"https://forge.coreweave.com/wandb/{_s.project}/weave/evaluations"
                        }
                    )
                ),
                ui.publication(mo, _s, names=("pending-mini-dev",)),
                mo.md("### Optional live ARIA audit (~3s submit, async thread in Forge)"),
                mo.callout(
                    mo.md(
                        "**Live pacing note:** Clicking **Start ARIA investigation** returns a native Forge thread link in about three seconds while ARIA completes asynchronously in the background, or open **Use the recorded investigation** for immediate citation review."
                    ),
                    kind="info",
                ),
                aria_investigate_card,
            ]
        )
    mo.vstack(_header) if _header else mo.md("")
    return (aria_investigate_card,)


# workshop-cell: pending_inc_mini/definitions/next_evals_btn
@app.cell(hide_code=True)
def _(aria, aria_investigate_card, get_display, get_state, get_step, mo, move_mini, ui):
    next_evals_btn = ui.next_step(mo, "4. Compare manual skill vs. editor-agent harness", "improve", move_mini)
    mo.stop(get_step() != "evals")
    _s = get_state().get("session")
    _completed = set(_s.read()["progress"].get("completed", [])) if _s else set()
    mo.stop(not get_state().get("evaluation") or (not get_display().get("evals") and "evals" not in _completed))
    mo.vstack([aria.response(mo, aria_investigate_card), next_evals_btn])
    return (next_evals_btn,)


# workshop-cell: pending_inc_mini/controls/run_improve_btn
@app.cell(hide_code=True)
def _(DEFAULT_MANUAL_SKILL, get_state, get_step, mo, move_mini, ui):
    prereq_improve = ui.prerequisite(mo, "Complete Step 3 evaluation first.", "evals", move_mini)
    mo.stop(get_step() != "improve")
    _s = get_state().get("session")
    _ready = bool(get_state().get("evaluation"))
    manual_skill_editor = mo.ui.text_area(
        value=_s.get_draft("pending/manual", DEFAULT_MANUAL_SKILL) if _s else DEFAULT_MANUAL_SKILL,
        label="Your verification skill (`skills/verify-operation.md`)",
        full_width=True,
        on_change=lambda v: _s.save_draft("pending/manual", v) if _s else None,
    )
    run_improve_btn = mo.ui.run_button(
        label="Run manual skill + editor-agent proposal and probe in one step (~60s)",
        disabled=not _ready,
        full_width=True,
    )
    mo.vstack(
        [
            mo.Html(
                ui.step(
                    "4. Harness engineering: manual skill vs. editor-agent revision",
                    "Test your `skills/verify-operation.md` procedure on both development tickets and ask the editor agent to propose and probe a competing harness revision (`verify_before_finish` plus instruction diff) in one step.",
                    "Check the `read_skill` indicator below: installing a skill file does not guarantee the model loaded or followed it.",
                )
            ),
            manual_skill_editor,
            run_improve_btn,
            prereq_improve if not _ready else mo.md(""),
        ]
    )
    return (manual_skill_editor, prereq_improve, run_improve_btn,)


# workshop-cell: pending_inc_mini/action/run_improve_btn
@app.cell
def _(CASES, Harness, asdict, batched_checkpoints, editor_decision, get_state, harness_diff, manual_skill_editor, mo, reflect_execution, refresh_mini, run_employee, run_improve_btn, set_display, teaching, time):
    mo.stop(not run_improve_btn.value)
    _s = get_state()["session"]
    _t0 = time.perf_counter()
    try:
        with mo.status.spinner(title="Running manual skill + editor-agent proposal and verification probe (~60s)..."):
            _skill_text = manual_skill_editor.value.strip()
            if not _skill_text:
                raise ValueError("Enter a verification skill procedure first.")
            _s.save_draft("pending/manual", _skill_text)
            _f = teaching.functions(_s)
            _state_now = teaching.restore(_s)
            _starting_h = _state_now["starting"]
            _manual_h = Harness(**{**asdict(_starting_h), "verification_skill": _skill_text})

            _first_ev_id = _state_now["original"][0]["events"][0]["id"]
            with _s.stage(
                "pending/manual-decision",
                sources=_manual_h.files(),
                inputs={"event": _first_ev_id},
            ) as _st_md:
                if _st_md.needs_run:
                    _st_md.record(
                        {
                            "diff": harness_diff(_starting_h, _manual_h),
                            "harness": asdict(_manual_h),
                            "fingerprint": _manual_h.fingerprint,
                            "authorship": "participant",
                        }
                    )

            _dev_cases = [c for c in CASES if c.split == "development"]
            with batched_checkpoints(_s):
                _manual_runs = [run_employee(_s, c, _manual_h, "pending/manual", **teaching.hooks(_f)) for c in _dev_cases]
                _proposal = editor_decision(
                    _s,
                    1,
                    "propose",
                    _manual_h,
                    _manual_runs,
                    tool_writer=_f["my_tool_span"],
                    model_writer=_f["my_model_span"],
                )
                _candidates = _proposal.get("candidates", [])
                _chosen = next((c for c in _candidates if c.get("decision") == "CHANGE"), _candidates[0])
                _agent_h = Harness(**_chosen["harness"])
                _probe_case = next(c for c in _dev_cases if c.id == "missing-seat")
                _probe_run = run_employee(
                    _s,
                    _probe_case,
                    _agent_h,
                    "pending/round-1/probe-selected",
                    **teaching.hooks(_f),
                )
                _reflection = reflect_execution(
                    _s,
                    1,
                    _probe_run,
                    tool_writer=_f["my_tool_span"],
                    model_writer=_f["my_model_span"],
                )

            _selected_h = _agent_h if _probe_run["status"] == "complete" else _manual_h
            _summary_payload = {
                "manual_harness": asdict(_manual_h),
                "agent_harness": asdict(_selected_h),
                "editor_title": _chosen.get("title", "Editor candidate"),
                "editor_decision": _chosen.get("decision", "KEEP"),
                "editor_rationale": _chosen.get("rationale", ""),
                "diff_vs_manual": harness_diff(_manual_h, _selected_h),
                "diff_vs_starting": harness_diff(_starting_h, _selected_h),
                "probe_run": _probe_run,
                "lesson": _reflection.get("lesson", ""),
                "limits": _reflection.get("limits", ""),
                "manual_skill_reads": {
                    r["case_id"]: any(e.get("name") == "read_skill" for e in r.get("events", []))
                    for r in _manual_runs
                },
            }
            with _s.stage(
                "pending-mini/improve-summary",
                sources=_selected_h.files(),
                inputs={"probe": _probe_run["stage_id"]},
            ) as _st_imp:
                if _st_imp.needs_run:
                    _st_imp.record(_summary_payload)

            _s.checkpoint("improve", publish=False)
            refresh_mini(_s)
            _dt = round(time.perf_counter() - _t0, 2)
            set_display(lambda prev: {**prev, "improve": {"elapsed_s": _dt}})
    except Exception as _err:
        set_display(lambda prev: {**prev, "improve": {"error": f"{type(_err).__name__}: {_err}"}})
    return


# workshop-cell: pending_inc_mini/definitions/next_improve_btn
@app.cell(hide_code=True)
def _(asdict, get_display, get_state, get_step, json, mo, move_mini, pending_visuals, render_runs_table, teaching, ui):
    next_improve_btn = ui.next_step(mo, "5. Freeze all 3 harnesses and evaluate on unseen tickets", "report", move_mini)
    mo.stop(get_step() != "improve")
    _imp_disp = get_display().get("improve", {})
    _st = get_state()
    _s_chk = _st.get("session")
    _completed = set(_s_chk.read()["progress"].get("completed", [])) if _s_chk else set()
    _imp = _st.get("mini_improve")
    mo.stop((not _imp_disp and "improve" not in _completed) or (not _imp and not _imp_disp))
    if _imp_disp.get("error"):
        _out = mo.Html(ui.result("Improvement step error", {"Error": _imp_disp["error"]}, status="failed"))
    else:
        _s = _st["session"]
        _reqs = list(_s.read()["requests"].values())
        _manual_runs = _st.get("manual_runs", [])
        _skill_tabs = {
            r["case_id"]: mo.Html(
                pending_visuals.skill_view(
                    r,
                    [req for req in _reqs if req.get("id", "").startswith(r["stage_id"] + "/")],
                )
            )
            for r in _manual_runs
        }
        _reads_str = ", ".join(
            f"{cid}: {'read_skill called' if used else 'NOT read by model'}"
            for cid, used in _imp.get("manual_skill_reads", {}).items()
        )
        _comp_rows = (
            teaching.summary_rows(_st.get("original", []), "1. Starting")
            + teaching.summary_rows(_manual_runs, "2. Manual skill")
            + teaching.summary_rows([_imp["probe_run"]], "3. Editor-agent probe")
        )
        _out = mo.vstack(
            [
                mo.Html(
                    ui.result(
                        "Manual skill and editor-agent probe complete",
                        {
                            "Wall-clock runtime": f"{_imp_disp['elapsed_s']}s"
                            if "elapsed_s" in _imp_disp
                            else "restored from journal",
                            "Skill read check": _reads_str,
                            "Editor decision": f"{_imp['editor_decision']} · {_imp['editor_title']}",
                        },
                        status="complete",
                    )
                ),
                mo.md(f"**Editor rationale:** {_imp['editor_rationale']}"),
                mo.md(f"**Recorded reflection:** {_imp['lesson']} *(Limits: {_imp['limits']})*"),
                render_runs_table(_comp_rows),
                mo.accordion(
                    {
                        "Inspect harness diff (Starting to Editor-selected)": mo.Html(
                            ui.diff(
                                json.dumps(asdict(_st["starting"]), indent=2),
                                json.dumps(_imp["agent_harness"], indent=2),
                            )
                        ),
                        "Did the employee load `skills/verify-operation.md`?": mo.ui.tabs(_skill_tabs)
                        if _skill_tabs
                        else mo.md(""),
                    }
                ),
                next_improve_btn,
            ]
        )
    _out
    return (next_improve_btn,)


# workshop-cell: pending_inc_mini/controls/run_final_btn
@app.cell(hide_code=True)
def _(DEFAULT_CONCLUSION, get_state, get_step, mo, move_mini, ui):
    prereq_report = ui.prerequisite(mo, "Complete Step 4 harness comparison first.", "improve", move_mini)
    mo.stop(get_step() != "report")
    _s = get_state().get("session")
    _ready = bool(get_state().get("mini_improve"))
    suite_mode = mo.ui.radio(
        {
            "Live Session Sprint · 1 unseen timeout case (`onboarding-recovery` x 3 harnesses = 3 runs, ~90s)": "sprint1",
            "Balanced Holdout · 2 unseen edge cases (`two-invoices` + `onboarding-recovery` x 3 = 6 runs, ~175s)": "sprint2",
            "Full Holdout Suite · all 4 unseen cases (`already-refunded`, `two-invoices`, `onboarding-recovery`, `clarify-access` x 3 = 12 runs, ~330s)": "full",
        },
        value="Live Session Sprint · 1 unseen timeout case (`onboarding-recovery` x 3 harnesses = 3 runs, ~90s)",
        label="Held-out benchmark scope",
    )
    conclusion_editor = mo.ui.text_area(
        value=_s.get_draft("pending/conclusion", DEFAULT_CONCLUSION) if _s else DEFAULT_CONCLUSION,
        label="Written takeaway (published into your Forge Report)",
        full_width=True,
        on_change=lambda v: _s.save_draft("pending/conclusion", v) if _s else None,
    )
    run_final_btn = mo.ui.run_button(
        label="Freeze 3 harnesses, evaluate unseen tickets, and publish Forge Report",
        disabled=not _ready,
        full_width=True,
    )
    mo.vstack(
        [
            mo.Html(
                ui.step(
                    "5. Freeze versions, test on unseen tickets, and publish Forge Report",
                    "Freeze all three harnesses (`Starting`, `Manual Skill`, `Editor Agent`), run them on fresh tickets kept outside the editor's context, score both account state and explanation grounding, publish to Forge EvalTables, and generate a shareable Forge Report.",
                    "When all three harnesses tie or diverge on held-out cases, the comparison shows whether added prompt or gate rules earned their extra tool calls.",
                )
            ),
            suite_mode,
            conclusion_editor,
            run_final_btn,
            prereq_report if not _ready else mo.md(""),
        ]
    )
    return (conclusion_editor, prereq_report, run_final_btn, suite_mode,)


# workshop-cell: pending_inc_mini/action/run_final_btn
@app.cell
def _(CASES, DEFAULT_RUBRIC, Harness, asdict, batched_checkpoints, conclusion_editor, get_state, json, judge_explanation, mo, publish_comparison, publish_report, refresh_mini, run_employee, run_final_btn, safe_evidence_links, set_display, suite_mode, table_safe_comparison_rows, teaching, time, ui):
    mo.stop(not run_final_btn.value)
    _s = get_state()["session"]
    _t0 = time.perf_counter()
    try:
        with mo.status.spinner(title="Running frozen harnesses on unseen tickets, publishing EvalTables and Forge Report..."):
            _conclusion = conclusion_editor.value.strip()
            if not _conclusion:
                raise ValueError("Write a short takeaway before publishing.")
            _s.save_draft("pending/conclusion", _conclusion)
            _f = teaching.functions(_s)
            _st = get_state()
            _imp = _st["mini_improve"]
            _versions = {
                "starting": _st["starting"],
                "manual": Harness(**_imp["manual_harness"]),
                "agent": Harness(**_imp["agent_harness"]),
            }
            _scope = suite_mode.value
            _case_filter = {
                "sprint1": {"onboarding-recovery"},
                "sprint2": {"two-invoices", "onboarding-recovery"},
                "full": {"already-refunded", "two-invoices", "onboarding-recovery", "clarify-access"},
            }.get(_scope, {"onboarding-recovery"})
            _heldout_cases = [c for c in CASES if c.split == "heldout" and c.id in _case_filter]

            with _s.stage(
                f"pending-mini/freeze-{_scope}",
                sources={k: json.dumps(asdict(v), sort_keys=True) for k, v in _versions.items()},
            ) as _st_frz:
                if _st_frz.needs_run:
                    _st_frz.record({"harnesses": {k: asdict(v) for k, v in _versions.items()}, "scope": _scope})

            _all_runs = {}
            _rubric = _s.get_draft("pending/rubric", DEFAULT_RUBRIC)
            with batched_checkpoints(_s):
                for _label, _h in _versions.items():
                    _v_runs = [
                        run_employee(_s, c, _h, f"pending-mini/final-{_scope}-{_label}", **teaching.hooks(_f))
                        for c in _heldout_cases
                    ]
                    for _r in _v_runs:
                        try:
                            _r["explanation_judgment"] = judge_explanation(
                                _s,
                                _r,
                                _rubric,
                                validate=_f["my_judge_validation"],
                                tool_writer=_f["my_tool_span"],
                                model_writer=_f["my_model_span"],
                            )
                        except Exception as _jerr:
                            _r["explanation_judgment"] = {"status": "unavailable", "error": str(_jerr)}
                    _all_runs[_label] = _v_runs

            _safe_rows = table_safe_comparison_rows(_all_runs)
            with _s.stage(
                "pending-mini/final-comparison",
                inputs={"freeze": _st_frz.id, "scope": _scope},
            ) as _st_fc:
                if _st_fc.needs_run:
                    _st_fc.record({"runs": _all_runs, "rows": _safe_rows, "scope": _scope})

            _comp_name = f"pending-mini-final-{_scope}"
            _published = publish_comparison(_s, _comp_name, _safe_rows)

            _links = dict(_s.read()["progress"].get("evidence", {}))
            _links.update(safe_evidence_links("Final ", _published))
            for _k, _rec in _s.read()["publications"].items():
                if _k.startswith("comparison/"):
                    _links.update(ui.comparison_links(_rec, suffix=_k.rsplit("/", 1)[-1][:6]))

            with _s.stage("pending/report", inputs={"conclusion": _conclusion, "links": _links, "scope": _scope}) as _st_rep:
                if _st_rep.needs_run:
                    _rep_url = publish_report(_s, _conclusion, _links)
                    _st_rep.record({"url": _rep_url, "conclusion": _conclusion})

            _s.checkpoint("report", evidence={"Report": _st_rep.result["url"]}, publish=False)
            if _s.publisher:
                try:
                    _s.publisher.publish_checkpoint()
                except Exception:
                    pass
            refresh_mini(_s)
            _dt = round(time.perf_counter() - _t0, 2)
            set_display(
                lambda prev: {
                    **prev,
                    "final": {
                        "elapsed_s": _dt,
                        "scope": _scope,
                        "comp_name": _comp_name,
                        "report_url": _st_rep.result["url"],
                    },
                }
            )
    except Exception as _err:
        set_display(lambda prev: {**prev, "final": {"error": f"{type(_err).__name__}: {_err}"}})
    return


# workshop-cell: pending_inc_mini/display/20
@app.cell(hide_code=True)
def _(get_display, get_state, get_step, mo, pending_visuals, render_runs_table, teaching, ui):
    mo.stop(get_step() != "report")
    _fin_disp = get_display().get("final", {})
    _st = get_state()
    _s_chk = _st.get("session")
    _completed = set(_s_chk.read()["progress"].get("completed", [])) if _s_chk else set()
    _fin = _st.get("mini_final")
    mo.stop((not _fin_disp and "report" not in _completed) or (not _fin and not _fin_disp))
    if _fin_disp.get("error"):
        _out = mo.Html(ui.result("Final comparison error", {"Error": _fin_disp["error"]}, status="failed"))
        final_case_picker = mo.ui.dropdown({"none": "none"}, value="none")
    else:
        _cases = pending_visuals.aligned_cases(_fin["runs"])
        final_case_picker = mo.ui.dropdown(
            {cid: cid for cid in _cases},
            value=_cases[0],
            label="Inspect unseen ticket side-by-side across all 3 harnesses",
            full_width=True,
        )
        _rows = [
            row
            for _lbl, _runs in _fin["runs"].items()
            for row in teaching.summary_rows(_runs, _lbl)
        ]
        _rep_url = _fin_disp.get("report_url") or _st.get("report", {}).get("url", "")
        _eff = teaching.efficiency_summary(_fin["runs"], _st.get("session"))
        _scorecard = {
            _lbl: f"{sum(1 for r in _runs if r['scores']['task_success'])}/{len(_runs)} state · "
            f"{sum(1 for r in _runs if r.get('explanation_judgment', {}).get('grounded'))}/{len(_runs)} grounded · "
            f"{_eff['versions'][_lbl]['tool_calls_per_case']} tools/case"
            + (
                f" · {_eff['versions'][_lbl]['tokens_per_passed_case']} tok/pass"
                if _eff["versions"][_lbl]["tokens_per_passed_case"] is not None
                else ""
            )
            for _lbl, _runs in _fin["runs"].items()
        }
        _scorecard["Efficiency verdict"] = _eff["verdict"]
        _final_links = {}
        if _rep_url:
            _final_links["Open Forge Report"] = _rep_url
        if _st.get("session"):
            _final_links["Open Forge Evaluations Scorecard"] = (
                f"https://forge.coreweave.com/wandb/{_st['session'].project}/weave/evaluations"
            )
        _final_links["Open Illustrated Pending Case Study"] = (
            "https://forge.coreweave.com/wandb/wandb/forge-workshop-kit/reports/"
            "Build-an-agent-you-can-inspect%2C-then-test-changes-to-its-harness--VmlldzoxODMxMzUzMQ=="
        )
        _out = mo.vstack(
            [
                mo.Html(
                    ui.result(
                        "Held-out comparison and Forge Report published",
                        {
                            "Wall-clock runtime": f"{_fin_disp['elapsed_s']}s"
                            if "elapsed_s" in _fin_disp
                            else "restored from journal",
                            **_scorecard,
                        },
                        status="complete",
                    )
                ),
                mo.Html(ui.links(_final_links)),
                ui.publication(
                    mo,
                    _st["session"],
                    names=(f"pending-mini-final-{_fin.get('scope', 'sprint1')}",),
                ),
                final_case_picker,
                mo.accordion({"All unseen evaluation rows": render_runs_table(_rows)}),
            ]
        )
    _out
    return (final_case_picker,)


# workshop-cell: pending_inc_mini/display/21
@app.cell(hide_code=True)
def _(final_case_picker, get_state, get_step, mo, pending_visuals):
    mo.stop(get_step() != "report")
    _fin = get_state().get("mini_final")
    mo.stop(not _fin or not final_case_picker.value or final_case_picker.value == "none")
    mo.Html(pending_visuals.comparison_view(_fin["runs"], final_case_picker.value))
    return

if __name__ == "__main__":
    app.run()
