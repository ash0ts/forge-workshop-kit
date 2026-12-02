"""Compile a condensed mini-workshop Slidev deck from its parent workshop deck."""
from __future__ import annotations

import json
import os
import re
import shutil
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "src/forge_workshop_kit/workshops.json"

MINI_PRESENTER_NOTES = {
    "pending_inc_mini": {
        "arrival": "Open with the fictional Pending, Inc. setting and the one-page handbook. Point out that the agent can mutate customer billing and access records, so a fluent reply is never enough.",
        "technical-overview": "Walk left to right across the 55-minute arc: customer ticket, tool-calling employee, independent account ledger check, and harness comparison in Forge.",
        "ticket": "Step 1 setup context: Acme has two captured $49 payments for invoice inv-1, while another account also owns an inv-1 record. Ask attendees to click Connect and verify health trace in the notebook.",
        "access-ticket": "Introduce the second development fixture before Step 2: Fern's provision_member write commits before returning a timeout, so blind retries create duplicate memberships.",
        "harness-inputs": "Step 2 prompt before clicking Run baseline and timeout check: show the four inputs that control the employee (system prompt, tool guide, skill names, and ticket).",
        "loop-3": "Trace one action through the Python dispatcher and back into tool observations. Keep this diagram visible while Step 2 executes (~45 seconds) and attendees open Forge Traces and Agent Lens.",
        "repair-result": "Contrast the two simulated retry policies from Step 2: a fresh operation_id creates two memberships, whereas reusing the operation_id and reading onboarding_status leaves one.",
        "scorer-cases": "Step 3 prompt before clicking Run evaluation and ARIA check: show why the deterministic state check rejects no-refund, partial-refund, and double-refund ledgers even when the reply sounds confident.",
        "aria-investigate-response": "While Step 3 publishes to Forge EvalTables (~45 seconds), review ARIA's live investigation and click its cited Agent Lens conversation to verify whether read_skill succeeded.",
        "editor": "Step 4 prompt before clicking Run manual vs. editor agent: participants edit the verification skill on the left while the editor agent proposes a bounded harness revision on the right.",
        "branch-3": "Keep the branch diagram up during Step 4 compute (~90 seconds). Emphasize what stays frozen across branches: model, tools, fixtures, deterministic grader, and budget.",
        "native-results": "Step 5 prompt before clicking Run held-out and generate Report: show how Native Evaluation Tables (Preview) compares starting, manual, and editor-selected harnesses on the same tickets.",
        "final-result": "Discuss the recorded 4/4 held-out tie honestly while Step 5 finishes (~90 seconds): separate account-state pass rates, grounded explanations, and tool-call counts.",
        "end": "Transition into the 35-minute Q&A: ask attendees to name one workflow in their own stack with an independently inspectable state check and one held-out case.",
        "workshop-take-home": "Leave this slide visible throughout the 35-minute Q&A so attendees can reopen their saved notebook, inspect the recorded Report, or grab the 90-minute facilitator guide.",
    }
}


def _find_mini_entry(deck_dir_name: str) -> dict:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for entry in manifest.get("mini_workshops", []):
        deck = entry.get("authoring", {}).get("deck", {})
        if deck.get("directory") == deck_dir_name:
            return entry
    raise KeyError(f"Unknown mini workshop deck directory: {deck_dir_name}")


def _parse_parent_slides(parent_deck: Path) -> tuple[dict[str, str], list[tuple[dict, str]]]:
    raw = (parent_deck / "slides.md").read_text(encoding="utf-8")
    slide_map = json.loads((parent_deck / "notes/slide-map.json").read_text(encoding="utf-8"))
    match = re.match(r"^---\n(.*?)\n---\n+(.*)$", raw, flags=re.DOTALL)
    if not match:
        raise ValueError(f"Malformed top frontmatter in {parent_deck / 'slides.md'}")
    top_fm_lines = {}
    for line in match.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            key, val = line.split(":", 1)
            top_fm_lines[key.strip()] = val.strip()
    chunks = re.split(r"\n---\n((?:[a-zA-Z]+:[^\n]*\n)*)---\n+", match.group(2))
    contents = [chunks[0], *(chunks[i + 1] for i in range(1, len(chunks), 2))]
    if len(contents) != len(slide_map["slides"]):
        raise ValueError(
            f"Slide count mismatch in {parent_deck}: {len(contents)} markdown slides vs {len(slide_map['slides'])} map entries"
        )
    return top_fm_lines, list(zip(slide_map["slides"], contents, strict=True))


def _split_slide_markdown(content: str) -> tuple[str, str, str]:
    notes = ""
    notes_match = re.search(r"\n<!--\n(.*?)\n-->\s*$", content, flags=re.DOTALL)
    if notes_match:
        notes = notes_match.group(1).strip()
        content = content[: notes_match.start()].rstrip()
    heading_match = re.match(r"^#\s+([^\n]+)\n+(.*)$", content.strip(), flags=re.DOTALL)
    if not heading_match:
        raise ValueError(f"Expected H1 heading at start of slide:\n{content[:120]}")
    return heading_match.group(1).strip(), heading_match.group(2).strip(), notes


def _flatten_setting_slide(cls: str, body: str) -> tuple[str, str]:
    classes = [token for token in cls.split() if token and token != "workshop-setting-slide"]
    detail_match = re.search(
        r'<figure\s+v-if="\$clicks\s*===\s*0"[^>]*>.*?</figure>\s*<div\s+v-else\s+class="workshop-setting-detail">(.*)</div>\s*$',
        body,
        flags=re.DOTALL,
    )
    if detail_match:
        body = detail_match.group(1).strip()
    return " ".join(classes), body


def _flatten_technical_guide(body: str, base: str) -> tuple[str, int]:
    match = re.search(r'<TechnicalGuide\s+:frames="([^"]+)"\s+:step="[^"]+"\s*/>', body)
    if not match:
        raise ValueError("Expected <TechnicalGuide :frames=... /> on technical-manual slide")
    frames = json.loads(unescape(match.group(1)))
    final_frame = dict(frames[-1])
    raw_src = final_frame["src"]
    guides_index = raw_src.find("/guides/")
    clean_src = raw_src[guides_index:] if guides_index >= 0 else raw_src
    final_frame["src"] = f"{base}{clean_src}" if base else clean_src
    encoded = escape(json.dumps([final_frame]), quote=True)
    replaced = f'<TechnicalGuide :frames="{encoded}" :step="0" />'
    return body[: match.start()] + replaced + body[match.end() :], 1


def _mini_share_body(entry: dict, short_url: str) -> str:
    mini_slug = entry["mini_slug"]
    route = entry["authoring"]["deck"]["route"].strip("/")
    runbook_stem = Path(entry["authoring"]["runbook"]).stem
    short_label = escape(short_url.removeprefix("https://"))
    safe_short = escape(short_url, quote=True)
    start_url = f"https://ash0ts.github.io/forge-workshop-kit/packet/start/mini-{mini_slug}.html"
    deck_url = f"https://ash0ts.github.io/forge-workshop-kit/{route}/"
    guide_url = f"https://ash0ts.github.io/forge-workshop-kit/packet/docs/{runbook_stem}.html"
    instructions = (
        "<p>Reopen your saved mini notebook or share the 90-minute session kit.</p>"
        f'<ol><li><strong>Resume the notebook.</strong> <a href="{start_url}">Open the mini start page</a> for <code>{Path(entry["authoring"]["notebook"]).name}</code> and launch commands.</li>'
        f'<li><strong>Review the evidence.</strong> <a href="{deck_url}">Reopen the 15-slide mini deck</a> or recorded Forge Report.</li>'
        f'<li><strong>Run a 90-minute session.</strong> <a href="{guide_url}">Follow the facilitator cue sheet</a> (55m live + 35m Q&amp;A).</li></ol>'
    )
    footer = "Scan the QR code or open the mini start page to download the current Python file. Your Forge records stay in your own project."
    return (
        '<div class="workshop-share-layout"><div class="workshop-share-instructions">'
        + instructions
        + '</div><div class="workshop-share-code"><a href="'
        + safe_short
        + '" aria-label="Open this workshop’s materials"><img src="/images/workshop-qr.svg" '
        + 'width="280" height="280" alt="QR code opening this workshop’s notebook, deck, Report, and run guide"></a>'
        + '<a class="workshop-share-url" href="'
        + safe_short
        + '">'
        + short_label
        + "</a>"
        + "<p>Mini notebook · Report · 15-slide deck · Run guide</p></div></div>"
        + '<p class="workshop-share-footer">'
        + footer
        + "</p>"
    )


def _sync_parent_assets(parent_deck: Path, deck_root: Path, bodies: list[str], has_guides: bool) -> None:
    shutil.copy2(parent_deck / "style.css", deck_root / "style.css")

    if (parent_deck / "data").is_dir():
        target_data = deck_root / "data"
        target_data.mkdir(parents=True, exist_ok=True)
        for item in sorted((parent_deck / "data").glob("*.json")):
            shutil.copy2(item, target_data / item.name)
        visuals_asset = ROOT / "src/forge_workshop_kit/assets/visuals.json"
        if (target_data / "visuals.json").exists() and visuals_asset.exists():
            shutil.copy2(visuals_asset, target_data / "visuals.json")

    joined = "\n".join(bodies)
    component_names = set(re.findall(r"<([A-Z][A-Za-z0-9]+)\b", joined))
    if has_guides:
        component_names.add("TechnicalGuide")
    target_components = deck_root / "components"
    target_components.mkdir(parents=True, exist_ok=True)
    for name in sorted(component_names):
        src_comp = parent_deck / "components" / f"{name}.vue"
        if src_comp.exists():
            shutil.copy2(src_comp, target_components / src_comp.name)

    for asset_match in sorted(set(re.findall(r'/(?:images|aria)/[^"\'\s>]+', joined))):
        rel = asset_match.lstrip("/")
        src_file = parent_deck / "public" / rel
        if src_file.is_file():
            dst_file = deck_root / "public" / rel
            dst_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_file, dst_file)


def build_mini_storyboard(deck_root: Path) -> list[dict]:
    deck_root = deck_root.resolve()
    entry = _find_mini_entry(deck_root.name)
    deck_cfg = entry["authoring"]["deck"]
    parent_slug = deck_cfg["parent_deck"]
    parent_deck = ROOT / "decks" / parent_slug
    base = os.environ.get("DECK_BASE", "").rstrip("/")

    top_fm, parent_pairs = _parse_parent_slides(parent_deck)
    by_key = {row["key"]: (row, md) for row, md in parent_pairs}

    share_manifest = json.loads((ROOT / "docs/share-links.json").read_text(encoding="utf-8"))
    share_record = share_manifest["links"][parent_slug]
    short_url = share_record["short_url"]

    sections = deck_cfg.get("sections", [])
    section_by_slide: dict[int, dict] = {}
    for sec in sections:
        slides_in_sec = sec.get("slides", [])
        per_slide = max(1, round(sec["duration_minutes"] / max(1, len(slides_in_sec))))
        cursor = sec["start_minute"]
        for idx, s_num in enumerate(slides_in_sec):
            dur = (
                max(1, sec["start_minute"] + sec["duration_minutes"] - cursor)
                if idx == len(slides_in_sec) - 1
                else per_slide
            )
            section_by_slide[s_num] = {
                "section": sec["anchor"],
                "section_title": sec["title"],
                "start_minute": cursor,
                "duration_minutes": dur,
            }
            cursor += dur

    custom_notes = MINI_PRESENTER_NOTES.get(entry["slug"], {})
    compiled: list[dict] = []
    guide_sequences: list[dict] = []
    overview_key: str | None = None

    for index, key in enumerate(deck_cfg["selected_keys"], start=1):
        if key not in by_key:
            raise KeyError(f"Slide key {key!r} not found in parent deck {parent_slug}")
        parent_row, raw_md = by_key[key]
        title, body, notes = _split_slide_markdown(raw_md)
        cls = parent_row.get("kind") or ""
        if cls == "explanation":
            cls = ""

        if "workshop-setting-slide" in cls:
            cls, body = _flatten_setting_slide(cls, body)

        technical_guide = parent_row.get("technical_guide")
        if "technical-manual" in cls:
            body, state_count = _flatten_technical_guide(body, base)
            if key == "technical-overview":
                overview_key = key
            elif technical_guide:
                guide_sequences.append(
                    {"guide": technical_guide, "slide_key": key, "states": state_count}
                )

        if base:
            body = body.replace('href="/aria/', f'href="{base}/aria/')

        if key == "workshop-take-home":
            cls = "workshop-sharing"
            body = _mini_share_body(entry, short_url)

        notes_text = custom_notes.get(key, notes)
        timing = section_by_slide.get(
            index,
            {
                "section": "session",
                "section_title": entry["title"],
                "start_minute": 0,
                "duration_minutes": 3,
            },
        )
        compiled.append(
            {
                "number": index,
                "key": key,
                "title": title,
                "body": body,
                "notes": notes_text,
                "cls": cls,
                "kind": cls or "explanation",
                "clicks": 0,
                "technical_guide": technical_guide,
                "concept": parent_row.get("concept", key),
                "exercise": None,
                "source": parent_row.get("source"),
                "evidence": parent_row.get("evidence"),
                "timing": timing,
                "answer": None,
            }
        )

    _sync_parent_assets(
        parent_deck,
        deck_root,
        [row["body"] for row in compiled],
        has_guides=bool(overview_key or guide_sequences),
    )

    first = compiled[0]
    author = top_fm.get("author", "Anish Shah")
    header_lines = [
        "---",
        "theme: default",
        *(["layout: default"] if "cover" not in first["cls"].split() else []),
        f"title: {deck_cfg['title']}",
        f"author: {author}",
        f"info: {entry.get('summary') or entry.get('promise') or entry.get('situation') or entry['title']}",
    ]
    if first["cls"]:
        header_lines.append(f"class: {first['cls']}")
    header_lines.extend(
        [
            "clicks: 0",
            "aspectRatio: 16/9",
            "canvasWidth: 1280",
            "colorSchema: light",
            "transition: fade",
            "fonts:",
            "  sans: IBM Plex Sans",
            "  mono: IBM Plex Mono",
            "  provider: none",
            "mdc: true",
            "highlighter: shiki",
            "lineNumbers: false",
            "drawings:",
            "  enabled: false",
            f"exportFilename: {deck_cfg['file_stem']}",
            "---",
        ]
    )

    parts: list[str] = []
    for idx, row in enumerate(compiled):
        content = f"# {row['title']}\n\n{row['body']}\n\n<!--\n{row['notes']}\n-->\n"
        if idx > 0:
            fm = "---\n"
            if row["cls"]:
                fm += f"class: {row['cls']}\n"
            fm += "---\n\n"
            content = fm + content
        parts.append(content)

    (deck_root / "slides.md").write_text(
        "\n".join(header_lines) + "\n" + "\n".join(parts), encoding="utf-8"
    )

    notes_dir = deck_root / "notes"
    notes_dir.mkdir(parents=True, exist_ok=True)
    duration = deck_cfg.get("duration_minutes", 55)
    qa_minutes = deck_cfg.get("qa_minutes", 35)
    (notes_dir / "facilitator-notes.md").write_text(
        f"# {deck_cfg['title']} presenter notes\n\n"
        f"Live walkthrough: {duration} minutes across {len(compiled)} slides, followed by {qa_minutes} minutes of open Q&A.\n\n"
        + "\n\n".join(
            f"## {row['number']}. {row['title'].replace('<br>', ' ')}\n\n"
            f"{row['timing']['section_title']} · {row['timing']['start_minute']}–"
            f"{row['timing']['start_minute'] + row['timing']['duration_minutes']} minutes\n\n"
            f"{row['notes']}"
            for row in compiled
        )
        + "\n",
        encoding="utf-8",
    )

    (notes_dir / "slide-map.json").write_text(
        json.dumps(
            {
                "duration_minutes": duration,
                "qa_minutes": qa_minutes,
                "total_slides": len(compiled),
                "main_slides": len(compiled),
                "sections": [
                    {
                        "anchor": sec["anchor"],
                        "title": sec["title"],
                        "start_minute": sec["start_minute"],
                        "duration_minutes": sec["duration_minutes"],
                    }
                    for sec in sections
                ],
                "slides": [
                    {
                        "number": row["number"],
                        "key": row["key"],
                        "title": row["title"],
                        "kind": row["kind"],
                        "notes": row["notes"],
                        "clicks": 0,
                        "technical_guide": row["technical_guide"],
                        "concept": row["concept"],
                        "exercise": None,
                        "source": row["source"],
                        "evidence": row["evidence"],
                        "timing": {
                            "section": row["timing"]["section"],
                            "start_minute": row["timing"]["start_minute"],
                            "duration_minutes": row["timing"]["duration_minutes"],
                        },
                        "answer": None,
                    }
                    for row in compiled
                ],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    if overview_key:
        (notes_dir / "technical-guide-coverage.json").write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "workshop": entry["slug"],
                    "overview": overview_key,
                    "sequences": guide_sequences,
                    "source": "visual-guides/index.json",
                    "runtime_changes": False,
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

    (notes_dir / "share-links.json").write_text(
        json.dumps(
            {
                "workshop": entry["slug"],
                "parent_workshop": parent_slug,
                "short_url": short_url,
                "destination": f"https://ash0ts.github.io/forge-workshop-kit/packet/start/mini-{entry['mini_slug']}.html",
                "closing_key": "workshop-take-home",
                "qr_asset": "public/images/workshop-qr.svg",
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print(f"Wrote {len(compiled)} mini-workshop slides to {deck_root / 'slides.md'}")
    return compiled
