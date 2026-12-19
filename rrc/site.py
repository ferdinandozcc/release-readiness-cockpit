"""Static, self-contained report page. No external scripts, fonts or trackers."""
import html
from datetime import date

from .readiness import CONDITIONAL, CRITERIA, GO, NO_GO

E = html.escape

CSS = r"""
:root{--ink:#0f172a;--ink2:#475569;--ink3:#8a97ab;--line:#e3e8ef;--bg:#f4f6f9;--card:#fff;--navy:#0b1f3a;--navy2:#13305a;
--blue:#257de0;--blue-soft:#e8f1fc;--good:#0aac23;--good-ink:#006c10;--good-bg:#e7f6ea;--warn:#fbb315;--warn-ink:#7a4f00;--warn-bg:#fff4d9;
--ser:#f18a59;--ser-ink:#8f3a12;--ser-bg:#fdece3;--crit:#dc3c3d;--crit-ink:#a51e1f;--crit-bg:#fce8e8;--neutral-bg:#eef1f5}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.55 Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;font-variant-numeric:tabular-nums}
a{color:var(--blue);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:1180px;margin:0 auto;padding:0 28px}
header.top{background:linear-gradient(135deg,var(--navy) 0%,var(--navy2) 100%);color:#fff;padding:34px 0 30px}
.eyebrow{font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:#9fb6d6;font-weight:600}
.top h1{font-size:30px;line-height:1.2;margin:10px 0 6px;font-weight:700;letter-spacing:-.01em}
.top .sub{color:#c9d6ea;font-size:15px}
.meta{display:flex;flex-wrap:wrap;gap:22px;margin-top:20px;font-size:13px;color:#c9d6ea}
.meta b{display:block;color:#fff;font-size:15px;font-weight:600}
.toprow{display:flex;justify-content:space-between;align-items:flex-start;gap:24px;flex-wrap:wrap}
.verdict{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.18);border-radius:12px;padding:14px 18px;min-width:250px}
.verdict .k{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#9fb6d6;font-weight:600}
.verdict .v{font-size:22px;font-weight:700;margin-top:4px}.verdict .s{font-size:12.5px;color:#c9d6ea}
nav.tabs{position:sticky;top:0;z-index:5;background:rgba(255,255,255,.96);backdrop-filter:blur(6px);border-bottom:1px solid var(--line)}
nav.tabs .wrap{display:flex;gap:4px;overflow-x:auto}
nav.tabs a{padding:13px 12px;font-size:13px;color:var(--ink2);white-space:nowrap;border-bottom:2px solid transparent;font-weight:500}
nav.tabs a:hover{color:var(--ink);text-decoration:none;border-bottom-color:var(--line)}
section{padding:34px 0 6px}
h2{font-size:20px;margin:0 0 4px;letter-spacing:-.01em}
.lede{color:var(--ink2);margin:0 0 18px;max-width:820px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px 22px;box-shadow:0 1px 2px rgba(15,23,42,.04)}
.grid4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}.grid2{display:grid;grid-template-columns:1fr 1fr;gap:14px}
@media(max-width:900px){.grid4{grid-template-columns:repeat(2,minmax(0,1fr))}.grid2{grid-template-columns:1fr}}@media(max-width:560px){.grid4{grid-template-columns:minmax(0,1fr)}.top h1{font-size:24px}}
.tile .k{font-size:12px;color:var(--ink2);font-weight:500}.tile .v{font-size:30px;font-weight:700;letter-spacing:-.02em;margin:4px 0 2px}
.tile .s{font-size:12.5px;color:var(--ink2)}
.reco{border-left:4px solid var(--blue);font-size:16.5px;line-height:1.6}
.reco .k{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--blue);font-weight:700;margin-bottom:6px}
ol.decisions{margin:6px 0 0;padding-left:20px}ol.decisions li{margin:6px 0}
table{width:100%;border-collapse:collapse;font-size:13px}
th{text-align:left;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--ink3);font-weight:600;padding:9px 10px;border-bottom:1px solid var(--line);white-space:nowrap}
td{padding:11px 10px;border-bottom:1px solid var(--line);vertical-align:top}
tr:last-child td{border-bottom:none}
td.num,th.num{text-align:right}
.badge{display:inline-flex;align-items:center;gap:6px;font-size:12px;font-weight:600;padding:3px 9px;border-radius:999px;white-space:nowrap}
.b-good{background:var(--good-bg);color:var(--good-ink)}.b-warn{background:var(--warn-bg);color:var(--warn-ink)}
.b-ser{background:var(--ser-bg);color:var(--ser-ink)}.b-crit{background:var(--crit-bg);color:var(--crit-ink)}.b-neutral{background:var(--neutral-bg);color:var(--ink2)}
.ic{width:14px;height:14px;flex:none}
.muted{color:var(--ink2)}.small{font-size:12px}.tiny{font-size:11.5px;color:var(--ink3)}
.mk{font-weight:700}.cond{font-size:12.5px;color:var(--ink2);margin-top:3px;max-width:420px}
.heat{display:grid;gap:4px}
.hcell{border-radius:8px;padding:9px 10px;font-size:12.5px;min-height:52px}
.hcell b{display:block;font-size:14px}
.hhead{font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--ink3);font-weight:600;padding:6px 4px;align-self:end}
.hrow{font-size:13px;font-weight:600;padding:9px 4px;align-self:center}
.legend{display:flex;gap:16px;flex-wrap:wrap;font-size:12px;color:var(--ink2);margin-top:12px}
.legend span{display:inline-flex;align-items:center;gap:6px}.sw{width:12px;height:12px;border-radius:3px;display:inline-block}
.kpi .head{display:flex;justify-content:space-between;align-items:center}.kpi .v{font-size:26px;font-weight:700;margin:6px 0 0}
.kpi .t{font-size:12px;color:var(--ink2)}
.spark-cell{display:flex;align-items:center;gap:8px}
.bar-track{height:8px;background:var(--neutral-bg);border-radius:4px;min-width:120px;position:relative}
.bar-fill{height:8px;border-radius:4px;background:var(--blue)}
.dots{display:inline-flex;gap:3px}.dot{width:8px;height:8px;border-radius:50%;background:var(--line)}.dot.on{background:var(--blue)}
.chip{font-size:11.5px;font-weight:600;border:1px solid var(--line);border-radius:6px;padding:1px 7px;color:var(--ink2)}
.qw{font-size:11px;font-weight:700;color:var(--good-ink);background:var(--good-bg);border-radius:6px;padding:2px 7px;margin-left:6px}
.mail{border:1px solid var(--line);border-radius:12px;overflow:hidden;background:#fff}
.mail .mh{background:#f8fafc;border-bottom:1px solid var(--line);padding:12px 18px;font-size:12.5px;color:var(--ink2)}
.mail .mh b{color:var(--ink)}.mail .mb{padding:18px 22px;white-space:pre-wrap;font-size:14px;line-height:1.65}
.check{display:flex;gap:10px;align-items:flex-start;margin-top:12px;padding:12px 14px;border-radius:10px;font-size:13px}
.method h3{font-size:14px;margin:0 0 6px}.method p,.method li{color:var(--ink2);font-size:13px}
.method code{background:var(--neutral-bg);padding:1px 6px;border-radius:5px;font-size:12px}
footer{padding:34px 0 50px;color:var(--ink3);font-size:12px}
.note{background:#fffbeb;border:1px solid #fde7a6;color:#6b4e00;border-radius:10px;padding:10px 14px;font-size:12.5px;margin-top:18px}
.fb{display:grid;gap:0}.fb .row{display:grid;align-items:center;border-bottom:1px solid var(--line);padding:8px 0}
.fb .row:last-child{border-bottom:none}
.bub{border-radius:50%;background:var(--blue);opacity:.85;margin:auto}
@media print{nav.tabs{display:none}body{background:#fff}.card{box-shadow:none}section{break-inside:avoid}}
"""

ICON = {
    "good": '<svg class="ic" viewBox="0 0 16 16"><circle cx="8" cy="8" r="7" fill="currentColor" opacity=".15"/><path d="M4.5 8.2l2.3 2.3 4.7-4.9" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "warn": '<svg class="ic" viewBox="0 0 16 16"><path d="M8 1.8l6.6 11.6H1.4z" fill="currentColor" opacity=".18"/><path d="M8 6v3.6M8 11.6v.1" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    "crit": '<svg class="ic" viewBox="0 0 16 16"><circle cx="8" cy="8" r="7" fill="currentColor" opacity=".15"/><path d="M5.5 5.5l5 5M10.5 5.5l-5 5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    "pause": '<svg class="ic" viewBox="0 0 16 16"><circle cx="8" cy="8" r="7" fill="currentColor" opacity=".15"/><path d="M6.3 5.2v5.6M9.7 5.2v5.6" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
}


def badge(kind, label):
    cls = {"good": "b-good", "warn": "b-warn", "ser": "b-ser", "crit": "b-crit", "neutral": "b-neutral"}[kind]
    icon = {"good": ICON["good"], "warn": ICON["warn"], "ser": ICON["warn"], "crit": ICON["crit"], "neutral": ICON["pause"]}[kind]
    return f'<span class="badge {cls}">{icon}{E(label)}</span>'


def decision_badge(d):
    return badge({GO: "good", CONDITIONAL: "warn", NO_GO: "crit"}[d], d)


def signoff_badge(s):
    return badge({"Signed off": "good", "Awaiting sign-off": "neutral", "Held": "crit"}[s], s)


def status_kind(s):
    return {"good": "good", "warning": "warn", "critical": "crit"}[s]


def fmt_date(iso):
    y, m, d = map(int, str(iso).split("-"))
    return date(y, m, d).strftime("%-d %b %Y")


def fmt_int(n):
    return f"{n:,}"


def sparkline(values, target, w=150, h=40, color="#257de0", show_target=True, title="", fluid=False):
    lo, hi = min(values + [target]), max(values + [target])
    pad = (hi - lo) * 0.15 or 0.5
    lo, hi = lo - pad, hi + pad
    x = lambda i: 3 + i * (w - 6) / (len(values) - 1)
    y = lambda v: h - 3 - (v - lo) / (hi - lo) * (h - 6)
    pts = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(values))
    tgt = (f'<line x1="0" x2="{w}" y1="{y(target):.1f}" y2="{y(target):.1f}" stroke="#8a97ab" stroke-width="1" '
           f'stroke-dasharray="3 3"/>') if show_target else ""
    last = f'<circle cx="{x(len(values)-1):.1f}" cy="{y(values[-1]):.1f}" r="3.2" fill="{color}" stroke="#fff" stroke-width="1.5"/>'
    size = f'width="100%" height="{h}" preserveAspectRatio="none"' if fluid else f'width="{w}" height="{h}"'
    return (f'<svg {size} viewBox="0 0 {w} {h}" role="img" style="display:block"><title>{E(title)}</title>{tgt}'
            f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>{last}</svg>')


def render(p, readiness, summ, cov, kpis, inc, prios, feedback, message, f):
    rel = p.release
    by = {d: [r for r in readiness if r["decision"] == d] for d in (GO, CONDITIONAL, NO_GO)}
    names = lambda rs: ", ".join(r["name"] for r in rs)
    cleared = len(by[GO]) + len(by[CONDITIONAL])

    # ---------- header ----------
    head = f"""
<header class="top"><div class="wrap"><div class="toprow"><div>
<div class="eyebrow">Release readiness report &middot; Consumer digital operations &middot; <span style="color:#ffd58a">fictional client, synthetic data</span></div>
<h1>{E(p.brand)} &middot; Release {E(rel.id)}</h1>
<div class="sub">{E(rel.name)} &mdash; business validation, market UAT and go/no-go across {len(p.markets)} markets</div>
<div class="meta"><div>Status as of<b>{fmt_date(rel.as_of)}</b></div><div>UAT closes<b>{fmt_date(rel.uat_closes)}</b></div>
<div>Planned go-live<b>{fmt_date(rel.go_live)}</b></div><div>Markets<b>{len(p.markets)}</b></div>
<div>Active consumers<b>{fmt_int(summ['consumers_total'])}</b></div></div></div>
<div class="verdict"><div class="k">Recommendation</div><div class="v">{cleared} of {len(p.markets)} markets go</div>
<div class="s">{len(by[CONDITIONAL])} with conditions &middot; {len(by[NO_GO])} on hold ({names(by[NO_GO])})</div></div>
</div></div></header>
<nav class="tabs"><div class="wrap">
<a href="#summary">Summary</a><a href="#gonogo">Go / no-go</a><a href="#coverage">UAT coverage</a><a href="#defects">Defects</a>
<a href="#platform">Platform performance</a><a href="#incidents">Incidents</a><a href="#priorities">Priorities</a>
<a href="#feedback">Market feedback</a><a href="#comms">Release communication</a><a href="#method">Method</a></div></nav>"""

    # ---------- summary ----------
    reco = (f"Approve go-live on {fmt_date(rel.go_live)} for <b>{cleared} of {len(p.markets)} markets</b>: "
            f"{names(by[GO])} as planned"
            + (f", and {names(by[CONDITIONAL])} once their conditions are closed by {fmt_date(rel.uat_closes)}" if by[CONDITIONAL] else "")
            + ". " + "".join(f"Hold <b>{E(r['name'])}</b> on the current release until {E(', '.join(r['blockers']))} is fixed and retested. " for r in by[NO_GO]))
    decisions = [f"Confirm go-live for {names(by[GO])}." + (f" Sign-off still needed from {names([r for r in by[GO] if r['signoff'] != 'Signed off'])}." if any(r['signoff'] != 'Signed off' for r in by[GO]) else "")]
    for r in by[CONDITIONAL]:
        decisions.append(f"Accept {r['name']} as a conditional go: {'; '.join(r['conditions'])}, by {fmt_date(rel.uat_closes)}.")
    for r in by[NO_GO]:
        decisions.append(f"Hold {r['name']}; agree the retest date for {', '.join(b.split(' (')[0] for b in r['blockers'])} and the message to consumers in that market.")
    for o in inc["overdue"]:
        decisions.append(f"Escalate the overdue action from {o['incident']}: {o['title'][0].lower() + o['title'][1:]} ({o['owner']}, due {fmt_date(o['due'])}).")
    s = summ
    tiles = [
        ("Markets cleared", f"{cleared}/{len(p.markets)}", f"{s['consumers_covered_pct']}% of active consumers"),
        ("Scenarios passed", f"{s['scenarios_passed']}/{s['scenarios']}", f"{round(100*s['scenarios_passed']/s['scenarios'],1)}% across journeys and markets"),
        ("Regulatory scenarios", f"{s['regulatory_passed']}/{s['regulatory_total']}", "age verification, consent, cancellation"),
        ("Open critical defects", f"{s['open_critical']}", f"{s['fixed_in_uat']} defects fixed during UAT"),
    ]
    summary = f"""
<section id="summary"><div class="wrap">
<div class="card reco"><div class="k">Recommendation to the steering meeting</div>{reco}</div>
<div class="grid4" style="margin-top:14px">{''.join(f'<div class="card tile"><div class="k">{k}</div><div class="v">{v}</div><div class="s">{E(sub)}</div></div>' for k, v, sub in tiles)}</div>
<div class="card" style="margin-top:14px"><h2 style="font-size:16px">Decisions needed</h2>
<ol class="decisions">{''.join(f'<li>{E(d)}</li>' for d in decisions)}</ol></div>
</div></section>"""

    # ---------- go / no-go ----------
    crit_heads = "".join(f'<th title="{E(t)}">{c}</th>' for c, t in CRITERIA.items())
    rows = ""
    for r in readiness:
        checks = "".join(f'<td title="{E(CRITERIA[c])}">{badge("good", "") if ok else badge("crit", "")}</td>'
                         for c, ok in r["checks"].items())
        notes = "".join(f'<div class="cond">Blocker: {E(b)}</div>' for b in r["blockers"]) + \
                "".join(f'<div class="cond">Condition: {E(c)}</div>' for c in r["conditions"])
        signed = f'<div class="tiny">{E(r["signed_by"])}, {fmt_date(r["signed_on"])}</div>' if r["signed_on"] else ""
        rows += (f'<tr><td><span class="mk">{E(r["name"])}</span><div class="tiny">{fmt_int(r["consumers"])} consumers</div></td>'
                 f'{checks}<td class="num">{r["exec_pct"]}%</td><td class="num">{r["pass_pct"]}%</td>'
                 f'<td>{decision_badge(r["decision"])}{notes}</td><td>{signoff_badge(r["signoff"])}{signed}</td></tr>')
    gonogo = f"""
<section id="gonogo"><div class="wrap"><h2>Go / no-go by market</h2>
<p class="lede">The decision is computed from five criteria agreed before UAT started. C1 and C2 are hard stops; failing C3 to C5 turns a go into a conditional go with named conditions. Hover a column for its definition.</p>
<div class="card" style="overflow-x:auto"><table><thead><tr><th>Market</th>{crit_heads}<th class="num">Executed</th><th class="num">Passed</th><th>Decision</th><th>Market sign-off</th></tr></thead>
<tbody>{rows}</tbody></table>
<div class="legend">{''.join(f'<span><b>{c}</b> {E(t)}</span>' for c, t in CRITERIA.items())}</div></div></div></section>"""

    # ---------- coverage heatmap ----------
    mk = [m.code for m in p.markets]
    cols = f"220px repeat({len(mk)},1fr)"
    cells = '<div class="hhead"></div>' + "".join(f'<div class="hhead">{E(m.name)}</div>' for m in p.markets)
    for j in p.journeys:
        cells += f'<div class="hrow">{E(j.name)}{" <span class=tiny>&middot; regulatory</span>" if j.regulatory else ""}</div>'
        for m in mk:
            c = cov[(j.code, m)]
            if c["reg_fail"]:
                bg, ink, lab = "var(--crit-bg)", "var(--crit-ink)", "regulatory fail"
            elif c["failed"]:
                bg, ink, lab = "var(--warn-bg)", "var(--warn-ink)", f"{c['failed']} failed"
            elif c["blocked"]:
                bg, ink, lab = "var(--neutral-bg)", "var(--ink2)", f"{c['blocked']} blocked"
            else:
                bg, ink, lab = "var(--good-bg)", "var(--good-ink)", "all passed"
            cells += (f'<div class="hcell" style="background:{bg};color:{ink}" title="{E(j.name)} &middot; {m}: {c["passed"]} of {c["planned"]} passed">'
                      f'<b>{c["passed"]}/{c["planned"]}</b>{lab}</div>')
    coverage = f"""
<section id="coverage"><div class="wrap"><h2>UAT coverage by consumer journey</h2>
<p class="lede">Scenarios passed out of planned, for each journey in each market. Regulatory journeys carry legal obligations, so a single failure there stops the market.</p>
<div class="card" style="overflow-x:auto"><div class="heat" style="grid-template-columns:{cols};min-width:820px">{cells}</div>
<div class="legend"><span><i class="sw" style="background:var(--good-bg);border:1px solid #bfe3c6"></i>All passed</span>
<span><i class="sw" style="background:var(--warn-bg);border:1px solid #f3d88f"></i>Failed scenarios</span>
<span><i class="sw" style="background:var(--crit-bg);border:1px solid #f1b9b9"></i>Regulatory scenario failed</span>
<span><i class="sw" style="background:var(--neutral-bg);border:1px solid #d7dde6"></i>Blocked, not executed</span></div></div></div></section>"""

    # ---------- defects ----------
    sev_kind = {"critical": "crit", "major": "ser", "minor": "neutral"}
    jn = {j.code: j.name for j in p.journeys}
    mname = {m.code: m.name for m in p.markets}
    open_d = sorted([d for d in p.defects if d.status == "open"], key=lambda d: ["critical", "major", "minor"].index(d.severity))
    fixed = [d for d in p.defects if d.status == "fixed"]
    drows = "".join(f'<tr><td class="mk">{d.id}</td><td>{badge(sev_kind[d.severity], d.severity.capitalize())}</td><td>{E(mname[d.market])}</td>'
                    f'<td>{E(jn[d.journey])}</td><td>{E(d.title)}</td><td>{"Yes" if d.workaround else "<b style=color:var(--crit-ink)>No</b>"}</td></tr>' for d in open_d)
    defects = f"""
<section id="defects"><div class="wrap"><h2>Open defects</h2>
<p class="lede">{len(open_d)} defects are open at the end of the second UAT cycle; {len(fixed)} were found and fixed earlier in UAT, {sum(1 for d in fixed if d.severity == 'critical')} of them critical. A major defect only allows a go when the market has a workaround it can live with.</p>
<div class="card" style="overflow-x:auto"><table><thead><tr><th>ID</th><th>Severity</th><th>Market</th><th>Journey</th><th>Description</th><th>Workaround</th></tr></thead><tbody>{drows}</tbody></table></div></div></section>"""

    # ---------- platform ----------
    unit = lambda k, v: f"{v:.2f}{k['unit']}" if k["unit"] == "%" else f"{v:.2f} {k['unit']}"
    kcards = ""
    for k in kpis:
        kcards += (f'<div class="card kpi"><div class="head"><span class="k" style="font-size:12.5px;font-weight:600">{E(k["kpi"])}</span>'
                   f'{badge(status_kind(k["status"]), "On target" if k["status"] == "good" else "Below target")}</div>'
                   f'<div class="v">{unit(k, k["latest"])}</div><div class="t">Target {unit(k, k["target"])} &middot; consumer-weighted, week {k["weeks"][-1][1:]}</div>'
                   f'<div style="margin-top:10px">{sparkline(k["overall"], k["target"], w=240, h=48, fluid=True, title=k["kpi"] + ": " + ", ".join(map(str, k["overall"])))}</div></div>')
    head_k = "".join(f'<th>{E(k["kpi"])}<div class="tiny" style="text-transform:none;letter-spacing:0">target {unit(k, k["target"])}</div></th>' for k in kpis)
    prow = ""
    for m in p.markets:
        prow += f'<tr><td class="mk">{E(m.name)}</td>'
        for k in kpis:
            mm = next(x for x in k["markets"] if x["market"] == m.code)
            col = {"good": "#257de0", "warning": "#c98500", "critical": "#dc3c3d"}[mm["status"]]
            mark = "" if mm["status"] == "good" else badge(status_kind(mm["status"]), "")
            prow += (f'<td><div class="spark-cell">{sparkline(mm["series"], k["target"], w=96, h=28, color=col, title=m.name + " " + k["kpi"] + ": " + ", ".join(map(str, mm["series"])))}'
                     f'<span><b>{unit(k, mm["value"])}</b></span>{mark}</div></td>')
        prow += "</tr>"
    platform = f"""
<section id="platform"><div class="wrap"><h2>Platform performance</h2>
<p class="lede">Last eight weeks, weighted by each market's active consumers. The dashed line is the target. Market rows show where the average hides a problem.</p>
<div class="grid4">{kcards}</div>
<div class="card" style="margin-top:14px;overflow-x:auto"><table><thead><tr><th>Market</th>{head_k}</tr></thead><tbody>{prow}</tbody></table></div></div></section>"""

    # ---------- incidents ----------
    band_kind = {"Severe": "crit", "High": "ser", "Moderate": "warn", "Low": "neutral"}
    band_col = {"Severe": "#dc3c3d", "High": "#f18a59", "Moderate": "#fbb315", "Low": "#b9c2cf"}
    mx = max(r["impact"] for r in inc["incidents"])
    irows = ""
    for r in inc["incidents"]:
        acts = "".join(f'<div class="small" style="margin-top:4px">{badge({"done": "good", "in_progress": "neutral", "overdue": "crit"}[a["status"]], a["status"].replace("_", " ").capitalize())} '
                       f'{E(a["title"])} <span class="tiny">&middot; {E(a["owner"])}, due {fmt_date(a["due"])}</span></div>' for a in r["actions"])
        irows += (f'<tr><td><span class="mk">{r["id"]}</span><div>{E(r["title"])}</div><div class="tiny">{E(r["journey"])} &middot; {", ".join(r["markets"])} &middot; {fmt_date(r["started"])}'
                  f'{" &middot; regulatory" if r["regulatory"] else ""}</div>{acts}</td>'
                  f'<td class="num">{fmt_int(r["consumers_affected"])}</td><td class="num">{r["duration_min"] // 60}h {r["duration_min"] % 60:02d}m</td>'
                  f'<td style="min-width:190px"><div style="display:flex;align-items:center;gap:8px"><div class="bar-track" style="flex:1" title="Impact {r["impact"]}">'
                  f'<div class="bar-fill" style="width:{100 * r["impact"] / mx:.0f}%;background:{band_col[r["band"]]}"></div></div><b>{r["impact"]:.0f}</b></div>'
                  f'<div style="margin-top:6px">{badge(band_kind[r["band"]], r["band"])}</div></td><td>{E(r["root_cause"])}</td></tr>')
    incidents = f"""
<section id="incidents"><div class="wrap"><h2>Incidents and business impact, last 90 days</h2>
<p class="lede">IT owns the technical fix; this view owns the consumer and market side. Impact = consumers affected (thousands) &times; journey criticality (1&ndash;5) &times; 1.5 when a regulatory journey is involved. {inc['actions_done']} of {inc['actions_total']} preventive actions are done, {inc['actions_in_progress']} in progress and <b>{inc['actions_overdue']} overdue</b>.</p>
<div class="card" style="overflow-x:auto"><table><thead><tr><th>Incident and preventive actions</th><th class="num">Consumers</th><th class="num">Duration</th><th>Business impact</th><th>Root cause</th></tr></thead><tbody>{irows}</tbody></table></div></div></section>"""

    # ---------- priorities ----------
    dots = lambda n: '<span class="dots">' + "".join(f'<i class="dot{" on" if i < n else ""}"></i>' for i in range(5)) + "</span>"
    prow2 = "".join(
        f'<tr><td class="num">{r["rank"]}</td><td><span class="mk">{r["id"]}</span> {E(r["title"])}{"<span class=qw>Quick win</span>" if r["quick_win"] else ""}'
        f'<div class="tiny">{E(r["journey"])} &middot; {", ".join(r["markets"]) if len(r["markets"]) < len(p.markets) else "all markets"} &middot; from {E(r["source"])}</div></td>'
        f'<td>{dots(r["consumer_value"])}</td><td title="{r["consumer_share_pct"]}% of active consumers">{dots(r["market_impact"])}</td><td>{dots(r["risk_reduction"])}</td><td>{dots(r["scalability"])}</td>'
        f'<td><span class="chip">{r["effort"]}</span></td><td style="min-width:150px"><div style="display:flex;align-items:center;gap:8px"><div class="bar-track" style="flex:1">'
        f'<div class="bar-fill" style="width:{r["score"]}%"></div></div><b>{r["score"]}</b></div></td></tr>' for r in prios)
    priorities = f"""
<section id="priorities"><div class="wrap"><h2>Improvement priorities</h2>
<p class="lede">Requests from incidents, UAT and markets, ranked on four criteria: consumer value (35%), market impact (25%, from the share of consumers in the markets that benefit), risk reduction (25%) and scalability across markets (15%). Effort sequences the work but does not change its value; a quick win scores 70 or more with small effort.</p>
<div class="card" style="overflow-x:auto"><table><thead><tr><th class="num">#</th><th>Improvement</th><th>Consumer value</th><th>Market impact</th><th>Risk reduction</th><th>Scalability</th><th>Effort</th><th>Priority</th></tr></thead><tbody>{prow2}</tbody></table></div></div></section>"""

    # ---------- feedback ----------
    mx_fb = max(max(t["markets"].values()) for t in feedback)
    fcols = f"220px repeat({len(mk)},1fr) 70px"
    fb = f'<div class="row" style="grid-template-columns:{fcols}"><div class="hhead">Theme</div>' + "".join(f'<div class="hhead" style="text-align:center">{c}</div>' for c in mk) + '<div class="hhead" style="text-align:right">Total</div></div>'
    for t in feedback:
        fb += f'<div class="row" style="grid-template-columns:{fcols}" title="{E(" | ".join(t["examples"]))}"><div><b style="font-size:13px">{E(t["theme"])}</b><div class="tiny">{E(t["examples"][0])}</div></div>'
        for c in mk:
            n = t["markets"].get(c, 0)
            size = 8 + 18 * n / mx_fb if n else 0
            fb += f'<div style="text-align:center">' + (f'<div class="bub" style="width:{size:.0f}px;height:{size:.0f}px" title="{c}: {n}"></div>' if n else '<span class="tiny">&ndash;</span>') + "</div>"
        fb += f'<div style="text-align:right;font-weight:700">{t["total"]}</div></div>'
    feedback_html = f"""
<section id="feedback"><div class="wrap"><h2>Market feedback, consolidated</h2>
<p class="lede">{sum(t['total'] for t in feedback)} items raised by market teams this cycle, grouped into themes. Themes reported by several markets are candidates for one global fix rather than local workarounds. Circle size shows the number of items.</p>
<div class="card" style="overflow-x:auto"><div class="fb" style="min-width:760px">{fb}</div></div></div></section>"""

    # ---------- communication ----------
    ok = not message["problems"]
    nchk = len(__import__("re").findall(r"\d+(?:[.,]\d+)?", message["text"]))
    chk = (f'<div class="check b-good">{ICON["good"]}<div><b>Grounding check passed.</b> {nchk} figures and every market decision in this draft were traced back to the data. '
           f'A draft that states a figure the data does not contain, or misstates a market\'s decision, is not published.</div></div>') if ok else \
          (f'<div class="check b-crit">{ICON["crit"]}<div><b>Grounding check failed.</b> {E("; ".join(message["problems"]))}</div></div>')
    who = "Drafted by AI from the data" if message["mode"] == "llm" else "Drafted from the data (template mode)"
    comms = f"""
<section id="comms"><div class="wrap"><h2>Release communication to markets</h2>
<p class="lede">The message to market leads is drafted from the same data as this report and checked before it goes out, so markets never receive a number or a decision that the data does not support.</p>
<div class="mail"><div class="mh"><b>To:</b> Market leads, D&amp;IT release management &nbsp;&middot;&nbsp; <b>Subject:</b> {E(rel.id)} go/no-go status, {fmt_date(rel.as_of)} &nbsp;&middot;&nbsp; <span class="tiny">{who}</span></div>
<div class="mb">{E(message["text"])}</div></div>{chk}</div></section>"""

    # ---------- method ----------
    method = f"""
<section id="method"><div class="wrap"><h2>Method</h2>
<p class="lede">How the numbers on this page are produced. Everything is computed from one data model; nothing is typed into the report by hand.</p>
<div class="grid2 method">
<div class="card"><h3>Go / no-go</h3><ul>{''.join(f'<li><b>{c}</b> {E(t)}{" (hard stop)" if c in ("C1","C2") else ""}</li>' for c, t in CRITERIA.items())}</ul>
<p>Criteria are agreed with market leads before UAT starts, so the decision on the day is a check, not a negotiation.</p></div>
<div class="card"><h3>Business impact of incidents</h3><p><code>impact = consumers affected / 1,000 &times; journey criticality &times; 1.5 if regulatory</code></p>
<p>Bands: Severe 150+, High 60+, Moderate 20+, Low below 20. Journey criticality: registration and age verification 5, checkout 5, subscriptions 4, consent 4, device registration 3, loyalty 2.</p></div>
<div class="card"><h3>Prioritisation</h3><p><code>priority = 20 &times; (0.35 value + 0.25 market impact + 0.25 risk reduction + 0.15 scalability)</code></p>
<p>Market impact comes from the share of active consumers in the markets that benefit: up to 10% scores 1, 25% scores 2, 50% scores 3, 75% scores 4, more scores 5.</p></div>
<div class="card"><h3>AI with a check</h3><p>The release message can be drafted by a language model or by a template. Either way it is published only if every figure in it appears in the data, every on-hold market is named as such and no market is given a decision it does not have.</p></div>
</div>
<div class="note"><b>Fictional client.</b> {E(p.brand)}, its markets, people and figures are invented to show a method; any resemblance to a real company is unintended. Built by Ferdinando Zanardi &middot; <a href="https://github.com/ferdinandozcc/release-readiness-cockpit">source code</a>.</div>
</div></section>"""

    foot = f'<footer><div class="wrap">Release readiness report &middot; generated from the data model on {fmt_date(rel.as_of)} &middot; fictional data</div></footer>'
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{E(p.brand)} &middot; Release {E(rel.id)} readiness</title><meta name="description" content="Is the release ready? Every go-live gate with its evidence, its owner and what still blocks it."><meta property="og:type" content="website"><meta property="og:title" content="Release readiness cockpit"><meta property="og:description" content="Is the release ready? Every go-live gate with its evidence, its owner and what still blocks it."><meta property="og:image" content="https://ferdinandozcc.github.io/release-readiness-cockpit/preview.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><style>{CSS}</style></head><body>'
            f'{head}<main>{summary}{gonogo}{coverage}{defects}{platform}{incidents}{priorities}{feedback_html}{comms}{method}</main>{foot}</body></html>')
