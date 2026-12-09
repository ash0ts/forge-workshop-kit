# Bio-ML lead-series triage · 55-minute mini workshop deck

Condensed 15-slide [Slidev](https://sli.dev/) deck paired with [`notebooks/bio_triage_mini.py`](../../notebooks/bio_triage_mini.py) and [`docs/run-bio-triage-mini.md`](../../docs/run-bio-triage-mini.md) for a 90-minute live session (`55m` guided walkthrough + `35m` Q&A).

Every slide renders its complete visual state on arrival (`clicks: 0`), so the 15 browser slides export 1-to-1 to 15 PDF pages and keep live presenter pacing predictable.

## Regenerate and validate

From the repository root:

```bash
python3 decks/bio_triage_mini/scripts/build-storyboard.py
python3 scripts/build_decks.py --only bio_triage_mini --pdf --validate
```

Published route on GitHub Pages: `https://ash0ts.github.io/forge-workshop-kit/mini/bio-triage/`
