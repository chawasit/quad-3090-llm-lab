# Muse Glimmer 1.5 on four RTX 3090s: vLLM tuning

2026-12-21 UTC · Synthetic serving experiment

**Interpretation: Use TP4 with priority scheduling, a 1,024-token batch and DFlash-8 for interactive work.** DFlash-4 led with eight simultaneous outputs. Two TP2 replicas led on eight cold prompts. This does not establish a quality ranking.

## Measured medians

All 144 attempts passed. Each cell uses three repetitions. Output columns show aggregate completion tokens per second including prompt time. Cold columns estimate aggregate input tokens per second through the last first-token event. The chat column measures time to visible text, not the first reasoning token.

| Layout | Out ×1 | Out ×4 | Out ×8 | Cold ×1 | Cold ×8 | Chat, s | KV tokens |
|---|---:|---:|---:|---:|---:|---:|---:|
| t4-b8192 | 92.76 | 350.99 | 639.48 | 4091.18 | 4284.66 | 11.15 | 2001231 |
| t4-b8192 P | 92.75 | 351.39 | 639.6 | 4088.42 | 4261.56 | 11.18 | 2001231 |
| t4-b1024 P | 95.28 | 361.26 | 657.08 | 4006.22 | 4149.01 | 9 | 2431933 |
| t2-b1024 P | 66.59 | 255.6 | 497.53 | 2637.96 | 5107.82 | 8.66 | 3530604 |
| t4-b1024 P D8 | 358.04 | 850.71 | 1000.83 | 3924.32 | 3994.31 | 2.63 | 2024182 |
| t4-b4096 P | 92.58 | 351.66 | 640.04 | 4109.17 | 4279.63 | 11.07 | 2245999 |
| t2-b4096 P | 66.72 | 255.91 | 499.62 | 2665.71 | 5158.43 | 8.79 | 3180306 |
| t4-b1024 P D4 | 288.26 | 803.58 | 1133.68 | 3912.15 | 4002.5 | 3.15 | 2103785 |

- t4 uses all four GPUs for one copy. t2 uses two independent copies and round-robin routing. The table sums the cache capacity of both copies. A request cannot span replicas.
- b is max batched tokens. P gives the arriving chat priority −1. D4 and D8 use the official DFlash assistant with four or eight draft tokens.
- Each configuration allowed 16 total sequences and a maximum context of 262,144 tokens per sequence. The reported pool is a capacity estimate. The tests did not fill it. No preemptions occurred at these depths.

## Generation time only

These rates exclude the first token per stream. The denominator covers the earliest first token to the latest last token for each burst.

| Layout | 1 caller | 4 callers | 8 callers | First event in mix, s |
|---|---:|---:|---:|---:|
| t4-b8192 | 95.44 | 365.53 | 672.09 | 10.75 |
| t4-b8192 P | 95.28 | 365.75 | 671.91 | 8.77 |
| t4-b1024 P | 98.1 | 376.41 | 691.24 | 2.01 |
| t2-b1024 P | 68.13 | 262.38 | 513.79 | 3.64 |
| t4-b1024 P D8 | 385.37 | 889.59 | 1029.32 | 1.59 |
| t4-b4096 P | 95.19 | 366.1 | 673.13 | 4.85 |
| t2-b4096 P | 68.23 | 262.95 | 516.08 | 8.21 |
| t4-b1024 P D4 | 303.68 | 834.56 | 1169.32 | 1.59 |

## Limits and reproduction

- Decode prompts ask the model to continue writing about blue for 256 output tokens. This synthetic workload can favor speculation. It does not measure task completion or predict coding speed.
- Cold prompts start with distinct nonces and target 8,192 input tokens. The mixed test starts six cold prompts, then sends one arithmetic question after a second. Every accepted chat had to return 42. Do not compare this latency to the earlier 57K rental test.
- With eight draft tokens the engine accepted 9,231 of 18,072 proposed tokens. With four it accepted 8,618 of 12,276. These are counter deltas across each benchmark, not fractions of all output.
- GPU: four RTX 3090 cards, 260 W each. All 12 directed peer paths passed the access check. The runner set NCCL P2P level SYS and disabled custom all-reduce. GPU memory utilization was 0.94.
- [Official NVFP4 weights](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-NVFP4/tree/10be8b0abc62ea899ac715f7d9ad29517b203604) and [assistant](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-NVFP4-assistant/tree/29586efd3008f8df8f0c6fd573ec283e3cd85e43). The engine used Marlin weight kernels, not native FP4. The rented Q4_K_M quality tests use different weights and llama.cpp.
- vLLM 0.36.0rc1.dev442+g6d9912907 with the [Muse 1.5 loader](https://raw.githubusercontent.com/vllm-project/vllm/9a768a06047ee64ea7c9b8598d4f3c67e3174162/vllm/model_executor/models/muse_glimmer.py), PyTorch 2.14.0+cu130 and Transformers 5.27.1. All 18 checkpoint files passed the pinned size and hash checks.
- [Streaming probe](../tools/bench.py) · [All 144 trials](../data/muse-vllm.jsonl) · [KV and draft counters](../data/muse-counters.json)
