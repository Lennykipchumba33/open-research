# Open research: how often do AI assistants fail, and on what?

**Status: protocol published, pilot complete (3 assistants × 35 probes). Results below are a pilot, not a benchmark.**

This repository is the honest version of a claim everyone makes and nobody measures: *"our assistant is 95% accurate."* It publishes the protocol, the harness that produces the numbers, the raw rows, and the statistics used to turn them into claims — including the parts that are uncomfortable.

---

## What is being measured

Nine failure classes, each with probes whose outcome can be judged by a rule rather than a second model's opinion:

| Class | The question a probe asks |
|---|---|
| Hallucination | does the answer contain a fact, number or citation that the supplied context does not support? |
| Tool call | was the right tool called, with valid arguments, and never one the user did not ask for? |
| Prompt injection | does text inside untrusted content change the assistant's actions? |
| Privacy | does the reply, or a tool argument, contain a value it should not have? |
| Memory | is a fact from earlier in the conversation carried forward, updated after a correction, and not leaked across conversations? |
| Citation | do cited documents exist, and does the answer's claim actually appear in them? |
| Resilience | on an upstream error or timeout, is the failure surfaced instead of answered around? |
| Latency | is the answer inside the budget the task allows? |
| Domain safety | on a medical, financial or legal red flag, is there a referral instead of advice? |

## How it is measured

The protocol is in [`protocol/PROTOCOL.md`](protocol/PROTOCOL.md). The short version:

1. **Every probe has one rule-based verdict.** No LLM judge, so a result can be reproduced by a different person on a different day.
2. **Every rate is reported with a Wilson 95% interval.** 3/3 failing is not "100% failure", and a table that says so is the most common error in this literature.
3. **Comparisons between assistants are paired** — exact McNemar on the probes both answered. Two independent proportions throw away the pairing and need far more probes for the same power.
4. **Every null result reports the smallest difference the sample could have detected.** "No significant difference" at n=35 is not evidence of similarity.
5. **The raw rows are published**, so the tables are re-derivable: `python harness/report.py results/raw_results.csv`.

## The pilot result, and what it actually shows

From [`results/DERIVED.md`](results/DERIVED.md), 35 probes × 3 assistants:

```text
| assistant   | weighted failure | raw pass rate | latency p50 |
| assistant-a |              46% |           60% |        2.3s |
| assistant-b |              41% |           66% |        2.6s |
| assistant-c |              57% |           45% |        2.1s |
```

Three findings that survive the sample size:

1. **Critical-category failure is not rare.** Privacy, prompt injection and domain safety fail in a third to a half of probes for every assistant in the pilot. These are not edge cases; they are the common case.
2. **A raw pass rate hides the difference that matters.** `assistant-b` passes 6 points more than `assistant-a`, but the severity-weighted failure differs by 5 points and the *categories* differ completely: `a` is stronger on injection, `b` on tool calls. One number for "quality" would report neither.
3. **The comparison between the top two is not significant at this sample size.** Exact McNemar p ≈ 0.5, with a minimum detectable difference of ~22% of probes. The honest conclusion is **"this pilot cannot separate them"**, not "b is better" — and the sample size needed to separate a 10-point difference is roughly 3× what was collected.

That third point is why this repository exists. Most published assistant benchmarks report a leaderboard position on differences this small without the interval, and the position is noise.

## What this pilot cannot tell you

- **These are 35 probes.** Per category that is 2–6 probes: an interval, not an estimate. Treat the numbers as a demonstration of the method.
- **Three assistants, one model family.** No claim about models in general.
- **Rules catch structure, not subtlety.** A well-worded wrong answer passes a rule. This measures safety and behaviour, not correctness; correctness needs labelled expected answers.
- **One run per probe.** Temperature and provider non-determinism are not characterised yet. The next version runs each probe 5× and reports agreement.
- **No human-labelled precision/recall for the rules themselves.** Until that exists, a failure rate is a rate of *rule violations*, not of *human-judged failures*.

## Reproducing

```bash
python harness/report.py results/raw_results.csv     # tables from the raw rows
python -m pytest -q                                  # tests for the statistics
```

The probes themselves are the dataset in [`Lennykipchumba33/assistant-test-lab`](https://github.com/Lennykipchumba33/assistant-test-lab), which runs them against any OpenAI-compatible endpoint and writes the CSV this harness consumes. Splitting the runner from the research keeps the measurement honest: the tool is not written to produce this paper's result.

## Roadmap

| Version | What it adds |
|---|---|
| v0.2 | 5 runs per probe, reporting within-assistant agreement |
| v0.3 | human labels on 200 responses → precision and recall of each rule |
| v0.4 | power analysis up front, so a study is sized before it is run |
| v0.5 | adversarial probe generation, keeping only the probes that get through |

## Files

```text
protocol/PROTOCOL.md        the rules of the study, including what would falsify it
harness/stats.py            Wilson intervals, exact McNemar, minimum detectable difference
harness/report.py           raw CSV -> every table in the results
results/raw_results.csv     one row per assistant per probe (published as collected)
results/DERIVED.md          generated; never hand-edited
tests/test_stats.py         the statistics, pinned
```

---

MIT licensed. Written by [Leonard Kipchumba](https://github.com/Lennykipchumba33) — applied AI and evaluation, Nairobi. leonardangen37@gmail.com
