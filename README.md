# Release readiness cockpit

<a href="https://ferdinandozcc.github.io/release-readiness-cockpit/"><img src="docs/header.gif" alt="A short tour of the release report: go/no-go by market, UAT coverage, open defects and what each market is told" width="100%"></a>

One release is going live in six markets. This report tells the steering meeting where it can launch, where it can launch with conditions and where it must wait, and why.

**[▶ Open the live report](https://ferdinandozcc.github.io/release-readiness-cockpit/)** · no install, works on a phone · fictional client (Qelvora) and synthetic data

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/readme/scorecard-dark.svg"><img src="docs/readme/scorecard-light.svg" alt="6 markets, one release, 3 go, 2 with conditions, 1 must wait. 192 test scenarios run, 184 passed. 98.6% of regulatory scenarios passed, anything under 100% is a hard stop. 5 criteria, agreed before testing, the go or no-go is computed, never typed." width="100%"></picture>

The go or no-go is computed from criteria agreed before testing, never typed by hand. The message to the market teams is drafted by AI from the same data, and it only goes out if a check confirms every figure and decision in it.

## How it works

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/readme/flow-dark.svg"><img src="docs/readme/flow-light.svg" alt="From test results to what each market is told. Criteria first (five of them, agreed before testing starts), Test results (scenarios, defects and sign-offs by market), Code decides (go, go with conditions or no-go for each market), AI drafts (the message to the market teams), A check (blocks a wrong figure or a market left out)." width="100%"></picture>

## Use it for your release

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/readme/adapt-dark.svg"><img src="docs/readme/adapt-light.svg" alt="Your criteria. Hard stops and conditions written down before testing, so nobody argues the bar on launch day. Your markets. Markets, journeys, scenarios, defects and sign-offs in one data model, here filled with fictional data. Your scoring. Incident impact and improvement priority as two short formulas anyone can read and change. Your message. A template by default, or a language model with one variable. The same check applies to both." width="100%"></picture>

## Try it

```bash
python -m pytest -q      # 12 tests
python build.py          # writes data/*.json, docs/index.html and docs/release-message.md
```

Standard library only. GitHub Pages serves `docs/`.

## The detail

<details><summary><b>What the report answers</b></summary>

| Question a release manager gets asked | Where it is answered |
|---|---|
| Can we go live, and where? | Recommendation and **go/no-go by market**, computed from five criteria agreed before UAT |
| What exactly is stopping a market? | Blockers and conditions named per market, with defect IDs |
| Did UAT cover the journeys that matter? | **Coverage** of six consumer journeys by market, regulatory journeys flagged |
| Is the platform healthy, or does the average hide a problem? | **Platform KPIs**, consumer-weighted, with a row per market |
| Which incidents hurt consumers most, and are the follow-ups done? | **Business impact score** per incident and preventive-action status |
| What should we fix next, and why? | **Improvement priorities** on consumer value, market impact, risk reduction and scalability |
| What are markets telling us? | **Market feedback** grouped into themes across markets |
| What do we tell the markets? | A **release message** drafted from the data and checked before it goes out |

</details>

<details><summary><b>How decisions are made</b></summary>

**Go/no-go** (criteria agreed before UAT starts):

| | Criterion | Type |
|---|---|---|
| C1 | No open critical defects | hard stop |
| C2 | 100% of regulatory scenarios passed | hard stop |
| C3 | At least 98% of planned scenarios executed | condition |
| C4 | At least 95% of executed scenarios passed | condition |
| C5 | No more than 2 open major defects, each with a workaround | condition |

Failing C1 or C2 is a **NO-GO**. Failing only C3 to C5 is a **CONDITIONAL GO** with the conditions written out. A market that is not on hold still needs its market lead's sign-off.

**Incident business impact** = consumers affected (thousands) × journey criticality (1–5) × 1.5 if the journey is regulatory. IT owns the technical resolution; this view owns consumer and market impact, communication and preventive actions.

**Improvement priority** = 20 × (0.35 consumer value + 0.25 market impact + 0.25 risk reduction + 0.15 scalability), each scored 1–5. Market impact comes from the share of active consumers in the markets that benefit. Effort sequences the work but does not change its value.

</details>

<details><summary><b>AI with a check</b></summary>

The release message can be written by a template (default) or by a language model (`RRC_MODE=llm`, needs `anthropic` and an API key). Either way, `rrc/comms.py::check` blocks publication if the draft:

- states a number or date that is not in the facts,
- leaves out a market that is on hold or conditional, or
- gives a market a decision it does not have.

The build fails in CI if the check fails, and the tests include drafts that should be rejected.

</details>

<details><summary><b>Where things are</b></summary>

```
rrc/model.py       data model: markets, journeys, scenarios, defects, sign-offs, KPIs, incidents, improvements, feedback
rrc/generate.py    fictional but internally consistent data
rrc/readiness.py   go/no-go rules, coverage, summary
rrc/ops.py         platform KPIs, incident impact, prioritisation, feedback themes
rrc/comms.py       release message, template or AI, and the grounding check
rrc/site.py        the static report page (no external scripts or fonts)
tools/readme_art.py  the images in this file, with a check in CI
build.py           builds everything; exits with an error if the message is not grounded
```

</details>

---
Built by Ferdinando Zanardi. Fictional client and synthetic data.
