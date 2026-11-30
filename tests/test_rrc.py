import copy

from rrc.comms import check, facts, template_narrative
from rrc.generate import build
from rrc.model import Defect
from rrc.ops import band, feedback_view, impact_score, incident_view, prioritise
from rrc.readiness import CONDITIONAL, GO, NO_GO, market_readiness, summary


def _all():
    p = build()
    r = market_readiness(p)
    s = summary(r, p)
    i = incident_view(p)
    pr = prioritise(p)
    return p, r, s, i, pr, facts(p, r, s, i, pr)


def test_decisions_follow_the_rules():
    _, readiness, *_ = _all()
    for r in readiness:
        hard = not r["checks"]["C1"] or not r["checks"]["C2"]
        soft = not all(r["checks"][c] for c in ("C3", "C4", "C5"))
        expected = NO_GO if hard else (CONDITIONAL if soft else GO)
        assert r["decision"] == expected, r["market"]


def test_open_critical_defect_stops_a_market():
    p = build()
    target = next(m.code for m in p.markets if m.code == "PT")
    p.defects.append(Defect("DEF-999", f"{target}-J2-09", "J2", target, "Card payment fails", "critical", "open"))
    r = next(x for x in market_readiness(p) if x["market"] == target)
    assert r["decision"] == NO_GO and "C1" in r["failed_criteria"]


def test_failed_regulatory_scenario_stops_a_market():
    p = build()
    s = next(s for s in p.scenarios if s.market == "DE" and s.regulatory)
    s.status = "failed"
    r = next(x for x in market_readiness(p) if x["market"] == "DE")
    assert r["decision"] == NO_GO and "C2" in r["failed_criteria"]


def test_blocked_scenarios_make_a_conditional_go_with_named_conditions():
    _, readiness, *_ = _all()
    cz = next(r for r in readiness if r["market"] == "CZ")
    assert cz["decision"] == CONDITIONAL and cz["conditions"] and "blocked" in cz["conditions"][0]


def test_no_go_market_has_no_signoff():
    _, readiness, *_ = _all()
    for r in readiness:
        if r["decision"] == NO_GO:
            assert r["signoff"] == "Held"


def test_impact_score_and_bands():
    p = build()
    j = {x.code: x for x in p.journeys}
    inc = next(i for i in p.incidents if i.id == "INC-2027")
    assert impact_score(inc, j) == 41.0 * 4 * 1.5
    assert band(150) == "Severe" and band(59.9) == "Moderate" and band(5) == "Low"
    rows = incident_view(p)["incidents"]
    assert [r["impact"] for r in rows] == sorted((r["impact"] for r in rows), reverse=True)


def test_prioritisation_is_ranked_and_bounded():
    rows = prioritise(build())
    assert [r["rank"] for r in rows] == list(range(1, len(rows) + 1))
    assert all(0 <= r["score"] <= 100 for r in rows)
    assert [r["score"] for r in rows] == sorted((r["score"] for r in rows), reverse=True)


def test_every_feedback_item_gets_a_theme():
    p = build()
    assert sum(t["total"] for t in feedback_view(p)) == len(p.feedback)


def test_template_message_passes_the_check():
    *_, f = _all()
    assert check(template_narrative(f), f) == []


def test_check_rejects_an_invented_number():
    *_, f = _all()
    text = template_narrative(f).replace("cover", "cover 91.2% of revenue and")
    assert any("91.2" in p for p in check(text, f))


def test_check_rejects_a_hidden_no_go():
    *_, f = _all()
    text = "\n".join(l for l in template_narrative(f).splitlines() if "NO-GO" not in l)
    assert any("Poland" in p for p in check(text, f))


def test_check_rejects_a_market_given_the_wrong_decision():
    *_, f = _all()
    text = template_narrative(f) + "\nSpain is a NO-GO until further notice."
    assert any("Spain" in p for p in check(text, f))
