# What finished without a per-task budget?

**Muse Q4_K_M submitted all 36 repository attempts. Thirteen passed hidden tests, up from five with limits.** Nano submitted two passing patches, both on cattrs at low effort. Twelve other attempts were still open at lease expiry and 13 never started. A model ranking from those two completed Nano attempts would be misleading.

## MaxxBench: submission and correctness are different

| Setting | cattrs | TOML Kit | Vulture | Unscored | Never started |
|---|---:|---:|---:|---:|---:|
| muse high | 1/3 | 2/3 | 0/3 | 0 | 0 |
| muse low | 3/3 | 0/3 | 1/3 | 0 | 0 |
| muse medium | 3/3 | 0/3 | 0/3 | 0 | 0 |
| muse xhigh | 3/3 | 0/3 | 0/3 | 0 | 0 |
| nano high | — | — | — | 4 | 5 |
| nano low | 2/2 | — | — | 5 | 2 |
| nano max | — | — | — | 3 | 6 |

Each setting planned three attempts per repository. A fraction counts passing submissions over concluded attempts. A dash means no concluded attempt. Unscored means the lease ended before submission. These are three public tasks from unLAP MaxxBench, not the full benchmark.

- For Muse, nine previously unsuccessful trials passed on rerun and one previously successful trial failed. Of the 18 attempts that hit a work or output limit in the primary study, six now passed. The remaining twelve submitted incorrect patches. Removing the budget was not the only change: the server state, load and sampled trajectories also differed.
- For Nano, the two completed attempts used 64,009 and 78,221 generated tokens and 111 and 94 tool calls respectively. They took about 100 and 291 minutes under concurrent load. Time did not affect credit.
- **Seven of the 12 unfinished Nano patches already passed** when the verifier tested their last state. Three passed on cattrs and four on Vulture. None passed on TOML Kit. These snapshots show useful edits, not finished tasks. They earned no completion credit. No model received hidden-test feedback.

## All started attempts

| Model and panel | Started | Submitted | Wrong¹ | No finish | Censored | Credit |
|---|---:|---:|---:|---:|---:|---:|
| muse aa | 168 | 161 | 154 | 0 | 7 | 7/161 |
| muse coding | 12 | 12 | 0 | 0 | 0 | 12/12 |
| muse consolidate | 144 | 144 | 0 | 0 | 0 | 1152/1152 |
| muse extract | 288 | 288 | 9 | 0 | 0 | 1143/1152 |
| muse image | 106 | 90 | 39 | 0 | 16 | 51/90 |
| muse maxx | 36 | 36 | 23 | 0 | 0 | 13/36 |
| muse mmlu | 168 | 168 | 61 | 0 | 0 | 107/168 |
| muse ops | 36 | 36 | 0 | 0 | 0 | 36/36 |
| muse upstream | 24 | 23 | 1 | 0 | 1 | 22/23 |
| nano coding | 3 | 3 | 0 | 0 | 0 | 3/3 |
| nano maxx | 14 | 2 | 0 | 0 | 12 | 2/2 |
| nano ops | 9 | 9 | 0 | 0 | 0 | 9/9 |
| nano upstream | 2 | 2 | 0 | 0 | 0 | 2/2 |

¹ Wrong counts submitted attempts below full credit. It is a subset of submitted. For memory, one wrong value can reduce credit without invalidating the whole response. Extraction has four points per document and consolidation has eight per batch. Other tasks have one point per attempt. The image rows cover only part of BLINK Counting and IQ Test. Do not compare that ordered subset with the full 340-question panel.

The two separate rented hosts each had four RTX 3090 cards. Muse used llama.cpp and 24 concurrent callers. Nano used patched vLLM and 12 callers. The machines and queues were not speed-matched. The study prioritized repository work and previous cutoffs. It did not run the full fixed-budget selection a second time.

We removed benchmark output, turn and work budgets. Model context, server limits and paid host lifetimes still applied. Of 1,010 starts, 974 ended with submissions and 36 ended at lease expiry. Every start has one recorded outcome. No observed context cutoff entered the completed denominator. The two rental charges totaled **USD 12.906** against a combined USD 15 ceiling. These charges exclude earlier studies.

## Same task keys, different runs

| Setting | Paired | Before | After | Recovered | Regressed |
|---|---:|---:|---:|---:|---:|
| muse high | 106 | 34 | 49 | 18 | 3 |
| muse low | 111 | 44 | 45 | 7 | 6 |
| muse medium | 111 | 49 | 51 | 7 | 5 |
| muse xhigh | 108 | 31 | 52 | 26 | 5 |
| nano high | 5 | 5 | 5 | 0 | 0 |
| nano low | 6 | 4 | 6 | 2 | 0 |
| nano max | 5 | 2 | 5 | 3 | 0 |

These pairs match model, effort, panel, task ID and repetition, not a shared random trajectory. They exclude incomplete trials, the separate image set and multi-point memory tasks. Before and after count successes. Recovered and regressed count changes in opposite directions. Unequal denominators reflect selection and censoring. These are not unbiased estimates of the effect of a token limit.

### Only attempts that previously reached an output or work limit

| Setting | Paired | Before | After | Recovered | Regressed |
|---|---:|---:|---:|---:|---:|
| muse high | 43 | 0 | 18 | 18 | 0 |
| muse medium | 3 | 0 | 1 | 1 | 0 |
| muse xhigh | 54 | 0 | 26 | 26 | 0 |
| nano low | 2 | 0 | 2 | 2 | 0 |
| nano max | 3 | 0 | 3 | 3 | 0 |

The original low-effort Muse and high-effort Nano settings have no eligible, concluded pair in this last table. The primary results remain unchanged. The [scoring rules](quality.md) still require an explicit finish and a passing isolated verifier for repository work.

[All natural attempts](../data/natural.csv) · [Original trial scores](../data/primary.csv). Blank credit means unscored. A patch can pass with blank credit. Token counts at shutdown cover reported usage only. The image ordinal identifies the natural image queue, not the 206-task panel.
