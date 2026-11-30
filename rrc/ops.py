"""Run-side views: platform KPIs, incident business impact, improvement priorities, market feedback."""
from collections import Counter, defaultdict

# ---------- platform performance ----------

def kpi_status(value, target, higher_is_better, unit):
    gap = (value - target) if higher_is_better else (target - value)
    if gap >= 0:
        return "good"
    tolerance = 0.05 if unit == "%" and target > 99 else (0.1 * abs(target) if unit == "s" else 0.05 * abs(target))
    return "warning" if abs(gap) <= tolerance else "critical"


def kpi_overview(p):
    weights = {m.code: m.active_consumers for m in p.markets}
    total = sum(weights.values())
    by_kpi = defaultdict(list)
    for s in p.kpis:
        by_kpi[s.kpi].append(s)
    out = []
    for kpi, series in by_kpi.items():
        weeks = series[0].weeks
        agg = [round(sum(s.values[i] * weights[s.market] for s in series) / total, 2) for i in range(len(weeks))]
        s0 = series[0]
        latest = {s.market: s.values[-1] for s in series}
        out.append({
            "kpi": kpi, "unit": s0.unit, "target": s0.target, "higher_is_better": s0.higher_is_better,
            "weeks": weeks, "overall": agg, "latest": agg[-1],
            "status": kpi_status(agg[-1], s0.target, s0.higher_is_better, s0.unit),
            "markets": [{"market": m, "value": v, "series": next(s.values for s in series if s.market == m),
                         "status": kpi_status(v, s0.target, s0.higher_is_better, s0.unit)} for m, v in latest.items()],
        })
    return out

# ---------- incidents ----------

REG_MULTIPLIER = 1.5
BANDS = [(150, "Severe"), (60, "High"), (20, "Moderate"), (0, "Low")]


def impact_score(inc, journeys):
    crit = journeys[inc.journey].criticality
    score = inc.consumers_affected / 1000 * crit * (REG_MULTIPLIER if inc.regulatory else 1.0)
    return round(score, 1)


def band(score):
    return next(name for floor, name in BANDS if score >= floor)


def incident_view(p):
    journeys = {j.code: j for j in p.journeys}
    rows = []
    for inc in p.incidents:
        s = impact_score(inc, journeys)
        rows.append({
            "id": inc.id, "title": inc.title, "journey": journeys[inc.journey].name, "markets": inc.markets,
            "started": str(inc.started), "duration_min": inc.duration_min,
            "consumers_affected": inc.consumers_affected, "regulatory": inc.regulatory,
            "root_cause": inc.root_cause, "impact": s, "band": band(s),
            "actions": [{"title": a.title, "owner": a.owner, "due": str(a.due), "status": a.status} for a in inc.actions],
        })
    rows.sort(key=lambda r: -r["impact"])
    actions = [a for r in rows for a in r["actions"]]
    status = Counter(a["status"] for a in actions)
    return {
        "incidents": rows,
        "consumers_affected": sum(r["consumers_affected"] for r in rows),
        "regulatory": sum(1 for r in rows if r["regulatory"]),
        "actions_total": len(actions),
        "actions_done": status.get("done", 0),
        "actions_in_progress": status.get("in_progress", 0),
        "actions_overdue": status.get("overdue", 0),
        "overdue": [dict(a, incident=r["id"]) for r in rows for a in r["actions"] if a["status"] == "overdue"],
    }

# ---------- improvement prioritisation ----------

WEIGHTS = {"consumer_value": 0.35, "market_impact": 0.25, "risk_reduction": 0.25, "scalability": 0.15}


def market_impact(markets, p):
    share = sum(m.active_consumers for m in p.markets if m.code in markets) / sum(m.active_consumers for m in p.markets)
    for limit, score in ((0.10, 1), (0.25, 2), (0.50, 3), (0.75, 4)):
        if share <= limit:
            return score, share
    return 5, share


def prioritise(p):
    journeys = {j.code: j.name for j in p.journeys}
    rows = []
    for imp in p.improvements:
        mi, share = market_impact(imp.markets, p)
        parts = {"consumer_value": imp.consumer_value, "market_impact": mi,
                 "risk_reduction": imp.risk_reduction, "scalability": imp.scalability}
        score = round(20 * sum(WEIGHTS[k] * v for k, v in parts.items()))
        rows.append({"id": imp.id, "title": imp.title, "journey": journeys[imp.journey], "markets": imp.markets,
                     "consumer_share_pct": round(100 * share, 1), **parts, "score": score, "effort": imp.effort,
                     "source": imp.source, "quick_win": score >= 70 and imp.effort == "S"})
    rows.sort(key=lambda r: (-r["score"], r["effort"]))
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    return rows

# ---------- market feedback ----------

THEMES = [
    ("Age verification friction", ["age check", "age verification", "document", "selfie", "age-verification"]),
    ("Payment and checkout", ["payment", "card", "checkout", "3-d secure", "declined", "wallet"]),
    ("Subscriptions", ["subscription", "pause", "frequency", "renewal"]),
    ("Device registration and warranty", ["device", "qr", "serial", "warranty"]),
    ("Loyalty and rewards", ["points", "reward", "tier", "loyalty"]),
    ("Content and translation", ["translat", "wording", "english", "help text", "descriptions"]),
    ("Speed", ["slow", "loading", "load "]),
]


def theme_of(text):
    t = text.lower()
    for name, keys in THEMES:
        if any(k in t for k in keys):
            return name
    return "Other"


def feedback_view(p):
    matrix = defaultdict(Counter)
    examples = defaultdict(list)
    for f in p.feedback:
        th = theme_of(f.text)
        matrix[th][f.market] += 1
        examples[th].append(f"{f.market}: {f.text}")
    themes = sorted(matrix, key=lambda t: -sum(matrix[t].values()))
    return [{"theme": t, "total": sum(matrix[t].values()), "markets": dict(matrix[t]),
             "markets_count": len(matrix[t]), "examples": examples[t][:3]} for t in themes]
