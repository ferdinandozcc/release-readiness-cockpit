"""Data model for a multi-market consumer release, seen from the business side."""
from dataclasses import dataclass, field, asdict
from datetime import date
from typing import List, Optional


@dataclass
class Market:
    code: str
    name: str
    active_consumers: int
    lead: str                      # role of the person who signs off for the market


@dataclass
class Journey:
    code: str
    name: str
    criticality: int               # 1-5: how much a failure hurts consumers and revenue
    regulatory: bool               # journeys carrying legal obligations (age verification, consent)


@dataclass
class Scenario:
    id: str
    journey: str
    market: str
    title: str
    regulatory: bool
    status: str                    # passed | failed | blocked | not_run (latest run)


@dataclass
class Defect:
    id: str
    scenario: str
    journey: str
    market: str
    title: str
    severity: str                  # critical | major | minor
    status: str                    # open | fixed
    workaround: bool = False


@dataclass
class SignOff:
    market: str
    signed: bool
    by: str = ""
    on: Optional[date] = None


@dataclass
class Release:
    id: str
    name: str
    go_live: date
    uat_closes: date
    as_of: date


@dataclass
class KpiSeries:
    kpi: str
    market: str
    unit: str
    target: float
    higher_is_better: bool
    weeks: List[str]
    values: List[float]


@dataclass
class PreventiveAction:
    title: str
    owner: str
    due: date
    status: str                    # done | in_progress | overdue


@dataclass
class Incident:
    id: str
    title: str
    journey: str
    markets: List[str]
    started: date
    duration_min: int
    consumers_affected: int
    regulatory: bool
    root_cause: str
    actions: List[PreventiveAction] = field(default_factory=list)


@dataclass
class Improvement:
    id: str
    title: str
    journey: str
    markets: List[str]
    consumer_value: int            # 1-5
    risk_reduction: int            # 1-5
    scalability: int               # 1-5: can it be reused across markets as is
    effort: str                    # S | M | L
    source: str                    # where the need came from


@dataclass
class Feedback:
    market: str
    text: str


@dataclass
class Programme:
    brand: str
    release: Release
    markets: List[Market]
    journeys: List[Journey]
    scenarios: List[Scenario]
    defects: List[Defect]
    signoffs: List[SignOff]
    kpis: List[KpiSeries]
    incidents: List[Incident]
    improvements: List[Improvement]
    feedback: List[Feedback]

    def to_dict(self):
        return asdict(self)
