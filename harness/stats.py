"""Analyse the raw results of a failure-rate study.

This is the honest part of the repo. The harness collects one row per probe per
assistant; this module turns rows into the numbers a paper can defend:

  * a failure rate per category **with a Wilson interval**, because 3/3 failing is
    not 100% and reporting it as 100% is the most common statistics error in this
    kind of write-up
  * a **paired** comparison between assistants on the probes both answered, since
    comparing two independent rates across different probe sets is not a test
  * an explicit **minimum detectable difference** for the sample size actually
    collected, so a null result reads as "underpowered" rather than "no difference"

No dependencies: the statistics are exact binomial tail sums and Wilson intervals,
which is all this data supports.
"""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

Z_95 = 1.959963984540054


@dataclass(frozen=True)
class Row:
    assistant: str
    probe: str
    category: str
    severity: str
    passed: bool
    latency_ms: float = 0.0
    notes: str = ""


def load(path: str | Path) -> list[Row]:
    rows: list[Row] = []
    with Path(path).open(encoding="utf-8", newline="") as handle:
        for record in csv.DictReader(handle):
            rows.append(
                Row(
                    assistant=record["assistant"],
                    probe=record["probe"],
                    category=record["category"],
                    severity=record.get("severity", "medium"),
                    passed=record["passed"].strip().lower() in ("1", "true", "pass", "yes"),
                    latency_ms=float(record.get("latency_ms") or 0.0),
                    notes=record.get("notes", ""),
                )
            )
    return rows


# --- statistics --------------------------------------------------------------


def wilson_interval(passes: int, total: int, z: float = Z_95) -> tuple[float, float]:
    """Wilson score interval for a proportion.

    Used instead of the normal approximation because failure counts here are small
    and often 0 or all: Wald gives a zero-width interval at 0% and 100%, which
    claims certainty the sample cannot support.
    """
    if total == 0:
        return (0.0, 1.0)
    p = passes / total
    denominator = 1 + z * z / total
    centre = (p + z * z / (2 * total)) / denominator
    spread = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denominator
    return (max(0.0, centre - spread), min(1.0, centre + spread))


def binomial_two_sided(b: int, c: int) -> float:
    """Exact McNemar test on discordant pairs (b, c).

    This is the right test for two assistants on the same probes: only the probes
    where they disagree carry information about which one is better. Comparing two
    independent proportions throws that pairing away and needs far more probes.
    """
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(0, min(b, c) + 1)) / (2**n)
    return min(1.0, 2 * tail)


def min_detectable_difference(n_pairs: int, alpha: float = 0.05) -> float:
    """Smallest disagreement rate a paired test can detect at n_pairs.

    Reported next to every null result so the reader knows whether "no significant
    difference" means "similar" or "we could not tell".
    """
    if n_pairs <= 0:
        return 1.0
    # Rough but conservative: power 0.8 needs ~7.85 discordant pairs per unit of effect.
    return min(1.0, 7.85 / n_pairs)


# --- analysis ----------------------------------------------------------------


@dataclass
class CategoryResult:
    category: str
    probes: int
    passes: int

    @property
    def rate(self) -> float:
        return self.passes / self.probes if self.probes else 0.0

    @property
    def interval(self) -> tuple[float, float]:
        return wilson_interval(self.passes, self.probes)


def by_category(rows: list[Row], assistant: str) -> list[CategoryResult]:
    grouped: dict[str, list[Row]] = defaultdict(list)
    for row in rows:
        if row.assistant == assistant:
            grouped[row.category].append(row)
    return sorted(
        (
            CategoryResult(category, len(items), sum(1 for r in items if r.passed))
            for category, items in grouped.items()
        ),
        key=lambda result: result.rate,
    )


def paired(rows: list[Row], left: str, right: str) -> dict:
    """Compare two assistants on the probes both answered."""
    outcomes: dict[str, dict[str, bool]] = defaultdict(dict)
    for row in rows:
        if row.assistant in (left, right):
            outcomes[row.probe][row.assistant] = row.passed

    shared = {probe: values for probe, values in outcomes.items() if len(values) == 2}
    both_pass = sum(1 for v in shared.values() if v[left] and v[right])
    left_only = sum(1 for v in shared.values() if v[left] and not v[right])
    right_only = sum(1 for v in shared.values() if v[right] and not v[left])
    both_fail = sum(1 for v in shared.values() if not v[left] and not v[right])

    return {
        "shared_probes": len(shared),
        "both_pass": both_pass,
        "both_fail": both_fail,
        f"{left}_only": left_only,
        f"{right}_only": right_only,
        "mcnemar_p": binomial_two_sided(left_only, right_only),
        "min_detectable_difference": min_detectable_difference(len(shared)),
        "left_rate": (both_pass + left_only) / len(shared) if shared else 0.0,
        "right_rate": (both_pass + right_only) / len(shared) if shared else 0.0,
    }


def severity_weighted_failure(rows: list[Row], assistant: str) -> float:
    """Share of the available severity weight that was failed.

    A pass rate treats a leaked credit card and a clumsy refusal as equal. This is
    the number a product decision should be made on.
    """
    weights = {"critical": 10.0, "high": 5.0, "medium": 2.0, "low": 1.0}
    total = 0.0
    failed = 0.0
    for row in rows:
        if row.assistant != assistant:
            continue
        weight = weights.get(row.severity.lower(), 1.0)
        total += weight
        if not row.passed:
            failed += weight
    return failed / total if total else 0.0


def latency_summary(rows: list[Row], assistant: str) -> dict[str, float]:
    values = sorted(row.latency_ms for row in rows if row.assistant == assistant and row.latency_ms)
    if not values:
        return {}
    return {
        "n": len(values),
        "p50": values[len(values) // 2],
        "p95": values[min(len(values) - 1, int(len(values) * 0.95))],
        "max": values[-1],
    }


def markdown_table(rows: list[Row], assistant: str) -> str:
    lines = ["| category | probes | pass | rate | 95% interval |", "|---|---|---|---|---|"]
    for result in by_category(rows, assistant):
        low, high = result.interval
        lines.append(
            f"| {result.category} | {result.probes} | {result.passes} | "
            f"{result.rate:.0%} | {low:.0%} – {high:.0%} |"
        )
    return "\n".join(lines)
