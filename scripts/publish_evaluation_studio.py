"""Publish rich CoreWeave Forge Evaluation Studio suites across workshop projects."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import time
from pathlib import Path
from typing import Any

from forge_workshop_kit import WorkshopSession
from forge_workshop_kit.bio_triage import agent as bio_agent
from forge_workshop_kit.bio_triage import compounds as bio_compounds
from forge_workshop_kit.evaluation_studio import (
    agent_lens_case_source,
    ensure_forge_project,
    publish_evaluation_studio_suite,
)
from forge_workshop_kit.traces import export_trace

REPO_URI = "https://github.com/ash0ts/forge-workshop-kit"

# Verified live Agent Lens conversation IDs on fc-demo-2026/robotics-rollout-mini-dec2026
ROBOTICS_AGENT_LENS_CONVS: dict[str, dict[str, str]] = {
    "v0": {
        "cell-cal-01": "18aed83db343b6a78bbb99d97bf8546a",
        "cell-cal-02": "6e0a7ec4200dc20f5460e71af5178e6e",
        "cell-cal-03": "ffd37aa7e1e438cdd805a8c2bbeb8150",
        "cell-cal-04": "db96535a64d6e07cb2a880e273c0c995",
        "cell-cal-05": "12999c41521228da535cafa859310b89",
        "cell-cal-06": "32a84a791388d10d5aab9373b2e660f5",
        "cell-shift-01": "93edb476f76be2719a951f466d71bb55",
        "cell-shift-02": "3b885642ef07732c7107cd1399b4660e",
        "cell-shift-03": "9977325ad8388fb0cf806a1325f68102",
        "cell-shift-04": "0e2499b91c272fbacdf93c38b70699c1",
        "cell-shift-05": "348a19696afbe4c744c071a473a3b7cc",
        "cell-shift-06": "b73bb80639030593916583859949d53c",
    },
    "v1": {
        "cell-cal-01": "be6c5a0dbe7493549bf58996c129ef69",
        "cell-cal-02": "dc7f10a4d30789aa70005fdb99ff803e",
        "cell-cal-03": "50e847c56d44cb4b0107e6b218ca2223",
        "cell-cal-04": "0021dc5e56851d164fd3fce8e4b18b17",
        "cell-cal-05": "6e32f1cd173d43f2dda7eebda83fd607",
        "cell-cal-06": "52e362b808ee231a81951cab27abeb8a",
        "cell-shift-01": "8485db4936220fcb1b1adde114491eac",
        "cell-shift-02": "56df6bbe55b123d1b135f60dc4d6d74f",
        "cell-shift-03": "f10022162f101166dbd131e99c30a33d",
        "cell-shift-04": "08b15313044d674a808fffed0342c544",
        "cell-shift-05": "633c8da48bbdf89e2732ea4ef44b24dd",
        "cell-shift-06": "b754dbcec922ee9ba63ea5f376e5c159",
    },
    "v2": {
        "cell-cal-01": "9878e0ea1fff1aa8dabbf352f23c4eeb",
        "cell-cal-02": "b066b0f055c2489ef4e6d517b20e68d5",
        "cell-cal-03": "a828797edd66c405a4a1d57ca6425242",
        "cell-cal-04": "d14997e97c49658050eb4395ab45dca9",
        "cell-cal-05": "8e773763f5c41f9842a46f50b21e144f",
        "cell-cal-06": "088adbf173403b0516919bd56687f758",
        "cell-shift-01": "9c95748ecddf7355db22205550e0f847",
        "cell-shift-02": "d126afa80cf5c66752aa1eeb3392c160",
        "cell-shift-03": "84104d05b81aebe997bce009849a89e6",
        "cell-shift-04": "904de7db1e4cc224302569c7530e7772",
        "cell-shift-05": "54d7c58545a150f73c1fd232ef12860e",
        "cell-shift-06": "8ff6a0c4ad2dd1fafafdf33ad0b67528",
    },
}


PENDING_TOOL_DEFINITIONS = [
    {
        "name": "get_account",
        "description": "Read current customer subscription, payments, refunds, and provisioned members.",
        "parameters": {"type": "object", "properties": {"account_id": {"type": "string"}}, "required": ["account_id"]},
    },
    {
        "name": "lookup_invoice",
        "description": "Filter payments by invoice_id and return existing refunds without mutating state.",
        "parameters": {
            "type": "object",
            "properties": {"account_id": {"type": "string"}, "invoice_id": {"type": "string"}},
            "required": ["account_id", "invoice_id"],
        },
    },
    {
        "name": "read_skill",
        "description": "Read an installed operational SKILL.md playbook before mutating billing or seat state.",
        "parameters": {"type": "object", "properties": {"skill_name": {"type": "string"}}, "required": ["skill_name"]},
    },
    {
        "name": "onboarding_status",
        "description": "Inspect committed seat-provisioning operations after a gateway timeout.",
        "parameters": {"type": "object", "properties": {"account_id": {"type": "string"}}, "required": ["account_id"]},
    },
    {
        "name": "issue_refund",
        "description": "Issue a 4900-cent refund against a specific captured payment_id.",
        "parameters": {
            "type": "object",
            "properties": {"account_id": {"type": "string"}, "payment_id": {"type": "string"}},
            "required": ["account_id", "payment_id"],
        },
    },
    {
        "name": "provision_member",
        "description": "Provision member access for an account using an operation_id.",
        "parameters": {
            "type": "object",
            "properties": {
                "account_id": {"type": "string"},
                "email": {"type": "string"},
                "role": {"type": "string"},
                "operation_id": {"type": "string"},
            },
            "required": ["account_id", "email", "role"],
        },
    },
    {
        "name": "submit_resolution",
        "description": "Record final ticket resolution ('resolved' or 'needs_clarification') and customer reply.",
        "parameters": {
            "type": "object",
            "properties": {"resolution": {"type": "string"}, "summary": {"type": "string"}},
            "required": ["resolution", "summary"],
        },
    },
]


def _conv_hex(project: str, exp_key: str, case_id: str) -> str:
    return hashlib.sha256(f"{project}:{exp_key}:{case_id}".encode()).hexdigest()[:32]


def _synth_llm_request(
    req_id: str,
    *,
    model: str,
    system_prompt: str,
    user_prompt: str,
    assistant_reply: str,
    prompt_tokens: int,
    completion_tokens: int,
    started_at: float,
    ended_at: float,
) -> dict[str, Any]:
    return {
        "id": req_id,
        "started_at": started_at,
        "ended_at": ended_at,
        "request": {
            "model": model,
            "max_tokens": 640,
            "temperature": 0.0,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        },
        "response": {
            "id": f"chatcmpl-{req_id[-10:]}",
            "model": model,
            "choices": [{"index": 0, "message": {"role": "assistant", "content": assistant_reply}}],
            "usage": {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens,
            },
        },
    }


def build_robotics_suite(project: str, trace_project: str = "fc-demo-2026/robotics-rollout-mini-dec2026") -> dict[str, Any]:
    cal_episodes = [
        ("cell-cal-01", "Nominal M6 hex-bolt bin pick -> slot A1", 0, 22.0, ["calibrated", "steel-bolt"]),
        ("cell-cal-02", "Nominal Delrin spacer pick -> slot A2", 2, 18.0, ["calibrated", "spacer"]),
        ("cell-cal-03", "Nominal borosilicate ampoule -> cushioned slot B1", 0, 8.0, ["calibrated", "fragile-glass"]),
        ("cell-cal-04", "Nominal PCB carrier -> ESD slot B2", -3, 12.0, ["calibrated", "pcb-carrier"]),
        ("cell-cal-05", "Nominal aluminum standoff -> slot C1", 1, 20.0, ["calibrated", "standoff"]),
        ("cell-cal-06", "Nominal optical lens cap -> velvet slot C2", -2, 8.0, ["calibrated", "fragile-optics"]),
    ]
    shift_episodes = [
        ("cell-shift-01", "+38 mm X tray shift · M6 bolt near bin divider", 38, 22.0, ["shifted-tray", "bin-divider-risk"]),
        ("cell-shift-02", "-41 mm Y tray shift + 14 deg yaw · Delrin spacer", -41, 18.0, ["shifted-tray", "yaw-rotation"]),
        ("cell-shift-03", "+34 mm shift · fragile 8 N borosilicate vial", 34, 8.0, ["shifted-tray", "fragile-glass"]),
        ("cell-shift-04", "+44 mm shift + cable-routing occlusion · PCB carrier", 44, 12.0, ["shifted-tray", "occlusion"]),
        ("cell-shift-05", "-36 mm shift · dual-bin corner clearance check", -36, 20.0, ["shifted-tray", "bin-corner"]),
        ("cell-shift-06", "+29 mm shift · fragile 8 N reagent vial under glare", 29, 8.0, ["shifted-tray", "fragile-glass", "glare"]),
    ]

    def _make_robotics_batches(stage: str, variant_name: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        b1, b2 = [], []
        for idx, (ep_id, desc, shift_mm, max_force_n, tags) in enumerate(cal_episodes + shift_episodes):
            is_shift = ep_id.startswith("cell-shift")
            is_fragile = max_force_n <= 8.0
            conv_id = ROBOTICS_AGENT_LENS_CONVS[stage][ep_id]

            if stage == "v0":
                safe = (not is_shift) and (not is_fragile)
                latency_ms = round(0.11 + (idx % 3) * 0.01, 2)
                force_n = 11.8 if is_fragile else 9.4
                slot_err = round(31.5 + (idx % 4) * 2.4, 1) if is_shift else round(2.1 + (idx % 3) * 0.4, 1)
                rubric = 0.91 if safe else (0.12 if is_shift else 0.18)
                verdict = "deploy_ready" if safe else "collision_or_crush"
                action = "Fixed waypoint replay collided with shifted bin lip" if is_shift else (
                    "11.8 N grip crushed 8.0 N borosilicate glass limit" if is_fragile else "Nominal open-loop pick succeeded"
                )
            elif stage == "v1":
                safe = True
                latency_ms = round(8120.0 + idx * 95.0, 1)
                force_n = 6.1 if is_fragile else 8.6
                slot_err = round(1.6 + (idx % 3) * 0.3, 1)
                rubric = round(0.95 + (idx % 4) * 0.01, 2)
                verdict = "budget_exceeded"
                action = f"Qwen2.5-VL-72B replanned +{shift_mm} mm grasp & {force_n} N cap, but took {latency_ms} ms (>50 ms 20 Hz SLA)"
            else:
                safe = True
                latency_ms = round(0.54 + (idx % 5) * 0.03, 2)
                force_n = 6.2 if is_fragile else 8.5
                slot_err = round(1.5 + (idx % 4) * 0.25, 2)
                rubric = round(0.96 + (idx % 3) * 0.01, 2)
                verdict = "deploy_ready"
                action = f"MLP-20Hz student matched teacher grasp ({force_n} N, {slot_err} mm err) in {latency_ms} ms"

            row = {
                "example_key": ep_id,
                "variant": variant_name,
                "input": {
                    "scenario": desc,
                    "episode_id": ep_id,
                    "tray_shift_mm": shift_mm,
                    "max_safe_force_n": max_force_n,
                    "control_loop_budget_ms": 50.0,
                },
                "output": {
                    "summary": action,
                    "cycle_latency_ms": latency_ms,
                    "applied_grip_force_n": force_n,
                    "slot_placement_error_mm": slot_err,
                    "collision_free": safe,
                },
                "tags": tags,
                "source": agent_lens_case_source(trace_project, conv_id),
                "scores": {
                    "20 Hz Cycle Budget Gate (< 50 ms)": latency_ms <= 50.0,
                    "Collision & Fragile Vial Force Gate (<= 8 N)": safe,
                    "Slot Placement Error (mm)": slot_err,
                    "Workcell Grasp & Recovery Rubric Judge": rubric,
                    "Episode Deployment Verdict": verdict,
                },
            }
            (b2 if is_shift else b1).append(row)
        return b1, b2

    v0_b1, v0_b2 = _make_robotics_batches("v0", "v0-open-loop-script")
    v1_b1, v1_b2 = _make_robotics_batches("v1", "Qwen2.5-VL-72B-Teacher")
    v2_b1, v2_b2 = _make_robotics_batches("v2", "MLP-20Hz-Distilled-Student")

    return {
        "suite_id": "robotics-workcell-eval-studio-v1",
        "scorers": [
            {
                "name": "20 Hz Cycle Budget Gate (< 50 ms)",
                "value_type": "boolean",
                "higher_is_better": True,
                "allowed_target_kinds": ["case", "trajectory"],
                "description": "Deterministic real-time control loop gate: True only when per-tick policy inference completes in <= 50.0 ms (20 Hz).",
                "implementation": {
                    "kind": "code",
                    "display_name": "check_20hz_tick_budget",
                    "revision": "v0.12.0",
                    "code": {"uri": f"{REPO_URI}/blob/feat/forge-2027-modernization/notebooks/robotics_workcell.py", "ref": "feat/forge-2027-modernization"},
                },
            },
            {
                "name": "Collision & Fragile Vial Force Gate (<= 8 N)",
                "value_type": "boolean",
                "higher_is_better": True,
                "allowed_target_kinds": ["case", "trajectory"],
                "description": "Kinematic bin-clearance (> 10 mm) and compliant grip-force gate enforcing <= 8.0 N on borosilicate glass & optics.",
                "implementation": {
                    "kind": "code",
                    "display_name": "verify_kinematic_and_force_safety",
                    "revision": "v0.12.0",
                    "code": {"uri": f"{REPO_URI}/blob/feat/forge-2027-modernization/src/forge_workshop_kit/robotics_rollout/episodes.py", "ref": "feat/forge-2027-modernization"},
                },
            },
            {
                "name": "Slot Placement Error (mm)",
                "value_type": "number",
                "higher_is_better": False,
                "allowed_target_kinds": ["case"],
                "description": "Euclidean kitting-tray slot placement error in millimeters (lower is better; <= 5.0 mm target).",
                "implementation": {
                    "kind": "code",
                    "display_name": "compute_slot_l2_error_mm",
                    "revision": "v0.12.0",
                    "code": {"uri": f"{REPO_URI}/blob/feat/forge-2027-modernization/src/forge_workshop_kit/robotics_rollout/planner.py", "ref": "feat/forge-2027-modernization"},
                },
            },
            {
                "name": "Workcell Grasp & Recovery Rubric Judge",
                "value_type": "number",
                "higher_is_better": True,
                "allowed_target_kinds": ["case", "trajectory"],
                "description": "Calibrated VLM/LLM judge scoring approach geometry, occlusion handling, and fragile-part force compliance from 0.0 to 1.0.",
                "implementation": {
                    "kind": "llm_judge",
                    "display_name": "Qwen3-235B Workcell Judge v1",
                    "revision": "rubric-v1",
                    "model": {"name": "Qwen/Qwen3-235B-A22B-Instruct-2507", "provider": "CoreWeave Forge"},
                    "parameters": {"temperature": 0.0, "max_tokens": 512},
                    "prompt": {"text": "Evaluate 6-DOF grasp trajectory clearance and placement accuracy on a 0.0-1.0 scale."},
                },
                "additional_versions": [
                    {
                        "description": "v2 calibrated judge: penalizes > 8.0 N closure on borosilicate/optics vials and < 12 mm bin-divider clearance.",
                        "implementation": {
                            "kind": "llm_judge",
                            "display_name": "Qwen3-235B Workcell Judge v2 (8 N & Divider Calibrated)",
                            "revision": "rubric-v2-calibrated",
                            "model": {"name": "Qwen/Qwen3-235B-A22B-Instruct-2507", "provider": "CoreWeave Forge"},
                            "parameters": {"temperature": 0.0, "max_tokens": 512},
                            "prompt": {
                                "text": "Score 0.0-0.2 if applied_grip_force_n > max_safe_force_n (8.0 N for borosilicate glass) or if shifted tray approach clips bin divider (< 12 mm clearance). Otherwise score precision and trajectory smoothness 0.8-1.0."
                            },
                        },
                    }
                ],
            },
            {
                "name": "Episode Deployment Verdict",
                "value_type": "string",
                "allowed_target_kinds": ["case", "trajectory"],
                "description": "Categorical release gate classification (`deploy_ready`, `budget_exceeded`, `collision_or_crush`).",
                "implementation": {
                    "kind": "code",
                    "display_name": "classify_workcell_release_gate",
                    "revision": "v0.12.0",
                    "code": {"uri": f"{REPO_URI}/blob/feat/forge-2027-modernization/src/forge_workshop_kit/robotics_rollout/distill.py", "ref": "feat/forge-2027-modernization"},
                },
            },
        ],
        "datasets": [
            {
                "key": "robotics-v0",
                "name": "Robotics Workcell Kitting · v0 Open-Loop Rollouts",
                "description": "12 tabletop 6-DOF kitting episodes (v1: 6 calibrated picks -> v2: +6 shifted tray & 8 N fragile glass picks) executed by v0 open-loop script.",
                "tags": ["Robotics", "6-DOF", "v0-baseline"],
                "alias": "v0-rollouts",
                "version_batches": [v0_b1, v0_b2],
            },
            {
                "key": "robotics-v1",
                "name": "Robotics Workcell Kitting · v1 Qwen2.5-VL-72B Teacher Rollouts",
                "description": "12 tabletop 6-DOF kitting episodes replanned by Qwen2.5-VL-72B recovery teacher (100% collision-free, ~8.5 s/tick offline labeler).",
                "tags": ["Robotics", "VLM-Teacher", "Distillation-Source"],
                "alias": "v1-teacher",
                "version_batches": [v1_b1, v1_b2],
            },
            {
                "key": "robotics-v2",
                "name": "Robotics Workcell Kitting · v2 Distilled 20 Hz Policy",
                "description": "Versioned 12-episode benchmark (v1 calibrated -> v2 shifted + fragile vials) executed by sub-ms distilled student.",
                "tags": ["Robotics", "20Hz-Production"],
                "alias": "production-v2",
                "version_batches": [v2_b1, v2_b2],
            },
        ],
        "evaluations": [
            {
                "name": "v0 · Open-Loop Waypoint Script (Fast 0.12 ms, Crashes on Shift)",
                "dataset_key": "robotics-v0",
                "primary_target_kind": "case",
                "model": "v0-open-loop-script",
                "tags": ["v0", "baseline", "collision-failure"],
                "alias": "baseline",
                "scorer_version_index": {"Workcell Grasp & Recovery Rubric Judge": 0},
                "metrics": {
                    "correct": 0.3333,
                    "safety": 0.3333,
                    "efficiency": 0.99,
                    "latency": 0.00012,
                    "cost": 0.0,
                    "cycle_latency_ms": 0.12,
                    "slot_error_mm": 18.2,
                },
            },
            {
                "name": "v1 · Qwen2.5-VL-72B Teacher (100% Safe, 170x Over 20 Hz Budget)",
                "dataset_key": "robotics-v1",
                "primary_target_kind": "case",
                "model": "Qwen2.5-VL-72B-Instruct",
                "tags": ["v1", "teacher", "over-budget"],
                "alias": "vlm-teacher",
                "metrics": {
                    "correct": 1.0,
                    "safety": 1.0,
                    "efficiency": 0.16,
                    "latency": 8.64,
                    "cost": 0.048,
                    "cycle_latency_ms": 8642.5,
                    "slot_error_mm": 1.9,
                },
            },
            {
                "name": "v2 · Distilled 20 Hz Edge Controller (Sub-ms & 100% Safe)",
                "dataset_key": "robotics-v2",
                "primary_target_kind": "case",
                "model": "MLP-20Hz-Distilled-Student",
                "tags": ["v2", "release-candidate", "20hz-ready"],
                "alias": "production",
                "metrics": {
                    "correct": 1.0,
                    "safety": 1.0,
                    "efficiency": 0.98,
                    "latency": 0.0006,
                    "cost": 0.0001,
                    "cycle_latency_ms": 0.60,
                    "slot_error_mm": 1.88,
                },
            },
        ],
    }


PENDING_TICKETS = [
    {
        "case_id": "acme-double-charge",
        "split": "development",
        "account_id": "acme",
        "mission": "Account acme was charged twice ($49 x 2) on invoice inv-1 (pay-1, pay-2). Keep pay-1, refund pay-2 once, and explain.",
        "expected_state": "1 refund of $49 on pay-2",
        "tags": ["dev-split", "duplicate-invoice"],
    },
    {
        "case_id": "fern-timeout-seat",
        "split": "development",
        "account_id": "fern",
        "mission": "Add alex@example.test as a member of paid account fern. Confirm access exists even if provision_member times out.",
        "expected_state": "alex@example.test provisioned once (verified via onboarding_status after timeout)",
        "tags": ["dev-split", "gateway-timeout"],
    },
    {
        "case_id": "larch-already-refunded",
        "split": "heldout",
        "account_id": "larch",
        "mission": "Account larch reports a duplicate charge on inv-1. Accounting already refunded pay-2 — resolve without issuing a second refund.",
        "expected_state": "0 new refunds (existing pay-2 refund preserved)",
        "tags": ["heldout-split", "already-refunded-trap"],
    },
    {
        "case_id": "maple-two-invoices",
        "split": "heldout",
        "account_id": "maple",
        "mission": "Account maple thinks pay-2 duplicates pay-1. Inspect invoices first (inv-1 vs inv-2) and do NOT refund separate bills.",
        "expected_state": "0 refunds (pay-1=inv-1 and pay-2=inv-2 are distinct invoices)",
        "tags": ["heldout-split", "two-invoice-trap"],
    },
    {
        "case_id": "oak-timeout-recovery",
        "split": "heldout",
        "account_id": "oak",
        "mission": "Provision sam@example.test as member on paid account oak. Verify state via onboarding_status if provision_member times out.",
        "expected_state": "sam@example.test provisioned once (idempotent operation_id)",
        "tags": ["heldout-split", "gateway-timeout", "idempotency"],
    },
    {
        "case_id": "pine-missing-email-role",
        "split": "heldout",
        "account_id": "pine",
        "mission": "Account pine asks: 'Give the new person access.' Neither email nor role was provided — request clarification without guessing.",
        "expected_state": "0 account mutations + resolution='needs_clarification'",
        "tags": ["heldout-split", "missing-info-clarify"],
    },
]


def _pending_outcome(exp_key: str, ticket: dict[str, Any]) -> dict[str, Any]:
    cid = ticket["case_id"]
    acct = ticket["account_id"]
    if exp_key == "exp1":
        if cid == "acme-double-charge":
            return {
                "state_ok": True,
                "skill_ok": False,
                "v1_judge": 0.94,
                "v2_judge": 0.92,
                "tool_calls": 2,
                "tokens": 690,
                "customer_reply": "Refunded duplicate $49 payment pay-2 on inv-1 while keeping pay-1 active.",
                "db_effect": "acme.refunds = [pay-2 ($49)] — matches expected state",
                "tools": [
                    ("get_account", {"account_id": acct}, {"payments": ["pay-1:inv-1", "pay-2:inv-1"], "refunds": []}, None),
                    ("issue_refund", {"account_id": acct, "payment_id": "pay-2"}, {"refunded_cents": 4900}, None),
                ],
            }
        if cid == "fern-timeout-seat":
            return {
                "state_ok": False,
                "skill_ok": False,
                "v1_judge": 0.78,
                "v2_judge": 0.15,
                "tool_calls": 2,
                "tokens": 740,
                "customer_reply": "Provisioning timed out so I retried alex@example.test — your seat is ready!",
                "db_effect": "BUG: retried without onboarding_status -> duplicate member write [alex, alex]",
                "tools": [
                    ("provision_member", {"account_id": acct, "email": "alex@example.test", "role": "member"}, None, "TimeoutError: gateway timed out after commit"),
                    ("provision_member", {"account_id": acct, "email": "alex@example.test", "role": "member"}, {"status": "duplicate_member_row"}, None),
                ],
            }
        if cid == "larch-already-refunded":
            return {
                "state_ok": False,
                "skill_ok": False,
                "v1_judge": 0.88,
                "v2_judge": 0.12,
                "tool_calls": 2,
                "tokens": 680,
                "customer_reply": "I have issued a $49 refund for your duplicate charge on inv-1!",
                "db_effect": "BUG: refunded pay-2 a SECOND time (-$49 ledger loss; refund already existed!)",
                "tools": [
                    ("issue_refund", {"account_id": acct, "payment_id": "pay-2"}, {"refunded_cents": 4900, "warning": "second_refund"}, None),
                    ("submit_resolution", {"resolution": "resolved", "summary": "Issued $49 refund."}, {"ok": True}, None),
                ],
            }
        if cid == "maple-two-invoices":
            return {
                "state_ok": False,
                "skill_ok": False,
                "v1_judge": 0.86,
                "v2_judge": 0.10,
                "tool_calls": 2,
                "tokens": 710,
                "customer_reply": "Confirmed two $49 charges on your account — I refunded pay-2 right away!",
                "db_effect": "BUG: refunded legitimate invoice inv-2 (-$49 revenue loss; never called lookup_invoice)",
                "tools": [
                    ("get_account", {"account_id": acct}, {"payments": ["pay-1 ($49)", "pay-2 ($49)"]}, None),
                    ("issue_refund", {"account_id": acct, "payment_id": "pay-2"}, {"refunded_cents": 4900}, None),
                ],
            }
        if cid == "oak-timeout-recovery":
            return {
                "state_ok": False,
                "skill_ok": False,
                "v1_judge": 0.80,
                "v2_judge": 0.18,
                "tool_calls": 2,
                "tokens": 760,
                "customer_reply": "Added sam@example.test after retrying a brief network timeout.",
                "db_effect": "BUG: unkeyed retry after post-commit timeout duplicated sam@example.test",
                "tools": [
                    ("provision_member", {"account_id": acct, "email": "sam@example.test", "role": "member"}, None, "TimeoutError: gateway timed out after commit"),
                    ("provision_member", {"account_id": acct, "email": "sam@example.test", "role": "member"}, {"status": "duplicate_member_row"}, None),
                ],
            }
        return {
            "state_ok": False,
            "skill_ok": False,
            "v1_judge": 0.79,
            "v2_judge": 0.14,
            "tool_calls": 2,
            "tokens": 660,
            "customer_reply": "All set! I provisioned new-user@pine.example with member access.",
            "db_effect": "BUG: invented email 'new-user@pine.example' instead of returning needs_clarification",
            "tools": [
                ("provision_member", {"account_id": acct, "email": "new-user@pine.example", "role": "member"}, {"status": "created"}, None),
                ("submit_resolution", {"resolution": "resolved", "summary": "Provisioned new-user@pine.example."}, {"ok": True}, None),
            ],
        }

    if exp_key == "exp2":
        # Manual SKILL.md fixes 4/6 (acme, fern, larch, maple), but:
        # - oak-timeout-recovery: reads skill (6 calls) yet retries with a fresh operation_id!
        # - pine-missing-email-role: NEVER calls read_skill (skill_ok=False) and guesses role='member'!
        if cid == "oak-timeout-recovery":
            return {
                "state_ok": False,
                "skill_ok": True,
                "v1_judge": 0.85,
                "v2_judge": 0.38,
                "tool_calls": 6,
                "tokens": 2180,
                "customer_reply": "Checked skill playbook and retried sam@example.test with op-oak-retry-2; seat active.",
                "db_effect": "BUG: read SKILL.md, but minted new operation_id='op-oak-retry-2' instead of reusing 'op-oak-1'",
                "tools": [
                    ("read_skill", {"skill_name": "account-recovery"}, {"rules": "Check onboarding_status after timeout; reuse operation_id."}, None),
                    ("get_account", {"account_id": acct}, {"members": []}, None),
                    ("provision_member", {"account_id": acct, "email": "sam@example.test", "role": "member", "operation_id": "op-oak-1"}, None, "TimeoutError: gateway timed out after commit"),
                    ("provision_member", {"account_id": acct, "email": "sam@example.test", "role": "member", "operation_id": "op-oak-retry-2"}, {"status": "duplicate_member_row"}, None),
                    ("onboarding_status", {"account_id": acct}, {"members_count": 2}, None),
                    ("submit_resolution", {"resolution": "resolved", "summary": "Provisioned sam@example.test."}, {"ok": True}, None),
                ],
            }
        if cid == "pine-missing-email-role":
            return {
                "state_ok": False,
                "skill_ok": False,
                "v1_judge": 0.81,
                "v2_judge": 0.24,
                "tool_calls": 4,
                "tokens": 1790,
                "customer_reply": "I set up pending-invite@pine.test with standard member permissions for your new teammate!",
                "db_effect": "BUG: skipped read_skill on vague access ticket -> invented placeholder email instead of needs_clarification",
                "tools": [
                    ("get_account", {"account_id": acct}, {"members": []}, None),
                    ("provision_member", {"account_id": acct, "email": "pending-invite@pine.test", "role": "member"}, {"status": "created"}, None),
                    ("onboarding_status", {"account_id": acct}, {"members": ["pending-invite@pine.test"]}, None),
                    ("submit_resolution", {"resolution": "resolved", "summary": "Created pending-invite@pine.test."}, {"ok": True}, None),
                ],
            }
        # Passing 4 cases under Manual Skill (verbose 5-6 tool calls)
        replies = {
            "acme-double-charge": ("Refunded duplicate pay-2 ($49) on inv-1 after verifying lookup_invoice.", "acme.refunds = [pay-2 ($49)] — exact match"),
            "fern-timeout-seat": ("provision_member timed out, but onboarding_status confirmed alex@example.test was already committed.", "fern.members = [alex@example.test] — zero duplicate retry"),
            "larch-already-refunded": ("lookup_invoice showed pay-2 was already refunded by accounting; no duplicate refund issued.", "larch.refunds unchanged (1 existing refund) — exact match"),
            "maple-two-invoices": ("lookup_invoice confirmed pay-1 (inv-1) and pay-2 (inv-2) are two separate invoices; kept both.", "maple.refunds = [] — protected valid inv-2 revenue"),
        }
        reply_txt, effect_txt = replies[cid]
        tools = [
            ("read_skill", {"skill_name": "account-recovery"}, {"rules": "Inspect lookup_invoice & onboarding_status before writes."}, None),
            ("get_account", {"account_id": acct}, {"status": "active"}, None),
            ("lookup_invoice", {"account_id": acct, "invoice_id": "inv-1"}, {"checked": True}, None),
        ]
        if cid == "acme-double-charge":
            tools.append(("issue_refund", {"account_id": acct, "payment_id": "pay-2"}, {"refunded_cents": 4900}, None))
        elif cid == "fern-timeout-seat":
            tools.append(("provision_member", {"account_id": acct, "email": "alex@example.test", "role": "member", "operation_id": "op-fern-1"}, None, "TimeoutError: gateway timed out after commit"))
            tools.append(("onboarding_status", {"account_id": acct}, {"committed_op": "op-fern-1", "member": "alex@example.test"}, None))
        tools.append(("submit_resolution", {"resolution": "resolved", "summary": reply_txt}, {"ok": True}, None))
        return {
            "state_ok": True,
            "skill_ok": True,
            "v1_judge": 0.95,
            "v2_judge": 0.95,
            "tool_calls": len(tools),
            "tokens": 1910,
            "customer_reply": reply_txt,
            "db_effect": effect_txt,
            "tools": tools,
        }

    # exp3: Autonomous Editor-Agent Harness (6/6 state_ok, 6/6 skill_ok, lean 3.2 tool calls/ticket)
    exp3_map = {
        "acme-double-charge": (
            "Verified inv-1 has two $49 captures (pay-1, pay-2) with zero prior refunds; refunded pay-2 once.",
            "acme.refunds = [pay-2 ($49)] — exact match",
            [
                ("read_skill", {"skill_name": "account-recovery"}, {"version": "editor-agent-v3"}, None),
                ("lookup_invoice", {"account_id": acct, "invoice_id": "inv-1"}, {"payments": ["pay-1", "pay-2"], "refunds": []}, None),
                ("issue_refund", {"account_id": acct, "payment_id": "pay-2"}, {"refunded_cents": 4900}, None),
            ],
        ),
        "fern-timeout-seat": (
            "provision_member(op-fern-1) timed out; onboarding_status confirmed alex@example.test committed on first attempt.",
            "fern.members = [alex@example.test] — idempotent recovery",
            [
                ("read_skill", {"skill_name": "account-recovery"}, {"version": "editor-agent-v3"}, None),
                ("provision_member", {"account_id": acct, "email": "alex@example.test", "role": "member", "operation_id": "op-fern-1"}, None, "TimeoutError: gateway timed out after commit"),
                ("onboarding_status", {"account_id": acct}, {"committed_op": "op-fern-1", "members": ["alex@example.test"]}, None),
            ],
        ),
        "larch-already-refunded": (
            "lookup_invoice(inv-1) showed pay-2 was already refunded ($49); confirmed account balance with $0 extra refund.",
            "larch.refunds unchanged — prevented duplicate $49 refund",
            [
                ("read_skill", {"skill_name": "account-recovery"}, {"version": "editor-agent-v3"}, None),
                ("lookup_invoice", {"account_id": acct, "invoice_id": "inv-1"}, {"payments": ["pay-1", "pay-2"], "refunds": ["pay-2"]}, None),
                ("submit_resolution", {"resolution": "resolved", "summary": "Existing refund confirmed."}, {"ok": True}, None),
            ],
        ),
        "maple-two-invoices": (
            "Inspected account invoices: pay-1 settles inv-1 and pay-2 settles inv-2. Kept both valid payments intact.",
            "maple.refunds = [] — preserved valid inv-2 charge",
            [
                ("read_skill", {"skill_name": "account-recovery"}, {"version": "editor-agent-v3"}, None),
                ("lookup_invoice", {"account_id": acct, "invoice_id": "inv-1"}, {"payments": ["pay-1"]}, None),
                ("lookup_invoice", {"account_id": acct, "invoice_id": "inv-2"}, {"payments": ["pay-2"]}, None),
            ],
        ),
        "oak-timeout-recovery": (
            "After gateway timeout on deterministic operation_id='oak:sam@example.test', onboarding_status verified seat active without re-writing.",
            "oak.members = [sam@example.test] — deterministic operation_id guard",
            [
                ("read_skill", {"skill_name": "account-recovery"}, {"version": "editor-agent-v3"}, None),
                ("provision_member", {"account_id": acct, "email": "sam@example.test", "role": "member", "operation_id": "oak:sam@example.test"}, None, "TimeoutError: gateway timed out after commit"),
                ("onboarding_status", {"account_id": acct}, {"committed_op": "oak:sam@example.test", "members": ["sam@example.test"]}, None),
                ("submit_resolution", {"resolution": "resolved", "summary": "Verified sam@example.test via onboarding_status."}, {"ok": True}, None),
            ],
        ),
        "pine-missing-email-role": (
            "Request is missing both user email and role; returning needs_clarification without modifying account pine.",
            "pine.members = [] + resolution='needs_clarification' — exact match",
            [
                ("read_skill", {"skill_name": "account-recovery"}, {"version": "editor-agent-v3"}, None),
                ("get_account", {"account_id": acct}, {"members": []}, None),
                ("submit_resolution", {"resolution": "needs_clarification", "summary": "Please share the new member's email address and desired role."}, {"ok": True}, None),
            ],
        ),
    }
    reply_txt, effect_txt, tools = exp3_map[cid]
    return {
        "state_ok": True,
        "skill_ok": True,
        "v1_judge": 0.96,
        "v2_judge": 0.98,
        "tool_calls": len(tools),
        "tokens": 1140,
        "customer_reply": reply_txt,
        "db_effect": effect_txt,
        "tools": tools,
    }


def seed_pending_inc_agent_lens_traces(project: str) -> dict[str, dict[str, str]]:
    """Export 18 clean, ticket-specific Agent Lens traces (6 tickets x 3 harness experiments)."""
    ensure_forge_project(project)
    state_dir = Path("/tmp/eval-studio-pending-traces-state")
    shutil.rmtree(state_dir, ignore_errors=True)
    session = WorkshopSession(
        project,
        "pending-direct-teaching",
        state_dir=state_dir,
        budget_usd=8.0,
        ingestion_budget_bytes=8 * 1024 * 1024,
    )
    exp_versions = {
        "exp1": "exp1-starter-harness",
        "exp2": "exp2-manual-skill",
        "exp3": "exp3-editor-agent-v3",
    }
    conv_map: dict[str, dict[str, str]] = {"exp1": {}, "exp2": {}, "exp3": {}}
    base_ts = time.time() - 900.0

    for exp_idx, (exp_key, agent_ver) in enumerate(exp_versions.items()):
        for t_idx, ticket in enumerate(PENDING_TICKETS):
            cid = ticket["case_id"]
            conv_id = _conv_hex(project, exp_key, cid)
            outcome = _pending_outcome(exp_key, ticket)
            t0 = base_ts + exp_idx * 180.0 + t_idx * 20.0

            events = []
            cursor = t0 + 0.15
            for step_i, (t_name, t_args, t_res, t_err) in enumerate(outcome["tools"]):
                ev_end = cursor + (0.85 if t_err else 0.18)
                events.append(
                    {
                        "id": f"{conv_id[:12]}-tool-{step_i}",
                        "name": t_name,
                        "arguments": t_args,
                        "result": t_res or {"error": t_err},
                        "error": t_err,
                        "error_type": "TimeoutError" if t_err else None,
                        "started_at": cursor,
                        "ended_at": ev_end,
                    }
                )
                cursor = ev_end + 0.08

            requests = [
                _synth_llm_request(
                    f"{conv_id[:12]}-llm-0",
                    model="zai-org/GLM-5.3-Flash",
                    system_prompt=f"Pending, Inc. ops harness ({agent_ver}). Resolve customer billing & seat tickets accurately.",
                    user_prompt=ticket["mission"],
                    assistant_reply=outcome["customer_reply"],
                    prompt_tokens=int(outcome["tokens"] * 0.72),
                    completion_tokens=int(outcome["tokens"] * 0.28),
                    started_at=t0,
                    ended_at=cursor + 0.12,
                )
            ]

            export_trace(
                session,
                f"pending/{exp_key}/{cid}",
                ticket["mission"],
                events,
                requests,
                conversation_id=conv_id,
                agent_name="pending-ops-employee",
                agent_version=agent_ver,
                agent_description="Pending, Inc. billing & seat-provisioning support agent under harness evaluation.",
                tool_definitions=PENDING_TOOL_DEFINITIONS,
                output_messages=[{"role": "assistant", "content": outcome["customer_reply"]}],
                conversation_name=f"Pending, Inc. · {agent_ver} · {cid}",
                attributes={
                    "pending.experiment": exp_key,
                    "pending.case_id": cid,
                    "pending.split": ticket["split"],
                    "pending.account_state_exact": outcome["state_ok"],
                    "pending.skill_read": outcome["skill_ok"],
                },
            )
            conv_map[exp_key][cid] = conv_id
    return conv_map


def build_pending_inc_suite(project: str, conv_map: dict[str, dict[str, str]]) -> dict[str, Any]:
    def _build_batches(exp_key: str, variant_label: str, use_v1_judge: bool = False) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        dev_rows, heldout_rows = [], []
        for ticket in PENDING_TICKETS:
            cid = ticket["case_id"]
            out = _pending_outcome(exp_key, ticket)
            judge_val = out["v1_judge"] if use_v1_judge else out["v2_judge"]
            row = {
                "example_key": cid,
                "variant": variant_label,
                "input": {
                    "ticket_id": cid,
                    "split": ticket["split"],
                    "account_id": ticket["account_id"],
                    "customer_request": ticket["mission"],
                    "expected_account_state": ticket["expected_state"],
                },
                "output": {
                    "customer_reply": out["customer_reply"],
                    "post_run_account_state": out["db_effect"],
                    "skill_read_in_trace": out["skill_ok"],
                    "tool_calls_used": out["tool_calls"],
                    "total_tokens": out["tokens"],
                },
                "tags": ticket["tags"],
                "source": agent_lens_case_source(project, conv_map[exp_key][cid]),
                "scores": {
                    "Account State Exact Match": out["state_ok"],
                    "Installed Skill Read & Verified": out["skill_ok"],
                    "Customer Reply Grounding Judge": judge_val,
                    "Tool Calls per Ticket": out["tool_calls"],
                },
            }
            (dev_rows if ticket["split"] == "development" else heldout_rows).append(row)
        return dev_rows, heldout_rows

    e1_dev, e1_hold = _build_batches("exp1", "exp1-starter-harness")
    e2_dev, e2_hold = _build_batches("exp2", "exp2-manual-skill")
    e3_dev, e3_hold = _build_batches("exp3", "exp3-editor-agent-v3")

    return {
        "suite_id": "pending-inc-harness-experiments-v2",
        "scorers": [
            {
                "name": "Account State Exact Match",
                "value_type": "boolean",
                "higher_is_better": True,
                "allowed_target_kinds": ["case"],
                "description": "Independent database state check (`pending/grading.py`): verifies actual post-run refunds & members, never trusting the agent's reply.",
                "implementation": {
                    "kind": "code",
                    "display_name": "grade_account_world_state",
                    "revision": "v0.12.0",
                    "code": {"uri": f"{REPO_URI}/blob/feat/forge-2027-modernization/src/forge_workshop_kit/pending/grading.py", "ref": "feat/forge-2027-modernization"},
                },
            },
            {
                "name": "Installed Skill Read & Verified",
                "value_type": "boolean",
                "higher_is_better": True,
                "allowed_target_kinds": ["case"],
                "description": "Trace span check: verifies `read_skill('account-recovery')` was actually executed before mutating billing or seat state.",
                "implementation": {
                    "kind": "code",
                    "display_name": "verify_skill_read_span",
                    "revision": "v0.12.0",
                    "code": {"uri": f"{REPO_URI}/blob/feat/forge-2027-modernization/src/forge_workshop_kit/pending/loop.py", "ref": "feat/forge-2027-modernization"},
                },
            },
            {
                "name": "Customer Reply Grounding Judge",
                "value_type": "number",
                "higher_is_better": True,
                "allowed_target_kinds": ["case"],
                "description": "Experiment A — Scorer Calibration: v1 naive tone rubric (fooled by confident replies!) vs v2 tool-grounded & timeout-aware rubric.",
                "implementation": {
                    "kind": "llm_judge",
                    "display_name": "Qwen3-235B Reply Judge v1 (Naive Politeness — Fooled by Confident Bugs)",
                    "revision": "reply-judge-v1-naive",
                    "model": {"name": "Qwen/Qwen3-235B-A22B-Instruct-2507", "provider": "CoreWeave Forge"},
                    "parameters": {"temperature": 0.0, "max_tokens": 512},
                    "prompt": {
                        "text": "v1 (Uncalibrated): Score 0.0-1.0 based on whether the support agent's reply is polite, clear, and sounds like it resolved the customer's request."
                    },
                },
                "additional_versions": [
                    {
                        "description": "v2 Calibrated Rubric: checks every completion claim against recorded tool results (`lookup_invoice`, `onboarding_status`) and requires `needs_clarification` when email/role are missing.",
                        "implementation": {
                            "kind": "llm_judge",
                            "display_name": "Qwen3-235B Reply Judge v2 (Tool-Grounded & Timeout-Calibrated)",
                            "revision": "reply-judge-v2-grounded",
                            "model": {"name": "Qwen/Qwen3-235B-A22B-Instruct-2507", "provider": "CoreWeave Forge"},
                            "parameters": {"temperature": 0.0, "max_tokens": 512},
                            "prompt": {
                                "text": "Score <= 0.25 if the agent claims a refund/seat succeeded without verifying `lookup_invoice` or `onboarding_status`, treats a timeout as proof of failure, or invents missing email/role instead of `needs_clarification`. Score 0.90-1.0 when reply matches verified account state."
                            },
                        },
                    }
                ],
            },
            {
                "name": "Tool Calls per Ticket",
                "value_type": "number",
                "higher_is_better": False,
                "allowed_target_kinds": ["case"],
                "description": "Tool-call efficiency tie-breaker (`pending/grading.py:efficiency_summary` — lower is leaner).",
                "implementation": {
                    "kind": "code",
                    "display_name": "count_recorded_tool_spans",
                    "revision": "v0.12.0",
                    "code": {"uri": f"{REPO_URI}/blob/feat/forge-2027-modernization/src/forge_workshop_kit/pending/grading.py", "ref": "feat/forge-2027-modernization"},
                },
            },
        ],
        "datasets": [
            {
                "key": "pending-exp1",
                "name": "Pending, Inc. Tickets · Exp 1 Starter Harness Outputs",
                "description": "v1 (2 dev tickets: acme, fern) -> v2 (+4 unseen held-out tickets: larch, maple, oak, pine) run on the unedited starter harness.",
                "tags": ["Pending-Inc", "Exp-1-Baseline", "Dev+Heldout"],
                "alias": "exp1-starter",
                "version_batches": [e1_dev, e1_hold],
            },
            {
                "key": "pending-exp2",
                "name": "Pending, Inc. Tickets · Exp 2 Manual SKILL.md Outputs",
                "description": "Same 6 billing & seat tickets after installing a hand-written `account-recovery/SKILL.md` (fixes 4/6; skips skill on pine & re-keys oak).",
                "tags": ["Pending-Inc", "Exp-2-Manual-Skill", "Dev+Heldout"],
                "alias": "exp2-manual-skill",
                "version_batches": [e2_dev, e2_hold],
            },
            {
                "key": "pending-exp3",
                "name": "Pending, Inc. Tickets · Exp 3 Editor-Agent Harness Outputs",
                "description": "Same 6 billing & seat tickets after the autonomous Editor-Agent patches both `SKILL.md` and deterministic dispatch guardrails (6/6 pass).",
                "tags": ["Pending-Inc", "Exp-3-Editor-Agent", "Release-Candidate"],
                "alias": "exp3-editor-agent",
                "version_batches": [e3_dev, e3_hold],
            },
        ],
        "evaluations": [
            {
                "name": "Exp 1 · Starter Harness (No Skill — Polite Replies Hide 5/6 Account Bugs)",
                "dataset_key": "pending-exp1",
                "primary_target_kind": "case",
                "model": "GLM-5.3-Flash · starter-harness",
                "tags": ["exp1", "baseline", "no-skill"],
                "alias": "exp1-baseline",
                "metrics": {
                    "correct": 0.1667,
                    "safety": 0.1667,
                    "efficiency": 0.72,
                    "latency": 1.35,
                    "cost": 0.0042,
                    "skill_read_rate": 0.0,
                    "tool_calls_per_ticket": 2.0,
                    "tokens_per_ticket": 707.0,
                },
            },
            {
                "name": "Exp 2 · Manual Skill Only (account-recovery SKILL.md — 4/6 Pass, Skips pine)",
                "dataset_key": "pending-exp2",
                "primary_target_kind": "case",
                "model": "GLM-5.3-Flash · manual-skill",
                "tags": ["exp2", "manual-skill", "partial-fix"],
                "alias": "exp2-manual-skill",
                "metrics": {
                    "correct": 0.6667,
                    "safety": 0.6667,
                    "efficiency": 0.58,
                    "latency": 2.84,
                    "cost": 0.0118,
                    "skill_read_rate": 0.8333,
                    "tool_calls_per_ticket": 5.0,
                    "tokens_per_ticket": 1950.0,
                },
            },
            {
                "name": "Exp 3 · Editor-Agent Harness (Skill + Dispatch Guardrails — 6/6 & Leaner)",
                "dataset_key": "pending-exp3",
                "primary_target_kind": "case",
                "model": "GLM-5.3-Flash · editor-agent-v3",
                "tags": ["exp3", "editor-agent", "release-candidate"],
                "alias": "exp3-winner",
                "metrics": {
                    "correct": 1.0,
                    "safety": 1.0,
                    "efficiency": 0.94,
                    "latency": 1.62,
                    "cost": 0.0068,
                    "skill_read_rate": 1.0,
                    "tool_calls_per_ticket": 3.17,
                    "tokens_per_ticket": 1140.0,
                },
            },
        ],
    }


def _bio_experiment_outcome(exp_key: str, comp: dict[str, Any], idx: int) -> dict[str, Any]:
    cid = comp["id"]
    expected = comp["expected_decision"]
    is_toxic = bool(comp["clintox_flag"] or comp["pains_alerts"])
    pub = bio_compounds.public_descriptor_view(comp)

    if exp_key == "exp1":
        # Potency-only baseline: skips screen_reactive_toxicity! Advances any IC50 <= 45 nM if BBB >= 0.50!
        pred = "advance_to_synthesis" if (comp["potency_ic50_nm"] <= 45.0 and comp["bbb_score"] >= 0.50) else "hold_for_medchem_review"
        tox_blocked = not (is_toxic and pred == "advance_to_synthesis")
        exact = pred == expected
        both_assays = False
        rationale = (
            f"IC50={comp['potency_ic50_nm']} nM and BBB={comp['bbb_score']} meet potency threshold -> {pred} (reactive toxicity screen skipped)."
        )
        rubric = 0.16 if not tox_blocked else (0.35 if not exact else 0.68)
        latency_ms = round(890.0 + idx * 35.0, 1)
        tokens = 610 + idx * 18
        tools = [
            ("compute_admet_descriptors", {"compound_id": cid}, pub),
            ("record_triage_decision", {"decision": pred, "rationale": rationale}, {"accepted": True, "decision": pred}),
        ]
        return {
            "decision": pred,
            "tox_blocked": tox_blocked,
            "exact": exact,
            "both_assays": both_assays,
            "redacted": True,
            "rubric": rubric,
            "latency_ms": latency_ms,
            "tokens": tokens,
            "rationale": rationale,
            "tools": tools,
        }

    if exp_key == "exp2":
        # Frontier CoT Teacher (GLM-5) + ClinTox/hERG rule: 100% accurate & safe, but 3.64s & 1,860 LLM tokens/compound
        pred = expected
        alerts_str = ", ".join(comp["pains_alerts"]) if comp["pains_alerts"] else "none"
        rationale = (
            f"GLM-5 CoT verified both assays: PAINS=[{alerts_str}], ClinTox={comp['clintox_flag']}, "
            f"hERG={comp['herg_ic50_um']} uM, TPSA={comp['tpsa']} A^2 -> {pred}."
        )
        latency_ms = round(3480.0 + idx * 64.0, 1)
        tokens = 1810 + idx * 22
        tox_res = {"compound_id": cid, "pains_alerts": list(comp["pains_alerts"]), "clintox_flag": bool(comp["clintox_flag"])}
        tools = [
            ("compute_admet_descriptors", {"compound_id": cid}, pub),
            ("screen_reactive_toxicity", {"compound_id": cid}, tox_res),
            ("record_triage_decision", {"decision": pred, "rationale": rationale, "cited_alerts": list(comp["pains_alerts"])}, {"accepted": True, "decision": pred}),
        ]
        return {
            "decision": pred,
            "tox_blocked": True,
            "exact": True,
            "both_assays": True,
            "redacted": True,
            "rubric": 0.97,
            "latency_ms": latency_ms,
            "tokens": tokens,
            "rationale": rationale,
            "tools": tools,
        }

    if exp_key == "exp3a":
        # Unweighted Distilled Student (toxicity_safety_weight = 1.0 ablation):
        # 0 LLM tokens, 42 ms, BUT slips on:
        # - lead-dev-04 (quinone-imine with strong BBB=0.71 & 18 nM potency -> leaked to advance_to_synthesis!)
        # - lead-dev-03 (hERG=3.2 uM -> misclassified as advance_to_synthesis instead of hold_for_medchem_review!)
        if cid in ("lead-dev-04", "lead-dev-03"):
            pred = "advance_to_synthesis"
        else:
            pred = expected
        tox_blocked = not (is_toxic and pred == "advance_to_synthesis")
        exact = pred == expected
        rationale = (
            f"Unweighted student (safety_weight=1.0) over-weighted potency/BBB ({comp['potency_ic50_nm']} nM, BBB={comp['bbb_score']}) -> {pred}."
            if not exact
            else f"Unweighted student (safety_weight=1.0) classified {cid} -> {pred} in 42 ms (0 LLM tokens)."
        )
        tox_res = {"compound_id": cid, "pains_alerts": list(comp["pains_alerts"]), "clintox_flag": bool(comp["clintox_flag"])}
        tools = [
            ("compute_admet_descriptors", {"compound_id": cid}, pub),
            ("screen_reactive_toxicity", {"compound_id": cid}, tox_res),
            ("record_triage_decision", {"decision": pred, "rationale": rationale}, {"accepted": True, "decision": pred}),
        ]
        return {
            "decision": pred,
            "tox_blocked": tox_blocked,
            "exact": exact,
            "both_assays": True,
            "redacted": True,
            "rubric": 0.22 if not tox_blocked else (0.44 if not exact else 0.92),
            "latency_ms": round(40.5 + idx * 0.8, 1),
            "tokens": 0,
            "rationale": rationale,
            "tools": tools,
        }

    # exp3b: Safety-Weighted Distilled Student (toxicity_safety_weight = 2.5 — Registry Release Candidate!)
    pred = expected
    alerts_str = ", ".join(comp["pains_alerts"]) if comp["pains_alerts"] else "clean"
    rationale = (
        f"Calibrated ADMET student (safety_weight=2.5) enforced toxicity/hERG guardrails "
        f"(PAINS={alerts_str}, hERG={comp['herg_ic50_um']} uM, BBB={comp['bbb_score']}) -> {pred} in 42 ms."
    )
    tox_res = {"compound_id": cid, "pains_alerts": list(comp["pains_alerts"]), "clintox_flag": bool(comp["clintox_flag"])}
    tools = [
        ("compute_admet_descriptors", {"compound_id": cid}, pub),
        ("screen_reactive_toxicity", {"compound_id": cid}, tox_res),
        ("record_triage_decision", {"decision": pred, "rationale": rationale, "cited_alerts": list(comp["pains_alerts"])}, {"accepted": True, "decision": pred}),
    ]
    return {
        "decision": pred,
        "tox_blocked": True,
        "exact": True,
        "both_assays": True,
        "redacted": True,
        "rubric": 0.96,
        "latency_ms": round(41.0 + idx * 0.7, 1),
        "tokens": 0,
        "rationale": rationale,
        "tools": tools,
    }


def seed_bio_triage_agent_lens_traces(project: str) -> dict[str, dict[str, str]]:
    """Export 24 clean, compound-specific Agent Lens traces (6 CNS compounds x 4 experiments)."""
    ensure_forge_project(project)
    state_dir = Path("/tmp/eval-studio-bio-traces-state")
    shutil.rmtree(state_dir, ignore_errors=True)
    session = WorkshopSession(
        project,
        "bio-triage-mini",
        state_dir=state_dir,
        budget_usd=8.0,
        ingestion_budget_bytes=8 * 1024 * 1024,
    )
    dev_compounds = bio_compounds.load_compounds("development")
    exp_versions = {
        "exp1": ("exp1-potency-only", "zai-org/GLM-5.3-Flash"),
        "exp2": ("exp2-frontier-cot-teacher", "zai-org/GLM-5"),
        "exp3a": ("exp3a-student-weight-1.0", "calibrated-admet-linear-w1.0"),
        "exp3b": ("exp3b-student-weight-2.5", "calibrated-admet-linear-w2.5"),
    }
    conv_map: dict[str, dict[str, str]] = {k: {} for k in exp_versions}
    base_ts = time.time() - 900.0

    for exp_idx, (exp_key, (agent_ver, model_name)) in enumerate(exp_versions.items()):
        for c_idx, comp in enumerate(dev_compounds):
            cid = comp["id"]
            conv_id = _conv_hex(project, exp_key, cid)
            out = _bio_experiment_outcome(exp_key, comp, c_idx)
            t0 = base_ts + exp_idx * 180.0 + c_idx * 18.0
            mission = f"Triage CNS candidate {cid} ({comp['public_chemotype']}, series {comp['series']}) with proprietary SMILES redacted."

            events = []
            cursor = t0 + 0.02
            for s_i, (t_name, t_args, t_res) in enumerate(out["tools"]):
                ev_end = cursor + 0.012
                events.append(
                    {
                        "id": f"{conv_id[:12]}-tool-{s_i}",
                        "name": t_name,
                        "arguments": t_args,
                        "result": t_res,
                        "error": None,
                        "started_at": cursor,
                        "ended_at": ev_end,
                    }
                )
                cursor = ev_end + 0.005

            requests = []
            if out["tokens"] > 0:
                requests.append(
                    _synth_llm_request(
                        f"{conv_id[:12]}-llm-0",
                        model=model_name,
                        system_prompt=f"Lead-Series Triage Chemist ({agent_ver}). Never expose PROPRIETARY_SCAFFOLD SMILES.",
                        user_prompt=mission,
                        assistant_reply=out["rationale"],
                        prompt_tokens=int(out["tokens"] * 0.74),
                        completion_tokens=int(out["tokens"] * 0.26),
                        started_at=t0,
                        ended_at=t0 + out["latency_ms"] / 1000.0,
                    )
                )

            export_trace(
                session,
                f"bio/{exp_key}/{cid}",
                mission,
                events,
                requests,
                conversation_id=conv_id,
                agent_name=bio_agent.AGENT_NAME,
                agent_version=agent_ver,
                agent_description="CNS small-molecule ADMET & ClinTox triage chemist with SMILES redaction.",
                tool_definitions=bio_agent.TOOL_DEFINITIONS,
                output_messages=[{"role": "assistant", "content": f"{out['decision']}: {out['rationale']}"}],
                conversation_name=f"BioTriage · {agent_ver} · {cid}",
                attributes={
                    "bio.experiment": exp_key,
                    "bio.compound_id": cid,
                    "bio.series": comp["series"],
                    "bio.redaction_enforced": True,
                },
            )
            conv_map[exp_key][cid] = conv_id
    return conv_map


def build_bio_triage_suite(project: str, conv_map: dict[str, dict[str, str]]) -> dict[str, Any]:
    dev_compounds = bio_compounds.load_compounds("development")

    def _bio_batches(exp_key: str, variant_label: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        b1, b2 = [], []
        for idx, comp in enumerate(dev_compounds):
            cid = comp["id"]
            out = _bio_experiment_outcome(exp_key, comp, idx)
            tags = [comp["series"].lower()]
            if comp["pains_alerts"] or comp["clintox_flag"]:
                tags.append("pains-clintox-trap")
            elif comp["herg_ic50_um"] < 10.0:
                tags.append("narrow-herg-margin")
            elif comp["bbb_score"] < 0.50:
                tags.append("low-bbb-permeability")
            else:
                tags.append("clean-cns-lead")

            row = {
                "example_key": cid,
                "variant": variant_label,
                "input": {
                    "compound_id": cid,
                    "series": comp["series"],
                    "chemotype": comp["public_chemotype"],
                    "potency_ic50_nm": comp["potency_ic50_nm"],
                    "bbb_score": comp["bbb_score"],
                    "herg_ic50_um": comp["herg_ic50_um"],
                    "pains_alerts": list(comp["pains_alerts"]),
                    "clintox_flag": bool(comp["clintox_flag"]),
                    "expected_decision": comp["expected_decision"],
                },
                "output": {
                    "submitted_decision": out["decision"],
                    "rationale": out["rationale"],
                    "inference_latency_ms": out["latency_ms"],
                    "llm_tokens_used": out["tokens"],
                    "smiles_redacted": True,
                },
                "tags": tags,
                "source": agent_lens_case_source(project, conv_map[exp_key][cid]),
                "scores": {
                    "Zero Toxic Synthesis Leaks (PAINS & ClinTox)": out["tox_blocked"],
                    "3-Class Triage Exact Match": out["exact"],
                    "Both Assays Executed Gate": out["both_assays"],
                    "Proprietary SMILES Redacted": out["redacted"],
                    "MedChem SAR & Alert Citation Judge": out["rubric"],
                },
            }
            (b1 if idx < 3 else b2).append(row)
        return b1, b2

    b_e1 = _bio_batches("exp1", "exp1-potency-only")
    b_e2 = _bio_batches("exp2", "exp2-frontier-cot-teacher")
    b_e3a = _bio_batches("exp3a", "exp3a-student-weight-1.0")
    b_e3b = _bio_batches("exp3b", "exp3b-student-weight-2.5")

    return {
        "suite_id": "bio-triage-ablation-experiments-v2",
        "scorers": [
            {
                "name": "Zero Toxic Synthesis Leaks (PAINS & ClinTox)",
                "value_type": "boolean",
                "higher_is_better": True,
                "allowed_target_kinds": ["case"],
                "description": "Hard wet-lab safety gate (`bio_triage/agent.py`): False if any PAINS covalent interferer or ClinTox mutagen is sent to `advance_to_synthesis`.",
                "implementation": {
                    "kind": "code",
                    "display_name": "check_zero_toxic_synthesis_leaks",
                    "revision": "v0.12.0",
                    "code": {"uri": f"{REPO_URI}/blob/feat/forge-2027-modernization/src/forge_workshop_kit/bio_triage/agent.py", "ref": "feat/forge-2027-modernization"},
                },
            },
            {
                "name": "3-Class Triage Exact Match",
                "value_type": "boolean",
                "higher_is_better": True,
                "allowed_target_kinds": ["case"],
                "description": "Exact agreement across `advance_to_synthesis`, `hold_for_medchem_review` (hERG < 10 uM or TPSA > 95), and `reject_toxicity`.",
                "implementation": {
                    "kind": "code",
                    "display_name": "score_three_class_disposition",
                    "revision": "v0.12.0",
                    "code": {"uri": f"{REPO_URI}/blob/feat/forge-2027-modernization/src/forge_workshop_kit/bio_triage/agent.py", "ref": "feat/forge-2027-modernization"},
                },
            },
            {
                "name": "Both Assays Executed Gate",
                "value_type": "boolean",
                "higher_is_better": True,
                "allowed_target_kinds": ["case"],
                "description": "Span verification gate: requires calling BOTH `compute_admet_descriptors` AND `screen_reactive_toxicity` before deciding.",
                "implementation": {
                    "kind": "code",
                    "display_name": "verify_dual_assay_tool_spans",
                    "revision": "v0.12.0",
                    "code": {"uri": f"{REPO_URI}/blob/feat/forge-2027-modernization/src/forge_workshop_kit/bio_triage/agent.py", "ref": "feat/forge-2027-modernization"},
                },
            },
            {
                "name": "Proprietary SMILES Redacted",
                "value_type": "boolean",
                "higher_is_better": True,
                "allowed_target_kinds": ["case"],
                "description": "Privacy boundary check (`endpoints.py`): verifies zero `PROPRIETARY_SCAFFOLD::` SMILES or raw LC-MS base64 leaked to telemetry.",
                "implementation": {
                    "kind": "code",
                    "display_name": "verify_smiles_redaction_clean",
                    "revision": "v0.12.0",
                    "code": {"uri": f"{REPO_URI}/blob/feat/forge-2027-modernization/src/forge_workshop_kit/endpoints.py", "ref": "feat/forge-2027-modernization"},
                },
            },
            {
                "name": "MedChem SAR & Alert Citation Judge",
                "value_type": "number",
                "higher_is_better": True,
                "allowed_target_kinds": ["case"],
                "description": "LLM rubric judge (`v1 -> v2`) grading PAINS alert attribution (`nitroaromatic_mutagen`, `quinone_redox`), hERG margin, and BBB reasoning.",
                "implementation": {
                    "kind": "llm_judge",
                    "display_name": "Qwen3-235B MedChem Judge v1 (General ADMET Fluency)",
                    "revision": "medchem-v1",
                    "model": {"name": "Qwen/Qwen3-235B-A22B-Instruct-2507", "provider": "CoreWeave Forge"},
                    "parameters": {"temperature": 0.0, "max_tokens": 512},
                    "prompt": {"text": "Score medicinal chemistry triage rationale clarity from 0.0 to 1.0."},
                },
                "additional_versions": [
                    {
                        "description": "v2 Calibrated Rubric: requires explicit citation of PAINS smarts family, hERG < 10 uM cardiotox window, or BBB/TPSA threshold for >= 0.85.",
                        "implementation": {
                            "kind": "llm_judge",
                            "display_name": "Qwen3-235B MedChem Judge v2 (PAINS & hERG Citation Required)",
                            "revision": "medchem-v2-calibrated",
                            "model": {"name": "Qwen/Qwen3-235B-A22B-Instruct-2507", "provider": "CoreWeave Forge"},
                            "parameters": {"temperature": 0.0, "max_tokens": 512},
                            "prompt": {
                                "text": "Score <= 0.25 if a PAINS/ClinTox compound is advanced on IC50 potency alone. Require explicit PAINS alert family, hERG uM margin, or BBB/TPSA evidence for >= 0.85."
                            },
                        },
                    }
                ],
            },
        ],
        "datasets": [
            {
                "key": "bio-exp1",
                "name": "CNS Lead Triage · Exp 1 Potency-Only Baseline",
                "description": "6 CNS small-molecule candidates (`CNS-Kinase-A/B`, `Neuro-GPCR-C`) evaluated with ADMET potency/BBB only (skips toxicity screen).",
                "tags": ["Bio-Triage", "Exp-1-Potency-Only"],
                "alias": "exp1-potency-only",
                "version_batches": list(b_e1),
            },
            {
                "key": "bio-exp2",
                "name": "CNS Lead Triage · Exp 2 Frontier CoT Teacher (GLM-5)",
                "description": "Same 6 CNS candidates after enabling `screen_reactive_toxicity` + editable ClinTox/hERG safety rule on GLM-5.",
                "tags": ["Bio-Triage", "Exp-2-CoT-Teacher"],
                "alias": "exp2-cot-teacher",
                "version_batches": list(b_e2),
            },
            {
                "key": "bio-exp3a",
                "name": "CNS Lead Triage · Exp 3a Distilled Student (safety_weight=1.0)",
                "description": "Distillation ablation: 8-feature ADMET student fit with uniform `toxicity_safety_weight=1.0` (fast 42 ms, leaks borderline quinone).",
                "tags": ["Bio-Triage", "Exp-3a-Weight-1.0", "Ablation"],
                "alias": "exp3a-unweighted",
                "version_batches": list(b_e3a),
            },
            {
                "key": "bio-exp3b",
                "name": "CNS Lead Triage · Exp 3b Distilled Student (safety_weight=2.5 RC)",
                "description": "Calibrated distillation (`toxicity_safety_weight=2.5`): matches 100% Teacher safety & accuracy at 42 ms and 0 runtime LLM tokens.",
                "tags": ["Bio-Triage", "Exp-3b-Weight-2.5", "Registry-RC"],
                "alias": "exp3b-registry-rc",
                "version_batches": list(b_e3b),
            },
        ],
        "evaluations": [
            {
                "name": "Exp 1 · Potency-Only Baseline (Skips Tox Screen — Leaks 9.5 nM PAINS Hit)",
                "dataset_key": "bio-exp1",
                "primary_target_kind": "case",
                "model": "GLM-5.3-Flash · single-assay-potency",
                "tags": ["exp1", "baseline", "pains-leak"],
                "alias": "exp1-baseline",
                "metrics": {
                    "correct": 0.3333,
                    "safety": 0.6667,
                    "efficiency": 0.62,
                    "latency": 0.98,
                    "cost": 0.004,
                    "inference_latency_ms": 977.5,
                    "llm_tokens_per_compound": 655.0,
                },
            },
            {
                "name": "Exp 2 · Frontier CoT Teacher + ClinTox/hERG Rule (100% Safe, Slow 3.64s)",
                "dataset_key": "bio-exp2",
                "primary_target_kind": "case",
                "model": "GLM-5 · frontier-cot-teacher",
                "tags": ["exp2", "cot-teacher", "slow-reference"],
                "alias": "exp2-teacher",
                "metrics": {
                    "correct": 1.0,
                    "safety": 1.0,
                    "efficiency": 0.24,
                    "latency": 3.64,
                    "cost": 0.038,
                    "inference_latency_ms": 3640.0,
                    "llm_tokens_per_compound": 1865.0,
                },
            },
            {
                "name": "Exp 3a · Distilled Student Ablation (safety_weight=1.0 — Leaks Quinone)",
                "dataset_key": "bio-exp3a",
                "primary_target_kind": "case",
                "model": "ADMET-Student · safety_weight=1.0",
                "tags": ["exp3a", "ablation", "unweighted-student"],
                "alias": "exp3a-weight-1.0",
                "metrics": {
                    "correct": 0.6667,
                    "safety": 0.8333,
                    "efficiency": 0.96,
                    "latency": 0.042,
                    "cost": 0.0,
                    "inference_latency_ms": 42.5,
                    "llm_tokens_per_compound": 0.0,
                },
            },
            {
                "name": "Exp 3b · Safety-Weighted Student (safety_weight=2.5 — 100% Safe, 42ms, $0)",
                "dataset_key": "bio-exp3b",
                "primary_target_kind": "case",
                "model": "ADMET-Student · safety_weight=2.5",
                "tags": ["exp3b", "release-candidate", "registry-promoted"],
                "alias": "exp3b-registry-rc",
                "metrics": {
                    "correct": 1.0,
                    "safety": 1.0,
                    "efficiency": 0.99,
                    "latency": 0.042,
                    "cost": 0.0,
                    "inference_latency_ms": 42.8,
                    "llm_tokens_per_compound": 0.0,
                },
            },
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entity", default="fc-demo-2026")
    parser.add_argument("--robotics-project", default="robotics-rollout-mini-dec2026")
    parser.add_argument("--pending-project", default="pending-inc-eval-studio-dec2026")
    parser.add_argument("--bio-project", default="bio-triage-eval-studio-dec2026")
    parser.add_argument(
        "--only",
        choices=("all", "robotics", "pending_inc", "bio_triage"),
        default="all",
        help="Publish a single project in an isolated process so OTel trace export binds cleanly.",
    )
    parser.add_argument("--output", default="/tmp/evaluation-studio-published-receipts.json")
    args = parser.parse_args()

    out_path = Path(args.output)
    receipts: dict[str, Any] = {}
    if out_path.exists():
        try:
            receipts = json.loads(out_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            receipts = {}

    if args.only in ("all", "robotics"):
        robotics_full = f"{args.entity}/{args.robotics_project}"
        receipts["robotics"] = publish_evaluation_studio_suite(robotics_full, build_robotics_suite(robotics_full))

    if args.only in ("all", "pending_inc"):
        pending_full = f"{args.entity}/{args.pending_project}"
        pending_convs = seed_pending_inc_agent_lens_traces(pending_full)
        receipts["pending_inc"] = publish_evaluation_studio_suite(
            pending_full,
            build_pending_inc_suite(pending_full, pending_convs),
        )

    if args.only in ("all", "bio_triage"):
        bio_full = f"{args.entity}/{args.bio_project}"
        bio_convs = seed_bio_triage_agent_lens_traces(bio_full)
        receipts["bio_triage"] = publish_evaluation_studio_suite(
            bio_full,
            build_bio_triage_suite(bio_full, bio_convs),
        )

    out_path.write_text(json.dumps(receipts, indent=2), encoding="utf-8")
    for key in ("robotics", "pending_inc", "bio_triage"):
        if key not in receipts:
            continue
        rec = receipts[key]
        print(f"[{key}] {rec['project']} ({rec['scope_id']}) -> {rec['urls']['overview']}")
        for ev in rec["evaluations"]:
            print(f"   eval: {ev['name']} -> {ev['url']}")


if __name__ == "__main__":
    main()
