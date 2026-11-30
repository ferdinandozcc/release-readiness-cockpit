"""Synthetic but internally consistent data for a fictional consumer brand.

The brand, people and numbers are invented. The scenario outcomes are set per
market so the release tells a realistic story: two markets ready, one awaiting
sign-off, two conditional and one held on a regulatory failure.
"""
import json
import random
from datetime import date, timedelta

from .model import (Defect, Feedback, Improvement, Incident, Journey, KpiSeries, Market,
                    PreventiveAction, Programme, Release, Scenario, SignOff)

BRAND = "Qelvora"
AS_OF = date(2026, 11, 27)

MARKETS = [
    Market("DE", "Germany", 420_000, "Market lead DE"),
    Market("IT", "Italy", 310_000, "Market lead IT"),
    Market("ES", "Spain", 260_000, "Market lead ES"),
    Market("PL", "Poland", 180_000, "Market lead PL"),
    Market("PT", "Portugal", 90_000, "Market lead PT"),
    Market("CZ", "Czechia", 70_000, "Market lead CZ"),
]

JOURNEYS = [
    Journey("J1", "Registration and age verification", 5, True),
    Journey("J2", "Checkout and payment", 5, False),
    Journey("J3", "Subscription management", 4, False),
    Journey("J4", "Device registration and warranty", 3, False),
    Journey("J5", "Loyalty and rewards", 2, False),
    Journey("J6", "Consent and marketing preferences", 4, True),
]

# (journey, title, regulatory)
CATALOGUE = [
    ("J1", "Sign up with email", False),
    ("J1", "Sign up with social login", False),
    ("J1", "Age check: adult consumer passes", True),
    ("J1", "Age check: under-age consumer is blocked", True),
    ("J1", "Age check: retry after document upload", True),
    ("J1", "National age-verification method (market rules)", True),
    ("J1", "Account recovery", False),
    ("J2", "Age-restricted items cannot be bought as guest", True),
    ("J2", "Card payment", False),
    ("J2", "Wallet payment", False),
    ("J2", "Local payment method", False),
    ("J2", "Promo code applied at checkout", False),
    ("J2", "Order confirmation email", False),
    ("J2", "Refund flow", False),
    ("J3", "Start a subscription", False),
    ("J3", "Change delivery frequency", False),
    ("J3", "Pause a subscription", False),
    ("J3", "Cancel a subscription online in two steps", True),
    ("J3", "Renewal reminder sent before charge", True),
    ("J4", "Register device by serial number", False),
    ("J4", "Register device by QR code", False),
    ("J4", "Start a warranty claim", False),
    ("J4", "Firmware update prompt", False),
    ("J5", "Earn points on an order", False),
    ("J5", "Redeem a reward", False),
    ("J5", "Tier upgrade", False),
    ("J5", "Points expiry notice", False),
    ("J6", "Marketing opt-in unticked by default", True),
    ("J6", "Withdraw consent", True),
    ("J6", "Preference centre saves changes", True),
    ("J6", "Consent record exported on request", True),
    ("J6", "Cookie choices respected after login", True),
]

# Latest-run exceptions per market: (catalogue index, status, defect severity, defect title, workaround)
OUTCOMES = {
    "DE": [(26, "failed", "minor", "Expiry notice shows date in US format", True)],
    "PT": [],
    "ES": [(16, "failed", "major", "Paused subscription resumes one cycle early", True)],
    "IT": [(10, "failed", "major", "Local payment method times out on 3-D Secure step", True),
           (25, "failed", "minor", "Tier badge not updated until next login", True)],
    "PL": [(5, "failed", "critical", "National age-verification step can be skipped on app", False),
           (12, "failed", "minor", "Confirmation email subject not translated", True)],
    "CZ": [(20, "blocked", None, None, None),
           (21, "blocked", None, None, None)],
}

# Defects found and fixed earlier in UAT (scenario passes on retest)
FIXED = [
    ("DE", 8, "major", "Card payment double-charged on network retry"),
    ("IT", 3, "critical", "Under-age consumer could reach checkout after back button"),
    ("ES", 28, "major", "Consent withdrawal not saved on mobile web"),
    ("PL", 17, "major", "Cancellation needed a phone call in one flow"),
    ("PT", 14, "minor", "Subscription start shows wrong currency symbol"),
    ("CZ", 9, "major", "Wallet payment button missing on small screens"),
    ("IT", 30, "major", "Consent export missing marketing channel field"),
    ("DE", 2, "critical", "Adult consumer rejected when document has two surnames"),
]

SIGNOFFS = {"DE": date(2026, 11, 26), "PT": date(2026, 11, 25)}


def _scenarios_and_defects():
    scenarios, defects = [], []
    n = 1
    for m in MARKETS:
        exceptions = {i: (st, sev, title, wa) for i, st, sev, title, wa in OUTCOMES[m.code]}
        for i, (j, title, reg) in enumerate(CATALOGUE):
            sid = f"{m.code}-{j}-{i + 1:02d}"
            status = exceptions.get(i, ("passed",))[0]
            scenarios.append(Scenario(sid, j, m.code, title, reg, status))
            if i in exceptions and exceptions[i][1]:
                _, sev, dtitle, wa = exceptions[i]
                defects.append(Defect(f"DEF-{300 + n}", sid, j, m.code, dtitle, sev, "open", wa))
                n += 1
    for code, i, sev, dtitle in FIXED:
        j = CATALOGUE[i][0]
        defects.append(Defect(f"DEF-{300 + n}", f"{code}-{j}-{i + 1:02d}", j, code, dtitle, sev, "fixed", False))
        n += 1
    return scenarios, defects


WEEKS = [f"W{w}" for w in range(40, 48)]

KPI_SPECS = [
    # kpi, unit, target, higher_is_better, base per market, noise
    ("Availability", "%", 99.9, True, {"DE": 99.96, "IT": 99.95, "ES": 99.95, "PL": 99.93, "PT": 99.97, "CZ": 99.94}, 0.02),
    ("Checkout conversion", "%", 3.0, True, {"DE": 3.4, "IT": 2.9, "ES": 3.2, "PL": 3.1, "PT": 3.3, "CZ": 3.0}, 0.12),
    ("Age-verification success", "%", 92.0, True, {"DE": 94.5, "IT": 93.0, "ES": 93.8, "PL": 90.5, "PT": 94.0, "CZ": 92.6}, 0.7),
    ("Page load p95", "s", 2.5, False, {"DE": 2.1, "IT": 2.3, "ES": 2.2, "PL": 2.4, "PT": 2.0, "CZ": 2.7}, 0.08),
]

# Shocks that tie the KPIs to the incident log
SHOCKS = {("Availability", "PL", "W45"): -0.55, ("Availability", "CZ", "W45"): -0.4,
          ("Age-verification success", "PL", "W42"): -6.0,
          ("Checkout conversion", "IT", "W46"): -0.3, ("Checkout conversion", "IT", "W47"): -0.35}


def _kpis(rng):
    out = []
    for kpi, unit, target, hib, base, noise in KPI_SPECS:
        for m in MARKETS:
            vals = []
            for w in WEEKS:
                v = base[m.code] + rng.uniform(-noise, noise) + SHOCKS.get((kpi, m.code, w), 0.0)
                if kpi == "Availability":
                    v = min(v, 100.0)
                vals.append(round(v, 2))
            out.append(KpiSeries(kpi, m.code, unit, target, hib, WEEKS, vals))
    return out


def _incidents():
    P = PreventiveAction
    return [
        Incident("INC-2027", "Consent banner not shown after app update", "J6", ["DE", "IT", "ES", "PL", "PT", "CZ"],
                 date(2026, 9, 22), 300, 41_000, True, "Release regression",
                 [P("Consent scenarios added to the regression suite", "QA lead", date(2026, 10, 6), "done"),
                  P("Consent check added to the market release checklist", "Digital Operations", date(2026, 10, 13), "done")]),
        Incident("INC-2033", "Age-verification provider outage", "J1", ["PL"],
                 date(2026, 10, 14), 210, 9_800, True, "Third-party provider",
                 [P("Review provider SLA and service credits", "Procurement", date(2026, 11, 15), "overdue"),
                  P("Fallback verification route when the provider is down", "D&IT identity", date(2026, 12, 12), "in_progress")]),
        Incident("INC-2038", "Slow product pages during seasonal campaign", "J2", ["DE"],
                 date(2026, 10, 27), 140, 26_000, False, "Capacity",
                 [P("Load test before every campaign launch", "D&IT platform", date(2026, 11, 10), "done")]),
        Incident("INC-2041", "Payment provider timeouts at checkout", "J2", ["PL", "CZ"],
                 date(2026, 11, 5), 95, 18_400, False, "Third-party provider",
                 [P("Provider failover with automatic retry", "D&IT payments", date(2026, 12, 5), "in_progress"),
                  P("Status message template for market teams", "Digital Operations", date(2026, 11, 12), "done")]),
        Incident("INC-2045", "Loyalty points not credited after orders", "J5", ["IT"],
                 date(2026, 11, 18), 600, 12_500, False, "Data synchronisation",
                 [P("Daily reconciliation and consumer notification", "D&IT CRM", date(2026, 11, 30), "in_progress")]),
        Incident("INC-2019", "Subscription renewal reminders delayed", "J3", ["ES", "PT"],
                 date(2026, 9, 8), 720, 7_200, False, "Batch scheduling",
                 [P("Move reminder job to event trigger", "D&IT CRM", date(2026, 9, 30), "done")]),
        Incident("INC-2047", "QR device registration fails on older app versions", "J4", ["CZ"],
                 date(2026, 11, 21), 480, 2_100, False, "App version support",
                 [P("Support QR registration on the two previous app versions", "D&IT apps", date(2026, 12, 8), "in_progress")]),
    ]


def _improvements():
    allm = [m.code for m in MARKETS]
    return [
        Improvement("IMP-01", "Fallback age-verification route when the provider is down", "J1", allm, 5, 5, 4, "M", "INC-2033, UAT Poland"),
        Improvement("IMP-02", "Payment provider failover", "J2", ["PL", "CZ"], 5, 4, 4, "L", "INC-2041"),
        Improvement("IMP-03", "Consent check in every market's release checklist", "J6", allm, 3, 5, 5, "S", "INC-2027"),
        Improvement("IMP-04", "Clearer document-upload guidance in the age check", "J1", allm, 4, 3, 5, "S", "Market feedback"),
        Improvement("IMP-05", "Pause a subscription from the app", "J3", ["ES", "IT", "PT"], 4, 1, 4, "M", "Market feedback"),
        Improvement("IMP-06", "Campaign load test as a release gate", "J2", allm, 3, 4, 5, "S", "INC-2038"),
        Improvement("IMP-07", "Loyalty points reconciliation alert", "J5", ["IT"], 3, 3, 4, "S", "INC-2045"),
        Improvement("IMP-08", "Local payment method for Czechia", "J2", ["CZ"], 3, 2, 1, "M", "Market request, Czechia"),
        Improvement("IMP-09", "QR registration on older app versions", "J4", ["CZ", "PL"], 2, 2, 3, "S", "INC-2047"),
    ]


FEEDBACK_TEXTS = {
    "DE": ["Document upload for the age check rejects photos taken in low light",
           "Consumers ask why the selfie step is needed after the ID check",
           "Product pages were slow during the campaign weekend",
           "Expiry notice for points shows the wrong date format",
           "Wallet payment works well, fewer declined cards than last quarter",
           "Warranty claim form asks for the serial twice"],
    "IT": ["Points from last week's orders are still missing",
           "Loyalty tier did not change after reaching the threshold",
           "Local payment method declined on the 3-D Secure step",
           "Consumers want to pause the subscription from the app, not only the web",
           "Some help texts are translated literally and read badly",
           "Checkout loading is slow on older phones",
           "Age verification asks for a document again after login"],
    "ES": ["Paused subscription restarted earlier than expected",
           "Consumers ask to change delivery frequency without calling",
           "Consent wording in the preference centre is unclear",
           "Age check document upload fails on some Android devices",
           "Renewal reminder arrived after the charge"],
    "PL": ["Age verification provider was down and consumers could not register",
           "National age check feels long compared with other markets",
           "Payment timeouts at checkout during peak hours",
           "Order confirmation email arrives in English",
           "Device registration by QR does not open the right screen",
           "Card payment declined for some local banks"],
    "PT": ["Subscription renewal reminder arrived late",
           "Consumers like the new rewards catalogue",
           "Some product descriptions are not translated",
           "Age check retry after document upload is confusing"],
    "CZ": ["Device registration by QR fails on older app versions",
           "Consumers ask for a local payment method",
           "Payment provider timeouts at checkout",
           "Product pages load slowly on mobile",
           "Warranty claim status is hard to find"],
}


def build(seed: int = 11) -> Programme:
    rng = random.Random(seed)
    scenarios, defects = _scenarios_and_defects()
    signoffs = [SignOff(m.code, m.code in SIGNOFFS, m.lead if m.code in SIGNOFFS else "", SIGNOFFS.get(m.code))
                for m in MARKETS]
    feedback = [Feedback(code, t) for code, texts in FEEDBACK_TEXTS.items() for t in texts]
    release = Release("R26.12", "Subscriptions and loyalty update", date(2026, 12, 10), date(2026, 12, 3), AS_OF)
    return Programme(BRAND, release, MARKETS, JOURNEYS, scenarios, defects, signoffs,
                     _kpis(rng), _incidents(), _improvements(), feedback)


def to_json(p: Programme) -> str:
    return json.dumps(p.to_dict(), indent=2, default=str)
