"""Resolve one ordered sequence. Time stamps and suite totals never close a failure."""

from collections.abc import Iterable
from dataclasses import asdict, dataclass
from typing import Literal

Observation = Literal["failed", "passed", "skipped", "ambiguous"]
Identity = tuple[str, str]  # classname, name


class InvalidHistory(ValueError):
    """A history cannot be interpreted safely."""


@dataclass(frozen=True, slots=True)
class Result:
    outcome: Observation
    has_failure: bool


@dataclass(frozen=True, slots=True)
class Report:
    run: int
    lane: str
    filename: str
    cases: dict[Identity, Result]


@dataclass(slots=True)
class Finding:
    lane: str
    classname: str
    name: str
    first_failure: str
    last_failure: str
    last_seen: str
    observation: Observation
    verified_by: str | None = None

    def row(self, head: dict[str, str]) -> dict:
        if self.verified_by:
            state = "verified"
        elif self.lane not in head:
            state = "lane_missing"
        elif head[self.lane] != self.last_seen:
            state = "absent"
        else:
            state = self.observation
        return {**asdict(self), "state": state}


@dataclass(frozen=True, slots=True)
class History:
    runs: int
    reports: int
    latest: int
    head: dict[str, str]
    unresolved: list[dict]
    verified: list[dict]
    sources: list[dict]

    def summary(self) -> dict:
        return {
            "schema": 1,
            "runs": self.runs,
            "reports": self.reports,
            "latest": self.latest,
            "unresolved_count": len(self.unresolved),
            "verified_count": len(self.verified),
        }

    def document(self) -> dict:
        return {
            **self.summary(),
            "sources": self.sources,
            "head": self.head,
            "unresolved": self.unresolved,
            "verified": self.verified,
        }


def resolve(reports: Iterable[Report]) -> History:
    """Retain the latest failure episode per exact (lane, classname, name)."""
    episodes: dict[tuple[str, str, str], Finding] = {}
    head: dict[str, str] = {}
    sources: list[dict] = []
    runs = count = 0
    latest = -1
    for report in reports:
        if report.run < latest:
            raise InvalidHistory("Reports must be in increasing run order.")
        if report.run != latest:
            latest = report.run
            head = {}
            runs += 1
        if report.lane in head:
            raise InvalidHistory("Two files identify the same run and lane.")
        source = report.filename
        head[report.lane] = source
        count += 1
        sources.append(
            {
                "file": source,
                "identities": len(report.cases),
                "with_failure": sum(r.has_failure for r in report.cases.values()),
                "ambiguous": sum(r.outcome == "ambiguous" for r in report.cases.values()),
            }
        )
        for (classname, name), result in report.cases.items():
            key = report.lane, classname, name
            item = episodes.get(key)
            if item is None or item.verified_by:
                if result.has_failure:
                    episodes[key] = Finding(*key, source, source, source, result.outcome)
                elif item is not None:
                    item.last_seen = source
                    item.observation = result.outcome
                continue
            item.last_seen = source
            item.observation = result.outcome
            if result.has_failure:
                item.last_failure = source
            elif result.outcome == "passed":
                item.verified_by = source

    if not count:
        raise InvalidHistory("No reports found. Start with 1.xml or 1-linux.xml.")
    unresolved: list[dict] = []
    verified: list[dict] = []
    for key in sorted(episodes):
        item = episodes[key]
        target = verified if item.verified_by else unresolved
        target.append(item.row(head))
    return History(runs, count, latest, head, unresolved, verified, sources)
