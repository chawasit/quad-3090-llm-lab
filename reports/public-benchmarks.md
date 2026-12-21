# Text and vision: 340 public questions

Claude Fable 5.2 scored **318/340**, one more than Claude Opus 5.5. Muse Q4 and Flash-Next medium tied at **289/340**, but they disagreed on 38 outcomes.

At low effort and 2,048 output tokens, Muse Q4 and Nano both scored 178/180 on text. Muse led by 11 on BLINK and seven on ChartQA. The 18-point difference came entirely from images. Only Nano repeated the full suite at 8,192 tokens during this initial screen.

## What the scores measure

The 2026-12-18 to 2026-12-20 tests used 20 questions from each of 17 groups. These are sample counts, not official scores on complete datasets.

| Public source | Groups | Questions |
|---|---|---:|
| BLINK | Counting, IQ Test, Jigsaw, Multi-view Reasoning, Relative Depth, Spatial Relation | 120 |
| ChartQA | Human and machine questions | 40 |
| BIG-Bench Hard (BBH) | Seven-object logical deduction, seven-object tracking, temporal sequences, date understanding, penguins in a table, multistep arithmetic two, formal fallacies, navigation | 160 |
| GSM8K | Math word problems | 20 |

The 160 visual questions used 220 images. The suite gave one point for a completed answer that matched the reference under the task's strict rule. A cutoff earned zero. The denominator never changed. The tests used the same source questions and scorer across runs. Provider settings and image encoding differed.

## Full suite: 2,048 output tokens

All scores count correct answers. The cutoff column counts misses due to the output limit, already included in the total misses.

| Model and setting | BLINK /120 | ChartQA /40 | Text /180 | Total /340 | Cutoffs |
|---|---:|---:|---:|---:|---:|
| Claude Fable 5.2 default | 107 | 31 | 180 | 318 | 5 |
| Claude Opus 5.5 default | 101 | 37 | 179 | 317 | 1 |
| Claude Sonnet 5.5 default | 101 | 28 | 178 | 307 | 4 |
| GPT-6.3 Astra low | 113 | 12 | 179 | 304 | 0 |
| Claude Haiku 5.5 default | 80 | 22 | 178 | 280 | 3 |
| GPT-6.2 Sol low | 88 | 13 | 177 | 278 | 0 |
| Qwen3.8-Flash-Next off | 67 | 30 | 177 | 274 | 21 |
| Flash-Next low | 76 | 31 | 179 | 286 | 0 |
| Flash-Next medium | 80 | 30 | 179 | 289 | 0 |
| Muse Glimmer 1.5 Q4_K_M low | 89 | 22 | 178 | 289 | 3 |
| Muse Glimmer 1.5 Q8_0 low | 83 | 21 | 178 | 282 | 7 |
| Mistral 5 Nano Preview low | 78 | 15 | 178 | 271 | 22 |

### Breakdown by group

Each column below has 20 questions except BBH, which has 160. Depth means relative depth. Spatial means spatial relation. Human and machine refer to ChartQA.

| Model | Count | IQ | Jigsaw | Multi-view | Depth | Spatial | Human | Machine | BBH | GSM8K |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fable | 18 | 11 | 20 | 20 | 19 | 19 | 16 | 15 | 160 | 20 |
| Opus | 17 | 13 | 16 | 19 | 19 | 17 | 18 | 19 | 160 | 19 |
| Sonnet | 18 | 10 | 17 | 18 | 19 | 19 | 15 | 13 | 159 | 19 |
| Astra | 20 | 16 | 20 | 20 | 19 | 18 | 8 | 4 | 159 | 20 |
| Haiku | 14 | 5 | 16 | 8 | 18 | 19 | 15 | 7 | 158 | 20 |
| Sol | 18 | 10 | 20 | 5 | 19 | 16 | 9 | 4 | 158 | 19 |
| Flash-Next off | 13 | 2 | 12 | 5 | 19 | 16 | 15 | 15 | 157 | 20 |
| Flash-Next low | 14 | 6 | 15 | 4 | 20 | 17 | 16 | 15 | 159 | 20 |
| Flash-Next medium | 14 | 5 | 16 | 10 | 18 | 17 | 16 | 14 | 159 | 20 |
| Muse Q4 | 17 | 9 | 14 | 12 | 19 | 18 | 14 | 8 | 159 | 19 |
| Muse Q8 | 17 | 6 | 12 | 12 | 18 | 18 | 14 | 7 | 159 | 19 |
| Nano | 14 | 4 | 11 | 13 | 19 | 17 | 13 | 2 | 160 | 18 |

### Settings and comparability

- **Claude:** Native Messages API defaults for the full suite. The visual panel used explicit low and high effort with default thinking behavior.
- **Astra and Sol:** Fresh, tool-free Codex sessions used a short instruction without project context. The grader applied the token limit after generation. No baseline result exceeded it. The client re-encoded 50 of 220 images per model. Four Sol records contained multiple assistant events. Each counted as one answer after reconciliation.
- **Flash-Next:** Strata served UD-IQ4_XS with temperature 0 and top-p 1. Off disabled thinking. Low, medium and high enabled it. The full suite did not test high. Shared traffic varied across runs.
- **Muse:** [GGML Muse Glimmer 1.5 30B conversions](https://huggingface.co/ggml-org/Muse-Glimmer-1.5-30B-GGUF), not Meta's quantization-aware training weights. Both used the same Q8 vision projector, llama.cpp b13523, seven GPU layers and CPU offload on an RTX 4070 Ti. Each of 12 slots held 8,192 context tokens. The output limit remained 2,048. Both used low effort, temperature 0, top-p 1, seed 42 and no prompt cache.
- **Nano:** [NemoChonk-Nano-95B-A7B-Preview](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview) on [patched vLLM](https://github.com/tonyd2wild/Mistral5-NemoChonk-Nano-4x-RTX3090). Four RTX 3090s used tensor parallelism, MXFP4 experts, an INT8 trunk and three draft tokens. Both runs used eight concurrent requests, low effort, temperature 0, top-p 1 and seed 42.

These comparisons describe the tested configurations. They do not isolate the effects of hardware, quantization or reasoning effort across model families.

## ChartQA: numeric tolerance and units

The secondary score allowed 5% numeric error. A separate diagnostic flagged strict misses with the reference numeral followed by a percent sign, million or billion. It did not change the scores below. A dash means no recorded unit count, not zero. The [later exact-number regrade](quality.md#public-340-same-inputs-different-output-limits) also allowed specific separators and units. It did not allow numeric error.

| Setting | Strict /40 | Relaxed /40 | Unit candidates among misses |
|---|---:|---:|---:|
| Fable | 31 | 33 | 6 |
| Opus | 37 | 39 | 0 |
| Sonnet | 28 | 29 | 8 |
| Astra | 12 | 12 | 19 |
| Haiku | 22 | 22 | 14 |
| Sol | 13 | 13 | 19 |
| Flash-Next off | 30 | 32 | 6 |
| Flash-Next low | 31 | 33 | 5 |
| Flash-Next medium | 30 | 32 | 6 |
| Muse Q4 | 22 | 22 | — |
| Muse Q8 | 21 | 21 | — |
| Nano 2,048 | 15 | 15 | 15 |
| Nano 8,192 | 16 | 16 | 15 |

## Paired outcomes on 340 questions

A gain means the first configuration answered correctly and the reference missed. A loss means the reverse. All p-values use two-sided exact McNemar tests without adjustment for multiple comparisons. These exploratory tests do not establish equivalence.

| Configuration vs reference | Gains | Losses | p |
|---|---:|---:|---:|
| Fable vs Opus | 11 | 10 | 1.000 |
| Flash-Next low vs off | 16 | 4 | 0.0118 |
| Flash-Next medium vs off | 22 | 7 | 0.0081 |
| Flash-Next medium vs low | 13 | 10 | 0.6776 |
| Muse Q4 vs Q8 | 14 | 7 | 0.1892 |
| Muse Q4 vs Flash-Next low | 21 | 18 | 0.7493 |
| Muse Q4 vs Flash-Next medium | 19 | 19 | 1.000 |
| Muse Q8 vs Flash-Next low | 18 | 22 | 0.6358 |
| Muse Q8 vs Flash-Next medium | 16 | 23 | 0.3368 |
| Nano vs Flash-Next medium | 18 | 36 | 0.0198 |

Flash-Next generated 165,817 tokens with thinking off, 184,108 at low and 204,564 at medium. Medium used 11.1% more output tokens than low. Both missed the same date question. All Muse cutoffs occurred on IQ Test. Q4 generated 101,205 tokens and Q8 generated 104,582.

## Reasoning effort: 40 visual questions

After the baseline, the experiment selected two complete BLINK groups with room for improvement. This was not a fresh holdout or a repeat of all 340 questions.

The panel allowed 8,192 output tokens. Codex reused its original 40 uncapped low-effort replies per model. Its client re-encoded the same ten images per setting. Other settings used fresh replies. Only Flash-Next off had cutoffs at this limit (eight). Token counts are provider-reported totals across 40 questions. Codex reasoning counts were incomplete.

| Model | Effort | IQ /20 | Multi-view /20 | Total /40 | Output tokens |
|---|---|---:|---:|---:|---:|
| Astra | Low | 16 | 20 | 36 | 2,184 |
| Astra | High | 16 | 20 | 36 | 7,277 |
| Sol | Low | 10 | 5 | 15 | 2,545 |
| Sol | High | 17 | 16 | 33 | 12,883 |
| Fable | Low | 15 | 17 | 32 | 22,166 |
| Fable | High | 15 | 20 | 35 | 49,772 |
| Opus | Low | 13 | 16 | 29 | 27,400 |
| Opus | High | 11 | 17 | 28 | 45,086 |
| Sonnet | Low | 8 | 11 | 19 | 21,658 |
| Sonnet | High | 14 | 17 | 31 | 55,325 |
| Haiku | Low | 6 | 7 | 13 | 39,453 |
| Haiku | High | 7 | 9 | 16 | 76,693 |
| Flash-Next | Off | 7 | 7 | 14 | 125,142 |
| Flash-Next | Low | 8 | 7 | 15 | 79,929 |
| Flash-Next | Medium | 10 | 10 | 20 | 98,144 |
| Flash-Next | High | 9 | 16 | 25 | 220,049 |

| Comparison on the panel | Gains | Losses | p |
|---|---:|---:|---:|
| Astra high vs low | 2 | 2 | 1.000 |
| Sol high vs low | 19 | 1 | 0.000040 |
| Fable high vs low | 4 | 1 | 0.3750 |
| Opus high vs low | 1 | 2 | 1.000 |
| Sonnet high vs low | 14 | 2 | 0.0042 |
| Haiku high vs low | 11 | 8 | 0.6476 |
| Flash-Next low vs off | 6 | 5 | 1.000 |
| Flash-Next medium vs low | 9 | 4 | 0.2668 |
| Flash-Next high vs medium | 9 | 4 | 0.2668 |
| Flash-Next high vs off | 13 | 2 | 0.0074 |

At 2,048 tokens, Flash-Next off scored 7/40 with 17 cutoffs. The larger allowance alone raised that result to 14/40. At the larger allowance, high effort corrected nine wrong answers and four cutoffs relative to off. It also lost two correct answers.

## Nano: separate full-suite repeat

| Output limit | BLINK /120 | ChartQA /40 | Text /180 | Total /340 | Cutoffs | Output tokens |
|---|---:|---:|---:|---:|---:|---:|
| 2,048 | 78 | 15 | 178 | 271 | 22 | 114,782 |
| 8,192 | 86 | 16 | 179 | 281 | 13 | 215,314 |

All 22 original cutoffs occurred on BLINK. The repeat gained 16 answers and lost six (p = 0.0525). Against Flash-Next medium at **2,048** tokens, the longer Nano run gained 20 and lost 28 (p = 0.3123). That comparison used unequal limits.

## Controls and additional screens

- **Initial Flash-Next check:** Two questions per group, thinking off, 2,048 output tokens. With images, 8/16 correct and two cutoffs. Without images, 4/16 correct and one cutoff on identical question text. Text scored 17/18 with one cutoff. Replaying all 50 responses through the final scorer changed no decisions. The larger 2,040-question selection passed preparation only.
- **Muse and Nano:** Both passed arithmetic and reversed image-order controls. Each full run matched 340 source questions and 220 images. Two interruptions left 237 verified Muse Q8 answers. The resumed run added the remaining 103. The scorer checked all 680 Muse and 680 Nano answers again.
- **Muse speed:** Three single-stream generations of 96 tokens each gave median decode rates of 3.42 tokens/s for Q4 and 2.13 for Q8. These are CPU-offload results, not four-GPU throughput.
- **Nano Thai script:** All 15 prompts completed on six seeds (6–11), with temperature 1, top-p 0.5 and 2,048 tokens including reasoning. The detector flagged 0/90 for Chinese characters, orphan marks or misordered marks. It did not assess meaning. An earlier probe allowed 600 tokens without reasoning.
- **Nano tools:** All 45 synthetic trials passed (15 cases, three repeats, six streamed trials). The test used low effort, temperature 0, seed 42 and 2,048 tokens. No real tool ran.
- **Nano retrieval:** The model recovered one planted code at 40% depth in each of two synthetic inputs (31,561 and 231,602 prompt tokens). This does not measure general recall.

### Nano short-request speed

After warmup, a client on the test machine rotated through three loads three times. Each request generated 512 tokens at low effort and temperature 0. Aggregate rate divides total output by elapsed batch time, including startup and drain. The first token could contain reasoning.

| Concurrent requests | Median aggregate tokens/s | Median time to first token (s) |
|---:|---:|---:|
| 1 | 137.73 | 0.704 |
| 4 | 286.18 | 2.188 |
| 8 | 336.75 | 4.326 |

## Evidence and limits

The baseline and first panel account for 2,440 unique responses. The Fable and Flash-Next extension added 1,180. The tables use recorded summaries and per-question grading flags. The [later four-effort Muse experiment](quality.md) ran three passes per effort at both 2,048 and 8,192 tokens on a different machine.

The 340 questions do not measure Thai quality, tool execution or coding agents. Six MaxxBench tasks passed preparation and isolation checks only. No verifier ran, so there is no coding score from that check. The separate screens are not part of any 340-question total.
