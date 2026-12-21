# What the capped tests measured

2026-12-21 · Complete primary samples

**Muse medium and Nano low both passed all 93 short coding and tool attempts.** Muse medium submitted nine repository patches and passed three, all on cattrs. Nano low solved more short factual questions. Token limits interrupted all 27 Nano repository attempts. These results cannot establish which model finishes more work without a budget.

- **Nano**: Mistral 5 Nano Preview 95B-A7B, MXFP4 experts, INT8 trunk, vLLM.
- **Muse**: Muse Glimmer 1.5 30B Q4_K_M, Q8 vision projector, llama.cpp b13523.
- **Flash**: Qwen 3.8 Flash-Next UD-IQ4_XS, Strata. The system served other callers during the quality tests.

## Matched quality tests

All 11 configurations ran 206 tasks three times. The 6,798 primary records have unique trial keys. All configurations used the same fixture for each task. Some tools share the same opening prompt. The scores exclude follow-up trials. Effort names are engine settings, not equivalent reasoning budgets.

| Effort | Code /15 | Upstream /18 | Tools /60 | Thai JSON /60 | Unfenced /60 | ARC /144 | MMLU-Pro /144 | Omniscience /60 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Nano low | 15 | 18 | 60 | 55 | 55 | 144 | 118 | 14 |
| Nano high | 15 | 16 | 60 | 50 | 50 | 144 | 111 | 10 |
| Nano max | 13 | 12 | 57 | 52 | 52 | 144 | 101 | 9 |
| Muse low | 15 | 18 | 60 | 57 | 57 | 139 | 116 | 4 |
| Muse medium | 15 | 18 | 60 | 59 | 59 | 141 | 118 | 3 |
| Muse high | 15 | 16 | 60 | 57 | 57 | 141 | 108 | 4 |
| Muse xhigh | 15 | 15 | 60 | 55 | 55 | 140 | 104 | 5 |
| Flash off | 14 | 11 | 59 | 3 | 43 | 144 | 83 | 3 |
| Flash low | 15 | 18 | 60 | 3 | 45 | 144 | 121 | 6 |
| Flash medium | 15 | 18 | 60 | 6 | 34 | 144 | 112 | 5 |
| Flash high | 15 | 16 | 60 | 57 | 57 | 144 | 118 | 2 |

The unfenced column removes Markdown fences before validation. Thai JSON measures schema compliance and content, not general fluency. Omniscience is a 20-question factual sample with local scoring. It is not an Artificial Analysis Intelligence Index result.

## Repository work: unLAP MaxxBench subset

| Effort | Submitted /9 | Submitted + passed /9 | cattrs /3 | Vulture /3 | TOML Kit /3 | Length | Budget |
|---|---:|---:|---:|---:|---:|---:|---:|
| Nano low | 0 | 0 | 0 | 1 | 0 | 9 | 0 |
| Nano high | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| Nano max | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| Muse low | 9 | 2 | 1 | 1 | 0 | 0 | 0 |
| Muse medium | 9 | 3 | 3 | 0 | 0 | 0 | 0 |
| Muse high | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| Muse xhigh | 0 | 0 | 0 | 0 | 0 | 8 | 1 |
| Flash off | 0 | 0 | 0 | 0 | 0 | 1 | 8 |
| Flash low | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| Flash medium | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| Flash high | 0 | 0 | 0 | 0 | 0 | 9 | 0 |

The last three repositories each show raw test passes, even for interrupted patches. The second score requires both an explicit finish and a passing patch. Nano low left one passing Vulture patch without submitting it. Muse low passed on two different repositories. The sample covers three constrained-tool tasks, not the full leaderboard.

## Synthetic Hindsight replay

| Effort | Valid extracts /72 | Values /288 | Valid batches /36 | Decisions /288 | Evidence errors | Unsafe deletes | Safe merges |
|---|---:|---:|---:|---:|---:|---:|---:|
| Nano low | 72 | 285 | 36 | 287 | 0 | 0 | 6 |
| Nano high | 51 | 202 | 29 | 232 | 0 | 0 | 0 |
| Nano max | 5 | 20 | 6 | 48 | 0 | 0 | 0 |
| Muse low | 72 | 285 | 36 | 288 | 2 | 0 | 2 |
| Muse medium | 72 | 285 | 36 | 288 | 0 | 0 | 2 |
| Muse high | 72 | 287 | 36 | 288 | 0 | 0 | 4 |
| Muse xhigh | 72 | 286 | 36 | 288 | 0 | 0 | 6 |
| Flash off | 71 | 277 | 36 | 280 | 9 | 0 | 3 |
| Flash low | 6 | 24 | 33 | 247 | 3 | 0 | 6 |
| Flash medium | 72 | 288 | 36 | 283 | 3 | 0 | 6 |
| Flash high | 72 | 286 | 34 | 260 | 8 | 0 | 2 |

The runner prompted for JSON without constrained decoding. Invalid output gets zero credit. Flash low fenced 66 extraction responses. Nano max reached the length limit on 67 extracts and 30 batches. This replay used 24 synthetic documents and 12 consolidation batches. It did not touch the production memory bank.

## Public 340: same inputs, different output limits

Muse ran three passes per row. Each pass has 160 visual and 180 text questions. The adjusted chart score accepts the exact numeral with a permitted unit or separator. It does not convert scales or allow rounding.

| Muse | Cap | BLINK /360 | Chart /120 | Adjusted chart | BBH /480 | GSM8K /60 | Strict /1020 | Adjusted /1020 | Cutoffs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| High | 2048 | 151 | 54 | 102 | 430 | 53 | 688 | 736 | 255 |
| Low | 2048 | 264 | 60 | 100 | 473 | 57 | 854 | 894 | 7 |
| Medium | 2048 | 256 | 52 | 101 | 478 | 57 | 843 | 892 | 59 |
| Xhigh | 2048 | 138 | 54 | 102 | 411 | 53 | 656 | 704 | 291 |
| High | 8192 | 274 | 54 | 102 | 477 | 57 | 862 | 910 | 49 |
| Low | 8192 | 255 | 61 | 101 | 473 | 57 | 846 | 886 | 0 |
| Medium | 8192 | 283 | 52 | 101 | 477 | 57 | 869 | 918 | 2 |
| Xhigh | 8192 | 260 | 52 | 102 | 476 | 57 | 845 | 895 | 70 |

### Earlier single passes

| Effort | Cap | BLINK /120 | Chart /40 | Adjusted chart | BBH /160 | GSM8K /20 | Strict /340 | Adjusted /340 | Cutoffs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Nano low | 2048 | 78 | 15 | 34 | 160 | 18 | 271 | 290 | 22 |
| Nano low | 8192 | 86 | 16 | 35 | 160 | 19 | 281 | 300 | 13 |
| Flash low | 2048 | 76 | 31 | 33 | 159 | 20 | 286 | 288 | 0 |
| Flash medium | 2048 | 80 | 30 | 31 | 159 | 20 | 289 | 290 | 0 |
| Flash off | 2048 | 67 | 30 | 30 | 157 | 20 | 274 | 274 | 21 |

Muse medium averaged 306/340 adjusted at 8,192 tokens. Nano low scored 300/340 once. There is no full Flash result at this limit. The unequal repeat counts limit this comparison.

## Thai spelling

| Effort | Attempts | Complete | Length stops | CJK | Invalid marks |
|---|---:|---:|---:|---:|---:|
| Nano low (earlier) | 90 | 90 | 0 | 0 | 0 |
| Muse high | 270 | 103 | 167 | 2 | 0 |
| Muse low | 270 | 270 | 0 | 4 | 0 |
| Muse medium | 270 | 234 | 36 | 9 | 0 |
| Muse xhigh | 270 | 63 | 207 | 2 | 0 |

Each pass used 15 prompts and six seeds with a 2,048-token limit. Only complete responses count for script and mark errors. The older Flash data used a different limit.

## Workload output and missing usage

| Effort | Reported /618 | Output tokens | Length stops | Budget stops | False done |
|---|---:|---:|---:|---:|---:|
| Nano low | 618 | 735,829 | 18 | 0 | 0 |
| Nano high | 618 | 1,316,404 | 74 | 0 | 0 |
| Nano max | 617 | 1,895,729 | 170 | 3 | 0 |
| Muse low | 618 | 405,132 | 0 | 0 | 0 |
| Muse medium | 618 | 722,772 | 3 | 0 | 0 |
| Muse high | 618 | 1,242,956 | 45 | 0 | 0 |
| Muse xhigh | 617 | 1,351,202 | 56 | 1 | 0 |
| Flash off | 618 | 528,293 | 1 | 13 | 4 |
| Flash low | 618 | 883,987 | 9 | 0 | 0 |
| Flash medium | 618 | 938,450 | 9 | 0 | 0 |
| Flash high | 618 | 1,492,913 | 10 | 1 | 0 |

The engines count tokens differently. The token totals do not measure speed. One Nano max and one Muse xhigh response lack usage.

## Consistency and uncertainty

| Effort | Split tasks | With two extra runs | Majority changed | Extra attempts |
|---|---:|---:|---:|---:|
| Nano low | 5 | 5 | 1 | 110 |
| Nano high | 23 | 23 | 4 | 110 |
| Nano max | 15 | 15 | 4 | 110 |
| Muse low | 8 | 8 | 0 | 134 |
| Muse medium | 11 | 11 | 1 | 134 |
| Muse high | 8 | 8 | 1 | 134 |
| Muse xhigh | 8 | 8 | 3 | 134 |

Split means at least one different binary result in three attempts. For MaxxBench the result requires submission and a passing patch. The follow-up pool also includes shared targets from other efforts. Flash follow-ups were incomplete when this table closed. The repeats do not increase the primary sample size.

| A | B | Task | IDs | A − B, pp | 95% lower | 95% upper |
|---|---:|---:|---:|---:|---:|---:|
| Muse medium | Nano low | mmlu | 48 | 0.0 | -2.8 | 2.8 |
| Muse medium | Nano low | aa | 20 | -18.3 | -38.3 | 0.0 |
| Muse medium | Nano low | thai | 20 | 6.7 | -3.3 | 20.0 |
| Muse medium | Nano low | extract | 24 | 0.0 | 0.0 | 0.0 |
| Muse medium | Nano low | consolidate | 12 | 0.3 | 0.0 | 1.0 |
| Muse medium | Flash high | mmlu | 48 | 0.0 | -2.8 | 2.8 |
| Muse medium | Flash high | aa | 20 | 1.7 | -5.0 | 8.3 |
| Muse medium | Flash high | thai | 20 | 3.3 | 0.0 | 10.0 |
| Muse medium | Flash high | extract | 24 | -0.3 | -1.0 | 0.0 |
| Muse medium | Flash high | consolidate | 12 | 9.7 | 2.1 | 21.2 |
| Nano low | Flash high | mmlu | 48 | 0.0 | -3.5 | 4.2 |
| Nano low | Flash high | aa | 20 | 20.0 | 6.7 | 36.7 |
| Nano low | Flash high | thai | 20 | -3.3 | -18.3 | 11.7 |
| Nano low | Flash high | extract | 24 | -0.3 | -1.0 | 0.0 |
| Nano low | Flash high | consolidate | 12 | 9.4 | 1.4 | 21.2 |

Each interval uses 10,000 paired bootstrap samples of task IDs. Each ID keeps all three runs. Memory rates use planted facts per task. These intervals describe the sampled tasks, not unseen workloads. They do not correct for multiple comparisons.

[Primary trial ledger](../data/primary.csv) · [Protocol and data dictionary](../README.md#data-dictionary)
