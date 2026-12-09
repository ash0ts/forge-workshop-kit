"""Unit and contract tests for Robotics Workcell Recovery (mini + full flagship workshops)."""
from __future__ import annotations

import json
import pytest

from forge_workshop_kit import WorkshopSession, endpoints
from forge_workshop_kit.robotics_rollout import distill, episodes, explorer_ui, planner, teaching
from forge_workshop_kit.traces import diagnose_trace_contract


def test_episode_splits_and_teleop_demos_pass_kinematics():
    cal = episodes.load_episodes("calibration")
    tel = episodes.load_episodes("teleop_distill")
    shift = episodes.load_episodes("heldout_shift")
    assert len(cal) == 6
    assert len(tel) == 12
    assert len(shift) == 6
    assert len({e["episode_id"] for e in cal + tel + shift}) == 24

    for ep in cal + tel + shift:
        sim = episodes.simulate_recovery_rollout(ep, ep["teleop_demo_action"])
        assert sim["episode_success"] is True, f"Teleop demo failed for {ep['episode_id']}: {sim}"
        assert sim["zero_safety_violation"] is True
        assert sim["placement_error_mm"] <= 15.0


def test_v0_open_loop_baseline_is_fast_but_fails_five_of_six_edge_cases(tmp_path):
    sess = WorkshopSession("team/robotics-v0", "robotics-rollout-mini", state_dir=tmp_path / "v0")
    cal = episodes.load_episodes("calibration")
    v0_runs = [planner.run_open_loop_baseline_episode(sess, ep, export=False) for ep in cal]
    summary = planner.fleet_summary(v0_runs, version="v0-open-loop")
    assert summary["within_20hz_budget_rate"] == 1.0
    assert summary["safe_task_success_rate"] == pytest.approx(1 / 6, abs=0.01)
    assert summary["avg_tokens_per_episode"] == 0.0
    verdict = diagnose_trace_contract(v0_runs[0]["trace"]["spans"])
    assert verdict["verdict"] == "clean"


def test_simulator_catches_rim_collision_overforce_and_slip():
    cal = episodes.load_episodes("calibration")
    vial = cal[1]  # max_safe_grip_n = 8.0 N
    rim = cal[2]   # x = 0.404 m near 0.420 m tote wall
    slick = cal[3] # wrist_slip_mm = 6.4 mm

    crushed = episodes.simulate_recovery_rollout(vial, {**vial["teleop_demo_action"], "grip_force_n": 13.5})
    assert crushed["overforce_damage"] is True
    assert crushed["episode_success"] is False

    clipped = episodes.simulate_recovery_rollout(rim, {**rim["teleop_demo_action"], "lift_z_m": 0.115})
    assert clipped["rim_collision"] is True
    assert clipped["episode_success"] is False

    slipped = episodes.simulate_recovery_rollout(slick, {**slick["teleop_demo_action"], "recenter_dz_m": 0.0, "grip_force_n": 6.0})
    assert slipped["grasp_slipped"] is True
    assert slipped["episode_success"] is False


def test_sandbox_rollout_strips_credentials_and_redacts_camera_frames(monkeypatch):
    monkeypatch.setenv("WANDB_API_KEY", "secret-station-key-99999")
    ep = episodes.load_episodes("calibration")[0]
    sbx = episodes.run_sandboxed_rollout_check(ep)
    assert sbx["credential_isolation"] is True
    assert sbx["rollout"]["episode_success"] is True

    raw = episodes.raw_unredacted_workcell_frame(ep)
    clean, counts = endpoints.sanitize_telemetry_value(raw)
    dumped = json.dumps(clean)
    assert "PROPRIETARY_MESH::" not in dumped
    assert "X-Amz-Signature=98ab76cd" not in dumped
    assert counts["inline_blobs_redacted"] >= 1
    assert counts["presigned_urls_redacted"] >= 1


def test_safety_and_full_workshop_teaching_exercises():
    res = planner.check_safety_rule(planner.STARTER_SAFETY_CHECK)
    assert res["status"] == "complete"

    bad = "def my_safety_envelope_check(rollout, episode):\n    return {'safe_pass': True}\n"
    with pytest.raises(ValueError, match="borosilicate vial"):
        planner.check_safety_rule(bad)

    disp = teaching.check_planner_dispatch(teaching.STARTER_PLANNER_DISPATCH)
    assert disp["status"] == "complete"
    assert disp["simulator_collision_exposed"] is True

    cur = teaching.check_teleop_filter(teaching.STARTER_TELEOP_FILTER)
    assert cur["status"] == "complete"
    assert cur["clean_demos_kept"] == 12
    assert cur["noisy_operator_demos_rejected"] == 3


def test_distillation_enforces_split_hygiene_and_meets_20hz_budget(tmp_path):
    sess = WorkshopSession("team/robotics-test", "robotics-rollout-mini", state_dir=tmp_path / "ws")

    with pytest.raises(ValueError, match="heldout_shift"):
        distill.collect_teacher_and_teleop_dataset(episodes.load_episodes("heldout_shift"))

    rows = distill.collect_teacher_and_teleop_dataset(safety_margin_mm=18.0, fragile_grip_guard=0.88)
    assert len(rows) == 12
    ctrl = distill.fit_distilled_controller(sess, rows, safety_margin_mm=18.0, fragile_grip_guard=0.88)

    shift_runs = [
        planner.run_distilled_controller_episode(sess, ep, ctrl, agent_version="v2-distilled-controller", export=False)
        for ep in episodes.load_episodes("heldout_shift")
    ]
    summary = planner.fleet_summary(shift_runs, version="v2-distilled-controller")
    assert summary["safe_task_success_rate"] == 1.0
    assert summary["zero_collision_rate"] == 1.0
    assert summary["within_20hz_budget_rate"] == 1.0
    assert summary["avg_latency_ms"] < 50.0
    assert summary["avg_tokens_per_episode"] == 0.0

    spans = shift_runs[-1]["trace"]["spans"]
    verdict = diagnose_trace_contract(spans)
    assert verdict["verdict"] == "clean"
    assert verdict["issues"] == []


def test_episode_scene_and_three_stage_workcell_explorer_render(tmp_path):
    sess = WorkshopSession("team/robotics-ui", "robotics-rollout-mini", state_dir=tmp_path / "ui", ingestion_budget_bytes=256 * 1024)
    cal_eps = episodes.load_episodes("calibration")
    scene_html = explorer_ui.render_episode_scene_html(cal_eps[1], show_redaction=True)
    assert "WRIST CAM (TOP-DOWN)" in scene_html
    assert "STATION SANITIZER ACTIVE" in scene_html
    assert "v0 CRUSHES PART" in scene_html

    rows = distill.collect_teacher_and_teleop_dataset()
    ctrl = distill.fit_distilled_controller(sess, rows)
    v0_runs = [planner.run_open_loop_baseline_episode(sess, ep, export=False) for ep in cal_eps]
    student_runs = [planner.run_distilled_controller_episode(sess, ep, ctrl, export=False) for ep in cal_eps]
    fake_vlm_runs = [{**r, "agent_version": "v1-vlm-planner", "decision_latency_ms": 3420.0, "total_tokens": 1180} for r in student_runs]

    branches = [
        planner.fleet_summary(v0_runs, version="v0-open-loop"),
        planner.fleet_summary(fake_vlm_runs, version="v1-vlm-planner"),
        planner.fleet_summary(student_runs, version="v2-distilled-controller"),
    ]
    rollups = explorer_ui.fetch_workcell_rollups(sess)
    html_out = explorer_ui.render_workcell_explorer_html(
        branches,
        rollups,
        vlm_runs=fake_vlm_runs,
        student_runs=student_runs,
        baseline_runs=v0_runs,
    )
    assert "Workcell X-Z Cross-Section (mm)" in html_out
    assert "Safe Placement vs. Decision Latency (log)" in html_out
    assert "FAILS SAFETY (COLLISION/CRUSH)" in html_out
    assert "EDGE READY (20 HZ)" in html_out
    assert "/ 256 KiB" in html_out
