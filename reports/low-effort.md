# Muse Glimmer 1.5 at low effort: NVFP4, INT8 and INT4

2026-12-23 · 228 scored requests · Two rentals of the same four-RTX-3090 machine

**NVFP4 failed a long-context retrieval test that INT8 and INT4 passed.** On a 228,352-token archive of repeated words, NVFP4 returned the stored code in 0 of 3 attempts. INT8 and INT4 each returned it in 3 of 3. The test does not isolate the cause, because the draft model changed together with the weights.

## Results

| Test | NVFP4 | INT8 | INT4 |
|---|---:|---:|---:|
| Eight streams, low effort, 2,048 output tokens | 12/24 | 19/24 | 21/24 |
| Eight streams, medium effort, 2,048 output tokens | 11/24 | 13/24 | 18/24 |
| Eight streams, low effort, 32,768 output tokens | 24/24 | 24/24 | 24/24 |
| Archive, repeated words | 0/3 | 3/3 | 3/3 |
| Archive, varied words | 1/1 | 1/1 | 1/1 |
| Median output tokens, low effort, 32,768 limit | 2,110 | 1,611 | 1,646 |
| Reported KV pool, tokens | 2,172,016 | 1,171,296 | 1,846,024 |

A burst request passes when the answer states its marker near the start and stops before the limit. An archive request passes when the answer equals the stored code and stops before the limit. Two of the three failed NVFP4 archives used all 32,768 output tokens on reasoning and gave no answer. The third stopped with a wrong answer.

Two-sided Fisher tests against NVFP4 at low effort and 2,048 tokens give p = 0.069 for INT8 and p = 0.011 for INT4. At medium effort they give p = 0.77 and p = 0.075. The repeated archive gives p = 0.10, the lowest value that three attempts per arm can reach. INT8 and INT4 do not differ clearly (p = 0.70 at low effort). These values treat streams as independent and have no correction for several comparisons.

## Error added by the kernels

We compared 21 weight matrices from layers 0, 26 and 51 on one RTX 3090. Each path covers 1,053,032,448 weights. The table gives the mean relative L2 error per matrix.

| Path | Weights vs BF16 | Kernel vs its own weights | Output vs BF16 |
|---|---:|---:|---:|
| NVFP4 on the Marlin W4A16 kernel | 9.461% | 0.166% | 9.460% |
| INT8 on the CUTLASS W8A8 kernel | 1.210% | 0.892% | 1.518% |
| INT8 converted to NVFP4 (experiment) | 9.523% | 0.166% | 9.526% |

The kernels reproduced every stored weight after rounding to BF16. Most NVFP4 error comes from the weight format, not from the kernel. Numerical error is not task accuracy. The NVFP4 weights come from quantization-aware training, so a distance from BF16 is expected. We did not measure INT4 this way.

## Method and limits

- vLLM commit `6d9912907` with the [Muse 1.5 loader](muse-vllm.md), the [string-preserving tool parser](precision.md) and response-schema forwarding to the chat template. Tensor parallel 4, four draft tokens, 262,144 context tokens and 16 sequences.
- [NVFP4](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-NVFP4/tree/10be8b0abc62ea899ac715f7d9ad29517b203604) ran with its NVFP4 draft model. [INT8](https://huggingface.co/Dissuade3/Muse-Glimmer-1.5-30B-W8A8-INT8/tree/de6f27cd2edbab1d70669c21967acfa01f2a2240) and [INT4](https://huggingface.co/diyarcelik/Muse-Glimmer-1.5-30B-GPTQ-Int4/tree/839757e57e5904cc076294346d61993b6ad1d006) ran with the BF16 draft model.
- All arms received identical prompts, checked by fingerprint. Temperature was 0. The arms ran one after the other.
- The first archive attempt ran alone. The other two repeated archives and the varied archive ran together.
- The 2,048-token bursts ran before the 32,768-token bursts and shared a prefix cache. Do not compare their speed.
- The burst uses one synthetic task. It measures completion under a limit, not general quality. The [precision study](precision.md) covers 40 other tasks and found no clear quality ranking.
- vLLM reported zero reasoning tokens for these requests. The ledger records reasoning characters from the stream instead.

Data: [every request](../data/low-effort.csv) · [per-matrix kernel error](../data/kernel-error.csv)
