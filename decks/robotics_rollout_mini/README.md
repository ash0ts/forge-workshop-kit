# Robotics workcell recovery · 55-minute mini workshop deck

Condensed 15-slide [Slidev](https://sli.dev/) deck paired with [`notebooks/robotics_rollout_mini.py`](../../notebooks/robotics_rollout_mini.py) and [`docs/run-robotics-rollout-mini.md`](../../docs/run-robotics-rollout-mini.md) for a 90-minute live session (`55m` guided walkthrough + `35m` Q&A).

Every slide renders its complete visual state on arrival (`clicks: 0`), so the 15 browser slides export 1-to-1 to 15 PDF pages and keep live presenter pacing predictable.

## Regenerate and validate

From the repository root:

```bash
python3 decks/robotics_rollout_mini/scripts/build-storyboard.py
python3 scripts/build_decks.py --only robotics_rollout_mini --pdf --validate
```

Published route on GitHub Pages: `https://ash0ts.github.io/forge-workshop-kit/mini/robotics-rollout/`
