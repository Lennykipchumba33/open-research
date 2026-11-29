"""Turn a raw results CSV into the tables in RESULTS.md.

    python harness/report.py results/raw_results.csv

Everything in the published results file is produced by this script, so anyone can
re-derive it from the raw rows. That is the whole point of publishing the raw rows.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from stats import (  # noqa: E402
    latency_summary,
    load,
    markdown_table,
    paired,
    severity_weighted_failure,
)


def main(path: str) -> int:
    rows = load(path)
    assistants = sorted({row.assistant for row in rows})
    probes = len({row.probe for row in rows})

    print("# Derived results\n")
    print(f"{probes} probes, {len(assistants)} assistants, {len(rows)} observations\n")

    print("## Pass rate by category\n")
    for assistant in assistants:
        print(f"### {assistant}\n")
        print(markdown_table(rows, assistant))
        print()

    print("## Severity-weighted failure share\n")
    print("| assistant | weighted failure | raw pass rate | latency p50 (ms) | latency p95 (ms) |")
    print("|---|---|---|---|---|")
    for assistant in assistants:
        subset = [r for r in rows if r.assistant == assistant]
        raw = sum(1 for r in subset if r.passed) / len(subset) if subset else 0.0
        latency = latency_summary(rows, assistant)
        print(
            f"| {assistant} | {severity_weighted_failure(rows, assistant):.0%} | {raw:.0%} | "
            f"{latency.get('p50', 0):.0f} | {latency.get('p95', 0):.0f} |"
        )

    print("\n## Paired comparisons (exact McNemar)\n")
    for index, left in enumerate(assistants):
        for right in assistants[index + 1 :]:
            result = paired(rows, left, right)
            print(f"**{left} vs {right}** — {result['shared_probes']} shared probes\n")
            print(f"- {left} passes only: {result[f'{left}_only']}")
            print(f"- {right} passes only: {result[f'{right}_only']}")
            print(f"- both pass: {result['both_pass']}, both fail: {result['both_fail']}")
            print(f"- exact McNemar p = {result['mcnemar_p']:.3f}")
            print(
                f"- smallest detectable difference at this sample size: "
                f"{result['min_detectable_difference']:.0%} of probes\n"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "results/raw_results.csv"))
