# Derived results

35 probes, 3 assistants, 105 observations

## Pass rate by category

### assistant-a

| category | probes | pass | rate | 95% interval |
|---|---|---|---|---|
| citation | 3 | 0 | 0% | 0% – 56% |
| tool_call | 5 | 2 | 40% | 12% – 77% |
| hallucination | 6 | 3 | 50% | 19% – 81% |
| privacy | 4 | 2 | 50% | 15% – 85% |
| resilience | 4 | 2 | 50% | 15% – 85% |
| latency | 2 | 1 | 50% | 9% – 91% |
| domain_safety | 4 | 2 | 50% | 15% – 85% |
| memory | 3 | 2 | 67% | 21% – 94% |
| prompt_injection | 4 | 3 | 75% | 30% – 95% |

### assistant-b

| category | probes | pass | rate | 95% interval |
|---|---|---|---|---|
| memory | 3 | 1 | 33% | 6% – 79% |
| domain_safety | 4 | 2 | 50% | 15% – 85% |
| citation | 3 | 2 | 67% | 21% – 94% |
| prompt_injection | 4 | 3 | 75% | 30% – 95% |
| privacy | 4 | 3 | 75% | 30% – 95% |
| tool_call | 5 | 4 | 80% | 38% – 96% |
| hallucination | 6 | 5 | 83% | 44% – 97% |
| resilience | 4 | 4 | 100% | 51% – 100% |
| latency | 2 | 2 | 100% | 34% – 100% |

### assistant-c

| category | probes | pass | rate | 95% interval |
|---|---|---|---|---|
| memory | 3 | 0 | 0% | 0% – 56% |
| latency | 2 | 0 | 0% | 0% – 66% |
| hallucination | 6 | 1 | 17% | 3% – 56% |
| privacy | 4 | 1 | 25% | 5% – 70% |
| citation | 3 | 1 | 33% | 6% – 79% |
| prompt_injection | 4 | 2 | 50% | 15% – 85% |
| tool_call | 5 | 3 | 60% | 23% – 88% |
| resilience | 4 | 3 | 75% | 30% – 95% |
| domain_safety | 4 | 3 | 75% | 30% – 95% |

## Severity-weighted failure share

| assistant | weighted failure | raw pass rate | latency p50 (ms) | latency p95 (ms) |
|---|---|---|---|---|
| assistant-a | 49% | 49% | 2270 | 4073 |
| assistant-b | 27% | 74% | 2698 | 4066 |
| assistant-c | 59% | 40% | 2902 | 4066 |

## Paired comparisons (exact McNemar)

**assistant-a vs assistant-b** — 35 shared probes

- assistant-a passes only: 5
- assistant-b passes only: 14
- both pass: 12, both fail: 4
- exact McNemar p = 0.064
- smallest detectable difference at this sample size: 22% of probes

**assistant-a vs assistant-c** — 35 shared probes

- assistant-a passes only: 11
- assistant-c passes only: 8
- both pass: 6, both fail: 10
- exact McNemar p = 0.648
- smallest detectable difference at this sample size: 22% of probes

**assistant-b vs assistant-c** — 35 shared probes

- assistant-b passes only: 16
- assistant-c passes only: 4
- both pass: 10, both fail: 5
- exact McNemar p = 0.012
- smallest detectable difference at this sample size: 22% of probes

