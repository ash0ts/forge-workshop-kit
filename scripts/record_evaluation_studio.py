"""Record 1080p Evaluation Studio walkthrough videos against live CoreWeave Forge + CES."""

from __future__ import annotations

import argparse
import base64
import importlib
import json
import netrc
import os
import shutil
import sys
from pathlib import Path
from typing import Any
from unittest.mock import patch

from playwright.sync_api import BrowserContext, Route
from playwright.sync_api import sync_playwright as _orig_sync_playwright

WALKTHROUGH_SCRIPTS_DIR = Path("/Users/ashah/.codex/skills/record-walkthrough/scripts")
if str(WALKTHROUGH_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(WALKTHROUGH_SCRIPTS_DIR))

wt_record = importlib.import_module("record")


CLEAN_STUDIO_STYLE = """
(() => {
  const inject = () => {
    if (document.getElementById('__es-clean-style')) return;
    const s = document.createElement('style');
    s.id = '__es-clean-style';
    s.textContent = `
      #__wt-ring {
        box-shadow: 0 0 0 5px rgba(35,122,108,.28), 0 8px 24px rgba(15,18,34,.16) !important;
      }
      #onetrust-consent-sdk,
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
  const dismiss = () => {
    const btn = document.querySelector('button[aria-label="Dismiss banner"]');
    if (btn) btn.click();
  };
  setInterval(dismiss, 400);
})();
"""


def attach_forge_routes(context: BrowserContext, api_key: str) -> None:
    """Attach authenticated CoreWeave Forge / Gorilla / CES / Weave / Pulse proxy routes."""
    basic_auth = "Basic " + base64.b64encode(f"api:{api_key}".encode()).decode("ascii")
    bearer_auth = f"Bearer {api_key}"

    def handle_graphql(route: Route) -> None:
        resp = route.fetch(
            url="https://api.wandb.ai/graphql",
            headers={"content-type": "application/json", "authorization": basic_auth},
        )
        body = resp.body()
        try:
            payload = json.loads(body)
            orgs = ((payload.get("data") or {}).get("viewer") or {}).get("organizations") or []
            for org in orgs:
                for flag in org.get("featureFlags") or []:
                    if flag.get("rampKey") == "evaluation_studio":
                        flag["isEnabled"] = True
            body = json.dumps(payload).encode()
        except (UnicodeDecodeError, json.JSONDecodeError, TypeError, AttributeError):
            body = resp.body()
        route.fulfill(
            status=resp.status,
            headers={"content-type": "application/json"},
            body=body,
        )

    def make_basic_proxy(prefix: str, target_base: str):
        def _handler(route: Route) -> None:
            url = route.request.url.replace(prefix, target_base, 1)
            headers = {
                k: v
                for k, v in route.request.headers.items()
                if k.lower() not in ("cookie", "host", "origin", "referer", "content-length")
            }
            headers["authorization"] = basic_auth
            resp = route.fetch(url=url, headers=headers)
            route.fulfill(
                status=resp.status,
                headers={"content-type": resp.headers.get("content-type", "application/json")},
                body=resp.body(),
            )

        return _handler

    def handle_pulse(route: Route) -> None:
        headers = {
            k: v
            for k, v in route.request.headers.items()
            if k.lower() not in ("cookie", "content-length")
        }
        headers["authorization"] = bearer_auth
        resp = route.fetch(url=route.request.url, headers=headers)
        route.fulfill(
            status=resp.status,
            headers={"content-type": resp.headers.get("content-type", "application/json")},
            body=resp.body(),
        )

    context.route("https://forge.coreweave.com/api/wandb/graphql*", handle_graphql)
    context.route("https://api.wandb.ai/graphql*", handle_graphql)
    context.route(
        "https://forge.coreweave.com/api/evaluations/**",
        make_basic_proxy("https://forge.coreweave.com/api/evaluations", "https://evaluations.wandb.ai"),
    )
    context.route(
        "https://evaluations.wandb.ai/**",
        make_basic_proxy("https://evaluations.wandb.ai", "https://evaluations.wandb.ai"),
    )
    context.route(
        "https://forge.coreweave.com/api/trace/**",
        make_basic_proxy("https://forge.coreweave.com/api/trace", "https://trace.wandb.ai"),
    )
    context.route(
        "https://trace.wandb.ai/**",
        make_basic_proxy("https://trace.wandb.ai", "https://trace.wandb.ai"),
    )
    context.route("https://forge.coreweave.com/api/pulse/**", handle_pulse)


class EvaluationStudioRecorder(wt_record.Recorder):  # type: ignore[misc]
    """Walkthrough recorder wired directly to live Forge Evaluation Studio + Agent Lens."""

    def __init__(self, spec: dict[str, Any], out: Path, api_key: str, spec_dir: Path | None = None) -> None:
        super().__init__(spec, out, spec_dir=spec_dir)
        self.api_key = api_key

    def init_script(self) -> str:
        return str(super().init_script()) + "\n" + CLEAN_STUDIO_STYLE

    def run_step(self, page: Any, step: dict[str, Any]) -> None:
        if "select_option" in step:
            self.set_caption(page, step.get("caption"), step.get("position"), step.get("tone"))
            loc = self.locate(page, step["select_option"], step.get("nth"))
            self.glide(page, loc)
            loc.select_option(label=step["label"], timeout=step.get("timeout", wt_record.STEP_TIMEOUT))
            page.wait_for_timeout(step.get("ms", 1000))
            return
        super().run_step(page, step)


def run_recording(spec_path: Path, out_dir: Path, final_mp4: Path | None = None) -> Path:
    api_key = os.environ.get("WANDB_API_KEY") or ""
    if not api_key:
        auth = netrc.netrc().authenticators("api.wandb.ai")
        if auth:
            api_key = auth[2] or ""
    if not api_key:
        raise RuntimeError("Missing WANDB_API_KEY / W&B login session.")

    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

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

    recorder = EvaluationStudioRecorder(spec, out_dir, api_key=api_key, spec_dir=spec_path.parent)
    with patch.object(wt_record, "sync_playwright", _patched_sync_playwright):
        mp4 = Path(recorder.run())

    if final_mp4 is not None:
        final_mp4.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(mp4, final_mp4)
        return final_mp4
    return mp4


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--copy-mp4", type=Path, default=None)
    args = parser.parse_args()
    out_mp4 = run_recording(
        args.spec.resolve(),
        args.out.resolve(),
        args.copy_mp4.resolve() if args.copy_mp4 else None,
    )
    print(f"wrote {out_mp4}")


if __name__ == "__main__":
    main()
