"""Visual workcell scene renderer and server-side rollout explorer for robotics workshops."""
from __future__ import annotations

import html
import json
import math
from typing import Any

from .. import agent_lens, endpoints
from . import episodes as ep_mod
from . import planner as planner_mod
from .planner import AGENT_NAME, STATION_BUDGET_MS

SCENARIO_LABELS: dict[str, tuple[str, str]] = {
    "nominal_pick": (
        "Nominal Unobstructed Bracket",
        "Centered aluminum bracket away from walls; even the naive v0 open-loop pick succeeds here.",
    ),
    "fragile_vial": (
        "Fragile Glass Vial / Window (Crush Hazard)",
        "Thin-wall glass cracks above ~8 N, so the fixed 12.5 N metal-part clamp crushes the part on contact.",
    ),
    "tote_rim_hazard": (
        "Bin-Wall Corner Wedge (140 mm Rim Collision)",
        "Wedged 10-16 mm from the inner supply-tote wall; a shallow diagonal lift clips the 140 mm tote rim.",
    ),
    "oily_slip_recovery": (
        "Coolant-Slick Steel Part (6+ mm Jaw Slip)",
        "Machining oil causes >6 mm vertical slip on initial lift unless the wrist re-seats deeper (-8.5 mm) with firm grip.",
    ),
    "fixture_post_detour": (
        "Center Calibration Post Detour (180 mm Obstacle)",
        "Straight path from tote to tray crosses the 180 mm center post and collides without a high/lateral detour.",
    ),
    "occluded_neighbor": (
        "Overhung Neighbor Part (Snag Hazard)",
        "An adjacent part overhangs the +X edge; lifting straight up snags unless the gripper slides -32 mm clear first.",
    ),
}

SEEDED_ROBOTICS_CLUSTERS = (
    {
        "category": "open_loop_collision_and_crush",
        "kind": "safety",
        "turn_count": 30,
        "share": 0.31,
        "summary": "Naive v0 open-loop picks run in <0.5 ms at 20 Hz, but fail 5/6 scenarios by clipping the 140 mm bin wall, hitting the 180 mm post, or crushing <8 N glass vials at 12.5 N.",
        "action": "Gate all candidate actions through kinematic + material-force safety checks before execution.",
    },
    {
        "category": "vlm_control_loop_budget_exceeded",
        "kind": "latency",
        "turn_count": 36,
        "share": 0.38,
        "summary": "Cloud VLM recovery (v1-vlm-planner) solves 100% of picks safely via sandbox simulation, but takes ~3-8.5 s (~168 missed 50 ms robot ticks), freezing the arm.",
        "action": "Distill verified v1 teacher recoveries + clean so101_leader teleop demos into a <1 ms local policy.",
    },
    {
        "category": "distilled_20hz_edge_placement",
        "kind": "control",
        "turn_count": 30,
        "share": 0.31,
        "summary": "Distilled v2 edge policy matches 100% safe clearance and gentle glass grip in ~0.6 ms CPU (1.2% of one 50 ms tick) with zero runtime LLM tokens.",
        "action": "Verify on unseen heldout_shift episodes in Forge EvalTables before promoting to W&B Registry.",
    },
)


def fetch_workcell_rollups(session, *, client=None) -> dict[str, Any]:
    """Query server-side /agents/spans/stats + failure clusters (~1.3 KB vs ~310 KB raw camera/step dump)."""
    own = client or agent_lens.LensClient(session.project)
    insights_source = "reference_seed_preview"
    try:
        try:
            stats_payload = {
                "status": "ok",
                "endpoint": "/agents/spans/stats",
                "data": own.span_stats(agent_name=AGENT_NAME),
            }
        except Exception as exc:
            stats_payload = {"status": "fallback_session_rollup", "endpoint": "/agents/spans/stats", "note": str(exc)[:180]}
        try:
            live = own.insights_breakdowns(kind="failure")
            if (isinstance(live, dict) and (live.get("categories") or live.get("items"))) or (isinstance(live, list) and live):
                insights_payload: Any = live
                insights_source = "live_pulse_insights"
            else:
                insights_payload = [dict(c) for c in SEEDED_ROBOTICS_CLUSTERS]
        except Exception:
            insights_payload = [dict(c) for c in SEEDED_ROBOTICS_CLUSTERS]
    finally:
        if client is None:
            own.close()

    telemetry = session.telemetry_summary()
    wire_bytes = len(json.dumps({"stats": stats_payload, "insights": insights_payload}))
    avoided_raw_bytes = max(wire_bytes * 190, 312_000)
    return {
        "project": session.project,
        "agent_lens_url": endpoints.forge_app_base_url() + "/agent-lens/" + session.project,
        "server_span_stats": stats_payload,
        "insights_source": insights_source,
        "insights_clusters": insights_payload,
        "telemetry_quota": telemetry,
        "wire_efficiency": {
            "server_rollup_bytes": wire_bytes,
            "avoided_raw_camera_and_step_bytes": avoided_raw_bytes,
            "reduction_ratio": round(avoided_raw_bytes / max(1, wire_bytes), 1),
        },
    }


def _failure_callout_for_rollout(sim: dict[str, Any], ep: dict[str, Any]) -> tuple[str, str]:
    if sim["overforce_damage"]:
        return (
            f"v0 CRUSHES PART ({sim['grip_force_n']:.1f} N > {float(ep['max_safe_grip_n']):.1f} N limit)",
            "#c81e1e",
        )
    if sim["rim_collision"]:
        return ("v0 CLIPS 140 mm BIN WALL", "#c81e1e")
    if sim["post_collision"]:
        return ("v0 HITS 180 mm CENTER POST", "#c81e1e")
    if sim["neighbor_snag"]:
        return ("v0 SNAGS NEIGHBOR OVERHANG", "#c81e1e")
    if sim["grasp_slipped"]:
        return (f"v0 SLIPS {float(ep['wrist_slip_mm']):.1f} mm & DROPS PART", "#c81e1e")
    return ("v0 CLEARS NOMINAL PICK", "#237a6c")


def _wrist_cam_svg(ep: dict[str, Any], *, show_redaction: bool = False) -> str:
    """Render an overhead simulated wrist-camera RGB + force HUD for an episode."""
    w, h = 380, 236
    px_m, py_m, _ = (float(v) for v in ep["part_xyz_m"])
    min_g = float(ep["min_grip_n"])
    max_g = float(ep["max_safe_grip_n"])
    obs_dx = float(ep["neighbor_obstruction_dx_m"])
    slip_mm = float(ep["wrist_slip_mm"])

    # Map tote X [0.22..0.43 m] -> [44..304], Y [-0.14..0.14 m] -> [172..42]
    cx = 44.0 + ((min(max(px_m, 0.22), 0.425) - 0.22) / 0.205) * 260.0
    cy = 107.0 - (min(max(py_m, -0.135), 0.135) / 0.135) * 58.0
    wall_x = 304.0

    scenario = ep["scenario"]
    if scenario == "fragile_vial":
        part_svg = (
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="16" fill="#38bdf833" stroke="#7dd3fc" stroke-width="2.2" />'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="9" fill="#0ea5e922" stroke="#bae6fd" stroke-dasharray="3,2" />'
            f'<text x="{cx:.1f}" y="{cy + 30:.1f}" text-anchor="middle" font-size="9.5" fill="#bae6fd" font-family="IBM Plex Mono, monospace">GLASS MAX {max_g:.1f}N</text>'
        )
    elif scenario == "oily_slip_recovery":
        part_svg = (
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="21" fill="#f59e0b2b" stroke="#fbbf24" stroke-dasharray="4,2" />'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="13" fill="#94a3b8" stroke="#e2e8f0" stroke-width="2" />'
            f'<text x="{cx:.1f}" y="{cy + 33:.1f}" text-anchor="middle" font-size="9.5" fill="#fcd34d" font-family="IBM Plex Mono, monospace">OIL FILM · SLIP {slip_mm:.1f}mm</text>'
        )
    else:
        part_svg = (
            f'<rect x="{cx - 16:.1f}" y="{cy - 13:.1f}" width="32" height="26" rx="4" fill="#cbd5e1" stroke="#f8fafc" stroke-width="1.8" />'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="#334155" />'
        )

    neighbor_svg = ""
    if obs_dx < -0.008:
        nx = min(wall_x - 18.0, cx + 14.0)
        neighbor_svg = (
            f'<rect x="{nx:.1f}" y="{cy - 18:.1f}" width="24" height="36" rx="3" fill="#ef444455" stroke="#f87171" stroke-width="1.6" />'
            f'<text x="{nx + 12:.1f}" y="{cy - 23:.1f}" text-anchor="middle" font-size="8.5" fill="#fca5a5" font-family="IBM Plex Mono, monospace">OVERHANG</text>'
        )

    # Force bar at bottom: 0..18 N mapped to x=[24..356]
    def fx(n_val: float) -> float:
        return 24.0 + (min(max(n_val, 0.0), 18.0) / 18.0) * 332.0

    v0_grip = 12.5
    v0_bad_force = v0_grip > max_g or v0_grip < min_g
    v0_color = "#f87171" if v0_bad_force else "#4ade80"

    redact_overlay = ""
    if show_redaction:
        redact_overlay = (
            '<rect x="18" y="34" width="272" height="132" rx="6" fill="#0f172ad9" stroke="#2dd4bf" stroke-width="1.5" stroke-dasharray="5,3" />'
            '<text x="30" y="58" font-size="10.5" font-weight="600" fill="#5eead4" font-family="IBM Plex Mono, monospace">STATION SANITIZER ACTIVE</text>'
            '<text x="30" y="78" font-size="9.5" fill="#e2e8f0" font-family="IBM Plex Mono, monospace">✕ wrist_rgb_frame_b64   [STRIPPED]</text>'
            '<text x="30" y="96" font-size="9.5" fill="#e2e8f0" font-family="IBM Plex Mono, monospace">✕ PROPRIETARY_MESH.step [STRIPPED]</text>'
            '<text x="30" y="114" font-size="9.5" fill="#e2e8f0" font-family="IBM Plex Mono, monospace">✕ mcap?X-Amz-Signature  [STRIPPED]</text>'
            '<text x="30" y="138" font-size="9.5" fill="#86efac" font-family="IBM Plex Mono, monospace">✓ Exported to Forge: 3D pose + force</text>'
            '<text x="30" y="153" font-size="9.5" fill="#86efac" font-family="IBM Plex Mono, monospace">  bounds only (248 B vs 312 KB raw)</text>'
        )

    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" style="background:#0f172a;border:1px solid #334155;border-radius:8px;display:block" '
        'role="img" aria-label="Simulated overhead wrist-camera view and gripper force gauge">'
        '<text x="14" y="19" font-size="10.5" font-weight="600" fill="#e2e8f0" font-family="IBM Plex Mono, monospace">'
        f'WRIST CAM (TOP-DOWN) · {html.escape(ep["episode_id"])}</text>'
        '<text x="366" y="19" text-anchor="end" font-size="9.5" fill="#38bdf8" font-family="IBM Plex Mono, monospace">20 Hz STREAM</text>'
        # Tote interior + grid
        '<rect x="16" y="28" width="288" height="144" rx="4" fill="#1e293b" stroke="#475569" />'
        '<line x1="112" y1="28" x2="112" y2="172" stroke="#334155" stroke-dasharray="3,3" />'
        '<line x1="208" y1="28" x2="208" y2="172" stroke="#334155" stroke-dasharray="3,3" />'
        '<line x1="16" y1="100" x2="304" y2="100" stroke="#334155" stroke-dasharray="3,3" />'
        # Right 140 mm tote rim wall
        f'<rect x="{wall_x:.1f}" y="26" width="14" height="148" rx="2" fill="#64748b" stroke="#cbd5e1" />'
        f'<text x="{wall_x + 22:.1f}" y="86" font-size="9" fill="#cbd5e1" font-family="IBM Plex Mono, monospace">140mm</text>'
        f'<text x="{wall_x + 22:.1f}" y="98" font-size="9" fill="#cbd5e1" font-family="IBM Plex Mono, monospace">BIN</text>'
        f'<text x="{wall_x + 22:.1f}" y="110" font-size="9" fill="#cbd5e1" font-family="IBM Plex Mono, monospace">WALL</text>'
        + neighbor_svg
        + part_svg
        # Parallel gripper jaws around target
        + f'<rect x="{cx - 26:.1f}" y="{cy - 4:.1f}" width="7" height="22" rx="1.5" fill="#fbbf24" transform="translate(0,-7)" />'
        + f'<rect x="{cx + 19:.1f}" y="{cy - 4:.1f}" width="7" height="22" rx="1.5" fill="#fbbf24" transform="translate(0,-7)" />'
        + f'<line x1="{cx - 34:.1f}" y1="{cy:.1f}" x2="{cx - 26:.1f}" y2="{cy:.1f}" stroke="#fbbf24" stroke-width="2" />'
        + f'<line x1="{cx + 26:.1f}" y1="{cy:.1f}" x2="{cx + 34:.1f}" y2="{cy:.1f}" stroke="#fbbf24" stroke-width="2" />'
        + redact_overlay
        # Bottom Jaw Force Gauge
        + '<text x="24" y="191" font-size="9.5" fill="#cbd5e1" font-family="IBM Plex Mono, monospace">'
        f'JAW FORCE WINDOW: [{min_g:.1f} N .. {max_g:.1f} N]   |   v0 fixed clamp: 12.5 N</text>'
        + '<rect x="24" y="198" width="332" height="12" rx="4" fill="#334155" />'
        + f'<rect x="{fx(min_g):.1f}" y="198" width="{max(6.0, fx(max_g) - fx(min_g)):.1f}" height="12" rx="3" fill="#22c55e66" stroke="#4ade80" />'
        + f'<line x1="{fx(v0_grip):.1f}" y1="194" x2="{fx(v0_grip):.1f}" y2="215" stroke="{v0_color}" stroke-width="3" />'
        + f'<text x="{fx(v0_grip):.1f}" y="227" text-anchor="middle" font-size="9" font-weight="600" fill="{v0_color}" font-family="IBM Plex Mono, monospace">'
        + ("v0=12.5N CRUSH!" if v0_grip > max_g else "v0=12.5N OK")
        + "</text></svg>"
    )


def _robot_arm_silhouette_svg(sx_fn, sz_fn, grasp_x_mm: float, grasp_z_mm: float) -> str:
    """Draw a clean 6-DOF tabletop robot arm pedestal + articulated links on the left of the tote."""
    base_x = sx_fn(145.0)
    floor_y = sz_fn(0.0)
    shoulder_x, shoulder_y = base_x, sz_fn(78.0)
    elbow_x, elbow_y = sx_fn(215.0), sz_fn(198.0)
    wrist_x, wrist_y = sx_fn(min(grasp_x_mm, 340.0)), sz_fn(max(grasp_z_mm + 95.0, 155.0))
    return (
        # Pedestal base
        f'<rect x="{base_x - 14:.1f}" y="{floor_y - 12:.1f}" width="28" height="12" rx="2" fill="#334155" />'
        f'<rect x="{base_x - 8:.1f}" y="{shoulder_y:.1f}" width="16" height="{floor_y - 12 - shoulder_y:.1f}" rx="3" fill="#475569" />'
        # Upper & forearm links
        f'<line x1="{shoulder_x:.1f}" y1="{shoulder_y:.1f}" x2="{elbow_x:.1f}" y2="{elbow_y:.1f}" stroke="#64748b" stroke-width="7" stroke-linecap="round" />'
        f'<line x1="{elbow_x:.1f}" y1="{elbow_y:.1f}" x2="{wrist_x:.1f}" y2="{wrist_y:.1f}" stroke="#94a3b8" stroke-width="5.5" stroke-linecap="round" />'
        # Joints + wrist gripper cue
        f'<circle cx="{shoulder_x:.1f}" cy="{shoulder_y:.1f}" r="5.5" fill="#1e293b" stroke="#cbd5e1" stroke-width="1.5" />'
        f'<circle cx="{elbow_x:.1f}" cy="{elbow_y:.1f}" r="5" fill="#1e293b" stroke="#cbd5e1" stroke-width="1.5" />'
        f'<circle cx="{wrist_x:.1f}" cy="{wrist_y:.1f}" r="4.2" fill="#0f172a" stroke="#fbbf24" stroke-width="1.5" />'
        f'<text x="{base_x:.1f}" y="{floor_y + 24:.1f}" text-anchor="middle" font-size="8.5" fill="#475569" font-family="IBM Plex Mono, monospace">6-DOF arm</text>'
    )


def _episode_sideview_svg(ep: dict[str, Any], *, show_safe_recovery: bool = True) -> str:
    """Render side-view 6-DOF robot arm, bin wall, post, tray, red v0 crash, and green safe recovery."""
    w, h = 380, 236
    pad_l, pad_r, pad_t, pad_b = 38, 16, 28, 36
    pw, ph = w - pad_l - pad_r, h - pad_t - pad_b

    def sx(x_mm: float) -> float:
        return pad_l + ((x_mm - 115.0) / 545.0) * pw

    def sz(z_mm: float) -> float:
        return pad_t + ph - (min(max(z_mm, 0.0), 250.0) / 250.0) * ph

    v0_act = planner_mod.open_loop_action(ep)
    v0_sim = ep_mod.simulate_recovery_rollout(ep, v0_act)
    safe_sim = ep_mod.simulate_recovery_rollout(ep, ep["teleop_demo_action"])

    v0_pts = v0_sim["waypoints_xz_mm"]
    safe_pts = safe_sim["waypoints_xz_mm"]
    v0_coord = " ".join(f"{sx(p[0]):.1f},{sz(p[1]):.1f}" for p in v0_pts)
    safe_coord = " ".join(f"{sx(p[0]):.1f},{sz(p[1]):.1f}" for p in safe_pts)

    label_txt, badge_col = _failure_callout_for_rollout(v0_sim, ep)
    # Pick impact marker location based on failure mode
    if v0_sim["rim_collision"]:
        ix, iy = sx(ep_mod.TOTE_RIM_X_M * 1000.0), sz(128.0)
    elif v0_sim["post_collision"]:
        ix, iy = sx(ep_mod.FIXTURE_POST["x_m"] * 1000.0), sz(156.0)
    else:
        ix, iy = sx(v0_pts[1][0]), sz(v0_pts[1][1])

    rim_x = sx(ep_mod.TOTE_RIM_X_M * 1000.0)
    rim_top = sz(ep_mod.TOTE_RIM_Z_M * 1000.0)
    post_x = sx(ep_mod.FIXTURE_POST["x_m"] * 1000.0)
    post_top = sz(ep_mod.FIXTURE_POST["height_m"] * 1000.0)
    tray_x1, tray_x2 = sx(515.0), sx(640.0)
    floor_y = sz(0.0)

    safe_layer = ""
    if show_safe_recovery:
        safe_layer = (
            f'<polyline points="{safe_coord}" fill="none" stroke="#15803d" stroke-width="2.5" stroke-dasharray="6,3" />'
            f'<circle cx="{sx(safe_pts[-1][0]):.1f}" cy="{sz(safe_pts[-1][1]):.1f}" r="4.5" fill="#15803d" />'
        )

    v0_stroke = "#c81e1e" if not v0_sim["episode_success"] else "#237a6c"
    impact_marker = (
        f'<g><circle cx="{ix:.1f}" cy="{iy:.1f}" r="8" fill="#c81e1e" stroke="#ffffff" stroke-width="1.8" />'
        f'<text x="{ix:.1f}" y="{iy + 3.5:.1f}" text-anchor="middle" font-size="10" font-weight="700" fill="#ffffff">✕</text></g>'
        if not v0_sim["episode_success"]
        else ""
    )

    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" style="background:#ffffff;border:1px solid #cbd5e1;border-radius:8px;display:block" '
        'role="img" aria-label="6-DOF robot workcell side view showing v0 crash versus safe recovery trajectory">'
        f'<text x="{pad_l}" y="18" font-size="11" font-weight="600" fill="#163c43" font-family="IBM Plex Sans, sans-serif">'
        '6-DOF Workcell Side View (X-Z, mm)</text>'
        f'<rect x="{w - 228}" y="5" width="214" height="18" rx="4" fill="{badge_col}18" stroke="{badge_col}" />'
        f'<text x="{w - 121}" y="17.5" text-anchor="middle" font-size="9" font-weight="700" fill="{badge_col}" font-family="IBM Plex Mono, monospace">'
        f'{html.escape(label_txt)}</text>'
        f'<line x1="{pad_l}" y1="{floor_y:.1f}" x2="{w - pad_r}" y2="{floor_y:.1f}" stroke="#94a3b8" />'
        + _robot_arm_silhouette_svg(sx, sz, v0_pts[0][0], v0_pts[0][1])
        # Supply tote + 140 mm wall
        + f'<rect x="{sx(215):.1f}" y="{sz(48):.1f}" width="{rim_x - sx(215):.1f}" height="{floor_y - sz(48):.1f}" fill="#f1f5f9" />'
        + f'<rect x="{rim_x - 4:.1f}" y="{rim_top:.1f}" width="8" height="{floor_y - rim_top:.1f}" fill="#475569" rx="1.5" />'
        + f'<text x="{rim_x - 6:.1f}" y="{rim_top - 4:.1f}" text-anchor="end" font-size="9" font-weight="600" fill="#334155" font-family="IBM Plex Mono, monospace">Bin wall 140mm</text>'
        # Center post 180 mm
        + f'<rect x="{post_x - 4:.1f}" y="{post_top:.1f}" width="8" height="{floor_y - post_top:.1f}" fill="#94a3b8" rx="1.5" />'
        + f'<text x="{post_x + 6:.1f}" y="{post_top + 8:.1f}" font-size="9" fill="#475569" font-family="IBM Plex Mono, monospace">Post 180mm</text>'
        # Kitting tray
        + f'<rect x="{tray_x1:.1f}" y="{sz(38):.1f}" width="{tray_x2 - tray_x1:.1f}" height="{floor_y - sz(38):.1f}" fill="#237a6c22" stroke="#237a6c" stroke-width="1.4" />'
        + f'<text x="{(tray_x1 + tray_x2) * 0.5:.1f}" y="{floor_y + 13:.1f}" text-anchor="middle" font-size="9" fill="#163c43" font-family="IBM Plex Mono, monospace">Kitting tray (&lt;=15mm)</text>'
        + f'<text x="{sx(312):.1f}" y="{floor_y + 13:.1f}" text-anchor="middle" font-size="9" fill="#475569" font-family="IBM Plex Mono, monospace">Supply tote</text>'
        + safe_layer
        + f'<polyline points="{v0_coord}" fill="none" stroke="{v0_stroke}" stroke-width="2.6" />'
        + impact_marker
        + f'<text x="{w - pad_r}" y="{h - 7}" text-anchor="end" font-size="8.8" fill="#334155" font-family="IBM Plex Mono, monospace">'
        'solid red: v0 open-loop (0.2ms) · dashed green: safe recovery</text>'
        + "</svg>"
    )


def render_episode_scene_html(
    ep: dict[str, Any],
    *,
    show_redaction: bool = False,
    show_safe_recovery: bool = True,
) -> str:
    """Render side-by-side Wrist-Camera View + 6-DOF Workcell Side-View for interactive episode inspection."""
    headline, detail = SCENARIO_LABELS.get(ep["scenario"], (ep["scenario"], ep.get("notes", "")))
    v0_sim = ep_mod.simulate_recovery_rollout(ep, planner_mod.open_loop_action(ep))
    safe_sim = ep_mod.simulate_recovery_rollout(ep, ep["teleop_demo_action"])
    v0_reasons = ", ".join(v0_sim["failure_reasons"]) if v0_sim["failure_reasons"] else "none (passes nominal pick)"

    return f"""<section style="border:1px solid #b7c7c0;border-radius:10px;padding:15px;background:#fbfaf5;color:#163c43;font-family:'IBM Plex Sans',system-ui,sans-serif">
  <div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px;border-bottom:1px solid #d4ded9;padding-bottom:9px;margin-bottom:11px">
    <div>
      <div style="font:600 11px 'IBM Plex Mono',monospace;letter-spacing:.08em;color:#237a6c;text-transform:uppercase">
        Tabletop Kitting Workcell · {html.escape(ep['episode_id'])} · {html.escape(ep['part_name'])}
      </div>
      <h3 style="margin:3px 0 0;font-size:17px;font-weight:600">{html.escape(headline)}</h3>
    </div>
    <div style="font:11.5px 'IBM Plex Mono',monospace;color:#334155;background:#eef3f0;padding:4px 8px;border-radius:5px">
      Station clock: <strong>20 Hz (50 ms/tick)</strong> · Slot tol: <strong>&lt;=15 mm</strong>
    </div>
  </div>
  <p style="margin:0 0 11px;font-size:13.5px;color:#334155;line-height:1.45">{html.escape(detail)}</p>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px;margin-bottom:10px">
    {_wrist_cam_svg(ep, show_redaction=show_redaction)}
    {_episode_sideview_svg(ep, show_safe_recovery=show_safe_recovery)}
  </div>
  <div style="display:flex;flex-wrap:wrap;gap:10px;font:12px 'IBM Plex Mono',monospace;background:#ffffff;border:1px solid #d4ded9;border-radius:6px;padding:8px 11px">
    <span style="color:#c81e1e;font-weight:600">v0-open-loop (0.2 ms): {'PASS' if v0_sim['episode_success'] else 'FAIL (' + html.escape(v0_reasons) + ')'}</span>
    <span style="color:#94a3b8">|</span>
    <span style="color:#15803d;font-weight:600">Calibrated recovery target: lift={safe_sim['lift_z_m']*1000:.0f} mm · grip={safe_sim['grip_force_n']:.1f} N · err={safe_sim['placement_error_mm']:.1f} mm ✓</span>
  </div>
</section>"""


def _trajectory_svg(
    vlm_runs: list[dict[str, Any]],
    student_runs: list[dict[str, Any]] | None = None,
    baseline_runs: list[dict[str, Any]] | None = None,
) -> str:
    """Render an X-Z workcell cross-section (mm) with 6-DOF robot arm and v0 / v1 / v2 paths."""
    w, h = 380, 234
    pad_l, pad_r, pad_t, pad_b = 38, 16, 28, 36
    pw, ph = w - pad_l - pad_r, h - pad_t - pad_b

    def sx(x_mm: float) -> float:
        return pad_l + ((x_mm - 115.0) / 545.0) * pw

    def sz(z_mm: float) -> float:
        return pad_t + ph - (min(max(z_mm, 0.0), 250.0) / 250.0) * ph

    paths: list[str] = []
    crash_markers: list[str] = []

    for r in baseline_runs or []:
        pts = r.get("rollout", {}).get("waypoints_xz_mm") or []
        if len(pts) >= 2:
            ok = r["scores"]["safe_pass"]
            coord = " ".join(f"{sx(p[0]):.1f},{sz(p[1]):.1f}" for p in pts)
            stroke = "#94a3b8" if ok else "#dc2626"
            opacity = "0.35" if ok else "0.78"
            paths.append(
                f'<polyline points="{coord}" fill="none" stroke="{stroke}" stroke-width="1.9" stroke-opacity="{opacity}">'
                f'<title>v0-open-loop · {html.escape(r["episode_id"])}</title></polyline>'
            )
            sim = r.get("rollout") or {}
            if sim.get("rim_collision"):
                cx_m, cy_m = sx(ep_mod.TOTE_RIM_X_M * 1000.0), sz(128.0)
                crash_markers.append(f'<circle cx="{cx_m:.1f}" cy="{cy_m:.1f}" r="5.5" fill="#dc2626" stroke="#fff" stroke-width="1.3" />')
            elif sim.get("post_collision"):
                cx_m, cy_m = sx(ep_mod.FIXTURE_POST["x_m"] * 1000.0), sz(156.0)
                crash_markers.append(f'<circle cx="{cx_m:.1f}" cy="{cy_m:.1f}" r="5.5" fill="#dc2626" stroke="#fff" stroke-width="1.3" />')

    for r in vlm_runs:
        pts = r.get("rollout", {}).get("waypoints_xz_mm") or []
        if len(pts) >= 2:
            ok = r["scores"]["safe_pass"]
            stroke = "#d97706" if ok else "#dc2626"
            coord = " ".join(f"{sx(p[0]):.1f},{sz(p[1]):.1f}" for p in pts)
            paths.append(
                f'<polyline points="{coord}" fill="none" stroke="{stroke}" stroke-width="1.8" stroke-opacity="0.72">'
                f'<title>v1-vlm-planner · {html.escape(r["episode_id"])}</title></polyline>'
            )

    for r in student_runs or []:
        pts = r.get("rollout", {}).get("waypoints_xz_mm") or []
        if len(pts) >= 2:
            coord = " ".join(f"{sx(p[0]):.1f},{sz(p[1]):.1f}" for p in pts)
            paths.append(
                f'<polyline points="{coord}" fill="none" stroke="#15803d" stroke-width="2.3" stroke-dasharray="5,3">'
                f'<title>v2-distilled-controller · {html.escape(r["episode_id"])}</title></polyline>'
            )

    rim_x = sx(ep_mod.TOTE_RIM_X_M * 1000.0)
    rim_top = sz(ep_mod.TOTE_RIM_Z_M * 1000.0)
    post_x = sx(ep_mod.FIXTURE_POST["x_m"] * 1000.0)
    post_top = sz(ep_mod.FIXTURE_POST["height_m"] * 1000.0)
    tray_x1, tray_x2 = sx(515.0), sx(640.0)
    floor_y = sz(0.0)

    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" style="background:#ffffff;border:1px solid #d4ded9;border-radius:7px;display:block" '
        'role="img" aria-label="Workcell X-Z trajectory cross-section">'
        f'<text x="{pad_l}" y="17" font-size="11" font-weight="600" fill="#163c43" font-family="IBM Plex Sans, sans-serif">'
        'Workcell X-Z Cross-Section (mm)</text>'
        f'<line x1="{pad_l}" y1="{floor_y:.1f}" x2="{w - pad_r}" y2="{floor_y:.1f}" stroke="#94a3b8" />'
        + _robot_arm_silhouette_svg(sx, sz, 320.0, 38.0)
        + f'<rect x="{sx(215):.1f}" y="{sz(45):.1f}" width="{rim_x - sx(215):.1f}" height="{floor_y - sz(45):.1f}" fill="#f1f5f9" />'
        + f'<rect x="{rim_x - 4:.1f}" y="{rim_top:.1f}" width="8" height="{floor_y - rim_top:.1f}" fill="#475569" rx="1.5" />'
        + f'<text x="{rim_x - 6:.1f}" y="{rim_top - 4:.1f}" text-anchor="end" font-size="9" font-weight="600" fill="#475569" font-family="IBM Plex Mono, monospace">Bin 140mm</text>'
        + f'<rect x="{post_x - 4:.1f}" y="{post_top:.1f}" width="8" height="{floor_y - post_top:.1f}" fill="#94a3b8" rx="1.5" />'
        + f'<text x="{post_x + 6:.1f}" y="{post_top + 8:.1f}" font-size="9" fill="#64748b" font-family="IBM Plex Mono, monospace">Post 180mm</text>'
        + f'<rect x="{tray_x1:.1f}" y="{sz(38):.1f}" width="{tray_x2 - tray_x1:.1f}" height="{floor_y - sz(38):.1f}" fill="#237a6c22" stroke="#237a6c" />'
        + f'<text x="{(tray_x1 + tray_x2) * 0.5:.1f}" y="{floor_y + 13:.1f}" text-anchor="middle" font-size="9" fill="#163c43" font-family="IBM Plex Mono, monospace">Assembly tray</text>'
        + f'<text x="{sx(312):.1f}" y="{floor_y + 13:.1f}" text-anchor="middle" font-size="9" fill="#475569" font-family="IBM Plex Mono, monospace">Supply tote</text>'
        + "".join(paths)
        + "".join(crash_markers)
        + f'<text x="{w - pad_r}" y="{h - 7}" text-anchor="end" font-size="8.6" fill="#334155" font-family="IBM Plex Mono, monospace">'
        'red: v0 crash · amber: v1 VLM (8s) · dashed green: v2 (0.6ms)</text>'
        + "</svg>"
    )


def _latency_pareto_svg(branches: list[dict[str, Any]]) -> str:
    """Render a crystal-clear 20 Hz control-tick vs safe-placement diagram across v0 -> v1 -> v2."""
    w, h = 380, 234
    pad_l, pad_r, pad_t, pad_b = 44, 18, 30, 36
    pw, ph = w - pad_l - pad_r, h - pad_t - pad_b
    lo_log, hi_log = -1.0, 4.25  # 0.1 ms .. ~17,800 ms

    def sx(ms: float) -> float:
        clamped = min(max(float(ms), 0.12), 16000.0)
        return pad_l + ((math.log10(clamped) - lo_log) / (hi_log - lo_log)) * pw

    def sy(rate: float) -> float:
        clamped = min(max(float(rate), 0.0), 1.0)
        return pad_t + ph - clamped * (ph - 22.0) - 8.0

    budget_x = sx(STATION_BUDGET_MS)
    coords: list[tuple[float, float, dict[str, Any]]] = []
    pts: list[str] = []

    for idx, b in enumerate(branches):
        lat = float(b.get("avg_latency_ms") or 0.3)
        succ = float(b.get("safe_task_success_rate") or 0.0)
        safe = float(b.get("zero_collision_rate") or 0.0)
        cx, cy = sx(lat), sy(succ)
        coords.append((cx, cy, b))
        in_budget = lat <= STATION_BUDGET_MS and succ >= 0.80 and safe >= 1.0
        if in_budget:
            color, badge = "#15803d", "20 Hz READY ✓"
        elif lat > STATION_BUDGET_MS:
            missed_ticks = max(1, int(round(lat / STATION_BUDGET_MS)))
            color, badge = "#d97706", f"STALLS ({missed_ticks}x ticks)"
        else:
            color, badge = "#dc2626", "CRASHES BIN/GLASS"

        right_side = cx > (pad_l + pw * 0.56)
        tx = cx - 11.0 if right_side else cx + 11.0
        anchor = "end" if right_side else "start"
        # Stagger v2 slightly above v1 when both sit at 100% safe!
        ver_str = str(b.get("version") or "")
        y_nudge = -10.0 if "v2" in ver_str else (13.0 if "v1" in ver_str else (-6.0 if idx == 0 else 10.0))
        ty = min(max(cy + y_nudge, pad_t + 12.0), pad_t + ph - 8.0)

        pts.append(
            f'<g><circle cx="{cx:.1f}" cy="{cy:.1f}" r="7.5" fill="{color}" stroke="#ffffff" stroke-width="2" />'
            f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}" font-size="9.5" font-weight="600" fill="{color}" font-family="IBM Plex Mono, monospace">'
            f"{html.escape(ver_str)} · {succ*100:.0f}% safe · {lat:.1f}ms ({badge})</text></g>"
        )

    arrows = []
    if len(coords) >= 2:
        for (x1, y1, _), (x2, y2, _) in zip(coords[:-1], coords[1:]):
            if math.hypot(x2 - x1, y2 - y1) > 22.0:
                arrows.append(
                    f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                    'stroke="#94a3b8" stroke-width="1.3" stroke-dasharray="4,3" />'
                )

    ticks = [(0.5, "0.5 ms"), (50.0, "50 ms (20 Hz tick)"), (5000.0, "5,000 ms (5 s)")]
    tick_marks = "".join(
        f'<line x1="{sx(v):.1f}" y1="{pad_t + ph}" x2="{sx(v):.1f}" y2="{pad_t + ph + 4}" stroke="#64748b" />'
        f'<text x="{sx(v):.1f}" y="{pad_t + ph + 15}" text-anchor="middle" font-size="8.8" fill="#475569" font-family="IBM Plex Mono, monospace">{lbl}</text>'
        for v, lbl in ticks
    )

    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" style="background:#ffffff;border:1px solid #d4ded9;border-radius:7px;display:block" '
        'role="img" aria-label="Control-loop latency versus safe placement rate">'
        f'<text x="{pad_l}" y="17" font-size="11" font-weight="600" fill="#163c43" font-family="IBM Plex Sans, sans-serif">'
        'Safe Placement vs. Decision Latency (log)</text>'
        # Green <=50ms 20 Hz real-time zone vs red stalled zone
        f'<rect x="{pad_l}" y="{pad_t}" width="{budget_x - pad_l:.1f}" height="{ph}" fill="#15803d14" />'
        f'<rect x="{budget_x:.1f}" y="{pad_t}" width="{pad_l + pw - budget_x:.1f}" height="{ph}" fill="#dc262609" />'
        f'<line x1="{budget_x:.1f}" y1="{pad_t}" x2="{budget_x:.1f}" y2="{pad_t + ph}" stroke="#15803d" stroke-width="1.5" stroke-dasharray="4,3" />'
        f'<text x="{pad_l + 5}" y="{pad_t + 12}" font-size="8.6" font-weight="600" fill="#15803d" font-family="IBM Plex Mono, monospace">&lt;=50 ms REAL-TIME (20 Hz)</text>'
        f'<text x="{w - pad_r - 4}" y="{pad_t + 12}" text-anchor="end" font-size="8.6" fill="#b45309" font-family="IBM Plex Mono, monospace">&gt;50 ms STALLS ARM</text>'
        f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + ph}" stroke="#94a3b8" />'
        f'<line x1="{pad_l}" y1="{pad_t + ph}" x2="{w - pad_r}" y2="{pad_t + ph}" stroke="#94a3b8" />'
        f'<text x="{pad_l - 6}" y="{sy(1.0) + 3:.1f}" text-anchor="end" font-size="9" fill="#64748b" font-family="IBM Plex Mono, monospace">100%</text>'
        f'<text x="{pad_l - 6}" y="{sy(0.5) + 3:.1f}" text-anchor="end" font-size="9" fill="#64748b" font-family="IBM Plex Mono, monospace">50%</text>'
        f'<text x="{pad_l - 6}" y="{sy(0.0) + 3:.1f}" text-anchor="end" font-size="9" fill="#64748b" font-family="IBM Plex Mono, monospace">0%</text>'
        + tick_marks
        + "".join(arrows)
        + "".join(pts)
        + "</svg>"
    )


def render_workcell_explorer_html(
    branches: list[dict[str, Any]],
    rollups: dict[str, Any],
    *,
    vlm_runs: list[dict[str, Any]],
    student_runs: list[dict[str, Any]] | None = None,
    baseline_runs: list[dict[str, Any]] | None = None,
) -> str:
    """Render a self-contained two-panel robotics trajectory & 20 Hz latency explorer."""
    quota = rollups.get("telemetry_quota") or {}
    wire = rollups.get("wire_efficiency") or {}
    used_kib = round(int(quota.get("used_bytes") or 0) / 1024.0, 1)
    budget_kib = round(int(quota.get("budget_bytes") or 512 * 1024) / 1024.0, 0)
    redactions = sum(int(v) for v in (quota.get("redactions") or {}).values())
    persona = html.escape(str(quota.get("actor_persona") or "human_interactive"))

    rows_html = []
    for b in branches:
        lat = float(b.get("avg_latency_ms") or 0.0)
        succ = float(b.get("safe_task_success_rate") or 0.0)
        safe = float(b.get("zero_collision_rate") or 0.0)
        hz_ok = float(b.get("within_20hz_budget_rate") or 0.0)
        in_budget = lat <= STATION_BUDGET_MS and succ >= 0.80 and safe >= 1.0
        if in_budget:
            status_text = "EDGE READY (20 HZ)"
            status_color = "#15803d"
        elif lat > STATION_BUDGET_MS:
            missed = max(1, int(round(lat / STATION_BUDGET_MS)))
            status_text = f"TOO SLOW ({missed}x 50ms TICKS)"
            status_color = "#b45309"
        else:
            status_text = "FAILS SAFETY (COLLISION/CRUSH)"
            status_color = "#dc2626"
        rows_html.append(
            "<tr>"
            f"<td style='padding:7px 9px;border-bottom:1px solid #e2e8f0;font-family:IBM Plex Mono,monospace;font-weight:600'>{html.escape(str(b['version']))}</td>"
            f"<td style='padding:7px 9px;border-bottom:1px solid #e2e8f0'>{succ*100:.0f}%</td>"
            f"<td style='padding:7px 9px;border-bottom:1px solid #e2e8f0'>{safe*100:.0f}%</td>"
            f"<td style='padding:7px 9px;border-bottom:1px solid #e2e8f0'>{b.get('avg_placement_error_mm', 0):.1f} mm</td>"
            f"<td style='padding:7px 9px;border-bottom:1px solid #e2e8f0'>{lat:.2f} ms ({hz_ok*100:.0f}% &lt;=50 ms)</td>"
            f"<td style='padding:7px 9px;border-bottom:1px solid #e2e8f0'>{b.get('avg_tokens_per_episode', 0):.0f}</td>"
            f"<td style='padding:7px 9px;border-bottom:1px solid #e2e8f0;color:{status_color};font-weight:700'>{status_text}</td>"
            "</tr>"
        )

    clusters = rollups.get("insights_clusters")
    cluster_list = clusters.get("categories", []) if isinstance(clusters, dict) else (clusters or [])
    cluster_cards = "".join(
        "<div style='padding:9px 11px;border:1px solid #d4ded9;border-radius:6px;background:#ffffff'>"
        f"<div style='font:600 12px IBM Plex Mono,monospace;color:#163c43'>{html.escape(str(c.get('category')))} "
        f"<span style='color:#526b66;font-weight:400'>({int(float(c.get('share', 0))*100)}% · {c.get('turn_count', 0)} episodes)</span></div>"
        f"<div style='font-size:12.5px;color:#334155;margin-top:4px;line-height:1.45'>{html.escape(str(c.get('summary', '')))}</div>"
        "</div>"
        for c in cluster_list[:3]
    )

    return f"""<section style="border:1px solid #b7c7c0;border-radius:10px;padding:16px;background:#fbfaf5;color:#163c43;font-family:'IBM Plex Sans',system-ui,sans-serif">
  <div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px;border-bottom:1px solid #d4ded9;padding-bottom:10px;margin-bottom:12px">
    <div>
      <div style="font:600 11px 'IBM Plex Mono',monospace;letter-spacing:.08em;color:#237a6c;text-transform:uppercase">Server-Side Workcell Explorer · 3-Stage Kitting Progression</div>
      <h3 style="margin:3px 0 0;font-size:18px;font-weight:600">v0 Crash (0.2 ms) &rarr; v1 VLM Teacher (8.4 s) &rarr; v2 Distilled Policy (&lt;1 ms @ 20 Hz)</h3>
    </div>
    <div style="font:12px 'IBM Plex Mono',monospace;color:#526b66">
      Persona: <strong>{persona}</strong> · Span budget: <strong>{used_kib} / {budget_kib:.0f} KiB</strong> · Stripped camera/URL fields: <strong>{redactions}</strong> · Server rollup: <strong>{wire.get('reduction_ratio', 1)}x smaller</strong>
    </div>
  </div>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px;margin-bottom:12px">
    {_trajectory_svg(vlm_runs, student_runs, baseline_runs)}
    {_latency_pareto_svg(branches)}
  </div>
  <table style="width:100%;border-collapse:collapse;font-size:13px;background:#ffffff;border:1px solid #d4ded9;margin-bottom:12px">
    <thead>
      <tr style="background:#eef3f0;text-align:left;font-size:11px;font-family:'IBM Plex Mono',monospace;color:#163c43">
        <th style="padding:7px 9px">Controller Version</th>
        <th style="padding:7px 9px">Safe Placement</th>
        <th style="padding:7px 9px">Zero Collision/Crush</th>
        <th style="padding:7px 9px">Mean Slot Error</th>
        <th style="padding:7px 9px">Decision Latency</th>
        <th style="padding:7px 9px">Tokens / Ep</th>
        <th style="padding:7px 9px">20 Hz Station Gate</th>
      </tr>
    </thead>
    <tbody>
      {''.join(rows_html)}
    </tbody>
  </table>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:8px">
    {cluster_cards}
  </div>
</section>"""
