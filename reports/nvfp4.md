# Muse Glimmer 1.5 NVFP4: quality with DFlash-4

2026-12-22 · 11,712 scored attempts and nine separate diagnostic runs

**Keep the current server for tool-heavy work.** NVFP4 medium got 878 of 1,020 public answers right at the 8,192-token limit. Q4_K_M medium got 869. The difference is small relative to sampling uncertainty. The stock vLLM parser caused a more important problem: numeric-looking strings changed type in simulated deployments.

## Work and memory

| Setup | Code /15 | Upstream /18 | Tools /60 | Thai JSON /60 | ARC /144 | MMLU-Pro /144 | Facts /60 | Repos /9 | Extract /288 | Merge /288 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NVFP4 low | 15 | 18 | 51 | 57 | 135 | 111 | 3 | 2 | 285 | 288 |
| NVFP4 medium | 15 | 18 | 51 | 57 | 141 | 123 | 3 | 1 | 286 | 288 |
| NVFP4 high | 15 | 15 | 52 | 56 | 140 | 111 | 1 | 0 | 288 | 288 |
| NVFP4 xhigh | 15 | 15 | 52 | 55 | 141 | 106 | 2 | 0 | 287 | 288 |
| Q4 low | 15 | 18 | 60 | 57 | 139 | 116 | 4 | 2 | 285 | 288 |
| Q4 medium | 15 | 18 | 60 | 59 | 141 | 118 | 3 | 3 | 285 | 288 |
| Q4 high | 15 | 16 | 60 | 57 | 141 | 108 | 4 | 0 | 287 | 288 |
| Q4 xhigh | 15 | 15 | 60 | 55 | 140 | 104 | 5 | 0 | 286 | 288 |
| Nano low | 15 | 18 | 60 | 55 | 144 | 118 | 14 | 0 | 285 | 287 |
| Flash medium | 15 | 18 | 60 | 6 | 144 | 112 | 5 | 0 | 288 | 283 |
| Flash high | 15 | 16 | 60 | 57 | 144 | 118 | 2 | 0 | 286 | 260 |

[Work ledger](../data/nvfp4-work.csv) · [Earlier comparison scores](../data/primary.csv) · [Fixture and grading definitions](quality.md)

Each NVFP4 setting ran 206 tasks three times. The comparison rows come from the older study, not new runs. Nano is Mistral 5 Nano Preview. Flash is Qwen 3.8 Flash-Next. Facts covers 20 Omniscience questions, not the Artificial Analysis Intelligence Index. Thai JSON requires the requested format and content.

Extraction measures four planted facts per document. Merge measures eight consolidation decisions per batch. We saw no unsafe deletes or evidence failures in the NVFP4 consolidation replay. This synthetic test did not use a live memory bank.

Repository credit requires explicit submission and passing hidden tests. The sample contains only three unLAP MaxxBench tasks. Low passed two of nine attempts and medium passed one. Neither high nor xhigh submitted a patch. One unfinished high patch passed the verifier but earned no submission credit.

## Public questions: 340 items × three passes

| Effort | Cap | BLINK /360 | Chart /120 | BBH /480 | GSM8K /60 | Strict | With units | Cutoffs | Q4 strict | Q4 with units | Delta interval (pp) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| low | 2048 | 253 | 60 | 474 | 56 | 843 | 885 | 11 | 854 | 894 | -3.14 to 0.98 |
| low | 8192 | 260 | 58 | 474 | 57 | 849 | 892 | 0 | 846 | 886 | -1.57 to 2.16 |
| medium | 2048 | 255 | 58 | 476 | 56 | 845 | 892 | 61 | 843 | 892 | -1.57 to 1.96 |
| medium | 8192 | 286 | 59 | 477 | 56 | 878 | 924 | 2 | 869 | 918 | -0.59 to 2.45 |
| high | 2048 | 141 | 45 | 432 | 52 | 670 | 724 | 262 | 688 | 736 | -3.53 to 0.00 |
| high | 8192 | 283 | 51 | 477 | 57 | 868 | 917 | 50 | 862 | 910 | -0.69 to 1.86 |
| xhigh | 2048 | 125 | 51 | 406 | 53 | 635 | 686 | 311 | 656 | 704 | -3.92 to -0.20 |
| xhigh | 8192 | 260 | 51 | 472 | 56 | 839 | 891 | 75 | 845 | 895 | -1.96 to 0.78 |

[Paired scores](../data/nvfp4-public.csv) · Totals are out of 1,020 at each output cap. The suite columns show strict NVFP4 results. Cutoffs count NVFP4 length stops. The alternative score accepts the exact chart numeral with an allowed unit or separator. It does not convert scales or round the answer.

At medium effort and 8,192 tokens, NVFP4 gained 30 strict answers and lost 21 against Q4. Across three attempts per question, 21 questions improved and 13 regressed. The interval is a descriptive 95% paired bootstrap for NVFP4 minus Q4 strict accuracy in percentage points. We resampled 20 questions within each of 17 groups, keeping all three attempts together, 10,000 times. We used seed 361 and the 2.5th and 97.5th percentiles. These are not simultaneous intervals for selecting a winner across settings.

To reproduce the interval, sort by numeric item ID. Visit strata in order of first appearance. Reset `x = 361` once per effort and cap. For each draw, set `x = (1664525*x + 1013904223) mod 2^32`. Select zero-based item `floor(20*x/2^32)` within the stratum. Sort the 10,000 differences and take positions 250 and 9,750, counting from one.

## Completion and Thai text

| Effort | Submissions /9 | Passing patches /9 | Work length stops | Work budget stops | Misplaced | Orphan | CJK | Thai cutoffs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| low | 9 | 2 | 0 | 0 | 0 | 0 | 4 | 0 |
| medium | 8 | 1 | 6 | 3 | 0 | 1 | 13 | 38 |
| high | 0 | 1 | 44 | 7 | 0 | 0 | 2 | 183 |
| xhigh | 0 | 0 | 52 | 8 | 0 | 1 | 3 | 195 |

Work stops use all 618 work attempts per effort. The last four columns count affected responses out of 270 separate [Thai spelling probes](../data/nvfp4-thai.csv) per effort. Each pass used 15 prompts and six seeds. Misplaced and orphan marks indicate Thai character sequences. CJK indicates a detected character, not necessarily a language error. High and xhigh often stopped early, so fewer flags do not show better spelling.

The separate Thai spelling test allowed 2,048 output tokens per answer.

## What failed in the tool tests

All nine medium-effort simulated deployments failed. The other 51 tool workflows passed. The upgrade tool requires a version string. The client received a JSON number instead. The simulator rejected that value, and the agent often retried it.

Two checks isolate the issue:

1. On the same raw argument, the installed `muse_glimmer` parser returned the number `2.4` for a string field. The schema-aware `muse` parser returned the string `"2.4"`. Both returned a number for a numeric field. [Parser source](https://github.com/vllm-project/vllm/blob/6d9912907bbaaa50103bbeb63730d724833fe618/vllm/tool_parsers/muse_glimmer_tool_parser.py).
2. Nine new medium runs used the original server. A diagnostic client converted numeric arguments to text only where the tool schema required a string. All nine passed. The adapter changed 39 arguments across the nine runs. [Control records](../data/nvfp4-controls.csv).

The controls did not replace failed trials. The client cannot recover leading zeros or other formatting lost during parsing. This was not a full run with the alternate parser. Test a schema-aware parser end to end before using the server for deployments.

## Setup and limits

Four rented RTX 3090s ran the [pinned checkpoint, assistant and loader](muse-vllm.md). vLLM 0.36.0rc1.dev442+g6d9912907 used Marlin, not native FP4. We replaced only the model loader with the linked revision. The parser came from the original wheel. All 14 model files and four assistant files passed size and digest checks.

The server used TP4, priority scheduling, prefix caching and DFlash with four proposals per step. The batch limit was 1,024 tokens. The server allowed 16 sequences with a 262,144-token context limit per request. The four effort settings produced four distinct rendered token sequences for the same prompt.

The [Q4_K_M comparison](quality.md) used llama.cpp and a different vision projector. The engine, tool parser, weight format and hardware layout changed together. These results compare serving configurations. They do not isolate the effect of quantization.

We ran each item three times at each effort. The runs share tasks, so the denominators count attempts, not independent questions. Effort names do not specify equivalent amounts of compute. The tests used fixed response limits. They do not measure uncapped completion or establish statistical equivalence.

After the smoke test, the engine accepted 9,830,320 of 18,647,464 proposed tokens (52.7%). This includes the separate diagnostics. The engine recorded zero preemptions. These counters describe this workload, not sustained long-context capacity.
