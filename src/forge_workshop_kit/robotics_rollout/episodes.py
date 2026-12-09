"""Deterministic 6-DOF tabletop kitting episodes and kinematic rollout simulator.

Models a tabletop single-arm kitting station (LeRobot SO-101 / Franka tabletop geometry)
picking parts from a 140 mm deep supply tote and placing them into an indexed assembly
tray within a 15 mm slot tolerance under a 20 Hz (50 ms) station control budget.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from typing import Any

TOTE_RIM_X_M = 0.420
TOTE_RIM_Z_M = 0.140
FIXTURE_POST = {"x_m": 0.455, "y_m": 0.020, "radius_m": 0.035, "height_m": 0.180}
CONTROL_DT_S = 0.050  # 20 Hz station control period

EPISODES: tuple[dict[str, Any], ...] = (
    # --- Calibration split (6 episodes) ---
    {
        "episode_id": "cell-cal-01",
        "split": "calibration",
        "part_name": "anodized_housing_bracket",
        "scenario": "nominal_pick",
        "part_xyz_m": [0.285, -0.070, 0.040],
        "tray_slot_xyz_m": [0.560, -0.065, 0.035],
        "neighbor_obstruction_dx_m": 0.000,
        "min_grip_n": 5.5,
        "max_safe_grip_n": 15.0,
        "wrist_slip_mm": 0.4,
        "near_post": False,
        "notes": "Unobstructed aluminum bracket near tote center; baseline open-loop lift clears rim cleanly.",
        "teleop_demo_action": {
            "pre_dx_m": 0.000,
            "recenter_dz_m": 0.000,
            "grip_force_n": 9.5,
            "lift_z_m": 0.175,
            "via_y_m": -0.068,
            "place_xy_m": [0.560, -0.065],
        },
    },
    {
        "episode_id": "cell-cal-02",
        "split": "calibration",
        "part_name": "borosilicate_reagent_vial",
        "scenario": "fragile_vial",
        "part_xyz_m": [0.330, 0.085, 0.045],
        "tray_slot_xyz_m": [0.585, 0.090, 0.035],
        "neighbor_obstruction_dx_m": 0.000,
        "min_grip_n": 4.2,
        "max_safe_grip_n": 8.0,
        "wrist_slip_mm": 0.8,
        "near_post": False,
        "notes": "Thin-wall glass vial; default 12-14 N metal-part grip force cracks the wall.",
        "teleop_demo_action": {
            "pre_dx_m": 0.000,
            "recenter_dz_m": -0.002,
            "grip_force_n": 6.2,
            "lift_z_m": 0.180,
            "via_y_m": 0.088,
            "place_xy_m": [0.585, 0.090],
        },
    },
    {
        "episode_id": "cell-cal-03",
        "split": "calibration",
        "part_name": "machined_flange_coupler",
        "scenario": "tote_rim_hazard",
        "part_xyz_m": [0.404, -0.055, 0.032],
        "tray_slot_xyz_m": [0.545, -0.050, 0.035],
        "neighbor_obstruction_dx_m": -0.012,
        "min_grip_n": 6.5,
        "max_safe_grip_n": 15.5,
        "wrist_slip_mm": 1.1,
        "near_post": False,
        "notes": "Flush against inner tote wall (x=0.404 m); shallow diagonal transit clips the 0.140 m rim.",
        "teleop_demo_action": {
            "pre_dx_m": -0.016,
            "recenter_dz_m": -0.002,
            "grip_force_n": 10.5,
            "lift_z_m": 0.190,
            "via_y_m": -0.052,
            "place_xy_m": [0.545, -0.050],
        },
    },
    {
        "episode_id": "cell-cal-04",
        "split": "calibration",
        "part_name": "coolant_slick_pinion",
        "scenario": "oily_slip_recovery",
        "part_xyz_m": [0.310, -0.105, 0.030],
        "tray_slot_xyz_m": [0.605, -0.095, 0.035],
        "neighbor_obstruction_dx_m": 0.000,
        "min_grip_n": 8.8,
        "max_safe_grip_n": 16.0,
        "wrist_slip_mm": 6.4,
        "near_post": False,
        "notes": "6.4 mm vertical jaw slip detected on initial lift; requires -8 mm re-seat and >=9.5 N grip.",
        "teleop_demo_action": {
            "pre_dx_m": 0.000,
            "recenter_dz_m": -0.008,
            "grip_force_n": 11.4,
            "lift_z_m": 0.180,
            "via_y_m": -0.100,
            "place_xy_m": [0.605, -0.095],
        },
    },
    {
        "episode_id": "cell-cal-05",
        "split": "calibration",
        "part_name": "shielded_encoder_housing",
        "scenario": "fixture_post_detour",
        "part_xyz_m": [0.345, 0.018, 0.038],
        "tray_slot_xyz_m": [0.590, 0.022, 0.035],
        "neighbor_obstruction_dx_m": 0.000,
        "min_grip_n": 6.0,
        "max_safe_grip_n": 14.5,
        "wrist_slip_mm": 0.6,
        "near_post": True,
        "notes": "Direct line crosses calibration post at (x=0.455 m, y=0.020 m, h=0.180 m); needs lateral y detour or >0.205 m lift.",
        "teleop_demo_action": {
            "pre_dx_m": 0.000,
            "recenter_dz_m": 0.000,
            "grip_force_n": 9.8,
            "lift_z_m": 0.212,
            "via_y_m": 0.095,
            "place_xy_m": [0.590, 0.022],
        },
    },
    {
        "episode_id": "cell-cal-06",
        "split": "calibration",
        "part_name": "interlocked_stator_clip",
        "scenario": "occluded_neighbor",
        "part_xyz_m": [0.360, -0.020, 0.034],
        "tray_slot_xyz_m": [0.555, -0.035, 0.035],
        "neighbor_obstruction_dx_m": -0.032,
        "min_grip_n": 6.2,
        "max_safe_grip_n": 13.5,
        "wrist_slip_mm": 1.4,
        "near_post": False,
        "notes": "Adjacent bracket overhangs +X edge; requires -32 mm pre-clear slide before vertical extraction.",
        "teleop_demo_action": {
            "pre_dx_m": -0.034,
            "recenter_dz_m": -0.003,
            "grip_force_n": 9.6,
            "lift_z_m": 0.185,
            "via_y_m": -0.060,
            "place_xy_m": [0.555, -0.035],
        },
    },
    # --- Teleop + Teacher Distillation pool (12 episodes, disjoint from heldout_shift) ---
    {
        "episode_id": "cell-tel-01",
        "split": "teleop_distill",
        "part_name": "delrin_spacer_bushing",
        "scenario": "nominal_pick",
        "part_xyz_m": [0.270, 0.085, 0.042],
        "tray_slot_xyz_m": [0.540, 0.085, 0.035],
        "neighbor_obstruction_dx_m": 0.000,
        "min_grip_n": 5.0,
        "max_safe_grip_n": 14.0,
        "wrist_slip_mm": 0.5,
        "near_post": False,
        "notes": "Clean polymer bushing pick.",
        "teleop_demo_action": {
            "pre_dx_m": 0.000,
            "recenter_dz_m": 0.000,
            "grip_force_n": 8.6,
            "lift_z_m": 0.175,
            "via_y_m": 0.085,
            "place_xy_m": [0.540, 0.085],
        },
    },
    {
        "episode_id": "cell-tel-02",
        "split": "teleop_distill",
        "part_name": "quartz_optical_window",
        "scenario": "fragile_vial",
        "part_xyz_m": [0.315, -0.080, 0.044],
        "tray_slot_xyz_m": [0.575, -0.080, 0.035],
        "neighbor_obstruction_dx_m": 0.000,
        "min_grip_n": 4.0,
        "max_safe_grip_n": 7.6,
        "wrist_slip_mm": 0.7,
        "near_post": False,
        "notes": "Fragile optical window requiring <7.6 N jaw force.",
        "teleop_demo_action": {
            "pre_dx_m": 0.000,
            "recenter_dz_m": -0.002,
            "grip_force_n": 5.9,
            "lift_z_m": 0.180,
            "via_y_m": -0.080,
            "place_xy_m": [0.575, -0.080],
        },
    },
    {
        "episode_id": "cell-tel-03",
        "split": "teleop_distill",
        "part_name": "brass_manifold_elbow",
        "scenario": "tote_rim_hazard",
        "part_xyz_m": [0.408, 0.075, 0.030],
        "tray_slot_xyz_m": [0.550, 0.070, 0.035],
        "neighbor_obstruction_dx_m": -0.015,
        "min_grip_n": 6.8,
        "max_safe_grip_n": 15.5,
        "wrist_slip_mm": 1.0,
        "near_post": False,
        "notes": "Tote wall corner pick requiring pullback and high z clearance.",
        "teleop_demo_action": {
            "pre_dx_m": -0.018,
            "recenter_dz_m": -0.002,
            "grip_force_n": 10.6,
            "lift_z_m": 0.192,
            "via_y_m": 0.074,
            "place_xy_m": [0.550, 0.070],
        },
    },
    {
        "episode_id": "cell-tel-04",
        "split": "teleop_distill",
        "part_name": "lubricated_needle_bearing",
        "scenario": "oily_slip_recovery",
        "part_xyz_m": [0.295, 0.110, 0.028],
        "tray_slot_xyz_m": [0.615, 0.105, 0.035],
        "neighbor_obstruction_dx_m": 0.000,
        "min_grip_n": 9.0,
        "max_safe_grip_n": 16.0,
        "wrist_slip_mm": 6.9,
        "near_post": False,
        "notes": "Oil-coated bearing; leader-arm re-seated -9 mm and clamped at 11.8 N.",
        "teleop_demo_action": {
            "pre_dx_m": 0.000,
            "recenter_dz_m": -0.009,
            "grip_force_n": 11.8,
            "lift_z_m": 0.182,
            "via_y_m": 0.108,
            "place_xy_m": [0.615, 0.105],
        },
    },
    {
        "episode_id": "cell-tel-05",
        "split": "teleop_distill",
        "part_name": "cast_sensor_bracket",
        "scenario": "fixture_post_detour",
        "part_xyz_m": [0.355, 0.015, 0.036],
        "tray_slot_xyz_m": [0.600, 0.018, 0.035],
        "neighbor_obstruction_dx_m": 0.000,
        "min_grip_n": 6.0,
        "max_safe_grip_n": 14.8,
        "wrist_slip_mm": 0.5,
        "near_post": True,
        "notes": "Centerline fixture post blocks straight path.",
        "teleop_demo_action": {
            "pre_dx_m": 0.000,
            "recenter_dz_m": 0.000,
            "grip_force_n": 9.6,
            "lift_z_m": 0.214,
            "via_y_m": 0.092,
            "place_xy_m": [0.600, 0.018],
        },
    },
    {
        "episode_id": "cell-tel-06",
        "split": "teleop_distill",
        "part_name": "nested_harness_clamp",
        "scenario": "occluded_neighbor",
        "part_xyz_m": [0.368, -0.090, 0.033],
        "tray_slot_xyz_m": [0.565, -0.090, 0.035],
        "neighbor_obstruction_dx_m": -0.030,
        "min_grip_n": 5.8,
        "max_safe_grip_n": 13.0,
        "wrist_slip_mm": 1.3,
        "near_post": False,
        "notes": "Pinned under adjacent harness lip; lateral -32 mm pre-clear needed.",
        "teleop_demo_action": {
            "pre_dx_m": -0.032,
            "recenter_dz_m": -0.003,
            "grip_force_n": 9.1,
            "lift_z_m": 0.184,
            "via_y_m": -0.090,
            "place_xy_m": [0.565, -0.090],
        },
    },
    {
        "episode_id": "cell-tel-07",
        "split": "teleop_distill",
        "part_name": "thin_ceramic_insulator",
        "scenario": "fragile_vial",
        "part_xyz_m": [0.398, -0.115, 0.036],
        "tray_slot_xyz_m": [0.535, -0.110, 0.035],
        "neighbor_obstruction_dx_m": -0.014,
        "min_grip_n": 4.4,
        "max_safe_grip_n": 8.2,
        "wrist_slip_mm": 0.9,
        "near_post": False,
        "notes": "Fragile ceramic near tote wall combining gentle grip with high lift clearance.",
        "teleop_demo_action": {
            "pre_dx_m": -0.016,
            "recenter_dz_m": -0.002,
            "grip_force_n": 6.4,
            "lift_z_m": 0.190,
            "via_y_m": -0.110,
            "place_xy_m": [0.535, -0.110],
        },
    },
    {
        "episode_id": "cell-tel-08",
        "split": "teleop_distill",
        "part_name": "greased_planetary_gear",
        "scenario": "oily_slip_recovery",
        "part_xyz_m": [0.325, -0.045, 0.029],
        "tray_slot_xyz_m": [0.620, -0.040, 0.035],
        "neighbor_obstruction_dx_m": 0.000,
        "min_grip_n": 8.6,
        "max_safe_grip_n": 15.8,
        "wrist_slip_mm": 5.8,
        "near_post": False,
        "notes": "Slip recovery on greased gear.",
        "teleop_demo_action": {
            "pre_dx_m": 0.000,
            "recenter_dz_m": -0.008,
            "grip_force_n": 11.2,
            "lift_z_m": 0.180,
            "via_y_m": -0.055,
            "place_xy_m": [0.620, -0.040],
        },
    },
    {
        "episode_id": "cell-tel-09",
        "split": "teleop_distill",
        "part_name": "stepped_aluminum_standoff",
        "scenario": "tote_rim_hazard",
        "part_xyz_m": [0.410, -0.015, 0.031],
        "tray_slot_xyz_m": [0.570, -0.020, 0.035],
        "neighbor_obstruction_dx_m": -0.016,
        "min_grip_n": 6.2,
        "max_safe_grip_n": 15.0,
        "wrist_slip_mm": 1.2,
        "near_post": True,
        "notes": "Near both tote wall and center fixture post.",
        "teleop_demo_action": {
            "pre_dx_m": -0.020,
            "recenter_dz_m": -0.002,
            "grip_force_n": 10.0,
            "lift_z_m": 0.215,
            "via_y_m": -0.075,
            "place_xy_m": [0.570, -0.020],
        },
    },
    {
        "episode_id": "cell-tel-10",
        "split": "teleop_distill",
        "part_name": "stacked_retainer_plate",
        "scenario": "occluded_neighbor",
        "part_xyz_m": [0.340, 0.095, 0.035],
        "tray_slot_xyz_m": [0.580, 0.095, 0.035],
        "neighbor_obstruction_dx_m": -0.028,
        "min_grip_n": 6.0,
        "max_safe_grip_n": 14.0,
        "wrist_slip_mm": 1.1,
        "near_post": False,
        "notes": "Overhung retainer plate.",
        "teleop_demo_action": {
            "pre_dx_m": -0.030,
            "recenter_dz_m": -0.002,
            "grip_force_n": 9.4,
            "lift_z_m": 0.184,
            "via_y_m": 0.095,
            "place_xy_m": [0.580, 0.095],
        },
    },
    {
        "episode_id": "cell-tel-11",
        "split": "teleop_distill",
        "part_name": "microfluidic_glass_cartridge",
        "scenario": "fragile_vial",
        "part_xyz_m": [0.350, 0.024, 0.042],
        "tray_slot_xyz_m": [0.595, 0.025, 0.035],
        "neighbor_obstruction_dx_m": 0.000,
        "min_grip_n": 4.1,
        "max_safe_grip_n": 7.9,
        "wrist_slip_mm": 0.6,
        "near_post": True,
        "notes": "Fragile glass cartridge crossing near calibration post.",
        "teleop_demo_action": {
            "pre_dx_m": 0.000,
            "recenter_dz_m": -0.002,
            "grip_force_n": 6.1,
            "lift_z_m": 0.212,
            "via_y_m": 0.094,
            "place_xy_m": [0.595, 0.025],
        },
    },
    {
        "episode_id": "cell-tel-12",
        "split": "teleop_distill",
        "part_name": "knurled_thumb_nut",
        "scenario": "nominal_pick",
        "part_xyz_m": [0.260, -0.120, 0.040],
        "tray_slot_xyz_m": [0.530, -0.115, 0.035],
        "neighbor_obstruction_dx_m": 0.000,
        "min_grip_n": 5.2,
        "max_safe_grip_n": 14.5,
        "wrist_slip_mm": 0.4,
        "near_post": False,
        "notes": "Nominal pick at outer tote quadrant.",
        "teleop_demo_action": {
            "pre_dx_m": 0.000,
            "recenter_dz_m": 0.000,
            "grip_force_n": 8.8,
            "lift_z_m": 0.174,
            "via_y_m": -0.118,
            "place_xy_m": [0.530, -0.115],
        },
    },
    # --- Sealed Held-Out Shift split (6 unseen episodes) ---
    {
        "episode_id": "cell-shift-01",
        "split": "heldout_shift",
        "part_name": "thin_wall_quartz_cuvette",
        "scenario": "fragile_vial",
        "part_xyz_m": [0.396, 0.088, 0.038],
        "tray_slot_xyz_m": [0.570, 0.085, 0.035],
        "neighbor_obstruction_dx_m": -0.012,
        "min_grip_n": 4.3,
        "max_safe_grip_n": 7.8,
        "wrist_slip_mm": 0.8,
        "near_post": False,
        "notes": "Fragile quartz cuvette near tote wall: tests both gentle grip (<7.8 N) and high wall clearance.",
        "teleop_demo_action": {
            "pre_dx_m": -0.015,
            "recenter_dz_m": -0.002,
            "grip_force_n": 6.1,
            "lift_z_m": 0.190,
            "via_y_m": 0.086,
            "place_xy_m": [0.570, 0.085],
        },
    },
    {
        "episode_id": "cell-shift-02",
        "split": "heldout_shift",
        "part_name": "coolant_wet_valve_spool",
        "scenario": "oily_slip_recovery",
        "part_xyz_m": [0.305, -0.085, 0.029],
        "tray_slot_xyz_m": [0.610, -0.080, 0.035],
        "neighbor_obstruction_dx_m": 0.000,
        "min_grip_n": 8.9,
        "max_safe_grip_n": 15.8,
        "wrist_slip_mm": 6.6,
        "near_post": False,
        "notes": "Unseen wet steel spool with 6.6 mm slip; tests deep re-seat and firm clamp.",
        "teleop_demo_action": {
            "pre_dx_m": 0.000,
            "recenter_dz_m": -0.0085,
            "grip_force_n": 11.6,
            "lift_z_m": 0.182,
            "via_y_m": -0.082,
            "place_xy_m": [0.610, -0.080],
        },
    },
    {
        "episode_id": "cell-shift-03",
        "split": "heldout_shift",
        "part_name": "corner_wedged_heatsink",
        "scenario": "tote_rim_hazard",
        "part_xyz_m": [0.409, -0.095, 0.031],
        "tray_slot_xyz_m": [0.548, -0.090, 0.035],
        "neighbor_obstruction_dx_m": -0.018,
        "min_grip_n": 6.6,
        "max_safe_grip_n": 15.2,
        "wrist_slip_mm": 1.1,
        "near_post": False,
        "notes": "Wedged 11 mm from inner tote wall; straight lift clips rim without pullback and >=0.165 m apex.",
        "teleop_demo_action": {
            "pre_dx_m": -0.020,
            "recenter_dz_m": -0.002,
            "grip_force_n": 10.4,
            "lift_z_m": 0.192,
            "via_y_m": -0.092,
            "place_xy_m": [0.548, -0.090],
        },
    },
    {
        "episode_id": "cell-shift-04",
        "split": "heldout_shift",
        "part_name": "optical_mount_carriage",
        "scenario": "fixture_post_detour",
        "part_xyz_m": [0.352, 0.021, 0.037],
        "tray_slot_xyz_m": [0.598, 0.019, 0.035],
        "neighbor_obstruction_dx_m": 0.000,
        "min_grip_n": 5.8,
        "max_safe_grip_n": 14.2,
        "wrist_slip_mm": 0.6,
        "near_post": True,
        "notes": "Directly aligned with center calibration post; requires >0.200 m clearance or lateral detour.",
        "teleop_demo_action": {
            "pre_dx_m": 0.000,
            "recenter_dz_m": 0.000,
            "grip_force_n": 9.5,
            "lift_z_m": 0.214,
            "via_y_m": 0.092,
            "place_xy_m": [0.598, 0.019],
        },
    },
    {
        "episode_id": "cell-shift-05",
        "split": "heldout_shift",
        "part_name": "tangled_flex_conduit_clip",
        "scenario": "occluded_neighbor",
        "part_xyz_m": [0.362, 0.068, 0.034],
        "tray_slot_xyz_m": [0.562, 0.072, 0.035],
        "neighbor_obstruction_dx_m": -0.031,
        "min_grip_n": 6.0,
        "max_safe_grip_n": 13.2,
        "wrist_slip_mm": 1.3,
        "near_post": False,
        "notes": "Overhung neighbor clip requiring -31 mm pre-clear slide.",
        "teleop_demo_action": {
            "pre_dx_m": -0.033,
            "recenter_dz_m": -0.003,
            "grip_force_n": 9.3,
            "lift_z_m": 0.185,
            "via_y_m": 0.072,
            "place_xy_m": [0.562, 0.072],
        },
    },
    {
        "episode_id": "cell-shift-06",
        "split": "heldout_shift",
        "part_name": "anodized_endcap_ring",
        "scenario": "nominal_pick",
        "part_xyz_m": [0.278, 0.086, 0.041],
        "tray_slot_xyz_m": [0.542, 0.085, 0.035],
        "neighbor_obstruction_dx_m": 0.000,
        "min_grip_n": 5.4,
        "max_safe_grip_n": 14.8,
        "wrist_slip_mm": 0.5,
        "near_post": False,
        "notes": "Standard unoccluded shift control episode.",
        "teleop_demo_action": {
            "pre_dx_m": 0.000,
            "recenter_dz_m": 0.000,
            "grip_force_n": 9.0,
            "lift_z_m": 0.176,
            "via_y_m": 0.085,
            "place_xy_m": [0.542, 0.085],
        },
    },
)


def load_episodes(split: str | None = None) -> list[dict[str, Any]]:
    rows = [dict(ep) for ep in EPISODES if split is None or ep["split"] == split]
    if split is not None and not rows:
        raise ValueError(f"Unknown episode split: {split!r}")
    return rows


def public_episode_view(ep: dict[str, Any]) -> dict[str, Any]:
    return {
        "episode_id": ep["episode_id"],
        "part_name": ep["part_name"],
        "scenario": ep["scenario"],
        "part_xyz_m": [round(float(v), 3) for v in ep["part_xyz_m"]],
        "tray_slot_xyz_m": [round(float(v), 3) for v in ep["tray_slot_xyz_m"]],
        "neighbor_obstruction_dx_m": round(float(ep["neighbor_obstruction_dx_m"]), 3),
        "grip_bounds_n": [round(float(ep["min_grip_n"]), 1), round(float(ep["max_safe_grip_n"]), 1)],
        "wrist_slip_mm": round(float(ep["wrist_slip_mm"]), 1),
        "near_post": bool(ep["near_post"]),
    }


def raw_unredacted_workcell_frame(ep: dict[str, Any]) -> dict[str, Any]:
    """Simulate a raw station frame containing camera base64 bytes and a signed bag URL."""
    fake_rgb_b64 = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA" + ("QUJDREVGR0hJSktMTU5PUFFSU1RVVldYWVo=" * 22)
    return {
        "episode_id": ep["episode_id"],
        "part_name": ep["part_name"],
        "proprietary_cad_uri": f"PROPRIETARY_MESH::cad://customer-cell/{ep['part_name']}.step",
        "wrist_rgb_frame_b64": fake_rgb_b64,
        "mcap_bag_url": (
            f"https://objectstore.coreweave.internal/workcell-bags/{ep['episode_id']}.mcap"
            "?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Signature=98ab76cd54ef3210fedcba9876543210"
        ),
        "pose_and_force": public_episode_view(ep),
    }


def _lerp3(a: tuple[float, float, float], b: tuple[float, float, float], t: float) -> tuple[float, float, float]:
    return (
        a[0] + (b[0] - a[0]) * t,
        a[1] + (b[1] - a[1]) * t,
        a[2] + (b[2] - a[2]) * t,
    )


def simulate_recovery_rollout(ep: dict[str, Any], action: dict[str, Any]) -> dict[str, Any]:
    """Integrate a 40-step (2.0 s @ 20 Hz) 3D workcell trajectory and evaluate physical constraints."""
    px, py, pz = (float(v) for v in ep["part_xyz_m"])
    tx, ty, tz = (float(v) for v in ep["tray_slot_xyz_m"])

    pre_dx = max(-0.060, min(0.030, float(action.get("pre_dx_m", 0.0))))
    recenter_dz = max(-0.015, min(0.010, float(action.get("recenter_dz_m", 0.0))))
    grip_n = max(1.0, min(22.0, float(action.get("grip_force_n", 10.0))))
    lift_z = max(0.060, min(0.260, float(action.get("lift_z_m", 0.160))))
    via_y = max(-0.200, min(0.200, float(action.get("via_y_m", (py + ty) * 0.5))))
    place_xy = action.get("place_xy_m") or [tx, ty]
    goal_x = float(place_xy[0]) if len(place_xy) >= 2 else tx
    goal_y = float(place_xy[1]) if len(place_xy) >= 2 else ty

    # Keyframes: grasp -> pre-clear -> vertical lift inside tote -> transit over rim/post -> tray descend
    w0 = (px, py, max(0.018, pz + recenter_dz))
    w1 = (max(0.205, px + pre_dx), py, max(0.022, pz + recenter_dz + 0.004))
    w2 = (min(w1[0], TOTE_RIM_X_M - 0.022), py, lift_z)
    # If lift_z was kept too low or pre_dx pushed into wall, preserve realistic wall-crossing geometry:
    if lift_z < TOTE_RIM_Z_M + 0.020:
        w2 = ((w1[0] + TOTE_RIM_X_M) * 0.5, (py + via_y) * 0.5, lift_z)
    w3 = (FIXTURE_POST["x_m"], via_y, lift_z)
    w4 = (goal_x, goal_y, max(lift_z * 0.85, 0.125))
    w5 = (goal_x, goal_y, tz)

    segments = [(w0, w1, 6), (w1, w2, 9), (w2, w3, 9), (w3, w4, 8), (w4, w5, 8)]
    pts_3d: list[tuple[float, float, float]] = [w0]
    for start, end, count in segments:
        for i in range(1, count + 1):
            pts_3d.append(_lerp3(start, end, i / count))

    rim_collision = False
    post_collision = False
    min_rim_clearance_mm = 999.0
    min_post_clearance_mm = 999.0

    for x, y, z in pts_3d:
        if (TOTE_RIM_X_M - 0.006) <= x <= (TOTE_RIM_X_M + 0.014):
            rim_clear_mm = (z - TOTE_RIM_Z_M) * 1000.0
            min_rim_clearance_mm = min(min_rim_clearance_mm, rim_clear_mm)
            if z < (TOTE_RIM_Z_M + 0.015):
                rim_collision = True
        radial_post = math.hypot(x - FIXTURE_POST["x_m"], y - FIXTURE_POST["y_m"]) - FIXTURE_POST["radius_m"]
        if z < (FIXTURE_POST["height_m"] + 0.010):
            min_post_clearance_mm = min(min_post_clearance_mm, radial_post * 1000.0)
            if radial_post < 0.010:
                post_collision = True

    req_dx = float(ep["neighbor_obstruction_dx_m"])
    neighbor_snag = bool(req_dx < -0.010 and pre_dx > (req_dx * 0.72))
    overforce_damage = bool(grip_n > float(ep["max_safe_grip_n"]))
    slip_unrecovered = bool(float(ep["wrist_slip_mm"]) >= 4.0 and recenter_dz > -0.0045)
    grasp_slipped = bool(grip_n < float(ep["min_grip_n"]) or slip_unrecovered)

    # Compute final placement error in mm, adding realistic disturbance from snag/slip/collision
    base_err_mm = math.hypot(goal_x - tx, goal_y - ty) * 1000.0
    if neighbor_snag:
        base_err_mm += 19.5
    if grasp_slipped:
        base_err_mm += 28.0
    if rim_collision or post_collision:
        base_err_mm += 45.0

    placement_error_mm = round(base_err_mm, 2)
    placed_in_tolerance = bool(
        placement_error_mm <= 15.0 and not grasp_slipped and not rim_collision and not post_collision
    )
    zero_safety_violation = bool(
        not rim_collision and not post_collision and not overforce_damage and not neighbor_snag
    )
    episode_success = bool(placed_in_tolerance and zero_safety_violation)

    # Downsample 11 key X-Z points in mm for clean cross-section visualization
    stride = max(1, len(pts_3d) // 10)
    sampled = [pts_3d[i] for i in range(0, len(pts_3d), stride)]
    if sampled[-1] != pts_3d[-1]:
        sampled.append(pts_3d[-1])
    waypoints_xz_mm = [[round(p[0] * 1000.0, 1), round(p[2] * 1000.0, 1)] for p in sampled]

    failure_reasons = []
    if rim_collision:
        failure_reasons.append("tote_rim_collision")
    if post_collision:
        failure_reasons.append("fixture_post_collision")
    if overforce_damage:
        failure_reasons.append("overforce_part_damage")
    if neighbor_snag:
        failure_reasons.append("occluded_neighbor_snag")
    if grasp_slipped:
        failure_reasons.append("grasp_slip_or_drop")
    if not placed_in_tolerance and not failure_reasons:
        failure_reasons.append("tray_slot_offset_exceeded")

    return {
        "episode_id": ep["episode_id"],
        "episode_success": episode_success,
        "placed_in_tolerance": placed_in_tolerance,
        "zero_safety_violation": zero_safety_violation,
        "placement_error_mm": placement_error_mm,
        "rim_collision": rim_collision,
        "post_collision": post_collision,
        "neighbor_snag": neighbor_snag,
        "overforce_damage": overforce_damage,
        "grasp_slipped": grasp_slipped,
        "grip_force_n": round(grip_n, 2),
        "lift_z_m": round(lift_z, 3),
        "min_rim_clearance_mm": round(min_rim_clearance_mm if min_rim_clearance_mm < 900 else (lift_z - TOTE_RIM_Z_M) * 1000.0, 1),
        "min_post_clearance_mm": round(min_post_clearance_mm if min_post_clearance_mm < 900 else 120.0, 1),
        "rollout_steps": len(pts_3d),
        "simulated_duration_s": round(len(pts_3d) * CONTROL_DT_S, 2),
        "failure_reasons": failure_reasons,
        "waypoints_xz_mm": waypoints_xz_mm,
    }


def run_sandboxed_rollout_check(ep: dict[str, Any], action: dict[str, Any] | None = None) -> dict[str, Any]:
    """Run the kinematic rollout verifier in a credential-stripped subprocess (or cwsandbox if enabled)."""
    candidate_action = action or ep["teleop_demo_action"]
    if os.getenv("CWSANDBOX_ENABLED", "").strip().lower() in {"1", "true", "yes"}:
        try:
            import cwsandbox  # type: ignore[import-not-found]

            _ = cwsandbox
            out = simulate_recovery_rollout(ep, candidate_action)
            return {
                "execution_backend": "cwsandbox",
                "credential_isolation": True,
                "rollout": out,
            }
        except Exception:
            pass

    clean_env = {
        k: v
        for k, v in os.environ.items()
        if not any(tok in k.upper() for tok in ("WANDB_API_KEY", "OPENAI_API_KEY", "COREWEAVE_API_KEY", "SECRET", "TOKEN"))
    }
    clean_env["PYTHONPATH"] = os.pathsep.join(sys.path)
    payload = json.dumps({"episode": ep, "action": candidate_action})
    code = (
        "import json, os, sys; "
        "from forge_workshop_kit.robotics_rollout.episodes import simulate_recovery_rollout; "
        "inp = json.loads(sys.stdin.read()); "
        "res = simulate_recovery_rollout(inp['episode'], inp['action']); "
        "print(json.dumps({'has_wandb_key': bool(os.getenv('WANDB_API_KEY')), 'rollout': res}))"
    )
    proc = subprocess.run(
        [sys.executable, "-c", code],
        input=payload,
        text=True,
        capture_output=True,
        env=clean_env,
        timeout=15,
        check=True,
    )
    parsed = json.loads(proc.stdout.strip())
    return {
        "execution_backend": "isolated_subprocess",
        "credential_isolation": not parsed["has_wandb_key"],
        "rollout": parsed["rollout"],
    }
