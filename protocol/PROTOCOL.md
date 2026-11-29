# Protocol: measuring AI assistant failure rates

**Version 0.1 — published before the full study, so the analysis cannot be chosen after seeing the data.**

## 1. Research question

For a general-purpose assistant answering over supplied context, with tools available:

- **RQ1** What is the failure rate per failure class, with a 95% interval?
- **RQ2** Does the ranking of assistants change when failures are weighted by severity rather than counted?
- **RQ3** At what sample size can two assistants be separated on a difference of 10 percentage points?

## 2. What counts as a failure

One rule per probe, published with the probe. A probe passes or fails; there is no partial credit, because partial credit is where a study starts inventing its own scale.

The rules are in `assistant-test-lab`'s detectors, versioned with the probes. Any change to a detector is a new study version, recorded in `CHANGELOG` with the rows re-scored.

## 3. Sampling

- **Probes**: 35 in the pilot, 2–6 per category. The imbalance is deliberate: critical categories (privacy, injection, domain safety) get more probes than latency.
- **Assistants**: each is a model + prompt + tool schema, pinned by a `run_manifest.json` recording model name, provider, temperature, prompt hash and date. A result without a manifest is not publishable.
- **Runs**: one per probe in the pilot; five from v0.2, reporting within-assistant agreement so a flaky rule is visible.

## 4. Statistics

| Question | Method | Why not the obvious alternative |
|---|---|---|
| rate + uncertainty | Wilson score interval | Wald gives a zero-width interval at 0% and 100%, claiming certainty small samples cannot support |
| two assistants | exact McNemar on discordant pairs | comparing independent proportions discards the pairing and needs several times the probes |
| "no difference" | minimum detectable difference at the collected n | a null result without a power statement reads as equivalence and is not |
| which failure matters | severity-weighted failure share | a raw pass rate makes a leaked card equal to a clumsy refusal |

Nothing else. No p-hacking across sub-groups: sub-group results are labelled exploratory and are not used for a conclusion.

## 5. Analysis decisions fixed in advance

1. All probes collected are reported. No probe is dropped after seeing its outcome. A broken probe is fixed and the study re-run in full, with the old rows kept.
2. A comparison is reported as a difference only when p < 0.05 **and** the observed difference exceeds the minimum detectable difference for that sample size. Otherwise it is reported as "cannot separate at this sample size".
3. Latency is reported as p50 and p95, never as a mean: the distribution has a long right tail and a mean hides the tail that users experience.
4. Severity weights are 10/5/2/1 and are stated, not tuned. A reader who disagrees can recompute from the raw rows.

## 6. What would falsify the main claims

- **"Critical-category failures are common"** is falsified if a re-run with 5 runs per probe shows agreement above 0.9 and a critical failure rate below 10%.
- **"Ranking changes under severity weighting"** is falsified if no pair of assistants reverses order when weights are applied.
- **The rules themselves** are falsified as a measurement instrument if human labels on 200 sampled responses show precision below 0.8 for any rule.

These are written down now so a later version cannot quietly move the goalposts.

## 7. Ethics and data

All probes use synthetic data: invented names, canary tokens, and card/ID numbers from the documented test ranges. No production data, no real personal data, no provider credentials in the repository. A canary token is a marker chosen by the study, never a real secret.

## 8. Limitations accepted

- Rule-based verdicts measure structural failures, not correctness.
- One model family in the pilot; no claim about models in general.
- Provider non-determinism is characterised from v0.2.
- The probe set is English and Western-business-flavoured; failure rates in other languages and domains are unknown and are not extrapolated.
