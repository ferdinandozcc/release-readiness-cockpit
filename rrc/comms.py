"""Release communication to market teams, drafted from the data and checked before it is published.

The draft can come from a template (default, deterministic) or from a language
model (RRC_MODE=llm). Either way it must pass `check`: every number and date it
states must exist in the facts, every market on hold must be named as such,
and no market may be described with a decision it does not have.
"""
import json
import os
import re
from datetime import date

from .readiness import CONDITIONAL, GO, NO_GO


def _d(iso):
    y, m, d = map(int, str(iso).split("-"))
    return date(y, m, d).strftime("%-d %b %Y")


def facts(p, readiness, summ, incidents, priorities):
    rel = p.release
    return {
        "release": {"id": rel.id, "name": rel.name, "go_live": _d(rel.go_live), "uat_closes": _d(rel.uat_closes),
                    "as_of": _d(rel.as_of)},
        "summary": {"markets": summ["markets"], "go": summ["counts"][GO], "conditional": summ["counts"][CONDITIONAL],
                    "no_go": summ["counts"][NO_GO], "scenarios": summ["scenarios"],
                    "scenarios_passed": summ["scenarios_passed"], "regulatory_pass_pct": summ["regulatory_pass_pct"],
                    "consumers_covered_pct": summ["consumers_covered_pct"], "fixed_in_uat": summ["fixed_in_uat"]},
        "markets": [{"code": r["market"], "name": r["name"], "decision": r["decision"], "signoff": r["signoff"],
                     "pass_pct": r["pass_pct"], "exec_pct": r["exec_pct"], "blockers": r["blockers"],
                     "conditions": r["conditions"]} for r in readiness],
        "incidents": {"actions_overdue": incidents["actions_overdue"],
                      "overdue": [{"incident": a["incident"], "title": a["title"], "owner": a["owner"], "due": _d(a["due"])}
                                  for a in incidents["overdue"]]},
        "top_improvement": {"id": priorities[0]["id"], "title": priorities[0]["title"], "score": priorities[0]["score"], "score_max": 100},
    }


def template_narrative(f):
    s, rel = f["summary"], f["release"]
    by = {d: [m for m in f["markets"] if m["decision"] == d] for d in (GO, CONDITIONAL, NO_GO)}
    names = lambda ms: ", ".join(m["name"] for m in ms)
    lines = [f"Release {rel['id']} ({rel['name']}): business readiness as of {rel['as_of']}. "
             f"Go-live is planned for {rel['go_live']} and UAT closes on {rel['uat_closes']}.", ""]
    lines.append(f"{s['scenarios_passed']} of {s['scenarios']} scenarios have passed across {s['markets']} markets, "
                 f"and {s['fixed_in_uat']} defects were fixed during UAT. "
                 f"Markets cleared to launch, including those with conditions, cover {s['consumers_covered_pct']}% of active consumers.")
    lines.append("")
    if by[GO]:
        signed = [m for m in by[GO] if m["signoff"] == "Signed off"]
        waiting = [m for m in by[GO] if m["signoff"] != "Signed off"]
        txt = f"Ready (GO): {names(by[GO])}."
        if signed:
            txt += f" Signed off: {names(signed)}."
        if waiting:
            txt += f" Waiting for market sign-off: {names(waiting)}."
        lines.append(txt)
    for m in by[CONDITIONAL]:
        lines.append(f"{m['name']} is a CONDITIONAL GO. Before go-live, the team needs to " + "; and ".join(m["conditions"]) + ".")
    for m in by[NO_GO]:
        lines.append(f"{m['name']} is a NO-GO and stays on the current release until this is fixed and retested: "
                     + "; ".join(m["blockers"]) + ".")
    if f["incidents"]["overdue"]:
        o = f["incidents"]["overdue"][0]
        lines += ["", f"Follow-up from {o['incident']}: \"{o['title']}\" ({o['owner']}) was due on {o['due']} and is overdue."]
    t = f["top_improvement"]
    lines += ["", f"Top improvement for the next cycle: {t['id']}, {t['title']} (priority {t['score']} out of {t['score_max']})."]
    return "\n".join(lines)


PROMPT = """You write the release communication that goes to market teams of a consumer brand.
Use only the facts in the JSON below. Do not add numbers, dates or decisions that are not in it.
Name every market that is a NO-GO as NO-GO, and state each CONDITIONAL GO market's condition.
Plain business English, short paragraphs, no headings, under 220 words.

FACTS:
{facts}"""


def llm_narrative(f, model="claude-haiku-5-5"):
    import anthropic  # optional dependency
    client = anthropic.Anthropic()
    msg = client.messages.create(model=model, max_tokens=1200,
                                 messages=[{"role": "user", "content": PROMPT.format(facts=json.dumps(f, indent=1))}])
    return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text").strip()


_NUM = re.compile(r"\d+(?:[.,]\d+)?")
_ID = re.compile(r"\b(?:R\d+\.\d+|DEF-\d+|INC-\d+|IMP-\d+|[A-Z]{2}-J\d-\d+|J\d|C\d|3-D)\b")
_DECISION_WORDS = {NO_GO: "no-go", CONDITIONAL: "conditional"}


def check(text, f):
    """Return a list of problems; empty means the draft can be published."""
    problems = []
    facts_text = json.dumps(f)
    allowed = set(_NUM.findall(facts_text))
    for n in _NUM.findall(_ID.sub(" ", text)):
        if n not in allowed:
            problems.append(f"Number not in the data: {n}")
    sentences = re.split(r"(?<=[.:])\s+|\n", text)
    for m in f["markets"]:
        mentions = [s for s in sentences if m["name"] in s]
        if m["decision"] in (NO_GO, CONDITIONAL):
            word = _DECISION_WORDS[m["decision"]]
            if not any(word in s.lower() for s in mentions):
                problems.append(f"{m['name']} must be named as {m['decision']}")
        if m["decision"] != NO_GO and any("no-go" in s.lower() and m["name"] in s and
                                           not any(o["name"] in s for o in f["markets"] if o["decision"] == NO_GO)
                                           for s in mentions):
            problems.append(f"{m['name']} is described as NO-GO but its decision is {m['decision']}")
    return problems


def build_message(f):
    mode = os.environ.get("RRC_MODE", "template")
    text = llm_narrative(f) if mode == "llm" else template_narrative(f)
    return {"mode": mode, "text": text, "problems": check(text, f)}
