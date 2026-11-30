"""Build the data files, the release message and the static site in docs/."""
import json
import sys
from pathlib import Path

from rrc.comms import build_message, facts
from rrc.generate import build, to_json
from rrc.ops import feedback_view, incident_view, kpi_overview, prioritise
from rrc.readiness import coverage, market_readiness, summary
from rrc.site import render

ROOT = Path(__file__).parent


def main():
    p = build()
    readiness = market_readiness(p)
    summ = summary(readiness, p)
    inc = incident_view(p)
    prios = prioritise(p)
    f = facts(p, readiness, summ, inc, prios)
    message = build_message(f)
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "programme.json").write_text(to_json(p))
    (ROOT / "data" / "facts.json").write_text(json.dumps(f, indent=2))
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "release-message.md").write_text(f"# Release message ({message['mode']} mode)\n\n{message['text']}\n")
    page = render(p, readiness, summ, coverage(p), kpi_overview(p), inc, prios, feedback_view(p), message, f)
    (ROOT / "docs" / "index.html").write_text(page)
    if message["problems"]:
        print("Grounding check FAILED:", *message["problems"], sep="\n - ")
        sys.exit(1)
    print(f"Built docs/index.html ({len(page) // 1024} KB). Grounding check passed.")


if __name__ == "__main__":
    main()
