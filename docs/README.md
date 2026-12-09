# Documentation

Start with the [repository README](../README.md) to choose a workshop. Use this index when you need setup help, a teaching schedule, or the implementation behind an exercise.

## Participate or facilitate

| Need | Read |
| --- | --- |
| Understand the full and mini workshops and choose one | [Workshop overview](workshop-overview.md) |
| Watch the 2027 live product and industry walkthrough (Evaluation Studio, Agent Lens, custom explorers, Reports) | [2027 field walkthrough video](https://ash0ts.github.io/forge-workshop-kit/field-tour/) · [Sales, Product, and Marketing script](sales-product-marketing-script.md) |
| Watch the foundational diagram and Forge tour | [Ten-minute captioned tour](https://ash0ts.github.io/forge-workshop-kit/walkthrough/) |
| Download a QR code or use a tracked workshop link | [Sharing links and placement](share-links.md) |
| Prepare and lead a session | [Facilitator start guide](facilitator-start.md), with a short running guide for each deck |
| Choose materials for a reader, demo, hands-on pilot, or new workshop | [Use the workshop materials](use-the-workshops.md) |
| Learn from a worked example before opening the notebook | [Public learning Reports](../reports/README.md) |
| Download a notebook, run locally, or recover saved work | [Setup](setup.md) |
| Give a short demonstration using saved results | [Demo guide](current-demo-guide.md) |
| Lead a 25-minute browser-only session for PMs, domain specialists, or cold-start SE demos | [No-code PM & domain specialist walkthrough](domain-expert-ui-walkthrough.md) |
| Build custom HTML/React research explorers with Claude Code, Codex, Cursor, or OpenCode | [Vibecoding custom explorers](vibecoding-explorers.md) |
| Present the companion slides | [Deck guide](deck-guide.md) |
| Ask ARIA about a result and check its answer | [ARIA investigations](aria-investigations.md) |
| Compare cases or retry evaluation publication | [Evaluations](evaluations.md) |
| Understand the reported gains, ties, and failures | [Recorded results](recorded-results.md) |
| Check whether the workshop is ready for your audience | [Current status and next steps](../next-up.md), [release checks](release-checks.md) |

The [facilitator setup](setup.md#read-participant-progress) explains the saved roster and read-only progress monitor. It does not control participant executions.

## Workshop runbooks and evidence

| Workshop | Schedule and teaching guidance | Data, design, and recorded evidence |
| --- | --- | --- |
| Pending, Inc. | [Quick start](run-pending.md) · [Four-hour runbook](pending-facilitator.md) | [Exercise reference and recorded tie](deck-guide.md#pending-inc), [simulator source](../src/forge_workshop_kit/pending) |
| Solar Autoresearch | [Quick start](run-solar.md) · [Six-hour runbook](facilitator.md) | [Experiment contract](solar-contract.md), [data and first rehearsal](solar-evidence.md), [qualification across seeds](solar-qualification.md) |
| Customer request routing | [Quick start](run-routing.md) · [Five-and-a-half-hour workshop](routing-workshop.md) | Same guide covers Banking77, classifier results, and the release/rollback drill. |
| Circuit-board inspection | [Quick start](run-inspection.md) · [Four-hour workshop](inspection-workshop.md) | Same guide covers VisA PCB1, feature preparation, and both qualification recipes. |
| Transit software factory | [Quick start](run-transit.md) · [Six-hour runbook](transit-facilitator.md) | [Data, coordinator, and build results](transit-workshop.md) |
| Airline monitoring | [Quick start](run-airline_monitoring.md) · [Six-hour runbook](airline_monitoring-runbook.md) | [Qualification and native monitoring limitations](airline-monitoring-qualification.md), [data provenance](../src/forge_workshop_kit/assets/airline/provenance.json) |
| Robotics workcell | [Three-and-a-half-hour runbook](run-robotics.md) | [Public learning Report](../reports/robotics.md), [simulator and 3-stage explorer](../src/forge_workshop_kit/robotics_rollout) |

### Mini workshop runbooks

Condensed 90-minute editions (`55m` live walkthrough + `35m` Q&A) share the parent workshop's simulator and recorded evidence while pre-filling boilerplate setup for live pacing:

| Mini workshop | Schedule and cue sheet | Notebook and companion deck |
| --- | --- | --- |
| Pending, Inc. (Mini) | [90-minute run guide](run-pending-mini.md) | [`notebooks/pending_inc_mini.py`](../notebooks/pending_inc_mini.py) · [15-slide mini deck](https://ash0ts.github.io/forge-workshop-kit/mini/pending/) |
| Bio Lead Triage (Mini) | [90-minute run guide](run-bio-triage-mini.md) | [`notebooks/bio_triage_mini.py`](../notebooks/bio_triage_mini.py) · [15-slide mini deck](https://ash0ts.github.io/forge-workshop-kit/mini/bio-triage/) |
| Robotics Workcell Recovery (Mini) | [90-minute run guide](run-robotics-rollout-mini.md) | [`notebooks/robotics_rollout_mini.py`](../notebooks/robotics_rollout_mini.py) · [15-slide mini deck](https://ash0ts.github.io/forge-workshop-kit/mini/robotics-rollout/) |
| Systematic Signal Autoresearch (Mini) | [90-minute run guide](run-quant-alpha-mini.md) | [`notebooks/quant_alpha_mini.py`](../notebooks/quant_alpha_mini.py) · [15-slide mini deck](https://ash0ts.github.io/forge-workshop-kit/mini/quant-alpha/) |

[Data preparation](../data/README.md) links acquisition tools and immutable teaching bundles. [Advanced modules](advanced/README.md) cover optional training, release, and remote execution; their access checks are separate from the core workshops.

## Contribute or maintain

| Document | Owns |
| --- | --- |
| [CONTRIBUTING.md](../CONTRIBUTING.md) | Local contributor setup and the edit/check workflow |
| [techspec.md](../techspec.md) | Architecture, source map, identities, saving, accounting, and publication contracts |
| [Authoring](authoring.md) | Scaffolding, manifests, exercise references, and rehearsal adapters |
| [Platform interoperability](platform-interoperability.md) | Scored quest export/import, cohort leaderboards, leadership tracks, and Evaluation Studio integration |
| [Teaching sequence](teaching-sequence.md) | How to explain a concept, show its effect, and ask participants to investigate it |
| [Deck sources](../decks/README.md) | Shared Slidev installation and local presentation commands |
| [Technical visuals](technical-visuals.md) | Standalone skill, shared diagram sources, posters, and export commands |
| [Maintenance](maintenance.md) | Packaging, destination-verified publication, and release recovery |
| [AGENTS.md](../AGENTS.md) | Repository instructions for coding agents |
| [forge-workshops skill](../.agents/skills/forge-workshops/SKILL.md) | How an assistant should use these guides when authoring or rehearsing |
| [Sharing draft](sharing.md) and [recording script](loom-walkthrough.md) | Contributor communication drafts; excluded from participant downloads and site navigation |
| [Video production](video-production.md) | Narration, aligned captions, sound cues, asset organization, and public playback checks |
| [Collection media sources](../media/walkthrough/README.md) | Capture inventory, concrete exports, and current production records |

Keep implementation contracts in these guides and unfinished work in [next-up.md](../next-up.md). [Release notes](release-notes.md) describe changes between versions; the [archive](archive.md) preserves earlier checks and workshop releases. Historical evidence is not current setup guidance.
