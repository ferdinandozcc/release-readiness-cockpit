"""Go/no-go per market, from explicit criteria agreed before UAT starts.

The decision is computed, never typed. Hard criteria (critical defects,
regulatory scenarios) stop a market; soft criteria turn a go into a
conditional go with named conditions.
"""
from collections import defaultdict

CRITERIA = {
    "C1": "No open critical defects",
    "C2": "100% of regulatory scenarios passed",
    "C3": "At least 98% of planned scenarios executed",
    "C4": "At least 95% of executed scenarios passed",
    "C5": "No more than 2 open major defects, each with a workaround",
}
HARD = {"C1", "C2"}
EXEC_MIN, PASS_MIN, MAJOR_MAX = 98.0, 95.0, 2

GO, CONDITIONAL, NO_GO = "GO", "CONDITIONAL GO", "NO-GO"


def _lc(t):
    return t if t[:2].isupper() else t[0].lower() + t[1:]


def _pct(a, b):
    return round(100.0 * a / b, 1) if b else 0.0


def market_readiness(p):
    by_market = defaultdict(list)
    for s in p.scenarios:
        by_market[s.market].append(s)
    open_defects = [d for d in p.defects if d.status == "open"]
    signoff = {s.market: s for s in p.signoffs}
    out = []
    for m in p.markets:
        sc = by_market[m.code]
        planned = len(sc)
        executed = [s for s in sc if s.status in ("passed", "failed")]
        passed = [s for s in executed if s.status == "passed"]
        reg = [s for s in sc if s.regulatory]
        reg_passed = [s for s in reg if s.status == "passed"]
        defects = [d for d in open_defects if d.market == m.code]
        crit = [d for d in defects if d.severity == "critical"]
        majors = [d for d in defects if d.severity == "major"]
        exec_pct, pass_pct = _pct(len(executed), planned), _pct(len(passed), len(executed))
        checks = {
            "C1": not crit,
            "C2": len(reg_passed) == len(reg),
            "C3": exec_pct >= EXEC_MIN,
            "C4": pass_pct >= PASS_MIN,
            "C5": len(majors) <= MAJOR_MAX and all(d.workaround for d in majors),
        }
        failed = [c for c, ok in checks.items() if not ok]
        if any(c in HARD for c in failed):
            decision = NO_GO
        elif failed:
            decision = CONDITIONAL
        else:
            decision = GO
        conditions = []
        if not checks["C3"]:
            blocked = [s for s in sc if s.status in ("blocked", "not_run")]
            conditions.append(f"run the {len(blocked)} blocked scenarios (" + " and ".join(_lc(s.title) for s in blocked) + ")")
        if not checks["C4"]:
            conditions.append("retest and close " + " and ".join(f"{d.id} ({_lc(d.title)})" for d in defects if d.severity != "critical"))
        blockers = [f"{d.id} ({_lc(d.title)})" for d in crit]
        reg_failed = [s for s in reg if s.status != "passed"]
        so = signoff[m.code]
        if decision == NO_GO:
            signoff_state = "Held"
        elif so.signed:
            signoff_state = "Signed off"
        else:
            signoff_state = "Awaiting sign-off"
        out.append({
            "market": m.code, "name": m.name, "consumers": m.active_consumers,
            "planned": planned, "executed": len(executed), "passed": len(passed),
            "exec_pct": exec_pct, "pass_pct": pass_pct,
            "regulatory": len(reg), "regulatory_passed": len(reg_passed),
            "regulatory_failed": [s.title for s in reg_failed],
            "open_critical": len(crit), "open_major": len(majors),
            "open_minor": len([d for d in defects if d.severity == "minor"]),
            "checks": checks, "failed_criteria": failed, "decision": decision,
            "conditions": conditions, "blockers": blockers,
            "signoff": signoff_state, "signed_by": so.by, "signed_on": str(so.on) if so.on else "",
        })
    return out


def coverage(p):
    """Journeys x markets: planned, passed, failed, blocked and whether a regulatory scenario failed."""
    cells = {}
    for s in p.scenarios:
        c = cells.setdefault((s.journey, s.market), {"planned": 0, "passed": 0, "failed": 0, "blocked": 0, "reg_fail": False})
        c["planned"] += 1
        if s.status == "passed":
            c["passed"] += 1
        elif s.status == "failed":
            c["failed"] += 1
            c["reg_fail"] = c["reg_fail"] or s.regulatory
        else:
            c["blocked"] += 1
    for c in cells.values():
        c["pass_pct"] = _pct(c["passed"], c["planned"])
    return cells


def summary(readiness, p):
    counts = {d: sum(1 for r in readiness if r["decision"] == d) for d in (GO, CONDITIONAL, NO_GO)}
    total_consumers = sum(m.active_consumers for m in p.markets)
    ready_consumers = sum(r["consumers"] for r in readiness if r["decision"] != NO_GO)
    reg_total = sum(r["regulatory"] for r in readiness)
    reg_passed = sum(r["regulatory_passed"] for r in readiness)
    scen = sum(r["planned"] for r in readiness)
    passed = sum(r["passed"] for r in readiness)
    return {
        "counts": counts,
        "markets": len(readiness),
        "consumers_total": total_consumers,
        "consumers_covered_pct": _pct(ready_consumers, total_consumers),
        "regulatory_pass_pct": _pct(reg_passed, reg_total),
        "regulatory_total": reg_total, "regulatory_passed": reg_passed,
        "scenarios": scen, "scenarios_passed": passed,
        "open_critical": sum(r["open_critical"] for r in readiness),
        "open_major": sum(r["open_major"] for r in readiness),
        "fixed_in_uat": sum(1 for d in p.defects if d.status == "fixed"),
    }
