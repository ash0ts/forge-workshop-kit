# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = [
#   "forge-workshop-kit[inspection] @ https://github.com/ash0ts/forge-workshop-kit/releases/download/v0.12.0/forge_workshop_kit-0.12.0-py3-none-any.whl",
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
#   "fsspec==2026.9.0",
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
#   "mpmath==1.3.0",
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
#   "setuptools==84.2.1",
#   "sniffio==1.3.1",
#   "sortedcontainers==2.4.0",
#   "starlette==1.10.0 ; sys_platform != 'emscripten'",
#   "sympy==1.14.0",
#   "tenacity==9.2.1",
#   "threadpoolctl==3.8.0",
#   "tomlkit==0.15.2",
#   "torch==2.15.0 ; sys_platform == 'darwin'",
#   "torch==2.15.0+cpu ; sys_platform != 'darwin'",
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
# [tool.uv.sources]
# torch = [{ index = "pytorch-cpu", marker = "sys_platform != 'darwin'" }]
# [[tool.uv.index]]
# name = "pytorch-cpu"
# url = "https://download.pytorch.org/whl/cpu"
# explicit = true
# ///
import marimo
__generated_with = "0.25.2"
app = marimo.App(width="medium", app_title='Find defective parts before they ship')


# workshop-cell: visual_inspection/definitions/technical_guide_controls
@app.cell(hide_code=True)
def _():
    import json
    from pathlib import Path
    import numpy as np
    import marimo as mo
    from forge_workshop_kit import WorkshopSession, setup, ui, inspection
    from forge_workshop_kit import aria, technical_guides
    from forge_workshop_kit import inspection_teaching as teaching
    from forge_workshop_kit.session import digest
    from forge_workshop_kit.traces import event, export_trace
    from forge_workshop_kit.review import save_review
    from forge_workshop_kit.publication import publish_comparison, publish_report
    get_lab, set_lab = mo.state({})
    get_technical_guide_view, set_technical_guide_view = mo.state({}, allow_self_loops=True)
    technical_guide_controls = technical_guides.controls(mo, 'visual_inspection', set_technical_guide_view)
    get_step, set_step = mo.state("setup", allow_self_loops=True)
    get_feedback, set_feedback = mo.state({})
    return (Path, WorkshopSession, aria, digest, event, export_trace, get_feedback, get_lab, get_step, get_technical_guide_view, inspection, json, mo, np, publish_comparison, publish_report, save_review, set_feedback, set_lab, set_step, set_technical_guide_view, setup, teaching, technical_guide_controls, technical_guides, ui,)


# workshop-cell: visual_inspection/definitions/go_to
@app.cell(hide_code=True)
def _(get_lab, set_feedback, set_lab, set_step):
    def go_to(step):
        if get_lab().get("session"):
            get_lab()["session"].set_view(step)
        set_step(step)

    def feedback(name, value):
        set_feedback(lambda current: {**current, name: value})

    def refresh_inspection():
        set_lab(dict(get_lab()))
    return (feedback, go_to, refresh_inspection,)


# workshop-cell: visual_inspection/definitions/inspection_nav
@app.cell(hide_code=True)
def _(get_lab, get_step, go_to, mo, teaching, technical_guides, ui):
    _s = get_lab().get("session")
    inspection_nav = ui.navigation(mo, teaching.STEPS, get_step(), go_to, completed=teaching.completed_steps(_s), label="Workshop steps")
    mo.vstack([mo.Html(ui.STYLE + technical_guides.theme_style()), inspection_nav, mo.Html(ui.context(_s)) if _s else mo.md("Inspect the opening board, then connect. Looking at images and editing code does not train or publish.")])
    return (inspection_nav,)


# workshop-cell: visual_inspection/visual_guide
@app.cell(hide_code=True)
def _(get_step, get_technical_guide_view, mo, technical_guide_controls, technical_guides):
    technical_guide_view = technical_guides.panel(mo, 'visual_inspection', get_step(), get_technical_guide_view(), technical_guide_controls)
    technical_guide_view
    return (technical_guide_view,)


# workshop-cell: visual_inspection/display/5
@app.cell(hide_code=True)
def _(get_step, mo, ui):
    mo.stop(get_step() != "setup")
    mo.vstack([mo.md("**4-hour workshop, including breaks and exercises.** [Open the companion deck](https://ash0ts.github.io/forge-workshop-kit/inspection/). Its worked examples explain the code you will edit below."),mo.Html(ui.heading("Find defective parts before they ship", "You’re joining a fictional circuit-board inspection team. A missed defect can leave the factory; a false alarm sends a usable board for another inspection. Your job is to compare both outcomes before choosing a detector.", theme="inspection")),
    mo.md("The photographs are real **VisA PCB1** observations, released by the SPot-the-Difference authors under CC BY 4.0. They show one circuit-board family, with normal and defective examples and pixel masks identifying annotated defects. We’ll use the authors’ supervised split. The final 442 boards stay outside training and threshold selection."),
    mo.md("Start with a detector that compresses the whole photograph into one feature vector. Inspect a board it misses, then try features that preserve local patch information. Open the same board in EvalTables to compare its score and cutoff across versions. You'll also choose which additional boards to label and check whether that review helps. A factory pilot would need more products and operating conditions than this teaching set."),
    mo.md("The recorded follow-up improved average precision from **0.8729 to 0.8857**, with misses falling from 4 to 3 and false alarms from 23 to 18. It was a teaching retest of images already inspected during a failed first recipe. Your own run may differ; don’t select a model by looking at its final-test result.")])
    return


# workshop-cell: visual_inspection/controls/opening_example
@app.cell(hide_code=True)
def _(mo):
    opening_board_choice = mo.ui.radio(["Pass", "Send for inspection"], label="Would you pass this board?")
    opening_board_reveal = mo.ui.checkbox(label="Reveal the supplied defect annotation")
    return (opening_board_choice, opening_board_reveal,)


# workshop-cell: visual_inspection/opening_example
@app.cell(hide_code=True)
def _(get_step, mo, np, opening_board_choice, opening_board_reveal, teaching):
    _board=teaching.opening_board()
    _opening=[mo.md("### Inspect one board before connecting"),mo.image(_board["image"],alt="A VisA PCB1 circuit board photographed from above, with components and copper traces visible.",width=320),opening_board_choice,opening_board_reveal]
    if opening_board_reveal.value:
        from PIL import Image as _Image
        _mask=np.asarray(_Image.open(_board["mask"]))
        _opening.extend([mo.image(_Image.fromarray((_mask>0).astype("uint8")*255),alt="Supplied defect mask for the displayed board: white pixels mark annotated defects; black pixels are unmarked.",width=320),mo.md("Published label: **defective**. White pixels show the supplied annotation, not a model explanation."),mo.accordion({"Source and checksums":mo.md(f"Case: `{_board['case_id']}` · partition: `{_board['partition']}`\n\nSource image: `{_board['source_image']}`\n\nSource SHA-256: `{_board['source_sha256']}`\n\nBundled image SHA-256: `{_board['image_sha256']}`\n\nBundled mask SHA-256: `{_board['mask_sha256']}`")})])
    _opening.append(mo.md("VisA PCB1 fitting example · CC BY 4.0. This bundled example needs no account or download. [Dataset source](https://github.com/amazon-science/spot-diff)"))
    mo.vstack(_opening) if get_step()=="setup" else mo.md("")
    return


# workshop-cell: visual_inspection/controls/connect_inspection
@app.cell(hide_code=True)
def _(get_step, mo, setup, ui):
    mo.stop(get_step() != "setup")
    _context = setup.project_context()
    inspection_project = mo.ui.text(value=_context["project"], label="Your Forge entity/project", disabled=_context["hosted"] and _context["detected"], full_width=True)
    inspection_allowance = mo.ui.number(value=8, start=.01, stop=1000, label="Optional inference allowance in USD; this core classifier path uses no model API")
    inspection_enable_ces = ui.ces_addon_checkbox(mo)
    connect_inspection = mo.ui.run_button(label="Connect and restore my inspection work")
    mo.vstack([inspection_project, inspection_allowance, inspection_enable_ces, mo.md("Use your own writable project and the login command from this notebook’s start page. Feature extraction and classifier training use your laptop’s CPU. Hosted compute, if used, has separate charges."), connect_inspection])
    return (connect_inspection, inspection_allowance, inspection_enable_ces, inspection_project,)


# workshop-cell: visual_inspection/action/connect_inspection
@app.cell(hide_code=True)
def _(WorkshopSession, connect_inspection, feedback, inspection_allowance, inspection_enable_ces, inspection_project, mo, set_lab, set_step, setup):
    mo.stop(not connect_inspection.value)
    try:
        _session = WorkshopSession.from_environment("visual-inspection", project=inspection_project.value, budget_usd=inspection_allowance.value)
        _access = _session.check_access()
        _restored = _session.restore()
        setup.sync_ces_preference(_session, inspection_enable_ces.value)
        setup.save_access(_session, _access)
        set_lab({"session": _session})
        set_step(_session.get_view("setup"))
        feedback("setup", {"project": _session.project, "restore": _restored, "status": "complete"})
    except Exception as _error:
        feedback("setup", {"status": "unavailable", "message": str(_error), "next": "Check project write access and sign in again, then retry Connect."})
    return


# workshop-cell: visual_inspection/definitions/instrument_inspection_tool
@app.cell
def _():
    def instrument_inspection_tool(observation):
        from coreweave.forge.agentlens import tracing
        from opentelemetry import trace
        from forge_workshop_kit.traces import stamp
        with tracing.Tool(name=observation["name"], arguments=observation["arguments"], result=observation["result"],
            tool_call_id=observation["id"], started_at=stamp(observation["started_at"]), ended_at=stamp(observation["ended_at"])) as tool:
            tool.set_attributes({"workshop.exercise": "pcb-inspection"})
            # Add an attribute that describes the feature representation being tested.
            if observation.get("error"):
                tool.record_error(RuntimeError(observation["error"]))
            return format(trace.get_current_span().get_span_context().span_id, "016x")
    return (instrument_inspection_tool,)


# workshop-cell: visual_inspection/controls/first_inspection_trace
@app.cell(hide_code=True)
def _(get_feedback, get_lab, get_step, go_to, mo, ui):
    continue_inspection_data = ui.next_step(mo, "Next: inspect the boards", "data", go_to)
    mo.stop(get_step() != "setup")
    first_inspection_trace = mo.ui.run_button(label="Send my first inspection trace", disabled=not bool(get_lab().get("session")))
    mo.vstack([mo.md("**Read the tracing function above.** The Tool scope records actual arguments, result and timing. Add an attribute of your own, then send an environment trace. The same writer will record your classifier training calls."), first_inspection_trace, mo.Html(ui.result("Connection", get_feedback().get("setup", {}))), continue_inspection_data])
    return (continue_inspection_data, first_inspection_trace,)


# workshop-cell: visual_inspection/action/first_inspection_trace
@app.cell(hide_code=True)
def _(event, export_trace, feedback, first_inspection_trace, get_lab, instrument_inspection_tool, mo, np, refresh_inspection):
    mo.stop(not first_inspection_trace.value)
    _s = get_lab()["session"]
    with _s.stage("setup/trace", config={"device": "cpu"}) as _stage:
        if _stage.needs_run:
            _result, _event = event("inspect_classifier_environment", {}, lambda: {"numpy": np.__version__, "device": "cpu"}, on_error=_stage.record_event)
            _stage.record({"events": [_event]})
    try:
        _trace = export_trace(_s, _stage.id, "Inspect my circuit-board experiment", _stage.result["events"], tool_writer=instrument_inspection_tool)
        _s.checkpoint("setup", evidence={"Environment trace": _trace["url"]})
        feedback("trace", {"status": "complete", "url": _trace["url"]})
    except Exception as _error:
        feedback("trace", {"status": "publication pending", "message": str(_error), "next": "Click the same button to retry export. The saved environment check will not rerun."})
    refresh_inspection()
    return


# workshop-cell: visual_inspection/display/13
@app.cell(hide_code=True)
def _(get_feedback, get_lab, get_step, mo, teaching, ui):
    mo.stop(get_step() != "setup")
    _s = get_lab().get("session")
    mo.vstack([mo.Html(ui.result("Trace publication", get_feedback().get("trace", {}))), ui.evidence(mo, _s, stage_ids=teaching.stage_ids(_s, "setup/trace"), question="Open inspect_classifier_environment in Agent Lens. Find your attribute and the NumPy version returned by the operation.") if _s else mo.md("")])
    return


# workshop-cell: visual_inspection/controls/load_inspection
@app.cell(hide_code=True)
def _(get_lab, get_step, mo, ui):
    mo.stop(get_step() != "data")
    load_inspection = mo.ui.run_button(label="Download and verify the PCB1 teaching data", disabled=not bool(get_lab().get("session")))
    mo.vstack([mo.Html(ui.step("Inspect the parts before training", "Look at a board and decide whether it needs review before revealing the supplied label. The mask is an annotation for inspection, never a classifier input.", "Click Download, then choose a training board.")), load_inspection, mo.md("The download contains 1,104 real photos, defect masks, cached features, source checksums and the license. Of the official training partition, 397 boards fit models, 133 form the review pool, and 132 set validation choices. The authors’ 442 test boards remain untouched until your freeze step.")])
    return (load_inspection,)


# workshop-cell: visual_inspection/action/load_inspection
@app.cell(hide_code=True)
def _(get_lab, inspection, load_inspection, mo, set_lab, teaching):
    mo.stop(not load_inspection.value)
    _root = teaching.download()
    _data = inspection.load_data(_root)
    set_lab({**get_lab(), "data": _data})
    get_lab()["session"].checkpoint("data", evidence={"Dataset source": "https://github.com/amazon-science/spot-diff"})
    return


# workshop-cell: visual_inspection/definitions/continue_inspection_baseline
@app.cell(hide_code=True)
def _(get_lab, get_step, go_to, mo, ui):
    continue_inspection_baseline = ui.next_step(mo, "Next: train the whole-image baseline", "baseline", go_to)
    mo.stop(get_step() != "data")
    _data = get_lab().get("data")
    _options = {r["case_id"]: i for i, r in enumerate(_data["records"]) if r["partition"] == "fit"} if _data else {}
    board_choice = mo.ui.dropdown(_options, value=next(iter(_options), None), label="Training board", disabled=not bool(_options))
    show_board_label = mo.ui.checkbox(label="Reveal the published defect label and mask")
    mo.vstack([board_choice, show_board_label, continue_inspection_baseline])
    return (board_choice, continue_inspection_baseline, show_board_label,)


# workshop-cell: visual_inspection/display/17
@app.cell(hide_code=True)
def _(board_choice, get_lab, get_step, inspection, mo, show_board_label):
    mo.stop(get_step() != "data" or not get_lab().get("data"))
    inspection.render_case(get_lab()["data"], board_choice.value, reveal_label=show_board_label.value)
    return


# workshop-cell: visual_inspection/controls/check_inspection_features
@app.cell(hide_code=True)
def _(get_lab, get_step, go_to, mo, teaching, ui):
    continue_inspection_compare = ui.next_step(mo, "Next: train and compare", "compare", go_to)
    _s = get_lab().get("session")
    feature_editor = mo.ui.code_editor(value=_s.get_draft("inspection/features", teaching.FEATURE_STARTER) if _s else teaching.FEATURE_STARTER, language="python", on_change=lambda value: _s.save_draft("inspection/features", value) if _s else None, debounce=False)
    check_inspection_features = mo.ui.run_button(label="Check my patch-feature function")
    mo.vstack([mo.md("### Keep the local information\nThe fixed ImageNet encoder gives us a 512-value whole-image vector and a 14 × 14 grid of patch vectors. In `build_features`, turn the patch-error map into a row and append it to the whole-image features. The trained classifier will actually use your function."), feature_editor, check_inspection_features, mo.accordion({"Hint": mo.md("Use `inspection.nearest_patch_errors(data, rows, reference)` for nearest-patch. Apply np.log1p, reshape to `(len(rows), -1)`, then concatenate along axis 1."), "Worked answer": mo.md("```python\n" + teaching.FEATURE_SOLUTION + "\n```"), "What is cached?": mo.md("ResNet-18’s ImageNet weights stay fixed. We resize each board to 224 × 224, normalize channels, and extract whole-image and local features. The prepared cache preserves exact source and weight hashes. Fitting a classifier changes its weights, not the image encoder.")}), continue_inspection_compare]) if get_step() == "features" else mo.md("")
    return (check_inspection_features, continue_inspection_compare, feature_editor,)


# workshop-cell: visual_inspection/explanation/patch_distance
@app.cell(hide_code=True)
def _(get_step, mo):
    mo.stop(get_step() != 'features')
    mo.md('### A distance for one board position\nThe query and every normal reference use the same spatial position and 64 encoder channels. The following excerpt matches the free calculation below.\n```python\n# Stop a nearly constant channel from dominating after division.\nscale = np.maximum(normal_vectors.std(axis=0), 0.1)\n# Broadcasting compares one query with every normal reference.\nsquared_difference = ((query_vector - normal_vectors) / scale) ** 2\n# Average channels, then retain the closest actual normal board.\ndistance = squared_difference.mean(axis=1).min()\n# Compress large distances before appending them as features.\nfeature = np.log1p(distance)\n```\nRepeat at all 14 × 14 positions to obtain 196 values. Append these to 512 whole-image values along the feature axis: one row per board, 708 columns. A distance is not a probability or proof of what caused a defect.')
    return


# workshop-cell: visual_inspection/controls/patch_distance
@app.cell(hide_code=True)
def _(get_lab, get_step, mo):
    patch_distance_check = mo.ui.run_button(label="Calculate one patch distance",disabled=not bool(get_lab().get("data")))
    mo.vstack([mo.md("### Work through one position before flattening the map"),mo.md("The calculation below uses position (7, 7) of fitting board pcb1-anomaly-005 and normal fitting boards only. Find the smallest distance, then compare it with nearest_patch_errors."),patch_distance_check]) if get_step()=="features" else mo.md("")
    return (patch_distance_check,)


# workshop-cell: visual_inspection/action/patch_distance
@app.cell
def _(get_lab, inspection, mo, np, patch_distance_check, refresh_inspection):
    mo.stop(not patch_distance_check.value)
    _data=get_lab()["data"]
    _query=next(i for i,row in enumerate(_data["records"]) if row["case_id"]=="pcb1-anomaly-005" and row["partition"]=="fit")
    _fit=inspection.indices(_data,"fit")
    _normals=_fit[inspection.labels(_data,_fit)==0]
    _reference={"bank":_data["patches"][_normals],"case_ids":[_data["records"][int(i)]["case_id"] for i in _normals]}
    # Keep the same spatial position across all normal fitting boards.
    _bank=_reference["bank"][:,7,7,:]
    _query_vector=_data["patches"][_query,7,7,:]
    # One scale per feature channel; the floor prevents near-zero division.
    _scale=np.maximum(_bank.std(axis=0),.1)
    # Mean over 64 channels gives one distance per reference board.
    _distances=np.mean((_query_vector/_scale-_bank/_scale)**2,axis=1)
    # Select the nearest normal example, rather than averaging different boards.
    _closest=int(np.argmin(_distances))
    _expected=float(inspection.nearest_patch_errors(_data,np.array([_query]),_reference)[0,7,7])
    assert np.isclose(_distances[_closest],_expected,atol=1e-5)
    mo.ui.table([{"Query":"pcb1-anomaly-005","Position":"(7, 7)","Channels":len(_query_vector),"Normal fitting boards":len(_normals),"Closest board":_reference["case_ids"][_closest],"Mean squared scaled distance":float(_distances[_closest]),"log1p feature":float(np.log1p(_distances[_closest]))}],selection=None)
    refresh_inspection()
    return


# workshop-cell: visual_inspection/definitions/build_features
@app.cell
def _(feature_editor, teaching):
    def build_features(data, rows, method, reference=None):
        return teaching.functions(feature_editor.value)["build_features"](data, rows, method, reference)
    return (build_features,)


# workshop-cell: visual_inspection/action/check_inspection_features
@app.cell(hide_code=True)
def _(check_inspection_features, feature_editor, feedback, get_lab, mo, refresh_inspection, teaching):
    mo.stop(not check_inspection_features.value)
    try:
        feedback("features", teaching.check_features(feature_editor.value))
        if get_lab().get("session"):
            get_lab()["session"].checkpoint("features", publish=False)
    except Exception as _error:
        feedback("features", {"status": "needs work", "message": str(_error)})
    refresh_inspection()
    return


# workshop-cell: visual_inspection/controls/check_inspection_threshold
@app.cell(hide_code=True)
def _(get_lab, get_step, go_to, mo, teaching, ui):
    _s = get_lab().get("session")
    threshold_editor = mo.ui.code_editor(value=_s.get_draft("inspection/threshold", teaching.THRESHOLD_STARTER) if _s else teaching.THRESHOLD_STARTER, language="python", on_change=lambda value: _s.save_draft("inspection/threshold", value) if _s else None, debounce=False)
    check_inspection_threshold = mo.ui.run_button(label="Check my threshold function")
    train_whole = mo.ui.run_button(label="Train the whole-image baseline", disabled=not bool(get_lab().get("data")))
    _seen=bool(_s and (_s.get_draft("inspection/baseline-observation",None) or teaching.saved(_s,"compare/nearest-patch")))
    train_inspection = mo.ui.run_button(label="Train the patch-feature alternative", disabled=not bool(_s and teaching.saved(_s,"compare/whole")))
    mo.vstack([mo.md("### Choose an operating rule for the baseline"),mo.md("The baseline uses the 512 whole-image values already returned by build_features. Complete choose_threshold so at least 90% of validation defects score at or above the cutoff. Then fit the baseline and inspect a miss or false alarm. We will keep this rule and classifier settings fixed when adding patches."),threshold_editor,check_inspection_threshold,mo.accordion({"Worked answer":mo.md("```python"+chr(10)+teaching.THRESHOLD_SOLUTION+chr(10)+"```")}),train_whole]) if get_step()=="baseline" else mo.vstack([mo.md("### Test the added patch information"),mo.md("The patch model uses the same fitting boards, C=0.03, and threshold rule. Only the feature representation changes. The whole-image result stays saved."),train_inspection,mo.md("Inspect a validation board before testing patches. Saving a note is optional.") if not _seen else mo.md("The baseline observation is saved."),ui.next_step(mo,"Next: choose a review batch","review",go_to)]) if get_step()=="compare" else mo.md("")
    return (check_inspection_threshold, threshold_editor, train_inspection, train_whole,)


# workshop-cell: visual_inspection/controls/baseline_observation
@app.cell(hide_code=True)
def _(get_lab, get_step, inspection, mo, teaching):
    _s=get_lab().get("session")
    _data=get_lab().get("data")
    _base=teaching.saved(_s,"compare/whole") if _s else None
    _choices={}
    if _base and _data:
        _rows=inspection.indices(_data,"validation")
        _model=teaching.model_from_stage(_s,"compare/whole")
        _scores=inspection.score(_data,_rows,_model,build_features=teaching.functions(_base["sources"]["features.py"])["build_features"])
        _mistakes=[int(i) for i,score in zip(_rows,_scores) if bool(score>=_model["threshold"])!=bool(_data["records"][int(i)]["label"])]
        _choices={_data["records"][i]["case_id"]:i for i in (_mistakes or list(_rows))}
    validation_board=mo.ui.dropdown(_choices,value=next(iter(_choices),None),label="Validation board to investigate",disabled=not bool(_choices))
    inspection_baseline_note=mo.ui.text_area(value=_s.get_draft("inspection/baseline-note","") if _s else "",label="Optional note: what did the baseline miss or flag, and what might patches change?",on_change=lambda value:_s.save_draft("inspection/baseline-note",value) if _s else None,full_width=True)
    save_inspection_observation=mo.ui.run_button(label="Save my baseline observation",disabled=not bool(_choices))
    mo.vstack([mo.md("### Inspect a baseline decision"),validation_board,inspection_baseline_note,save_inspection_observation]) if get_step()=="baseline" else mo.md("")
    return (inspection_baseline_note, save_inspection_observation, validation_board,)


# workshop-cell: visual_inspection/display/baseline_board
@app.cell(hide_code=True)
def _(get_lab, get_step, inspection, mo, teaching, validation_board):
    mo.stop(get_step()!="baseline" or validation_board.value is None or not get_lab().get("data"))
    _s=get_lab()["session"]
    _data=get_lab()["data"]
    _base=teaching.saved(_s,"compare/whole")
    _model=teaching.model_from_stage(_s,"compare/whole")
    _score=float(inspection.score(_data,[validation_board.value],_model,build_features=teaching.functions(_base["sources"]["features.py"])["build_features"])[0])
    mo.vstack([inspection.render_case(_data,validation_board.value,reveal_label=True),mo.md("Saved whole-image model: score **"+str(round(_score,3))+"**, cutoff **"+str(round(_model["threshold"],3))+"**. Scores at or above the cutoff are flagged. This is a validation board, not a final-test example.")])
    return


# workshop-cell: visual_inspection/aria/investigate
@app.cell(hide_code=True)
def _(aria, get_lab, get_step, go_to, inspection_baseline_note, mo, teaching, ui, validation_board):
    mo.stop(get_step()!="baseline")
    _s=get_lab().get("session")
    _baseline=teaching.saved(_s,"compare/whole") if _s else None
    _selected_case=get_lab()["data"]["records"][validation_board.value]["case_id"] if get_lab().get("data") and validation_board.value is not None else None
    inspection_aria_investigate=aria.investigation(mo,_s,"investigate",record_ids=[_baseline["id"]] if _baseline else [],case_ids=[_selected_case] if _selected_case else [],interpretation=inspection_baseline_note.value,workshop="visual-inspection")
    inspection_after_aria=ui.next_step(mo,"Next: add patch features","features",go_to)
    mo.vstack([mo.md("Ask ARIA to check your explanation of the selected board. Compare its claim with the photograph, score, and cutoff. Would moving the cutoff address this mistake, and which other boards might that send for inspection?"),inspection_aria_investigate])
    return (inspection_after_aria, inspection_aria_investigate,)


# workshop-cell: visual_inspection/aria_response/investigate
@app.cell(hide_code=True)
def _(aria, inspection_after_aria, inspection_aria_investigate, mo):
    mo.vstack([aria.response(mo,inspection_aria_investigate),inspection_after_aria])
    return


# workshop-cell: visual_inspection/action/baseline_observation
@app.cell(hide_code=True)
def _(get_lab, inspection_baseline_note, mo, refresh_inspection, save_inspection_observation, validation_board):
    mo.stop(not save_inspection_observation.value)
    mo.stop(not inspection_baseline_note.value.strip(),mo.md("Write a note to save it, or continue without one."))
    _s=get_lab()["session"]
    _s.save_draft("inspection/baseline-observation",{"row":validation_board.value,"note":inspection_baseline_note.value})
    refresh_inspection()
    return


# workshop-cell: visual_inspection/display/30
@app.cell(hide_code=True)
def _(get_feedback, get_step, mo, ui):
    mo.stop(get_step() != "features")
    mo.Html(ui.result("Local check", get_feedback().get("features", {})))
    return


# workshop-cell: visual_inspection/definitions/choose_threshold
@app.cell
def _(teaching, threshold_editor):
    def choose_threshold(target, scores, recall=.90):
        return teaching.functions(threshold_editor.value)["choose_threshold"](target, scores, recall)
    return (choose_threshold,)


# workshop-cell: visual_inspection/action/check_inspection_threshold
@app.cell(hide_code=True)
def _(check_inspection_threshold, feedback, mo, refresh_inspection, teaching, threshold_editor):
    mo.stop(not check_inspection_threshold.value)
    try:
        feedback("threshold", teaching.check_threshold(threshold_editor.value))
    except Exception as _error:
        feedback("threshold", {"status": "needs work", "message": str(_error)})
    refresh_inspection()
    return


# workshop-cell: visual_inspection/action/train_whole
@app.cell
def _(build_features, choose_threshold, event, export_trace, feature_editor, feedback, get_lab, inspection, instrument_inspection_tool, mo, refresh_inspection, teaching, threshold_editor, train_whole):
    mo.stop(not train_whole.value)
    teaching.check_whole_features(feature_editor.value)
    teaching.check_threshold(threshold_editor.value)
    _s, _data = get_lab()["session"], get_lab()["data"]
    _fit, _val = inspection.indices(_data, "fit"), inspection.indices(_data, "validation")
    _method='whole'
    teaching.check_matched_settings(_s,_method,feature_editor.value,threshold_editor.value,_data)
    with _s.stage("compare/" + _method, config={"method": _method, "C": .03, "threshold_recall": .90}, sources={"features.py": feature_editor.value, "threshold.py": threshold_editor.value}) as _stage:
        if _stage.needs_run:
            def _train_and_validate():
                _model = inspection.fit_classifier(_data, _fit, _method, build_features=build_features, C=.03)
                _values = inspection.score(_data, _val, _model, build_features=build_features)
                _threshold = choose_threshold(inspection.labels(_data, _val), _values)
                _metrics = inspection.metrics(inspection.labels(_data, _val), _values, _threshold)
                _path = _stage.output_dir / "classifier.npz"
                _sha = inspection.save_classifier(_path, _model, _threshold)
                return {"metrics": _metrics, "model_file": _path.relative_to(_s.root).as_posix(), "model_sha256": _sha, "seconds": _model["seconds"]}
            _result, _event = event("train_and_validate_classifier", {"method": _method, "training_boards": len(_fit), "C": .03}, _train_and_validate, on_error=_stage.record_event)
            _stage.record({**_result, "events": [_event]}, files=[_s.file(_result["model_file"])])
    try:
        export_trace(_s, _stage.id, "Compare " + _method + " board features", _stage.result["events"], tool_writer=instrument_inspection_tool)
    except Exception as _error:
        feedback("publication", {"status": "trace pending", "message": str(_error)})

    _s.checkpoint("baseline")
    if teaching.saved(_s,"compare/whole") and teaching.saved(_s,"compare/nearest-patch"):
        _s.checkpoint("compare")
    feedback("compare", {"status": "saved", "representation": _method})
    refresh_inspection()
    return


# workshop-cell: visual_inspection/action/train_inspection
@app.cell
def _(build_features, choose_threshold, event, export_trace, feature_editor, feedback, get_lab, inspection, instrument_inspection_tool, mo, refresh_inspection, teaching, threshold_editor, train_inspection):
    mo.stop(not train_inspection.value)
    teaching.check_features(feature_editor.value)
    teaching.check_threshold(threshold_editor.value)
    _s, _data = get_lab()["session"], get_lab()["data"]
    _fit, _val = inspection.indices(_data, "fit"), inspection.indices(_data, "validation")
    _method='nearest-patch'
    teaching.check_matched_settings(_s,_method,feature_editor.value,threshold_editor.value,_data)
    with _s.stage("compare/" + _method, config={"method": _method, "C": .03, "threshold_recall": .90}, sources={"features.py": feature_editor.value, "threshold.py": threshold_editor.value}) as _stage:
        if _stage.needs_run:
            def _train_and_validate():
                _model = inspection.fit_classifier(_data, _fit, _method, build_features=build_features, C=.03)
                _values = inspection.score(_data, _val, _model, build_features=build_features)
                _threshold = choose_threshold(inspection.labels(_data, _val), _values)
                _metrics = inspection.metrics(inspection.labels(_data, _val), _values, _threshold)
                _path = _stage.output_dir / "classifier.npz"
                _sha = inspection.save_classifier(_path, _model, _threshold)
                return {"metrics": _metrics, "model_file": _path.relative_to(_s.root).as_posix(), "model_sha256": _sha, "seconds": _model["seconds"]}
            _result, _event = event("train_and_validate_classifier", {"method": _method, "training_boards": len(_fit), "C": .03}, _train_and_validate, on_error=_stage.record_event)
            _stage.record({**_result, "events": [_event]}, files=[_s.file(_result["model_file"])])
    try:
        export_trace(_s, _stage.id, "Compare " + _method + " board features", _stage.result["events"], tool_writer=instrument_inspection_tool)
    except Exception as _error:
        feedback("publication", {"status": "trace pending", "message": str(_error)})

    if teaching.saved(_s,"compare/whole") and teaching.saved(_s,"compare/nearest-patch"):
        _s.checkpoint("compare")
    feedback("compare", {"status": "saved", "representation": _method})
    refresh_inspection()
    return


# workshop-cell: visual_inspection/display/35
@app.cell(hide_code=True)
def _(get_feedback, get_lab, get_step, mo, teaching, ui):
    mo.stop(get_step() not in ("baseline", "compare"))
    _s = get_lab().get("session")
    _rows = []
    if _s:
        for _name in ["whole", "nearest-patch"]:
            _row = teaching.saved(_s, "compare/" + _name)
            if _row:
                _rows.append({"Representation": _name, **_row["result"]["metrics"], "Seconds": _row["result"]["seconds"]})
    mo.vstack([mo.Html(ui.result("Threshold check", get_feedback().get("threshold", {}))), mo.ui.table(_rows, selection=None), ui.evidence(mo, _s, stage_ids=teaching.stage_ids(_s, "compare"), question="Open each classifier run. Compare validation recall and false alarms, then open the saved classifier artifact.") if _s else mo.md("")])
    return


# workshop-cell: visual_inspection/controls/check_inspection_review
@app.cell(hide_code=True)
def _(get_lab, get_step, mo, teaching):
    _s = get_lab().get("session")
    review_editor = mo.ui.code_editor(value=_s.get_draft("inspection/review", teaching.REVIEW_STARTER) if _s else teaching.REVIEW_STARTER, language="python", on_change=lambda value: _s.save_draft("inspection/review", value) if _s else None, debounce=False)
    check_inspection_review = mo.ui.run_button(label="Check my review selector")
    select_inspection_review = mo.ui.run_button(label="Select 24 boards for each review method", disabled=not bool(_s and teaching.saved(_s, "compare/nearest-patch")))
    mo.vstack([mo.md("### Spend the same review effort\nSelect 24 cases closest to the decision threshold without reading their labels. Compare that choice with 24 uniformly sampled cases from the same review pool, using seed 17. Both methods get the same number of new labels. A larger training set alone does not prove that active selection helped."), review_editor, check_inspection_review, mo.accordion({"Worked answer": mo.md("```python\n" + teaching.REVIEW_SOLUTION + "\n```")}), select_inspection_review]) if get_step() == "review" else mo.md("")
    return (check_inspection_review, review_editor, select_inspection_review,)


# workshop-cell: visual_inspection/action/check_inspection_review
@app.cell(hide_code=True)
def _(check_inspection_review, feedback, mo, refresh_inspection, review_editor, teaching):
    mo.stop(not check_inspection_review.value)
    try:
        feedback("review_check", teaching.check_review(review_editor.value))
    except Exception as _error:
        feedback("review_check", {"status": "needs work", "message": str(_error)})
    refresh_inspection()
    return


# workshop-cell: visual_inspection/action/select_inspection_review
@app.cell(hide_code=True)
def _(feature_editor, feedback, get_lab, inspection, mo, refresh_inspection, review_editor, select_inspection_review, teaching):
    mo.stop(not select_inspection_review.value)
    teaching.check_review(review_editor.value)
    _s, _data = get_lab()["session"], get_lab()["data"]
    _parent = teaching.saved(_s, "compare/nearest-patch")
    if feature_editor.value != _parent["sources"]["features.py"]:
        raise ValueError("Your feature code changed. Train both representations before choosing a review batch.")
    _model = teaching.model_from_stage(_s, "compare/nearest-patch")
    _parent_features = teaching.functions(_parent["sources"]["features.py"])["build_features"]
    _pool = inspection.indices(_data, "review")
    _values = inspection.score(_data, _pool, _model, build_features=_parent_features)
    _active = teaching.functions(review_editor.value)["choose_review"](_values, _pool, _model["threshold"], 24, 17)
    _random = inspection.select_review(_values, _pool, _model["threshold"], 24, "random", 17)
    if len(set(_active)) != 24 or not set(_active).issubset(set(_pool)):
        raise ValueError("Select 24 different cases from the review pool.")
    with _s.stage("review/selection", config={"budget": 24, "seed": 17, "parent_stage": _parent["id"], "parent_model_sha256": _parent["result"]["model_sha256"]}, sources={"review.py": review_editor.value, "features.py": _parent["sources"]["features.py"]}) as _stage:
        if _stage.needs_run:
            _stage.record({"active": [int(i) for i in _active], "random": [int(i) for i in _random], "labels_revealed": False})
    feedback("review", {"status": "selected", "active_cases": [str(_data["records"][i]["case_id"]) for i in _active]})
    refresh_inspection()
    return


# workshop-cell: visual_inspection/controls/save_inspection_review
@app.cell(hide_code=True)
def _(get_feedback, get_lab, get_step, go_to, mo, teaching, ui):
    continue_inspection_freeze = ui.next_step(mo, "Next: freeze a detector", "freeze", go_to)
    mo.stop(get_step() != "review")
    _s, _data = get_lab().get("session"), get_lab().get("data")
    _selection = teaching.saved(_s, "review/selection") if _s else None
    _options = {_data["records"][i]["case_id"]: i for i in _selection["result"]["active"]} if _selection and _data else {}
    review_board = mo.ui.dropdown(_options, value=next(iter(_options), None), label="Board selected for review", disabled=not bool(_options))
    review_guess = mo.ui.radio(["normal", "defective", "needs another reviewer"], value="needs another reviewer", label="Your assessment before revealing the label")
    reveal_review = mo.ui.checkbox(label="Reveal the dataset annotation")
    save_inspection_review = mo.ui.run_button(label="Save my assessment", disabled=not bool(_options))
    train_reviewed = mo.ui.run_button(label="Reveal batch labels and train the two reviewed classifiers", disabled=not bool(_options))
    mo.vstack([mo.Html(ui.result("Selector check", get_feedback().get("review_check", {}))), review_board, review_guess, reveal_review, save_inspection_review, mo.md("Inspect a few selected boards and save your assessments. The batch step uses the authors’ supplied labels for all 24 selected cases. It is a simulation of label acquisition, not a claim that a human reviewed the entire batch. Your own assessment remains a separate record."), train_reviewed, continue_inspection_freeze])
    return (continue_inspection_freeze, reveal_review, review_board, review_guess, save_inspection_review, train_reviewed,)


# workshop-cell: visual_inspection/display/40
@app.cell(hide_code=True)
def _(get_lab, get_step, inspection, mo, reveal_review, review_board, teaching):
    mo.stop(get_step() != "review" or review_board.value is None or not get_lab().get("data"))
    inspection.render_case(get_lab()["data"], review_board.value, reveal_label=reveal_review.value, reference=teaching.model_from_stage(get_lab()["session"], "compare/nearest-patch")["reference"])
    return


# workshop-cell: visual_inspection/action/save_inspection_review
@app.cell(hide_code=True)
def _(feedback, get_lab, mo, refresh_inspection, reveal_review, review_board, review_guess, save_inspection_review, save_review):
    mo.stop(not save_inspection_review.value)
    _s, _data = get_lab()["session"], get_lab()["data"]
    _row = _data["records"][review_board.value]
    _review_record = save_review(_s, case_id=_row["case_id"], proposed_label=None, accepted_label=None if review_guess.value == "needs another reviewer" else review_guess.value, reviewer=_s.workspace_id, dataset_version=_data["manifest"]["version"], verified=review_guess.value != "needs another reviewer", evidence={"annotation_visible": reveal_review.value, "source_image": _row["source_image"]})
    with _s.stage("review/assessment/" + _row["case_id"], config={"assessment": review_guess.value, "annotation_visible": reveal_review.value}) as _stage:
        if _stage.needs_run:
            _stage.record({"case_id": _row["case_id"], "human_assessment": review_guess.value, "review_record_id": _review_record["id"], "reviewer": _s.workspace_id, "annotation_visible": reveal_review.value, "dataset_version": _data["manifest"]["version"]})
    feedback("assessment", {"status": "saved", "case": _row["case_id"]})
    refresh_inspection()
    return


# workshop-cell: visual_inspection/action/train_reviewed
@app.cell
def _(build_features, choose_threshold, event, export_trace, feature_editor, feedback, get_lab, inspection, instrument_inspection_tool, mo, np, refresh_inspection, review_editor, teaching, threshold_editor, train_reviewed):
    mo.stop(not train_reviewed.value)
    _s, _data = get_lab()["session"], get_lab()["data"]
    _selection_record = teaching.saved(_s, "review/selection")
    _parent = teaching.saved(_s, "compare/nearest-patch")
    if _selection_record["config"].get("parent_stage") != _parent["id"] or feature_editor.value != _parent["sources"]["features.py"] or review_editor.value != _selection_record["sources"]["review.py"]:
        raise ValueError("The detector or review code changed. Train the current detector and select its review batch again before using those labels.")
    _selection = _selection_record["result"]
    _fit, _val = inspection.indices(_data, "fit"), inspection.indices(_data, "validation")
    for _selection_name in ["active", "random"]:
        _chosen = np.array(_selection[_selection_name], dtype=int)
        with _s.stage("review/" + _selection_name, config={"budget": 24, "seed": 17, "label_source": "VisA published annotation", "method": "nearest-patch", "C": .03, "selection_stage": _selection_record["id"], "selected_cases": [_data["records"][i]["case_id"] for i in _chosen]}, sources={"features.py": feature_editor.value, "threshold.py": threshold_editor.value, "review.py": _selection_record["sources"]["review.py"]}) as _stage:
            if _stage.needs_run:
                def _train_reviewed_classifier():
                    _model = inspection.fit_classifier(_data, np.concatenate([_fit, _chosen]), "nearest-patch", build_features=build_features, C=.03)
                    _values = inspection.score(_data, _val, _model, build_features=build_features)
                    _threshold = choose_threshold(inspection.labels(_data, _val), _values)
                    _metrics = inspection.metrics(inspection.labels(_data, _val), _values, _threshold)
                    _path = _stage.output_dir / "classifier.npz"
                    _sha = inspection.save_classifier(_path, _model, _threshold)
                    return {"metrics": _metrics, "model_file": _path.relative_to(_s.root).as_posix(), "model_sha256": _sha, "acquired_labels": [{"case_id": _data["records"][i]["case_id"], "label": _data["records"][i]["label"], "source": "dataset annotation, simulated review"} for i in _chosen]}
                _result, _event = event("train_reviewed_classifier", {"selection": _selection_name, "new_labels": len(_chosen), "C": .03}, _train_reviewed_classifier, on_error=_stage.record_event)
                _stage.record({**_result, "events": [_event]}, files=[_s.file(_result["model_file"])])
        try:
            export_trace(_s, _stage.id, "Train using " + _selection_name + " review labels", _stage.result.get("events", []), tool_writer=instrument_inspection_tool)
        except Exception as _error:
            feedback("publication", {"status": "trace pending", "message": str(_error)})
    _s.checkpoint("review")
    feedback("review_training", {"status": "complete"})
    refresh_inspection()
    return


# workshop-cell: visual_inspection/display/43
@app.cell(hide_code=True)
def _(get_feedback, get_lab, get_step, mo, teaching, ui):
    mo.stop(get_step() != "review")
    _s = get_lab().get("session")
    mo.vstack([mo.Html(ui.result("Saved assessment", get_feedback().get("assessment", {}))), mo.Html(ui.result("Reviewed classifiers", get_feedback().get("review_training", {}))), ui.evidence(mo, _s, stage_ids=teaching.stage_ids(_s, "review/active", "review/random"), question="Open the active and random training calls. Check that each received 24 new labels and compare their validation mistakes.") if _s else mo.md("")])
    return


# workshop-cell: visual_inspection/controls/freeze_inspection
@app.cell(hide_code=True)
def _(get_feedback, get_lab, get_step, go_to, mo, teaching, ui):
    continue_inspection_evaluate = ui.next_step(mo, "Next: test the frozen versions", "evaluate", go_to)
    mo.stop(get_step() != "freeze")
    _s = get_lab().get("session")
    _rows = []
    if _s:
        for _name in ["compare/whole", "compare/nearest-patch", "review/active", "review/random"]:
            _r = teaching.saved(_s, _name)
            if _r:
                _rows.append({"Version": _name, **_r["result"]["metrics"]})
    freeze_choice = mo.ui.dropdown({r["Version"]: r["Version"] for r in _rows}, value=_rows[0]["Version"] if _rows else None, label="Version to take into final evaluation", disabled=not bool(_rows))
    freeze_reason = mo.ui.text_area(value=_s.get_draft("inspection/freeze-reason", "") if _s else "", on_change=lambda value: _s.save_draft("inspection/freeze-reason", value) if _s else None, label="Why this detector and threshold? Include validation mistakes and review cost.", full_width=True)
    freeze_inspection = mo.ui.run_button(label="Freeze models and thresholds before testing", disabled=len(_rows) != 4)
    mo.vstack([mo.md("### Make the choice before seeing test results\nCompare validation average precision, misses and false alarms below. Choose a detector and save your reason. We will evaluate all four frozen versions so the selected example remains part of the full comparison."), mo.ui.table(_rows, selection=None), freeze_choice, freeze_reason, freeze_inspection, mo.Html(ui.result("Frozen selection", get_feedback().get("freeze", {}))), continue_inspection_evaluate])
    return (continue_inspection_evaluate, freeze_choice, freeze_inspection, freeze_reason,)


# workshop-cell: visual_inspection/action/freeze_inspection
@app.cell(hide_code=True)
def _(feedback, freeze_choice, freeze_inspection, freeze_reason, get_lab, mo, refresh_inspection, teaching):
    mo.stop(not freeze_inspection.value)
    _s = get_lab()["session"]
    if not freeze_reason.value.strip():
        raise ValueError("Save a short reason for your selection.")
    _names = ["compare/whole", "compare/nearest-patch", "review/active", "review/random"]
    _missing=[name for name in _names if not teaching.saved(_s,name)]
    if _missing:
        raise ValueError("Complete both representations and both reviewed classifiers before freezing. Missing: " + ", ".join(_missing))
    _versions = {name: {"stage_id": teaching.saved(_s, name)["id"], "model_file": teaching.saved(_s, name)["result"]["model_file"], "sha256": teaching.saved(_s, name)["result"]["model_sha256"], "feature_source": teaching.saved(_s, name)["sources"]["features.py"]} for name in _names}
    _evaluated = teaching.saved(_s, "evaluate")
    if _evaluated:
        _tested = _s.read()["stages"][_evaluated["config"]["freeze"]]
        if _tested["result"]["selected"] != freeze_choice.value or _tested["result"]["versions"] != _versions:
            raise ValueError("This workspace has already evaluated the final test boards. Keep the tested selection; use a new teaching-retest workspace for different models or choices.")
        feedback("freeze", {"status": "retained", "message": "The identical frozen version is already evaluated. Its saved results remain available; no new freeze or evaluation ran."})
    else:
        with _s.stage("freeze", config={"selected": freeze_choice.value, "rationale": freeze_reason.value, "versions": _versions}) as _stage:
            if _stage.needs_run:
                _stage.record({"selected": freeze_choice.value, "rationale": freeze_reason.value, "versions": _versions})
        feedback("freeze", {"status": "complete", "selected": freeze_choice.value})
    _s.checkpoint("freeze")
    refresh_inspection()
    return


# workshop-cell: visual_inspection/controls/run_inspection_final
@app.cell(hide_code=True)
def _(get_lab, get_step, go_to, mo, teaching, ui):
    continue_inspection_reproduce = ui.next_step(mo, "Next: reproduce and write the conclusion", "reproduce", go_to)
    mo.stop(get_step() != "evaluate")
    _s = get_lab().get("session")
    run_inspection_final = mo.ui.run_button(label="Evaluate all four frozen detectors on 442 test boards", disabled=not bool(_s and teaching.saved(_s, "freeze")))
    retry_inspection_publication = mo.ui.run_button(label="Publish saved comparisons to Forge", disabled=not bool(_s and teaching.saved(_s, "evaluate")))
    mo.vstack([mo.md("### Check boards you did not use to choose the detector\nThis runs the frozen files and thresholds, not the current editor contents. Average precision summarizes ranking across thresholds. The operating results count missed defects and false alarms at the threshold you froze. Adding a review queue changes routing; it does not change detection quality."), run_inspection_final, retry_inspection_publication, continue_inspection_reproduce])
    return (continue_inspection_reproduce, retry_inspection_publication, run_inspection_final,)


# workshop-cell: visual_inspection/action/run_inspection_final
@app.cell
def _(feedback, get_lab, inspection, mo, refresh_inspection, run_inspection_final, teaching):
    mo.stop(not run_inspection_final.value)
    import hashlib as _hashlib
    _s, _data = get_lab()["session"], get_lab()["data"]
    _frozen = teaching.saved(_s, "freeze")
    _test = inspection.indices(_data, "test")
    with _s.stage("evaluate", config={"freeze": _frozen["id"]}) as _stage:
        if _stage.needs_run:
            _summaries, _versions = {}, {}
            for _name, _entry in _frozen["result"]["versions"].items():
                _path = _s.file(_entry["model_file"])
                if _hashlib.sha256(_path.read_bytes()).hexdigest() != _entry["sha256"]:
                    raise ValueError("A frozen classifier file changed.")
                _model = inspection.load_classifier(_path)
                _frozen_features = teaching.functions(_entry["feature_source"])["build_features"]
                _values = inspection.score(_data, _test, _model, build_features=_frozen_features)
                _summaries[_name] = inspection.metrics(inspection.labels(_data, _test), _values, _model["threshold"], review_margin=.5)
                _versions[_name] = inspection.prediction_rows(_data, _test, _model, _model["threshold"], build_features=_frozen_features, destination=_stage.output_dir / "media", root=_s.root)
            _stage.record({"summaries": _summaries, "versions": _versions, "selected": _frozen["result"]["selected"]}, files=list((_stage.output_dir / "media").glob("*")))
    _s.checkpoint("evaluate")
    feedback("evaluation", {"status": "complete"})
    refresh_inspection()
    return


# workshop-cell: visual_inspection/action/retry_inspection_publication
@app.cell(hide_code=True)
def _(feedback, get_lab, mo, publish_comparison, refresh_inspection, retry_inspection_publication, teaching):
    mo.stop(not retry_inspection_publication.value)
    _s = get_lab()["session"]
    _result = teaching.saved(_s, "evaluate")["result"]
    try:
        _receipt = publish_comparison(_s, "visual-inspection-final", _result["versions"], summaries=_result["summaries"])
        feedback("publication", {"status": "published", "receipt": _receipt})
    except Exception as _error:
        feedback("publication", {"status": "publication unavailable", "message": str(_error), "next": "The final results remain saved. Retry this publication button without rerunning the classifiers."})
    refresh_inspection()
    return


# workshop-cell: visual_inspection/definitions/final_board
@app.cell(hide_code=True)
def _(get_feedback, get_lab, get_step, mo, teaching, ui):
    mo.stop(get_step() != "evaluate")
    _s, _data = get_lab().get("session"), get_lab().get("data")
    _final = teaching.saved(_s, "evaluate") if _s else None
    _summaries = _final["result"]["summaries"] if _final else {}
    _options = {r["case_id"]: i for i, r in enumerate(_data["records"]) if r["partition"] == "test"} if _final and _data else {}
    final_board = mo.ui.dropdown(_options, value=next(iter(_options), None), label="Compare the same test board", disabled=not bool(_options))
    mo.vstack([mo.ui.table([{"Version": name, **values} for name, values in _summaries.items()], selection=None), final_board, mo.Html(ui.result("Publication", get_feedback().get("publication", {}))), ui.publication(mo, _s), ui.evidence(mo, _s, stage_ids=teaching.stage_ids(_s, "evaluate", "freeze"), question="In the saved comparison, find a false alarm and a missed defect. Open each photo and its mask. Check that the classifier artifact matches your frozen version.") if _s else mo.md("")])
    return (final_board,)


# workshop-cell: visual_inspection/display/50
@app.cell(hide_code=True)
def _(final_board, get_lab, get_step, inspection, mo, teaching):
    mo.stop(get_step() != "evaluate" or final_board.value is None or not get_lab().get("data"))
    _s, _data = get_lab()["session"], get_lab()["data"]
    _result = teaching.saved(_s, "evaluate")["result"]
    _case = _data["records"][final_board.value]["case_id"]
    _scores = {name: next(row for row in rows if row["case_id"] == _case)["prediction"]["score"] for name, rows in _result["versions"].items()}
    inspection.render_case(_data, final_board.value, _scores)
    return


# workshop-cell: visual_inspection/controls/reproduce_inspection
@app.cell(hide_code=True)
def _(get_lab, get_step, mo, teaching):
    mo.stop(get_step() != "reproduce")
    _s = get_lab().get("session")
    inspection_conclusion = mo.ui.text_area(value=_s.get_draft("inspection/conclusion", "") if _s else "", on_change=lambda value: _s.save_draft("inspection/conclusion", value) if _s else None, label="What changed, whether it helped, and what you would test next", full_width=True)
    reproduce_inspection = mo.ui.run_button(label="Reload the selected classifier and reproduce one prediction", disabled=not bool(get_lab().get("session") and teaching.saved(get_lab()["session"], "evaluate")))
    report_inspection = mo.ui.run_button(label="Publish my inspection Report", disabled=not bool(get_lab().get("session") and teaching.saved(get_lab()["session"], "evaluate")))
    mo.vstack([mo.md("### Leave the next engineer a reproducible result\nReload the selected file and reproduce a saved prediction. In your conclusion, separate the feature change, the extra labeled examples and the review policy. State which comparison improved and which did not. A lower missed-defect count is not a deployment guarantee."), inspection_conclusion, reproduce_inspection, mo.accordion({"Optional extension": mo.md("Link the evaluated classifier artifact to Registry if you have access. Load that exact version in a batch predictor, fail a release check, and return to the previous version. Registry tracks the selected artifact; it does not deploy this Python classifier for you.")})])
    return (inspection_conclusion, report_inspection, reproduce_inspection,)


# workshop-cell: visual_inspection/aria/conclusion
@app.cell(hide_code=True)
def _(aria, get_lab, get_step, inspection_conclusion, mo):
    mo.stop(get_step()!="reproduce")
    _s=get_lab().get("session")
    inspection_aria_conclusion=aria.investigation(mo,_s,"conclusion",interpretation=inspection_conclusion.value,workshop="visual-inspection")
    inspection_aria_conclusion
    return (inspection_aria_conclusion,)


# workshop-cell: visual_inspection/aria_response/conclusion
@app.cell(hide_code=True)
def _(aria, inspection_aria_conclusion, mo, report_inspection):
    mo.vstack([aria.response(mo,inspection_aria_conclusion),report_inspection])
    return


# workshop-cell: visual_inspection/action/reproduce_inspection
@app.cell
def _(feedback, get_lab, inspection, mo, np, refresh_inspection, reproduce_inspection, teaching):
    mo.stop(not reproduce_inspection.value)
    _s, _data = get_lab()["session"], get_lab()["data"]
    _final = teaching.saved(_s, "evaluate")["result"]
    _selected = _final["selected"]
    _frozen = teaching.saved(_s, "freeze")["result"]["versions"][_selected]
    _model = inspection.load_classifier(_s.file(_frozen["model_file"]))
    _index = inspection.indices(_data, "test")[0]
    _frozen_features = teaching.functions(_frozen["feature_source"])["build_features"]
    _value = float(inspection.score(_data, np.array([_index]), _model, build_features=_frozen_features)[0])
    _expected = _final["versions"][_selected][0]["prediction"]["score"]
    np.testing.assert_allclose(_value, _expected, rtol=1e-6, atol=1e-6)
    _s.checkpoint("reproduce")
    feedback("reproduction", {"status": "complete", "case": _data["records"][_index]["case_id"], "saved_score": _expected, "reloaded_score": _value})
    refresh_inspection()
    return


# workshop-cell: visual_inspection/action/report_inspection
@app.cell(hide_code=True)
def _(feedback, get_lab, inspection_conclusion, mo, publish_report, refresh_inspection, report_inspection, teaching, ui):
    mo.stop(not report_inspection.value)
    _s = get_lab()["session"]
    if not inspection_conclusion.value.strip():
        raise ValueError("Write your conclusion before publishing the Report.")
    _s.save_draft("inspection/conclusion", inspection_conclusion.value)
    try:
        _links=ui.stage_links(_s,teaching.stage_ids(_s))
        for _key,_receipt in _s.read()["publications"].items():
            if _key.startswith("comparison/"):
                _links.update(ui.comparison_links(_receipt,suffix=_key.rsplit("/",1)[-1][:6]))
        _report = publish_report(_s, inspection_conclusion.value, _links)
        feedback("report", {"status": "published", "result": _report})
    except Exception as _error:
        feedback("report", {"status": "publication unavailable", "message": str(_error)})
    refresh_inspection()
    return


# workshop-cell: visual_inspection/display/56
@app.cell(hide_code=True)
def _(get_feedback, get_step, mo, ui):
    mo.stop(get_step() != "reproduce")
    mo.vstack([mo.Html(ui.result("Reproduction check", get_feedback().get("reproduction", {}))), mo.Html(ui.result("Report", get_feedback().get("report", {})))])
    return


# workshop-cell: visual_inspection/controls/recompute_encoder
@app.cell(hide_code=True)
def _(get_lab, get_step, mo):
    mo.stop(get_step() != "features")
    recompute_encoder = mo.ui.run_button(label="Recompute four cached board features", disabled=not bool(get_lab().get("data")))
    mo.accordion({"See how photographs become feature vectors": mo.vstack([mo.md("This optional CPU check downloads the pinned 45 MB ImageNet checkpoint, then recomputes four training-board feature rows. It compares the arrays with the cache; it does not train an encoder or call a model provider."), recompute_encoder])})
    return (recompute_encoder,)


# workshop-cell: visual_inspection/action/recompute_encoder
@app.cell(hide_code=True)
def _(Path, event, export_trace, feedback, get_lab, instrument_inspection_tool, mo, recompute_encoder, refresh_inspection, teaching):
    mo.stop(not recompute_encoder.value)
    _s, _data = get_lab()["session"], get_lab()["data"]
    _weights = teaching.fetch_weights(Path("data/inspection-encoder/resnet18-f37072fd.pth"))
    with _s.stage("features/recompute", config={"encoder": _data["manifest"]["encoder"], "weights_sha256": _data["manifest"]["weights_sha256"]}) as _stage:
        if _stage.needs_run:
            _result, _event = event("recompute_encoder_features", {"boards": 4}, lambda: teaching.recompute_batch(_data["root"], _weights), on_error=_stage.record_event)
            _stage.record({**_result, "events": [_event]})
    try:
        _trace = export_trace(_s, _stage.id, "Recompute four cached PCB1 features", _stage.result["events"], tool_writer=instrument_inspection_tool)
        feedback("recompute", {"status": "complete", **_stage.result, "trace": _trace["url"]})
    except Exception as _error:
        feedback("recompute", {"status": "export pending", "message": str(_error), "next": "Click Recompute again to retry export from the saved feature check."})
    refresh_inspection()
    return


# workshop-cell: visual_inspection/display/59
@app.cell(hide_code=True)
def _(get_feedback, get_step, mo, ui):
    mo.stop(get_step() != "features")
    mo.Html(ui.result("Encoder cache check", get_feedback().get("recompute", {})))
    return


# workshop-cell: visual_inspection/controls/send_inspection_help
@app.cell(hide_code=True)
def _(get_lab, mo):
    _s = get_lab().get("session")
    inspection_help = mo.ui.text_area(label="What would you like help with?", full_width=True)
    send_inspection_help = mo.ui.run_button(label="Send a help request", disabled=not bool(_s))
    mo.accordion({"Ask the facilitator": mo.vstack([inspection_help, send_inspection_help, mo.md("This writes to your progress run. The facilitator can read the request but cannot run your notebook.")])})
    return (inspection_help, send_inspection_help,)


# workshop-cell: visual_inspection/action/send_inspection_help
@app.cell(hide_code=True)
def _(get_lab, inspection_help, mo, refresh_inspection, send_inspection_help):
    mo.stop(not send_inspection_help.value)
    get_lab()["session"].request_help(inspection_help.value)
    mo.md("Help request saved. Send an empty message when it is resolved.")
    refresh_inspection()
    return


# workshop-cell: visual_inspection/controls/allow_inspection_retry
@app.cell(hide_code=True)
def _(get_lab, mo):
    _s = get_lab().get("session")
    _options = _s.recovery_options() if _s else []
    _choices = {r["name"] + " · " + r["id"][:6]: r["id"] for r in _options}
    inspection_recovery = mo.ui.dropdown(_choices or {"No stopped executions": ""}, value=next(iter(_choices), "No stopped executions"), label="Stopped execution", disabled=not bool(_choices))
    inspection_confirm_stopped = mo.ui.checkbox(label="I checked that this execution has stopped; keep uncertain requests charged at their reserved maximum")
    allow_inspection_retry = mo.ui.run_button(label="Allow another attempt of this stopped execution", disabled=not bool(_choices))
    mo.accordion({"Recover a stopped execution": mo.vstack([inspection_recovery, inspection_confirm_stopped, allow_inspection_retry, mo.md("This permits a retry; it does not start one. Then return to the normal run button. For a publication error, use the publication button instead. Completed sibling runs stay saved.")])})
    return (allow_inspection_retry, inspection_confirm_stopped, inspection_recovery,)


# workshop-cell: visual_inspection/action/allow_inspection_retry
@app.cell(hide_code=True)
def _(allow_inspection_retry, feedback, get_lab, inspection_confirm_stopped, inspection_recovery, mo, refresh_inspection):
    mo.stop(not allow_inspection_retry.value)
    _s = get_lab()["session"]
    _route = _s.retry_stage(inspection_recovery.value, confirm_stopped=inspection_confirm_stopped.value)
    feedback("recovery", {"status": "retry allowed", "next": "Return to that step and click its run button.", "attempt": _route["attempt"]})
    refresh_inspection()
    return

if __name__ == "__main__":
    app.run()
