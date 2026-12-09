"""Record the continuous 1080p Forge 2027 Full Product & Industry Walkthrough Video.

Walks continuously across:
1. Public Workshop Hub, 90-Minute Mini Labs, and Sales/Product/Marketing Field Script
2. Enterprise Agent Ops (Pending, Inc. · Live Evaluation Studio Overview & 3-Way Compare)
3. Regulated Discovery (Bio-ML MoleculeNet · Live 3-Way Compare + 1.5 KB Compute Compass)
4. Embodied Physical AI (6-DOF Robotics · Live 3-Way Compare + 20 Hz X-Z Trajectory Explorer)
5. Systematic Quant Autoresearch (Quant Alpha · Live 3-Way Compare + Agent Lens + Regime Compass & PROJECT_CONTEXT.md)
6. Zero-Cookie Public Forge Report for Executive & Async Follow-Up
"""

from __future__ import annotations

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import netrc
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
from typing import Any
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from playwright.sync_api import sync_playwright as _orig_sync_playwright  # noqa: E402
from record_evaluation_studio import EvaluationStudioRecorder, attach_forge_routes, wt_record  # noqa: E402

SLEEK_WALKTHROUGH_STYLE = """
(() => {
  const inject = () => {
    if (document.getElementById('__fwk-tour-style')) return;
    const s = document.createElement('style');
    s.id = '__fwk-tour-style';
    s.textContent = `
      #__wt-caption {
        font-size: 15.5px !important;
        line-height: 1.38 !important;
        padding: 10px 18px !important;
        max-width: 1220px !important;
        bottom: 16px !important;
        border-radius: 10px !important;
      }
      #onetrust-consent-sdk,
      #onetrust-banner-sdk,
      .onetrust-pc-dark-filter {
        display: none !important;
      }
    `;
    (document.head || document.documentElement).appendChild(s);
  };
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', inject, { once: true });
  } else {
    inject();
  }
})();
"""


class _SiteHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        if path.startswith("/forge-workshop-kit/"):
            path = "/" + path[len("/forge-workshop-kit/") :]
        elif path == "/forge-workshop-kit":
            path = "/"
        return super().translate_path(path)

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _fmt_vtt_ts(seconds: float) -> str:
    ms = int(round(max(0.0, seconds) * 1000))
    hh, rem = divmod(ms, 3_600_000)
    mm, rem = divmod(rem, 60_000)
    ss, mmm = divmod(rem, 1000)
    return f"{hh:02d}:{mm:02d}:{ss:02d}.{mmm:03d}"


def _fmt_srt_ts(seconds: float) -> str:
    return _fmt_vtt_ts(seconds).replace(".", ",")


class TimedWalkthroughRecorder(EvaluationStudioRecorder):
    """Records exact caption cue timestamps alongside video frames for .vtt and .srt export."""

    def __init__(self, spec: dict[str, Any], out: Path, api_key: str, spec_dir: Path | None = None) -> None:
        super().__init__(spec, out, api_key=api_key, spec_dir=spec_dir)
        self.caption_log: list[tuple[float, str]] = []

    def init_script(self) -> str:
        return str(super().init_script()) + "\n" + SLEEK_WALKTHROUGH_STYLE

    def set_caption(self, page: Any, text: str | None, position: str | None = None, tone: str | None = None) -> None:
        if text and text != self.caption:
            now = float(self.tabs.elapsed() if self.tabs else time.monotonic() - self.t0)
            self.caption_log.append((max(0.0, now), text))
        super().set_caption(page, text, position, tone)


def build_walkthrough_spec(base_url: str) -> dict[str, Any]:
    pending_compare = (
        "https://forge.coreweave.com/evaluation-studio/fc-demo-2026/pending-saas-studio-v2/evaluations/"
        "01a25977-0974-7c46-a7d4-86b58308e7de?compare=%5B%2201a25977-055d-7556-a562-d5f0328a2b44%22%2C"
        "%2201a25977-0148-7af8-b0d7-96275ff26fa3%22%5D"
    )
    bio_compare = (
        "https://forge.coreweave.com/evaluation-studio/fc-demo-2026/bio-moleculenet-studio-v2/evaluations/"
        "01a25977-03a6-76fa-8bbf-025b91ba717f?compare=%5B%2201a25976-ff85-7986-be92-c190739a75d9%22%2C"
        "%2201a25976-fb6c-7723-821b-1ec60375f4e6%22%5D"
    )
    robo_compare = (
        "https://forge.coreweave.com/evaluation-studio/fc-demo-2026/robotics-rollout-mini-dec2026/evaluations/"
        "01a258ea-be11-73e2-94a3-7ae22f8969ab?compare=%5B%2201a258ea-ba57-7097-8f12-ddee9469ae29%22%2C"
        "%2201a258ea-b6cb-7d50-b7f9-f130063a4499%22%5D"
    )
    quant_compare = (
        "https://forge.coreweave.com/evaluation-studio/fc-demo-2026/quant-alpha-studio-v1/evaluations/"
        "01a25a08-f6f1-7e75-91d0-5a83c8dcfe19?compare=%5B%2201a25a08-f246-7cae-b72d-5d43f6d8ab6e%22%2C"
        "%2201a25a08-edde-7a0b-83c7-a48723b1b81f%22%5D"
    )
    quant_report = (
        "https://forge.coreweave.com/wandb/fc-demo-2026/quant-alpha-studio-v1/reports/"
        "Systematic-signal-autoresearch-%C2%B7-55-minute-mini-workshop:-e13485f4--VmlldzoxODQyNTMwMQ=="
    )

    return {
        "url": f"{base_url}/",
        "viewport": {"width": 1920, "height": 1080},
        "accent": "#237a6c",
        "ink": "#163c43",
        "steps": [
            # Chapter 1: Public Hub, Mini Workshops, and Field Playbook
            {
                "chapter": "01 · Public Hub, 90-Minute Mini Labs, and Coding-Agent Plugin",
                "tag": "01 · PUBLIC HUB & PLUGIN",
                "caption": "WHEN: First 60s of discovery or DevRel talks · WHERE: ash0ts.github.io/forge-workshop-kit/ (7 full workshops + 4 90m mini labs)",
                "ms": 3000,
            },
            {
                "still": "01-public-workshop-hub",
                "caption": "HOW: One hub links the 2027 Field Walkthrough, Sales/Product/Marketing Script, No-Code UI Tour, and Server-Side Explorers",
                "ms": 2600,
            },
            {
                "scroll": "#mini-workshops",
                "caption": "WHY: Busy customer teams need 90-minute vertical labs (~5m live compute) across SaaS, Bio-ML, 6-DOF Robotics, and Quant Alpha",
                "ms": 3400,
            },
            {
                "goto": f"{base_url}/packet/docs/sales-product-marketing-script.html",
                "arrival_caption": "IMPLEMENTATION & GTM: Field Playbook routes every persona (5m exec demo, 25m PM browser track, 90m mini lab, or 5m MCP plugin)",
                "ms": 3200,
            },
            {
                "still": "02-gtm-field-script",
                "caption": "WOW: Drop-in skills/forge-agent-loop + PROJECT_CONTEXT.md cuts trace wire bytes 150x-185x and blocks duplicate failed sweeps",
                "ms": 2600,
            },

            # Chapter 2: Enterprise Agent Ops (Pending, Inc.)
            {
                "chapter": "02 · Enterprise Agent Ops: Pending, Inc. Billing & Refund Harness",
                "tag": "02 · SAAS AGENT OPS",
            },
            {
                "goto": "https://forge.coreweave.com/evaluation-studio/fc-demo-2026/pending-saas-studio-v2/overview",
                "ready": "h1",
                "timeout": 18000,
                "arrival_caption": "WHEN: B2B SaaS & support agent deals · WHY: Naive polite-tone LLM judges score 0.95 while HTTP 504 retries double-refund customers",
                "ms": 5400,
            },
            {
                "still": "03-pending-eval-studio-overview",
                "caption": "WHERE: Live Evaluation Studio (pending-saas-studio-v2) audits Judge Calibration alongside Llama-3.1-8B and Frontier GLM-5.3",
                "ms": 2800,
            },
            {
                "goto": pending_compare,
                "ready": "h1",
                "timeout": 18000,
                "arrival_caption": "HOW & WOW: 3-way Compare proves Llama-3.1-8B + Policy Skill & Idempotent Guardrails lifts ledger accuracy 25% -> 100% at 8B speed",
                "ms": 5800,
            },
            {
                "still": "04-pending-three-way-compare",
                "caption": "IMPLEMENTATION: Post-turn SQLite ledger scorers + GenAI spans catch unguarded retries without paying frontier token latency",
                "ms": 2800,
            },

            # Chapter 3: Regulated Discovery (Bio-ML MoleculeNet)
            {
                "chapter": "03 · Regulated Discovery: Bio-ML MoleculeNet Lead Triage & Distillation",
                "tag": "03 · BIO-ML DISCOVERY",
            },
            {
                "goto": bio_compare,
                "ready": "h1",
                "timeout": 18000,
                "arrival_caption": "WHEN: Pharma & biotech R&D · WHY: Lipinski rules hit 33% ClinTox safety (advancing toxic KIN-408), while GLM-5.3 takes 4.36 s/drug",
                "ms": 5800,
            },
            {
                "still": "05-bio-moleculenet-compare",
                "caption": "WHERE: Evaluation Studio Compare (bio-moleculenet-studio-v2) verifies 100% Clinical Toxicity Safety across 36 MoleculeNet drugs",
                "ms": 2800,
            },
            {
                "goto": f"{base_url}/explorers/bio-compute-compass.html",
                "arrival_caption": "HOW & IMPLEMENTATION: Vibecoded Compute Compass uses a 1.5 KB server-side rollup (163x smaller than 251 KB raw SMILES traces)",
                "ms": 3600,
            },
            {
                "still": "06-bio-compute-compass",
                "caption": "WOW: Distilling GLM-5.3 + RDKit teacher into a 256-bit ECFP4 student keeps 100% ClinTox safety in 0.8 ms CPU (5,400x faster, 0 tokens)",
                "ms": 3200,
            },

            # Chapter 4: Embodied Physical AI (6-DOF Robotics Workcell)
            {
                "chapter": "04 · Embodied Physical AI: 6-DOF Robotics Workcell & 20 Hz Edge Policy",
                "tag": "04 · 6-DOF ROBOTICS",
            },
            {
                "goto": robo_compare,
                "ready": "h1",
                "timeout": 18000,
                "arrival_caption": "WHEN: Physical AI & edge control · WHY: v0 clips 140 mm bin walls & crushes 8 N vials (17% safe); cloud VLM stalls 20 Hz for 8.1 s",
                "ms": 5800,
            },
            {
                "still": "07-robotics-studio-compare",
                "caption": "WHERE: Evaluation Studio (robotics-rollout-mini-dec2026) compares v0 crash, v1 VLM+Sim teacher, and v2 20 Hz edge policy",
                "ms": 2800,
            },
            {
                "goto": f"{base_url}/explorers/robotics-20hz-explorer.html",
                "arrival_caption": "HOW & IMPLEMENTATION: 1.3 KB server rollup (185x smaller; 0 wrist-cam RGB bytes uploaded) + curated so101_leader teleop demos",
                "ms": 3600,
            },
            {
                "still": "08-robotics-20hz-explorer",
                "caption": "WOW: Distilled edge policy hits 100% unseen shift-pick safety (0 collisions, 0 crushes) in 0.7 ms CPU (11,000x faster inside 50 ms)",
                "ms": 3200,
            },

            # Chapter 5: Systematic Trading & Frontier Fleet (Quant Alpha)
            {
                "chapter": "05 · Systematic Trading: Quant Alpha Embargo & Parallel Frontier Fleet",
                "tag": "05 · QUANT FRONTIER FLEET",
            },
            {
                "goto": quant_compare,
                "ready": "h1",
                "timeout": 18000,
                "arrival_caption": "WHEN: Quant desks & parallel sweeps · WHY: Same-bar t0 leaks collapse to -8.99 OOS Net IR; unpenalized 36x Fleet A churns -2.69 IR",
                "ms": 5800,
            },
            {
                "still": "09-quant-alpha-compare",
                "caption": "WHERE: Live Evaluation Studio (quant-alpha-studio-v1) scores 3 generations across calm_carry, vol_spike, and liquidity_squeeze",
                "ms": 2800,
            },
            {
                "goto": "https://forge.coreweave.com/wandb/fc-demo-2026/quant-alpha-studio-v1/weave/agents",
                "ready": "button:has-text('Agents')",
                "timeout": 18000,
                "arrival_caption": "AGENT LENS: Live Weave Agents view tracks quant-alpha-researcher versions (v0, v1, v2) with zero raw alpha_expr leaks",
                "ms": 5200,
            },
            {
                "still": "10-quant-weave-agents",
                "caption": "IMPLEMENTATION: OpenTelemetry GenAI spans roll up tokens & latency cleanly in ClickHouse agent_versions_mv",
                "ms": 2800,
            },
            {
                "goto": f"{base_url}/explorers/quant-regime-compass.html",
                "arrival_caption": "HOW: 1,867-byte Regime Compass (168.7x smaller than 315 KB raw bars) highlights Fleet B (+3.34 OOS Net IR at 6x fewer sweeps)",
                "ms": 3600,
            },
            {
                "scroll": "#project-context-card",
                "caption": "WOW: Shared PROJECT_CONTEXT.md blocks parallel ARIA sweeps (DUPLICATE_REJECTED) from re-running rejected t0 lookahead features",
                "ms": 3400,
            },
            {
                "still": "11-quant-regime-and-project-context",
                "caption": "OUTCOME: Turnover-penalized Ridge student earns +3.34 OOS Net IR and +5.15 bps/bar in liquidity_squeeze with 0 LLM tokens",
                "ms": 2800,
            },

            # Chapter 6: Zero-Cookie Public Forge Report
            {
                "chapter": "06 · Zero-Cookie Public Forge Reports for Executive & Async Follow-Up",
                "tag": "06 · ZERO-COOKIE PROOF",
            },
            {
                "goto": quant_report,
                "ready": "h1",
                "timeout": 20000,
                "arrival_caption": "WHEN: Post-call executive emails, QR handouts, and async sign-off · WHERE: Public USER_READ Forge Report (works in incognito)",
                "ms": 6000,
            },
            {
                "still": "12-public-incognito-report",
                "caption": "WOW: Champions share live regime charts, EvalTables, and W&B Registry lineage with zero login wall, plus a 5m sandboxed notebook",
                "ms": 3600,
            },
        ],
    }


def write_captions_and_sync_field_tour(
    out_dir: Path,
    caption_log: list[tuple[float, str]],
    recorded_chapters: list[dict[str, Any]],
    total_duration: float,
) -> dict[str, Path]:
    vtt_lines = ["WEBVTT", ""]
    srt_lines: list[str] = []
    for idx, (start_s, text) in enumerate(caption_log, 1):
        next_s = caption_log[idx][0] if idx < len(caption_log) else total_duration
        end_s = max(start_s + 1.0, min(total_duration, next_s - 0.08))
        vtt_lines.append(f"{_fmt_vtt_ts(start_s)} --> {_fmt_vtt_ts(end_s)}")
        vtt_lines.append(text)
        vtt_lines.append("")
        srt_lines.append(str(idx))
        srt_lines.append(f"{_fmt_srt_ts(start_s)} --> {_fmt_srt_ts(end_s)}")
        srt_lines.append(text)
        srt_lines.append("")

    vtt_path = out_dir / "forge-2027-full-walkthrough.vtt"
    srt_path = out_dir / "forge-2027-full-walkthrough.srt"
    vtt_path.write_text("\n".join(vtt_lines), encoding="utf-8")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    # Sync exact recorded chapter start_seconds into media/walkthrough/field-tour.json
    field_tour_path = ROOT / "media/walkthrough/field-tour.json"
    if field_tour_path.is_file() and recorded_chapters:
        ft = json.loads(field_tour_path.read_text(encoding="utf-8"))
        for idx, ch in enumerate(ft.get("chapters", [])):
            if idx < len(recorded_chapters):
                mm_ss = str(recorded_chapters[idx].get("at", "00:00"))
                m = re.match(r"^(\d+):(\d+)$", mm_ss)
                if m:
                    ch["start_seconds"] = int(m.group(1)) * 60 + int(m.group(2))
        field_tour_path.write_text(json.dumps(ft, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return {"vtt": vtt_path, "srt": srt_path}


def main() -> None:
    api_key = os.environ.get("WANDB_API_KEY") or ""
    if not api_key:
        auth = netrc.netrc().authenticators("api.wandb.ai")
        if auth:
            api_key = auth[2] or ""
    if not api_key:
        raise RuntimeError("Missing WANDB_API_KEY / W&B login session.")

    site_dir = ROOT / "dist/decks/site"
    if not (site_dir / "index.html").is_file():
        raise RuntimeError(f"Build dist/decks/site first ({site_dir / 'index.html'} missing).")

    out_dir = ROOT / "dist/field_walkthrough_2027"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    port = _free_port()
    handler = partial(_SiteHandler, directory=str(site_dir))
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        base_url = f"http://127.0.0.1:{port}/forge-workshop-kit"
        spec = build_walkthrough_spec(base_url)
        (out_dir / "spec.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")

        def _patched_sync_playwright():
            cm = _orig_sync_playwright()

            class _WrappedCM:
                def __enter__(self):
                    pw = cm.__enter__()
                    orig_launch = pw.chromium.launch

                    def _launch(*args: Any, **kwargs: Any):
                        browser = orig_launch(*args, **kwargs)
                        orig_new_context = browser.new_context

                        def _new_context(*c_args: Any, **c_kwargs: Any):
                            ctx = orig_new_context(*c_args, **c_kwargs)
                            attach_forge_routes(ctx, api_key)
                            return ctx

                        browser.new_context = _new_context  # type: ignore[method-assign]
                        return browser

                    pw.chromium.launch = _launch  # type: ignore[method-assign]
                    return pw

                def __exit__(self, exc_type: object, exc: object, tb: object):
                    return cm.__exit__(exc_type, exc, tb)  # type: ignore[arg-type]

            return _WrappedCM()

        recorder = TimedWalkthroughRecorder(spec, out_dir, api_key=api_key, spec_dir=out_dir)
        # Note: Recorder.arrive clears self.caption when arrival_caption is set; log arrival_captions too!
        orig_arrive = recorder.arrive

        def _logged_arrive(page: Any, step: dict[str, Any]) -> None:
            orig_arrive(page, step)
            if step.get("arrival_caption"):
                now = float(recorder.tabs.elapsed() if recorder.tabs else time.monotonic() - recorder.t0)
                recorder.caption_log.append((max(0.0, now), str(step["arrival_caption"])))

        recorder.arrive = _logged_arrive  # type: ignore[method-assign]

        with patch.object(wt_record, "sync_playwright", _patched_sync_playwright):
            mp4 = Path(recorder.run())

        target_mp4 = out_dir / "forge-2027-full-walkthrough.mp4"
        shutil.copy2(mp4, target_mp4)

        probe = subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(target_mp4),
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        duration_s = float(probe.stdout.strip())
        caps = write_captions_and_sync_field_tour(out_dir, recorder.caption_log, recorder.chapters, duration_s)

        stills = sorted((out_dir / "stills").glob("*.png"))
        poster_src = next((p for p in stills if "09-quant-alpha-compare" in p.name), stills[0] if stills else None)
        poster_dst = out_dir / "forge-2027-full-walkthrough-poster.png"
        if poster_src:
            shutil.copy2(poster_src, poster_dst)

        print(
            json.dumps(
                {
                    "mp4": str(target_mp4),
                    "bytes": target_mp4.stat().st_size,
                    "duration_s": round(duration_s, 2),
                    "vtt": str(caps["vtt"]),
                    "srt": str(caps["srt"]),
                    "poster": str(poster_dst),
                    "stills_count": len(stills),
                    "chapters": recorder.chapters,
                },
                indent=2,
            )
        )
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
