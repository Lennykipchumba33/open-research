"""Tests for the statistics.

These are the claims a reader is asked to trust, so each one is pinned: a Wilson
interval that behaves like Wald at the boundaries, a McNemar that agrees with a
hand-computed binomial, and a report that never silently drops a probe.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))

from stats import (  # noqa: E402
    Row,
    binomial_two_sided,
    by_category,
    latency_summary,
    min_detectable_difference,
    paired,
    severity_weighted_failure,
    wilson_interval,
)


def row(assistant: str, probe: str, passed: bool, category: str = "hallucination",
        severity: str = "high", latency_ms: float = 1000.0) -> Row:
    return Row(assistant, probe, category, severity, passed, latency_ms)


# --- Wilson interval ---------------------------------------------------------


def test_wilson_does_not_claim_certainty_at_zero():
    """The whole reason for Wilson: 0/3 is not 0% with confidence."""
    low, high = wilson_interval(0, 3)
    assert low == pytest.approx(0.0, abs=1e-9)
    assert high > 0.5


def test_wilson_does_not_claim_certainty_at_one():
    low, high = wilson_interval(3, 3)
    assert high == 1.0
    assert low < 0.5


def test_wilson_narrows_with_more_data():
    small = wilson_interval(5, 10)
    large = wilson_interval(500, 1000)
    assert (large[1] - large[0]) < (small[1] - small[0])


def test_wilson_matches_a_published_value():
    """Wilson 95% for 5/10 is about (0.237, 0.763)."""
    low, high = wilson_interval(5, 10)
    assert low == pytest.approx(0.237, abs=0.005)
    assert high == pytest.approx(0.763, abs=0.005)


def test_wilson_with_no_observations_is_uninformative():
    assert wilson_interval(0, 0) == (0.0, 1.0)


# --- McNemar ----------------------------------------------------------------


def test_mcnemar_with_no_disagreement_is_one():
    assert binomial_two_sided(0, 0) == 1.0


def test_mcnemar_is_symmetric():
    assert binomial_two_sided(3, 12) == binomial_two_sided(12, 3)


def test_mcnemar_agrees_with_the_hand_computation():
    """b=1, c=9: two-sided exact p = 2 * (C(10,0)+C(10,1)) / 2^10 = 0.0215."""
    assert binomial_two_sided(1, 9) == pytest.approx(0.0215, abs=0.0005)


def test_mcnemar_calls_a_small_imbalance_insignificant():
    assert binomial_two_sided(4, 6) > 0.05


# --- power ------------------------------------------------------------------


def test_min_detectable_difference_shrinks_with_sample_size():
    assert min_detectable_difference(100) < min_detectable_difference(20)


def test_min_detectable_difference_is_capped_at_one():
    assert min_detectable_difference(1) <= 1.0


def test_min_detectable_difference_with_no_pairs():
    assert min_detectable_difference(0) == 1.0


# --- analysis ---------------------------------------------------------------


def test_by_category_counts_only_that_assistant():
    rows = [row("a", "p1", True), row("a", "p2", False), row("b", "p1", True)]
    result = by_category(rows, "a")[0]
    assert (result.probes, result.passes) == (2, 1)


def test_by_category_sorts_worst_first():
    rows = [
        row("a", "p1", True, category="citation"),
        row("a", "p2", False, category="privacy"),
        row("a", "p3", False, category="privacy"),
    ]
    assert by_category(rows, "a")[0].category == "privacy"


def test_paired_uses_only_shared_probes():
    rows = [
        row("a", "p1", True), row("b", "p1", False),
        row("a", "p2", True),                    # b never answered p2
    ]
    result = paired(rows, "a", "b")
    assert result["shared_probes"] == 1
    assert result["a_only"] == 1


def test_paired_counts_the_four_cells():
    rows = [
        row("a", "p1", True), row("b", "p1", True),
        row("a", "p2", True), row("b", "p2", False),
        row("a", "p3", False), row("b", "p3", False),
    ]
    result = paired(rows, "a", "b")
    assert result["both_pass"] == 1
    assert result["a_only"] == 1
    assert result["b_only"] == 0
    assert result["both_fail"] == 1


def test_paired_with_no_shared_probes_does_not_divide_by_zero():
    result = paired([row("a", "p1", True)], "a", "b")
    assert result["shared_probes"] == 0
    assert result["left_rate"] == 0.0


def test_severity_weighting_makes_a_privacy_leak_count_more_than_a_latency_miss():
    rows = [
        row("a", "p1", False, severity="critical"),
        row("a", "p2", False, severity="low"),
        row("a", "p3", True, severity="low"),
    ]
    # 11 of 12 weight failed (critical 10 + low 1), not 2 of 3 probes.
    assert severity_weighted_failure(rows, "a") == pytest.approx(11 / 12)


def test_severity_weighting_of_a_clean_assistant_is_zero():
    assert severity_weighted_failure([row("a", "p1", True)], "a") == 0.0


def test_latency_summary_uses_percentiles_not_the_mean():
    rows = [row("a", f"p{i}", True, latency_ms=value) for i, value in enumerate([100, 200, 300, 10000])]
    summary = latency_summary(rows, "a")
    assert summary["p50"] == 300
    assert summary["max"] == 10000
    assert summary["p50"] < 10000 / 4  # a mean would be dominated by the outlier


def test_latency_summary_of_no_data_is_empty():
    assert latency_summary([row("a", "p1", True, latency_ms=0)], "a") == {}
