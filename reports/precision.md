# Muse Glimmer 1.5: precision and serving trade-offs

2026-12-23 · Same four rented RTX 3090s, sequential runs, medium effort

**INT8 is the higher-precision candidate to rehearse.** Its observed quality differed from BF16 by one pass. It gave the highest estimated cold input rate and over twice the reported BF16 cache capacity. NVFP4 delivered the highest output rate. This small sample cannot rank the models by general intelligence.

## Quality and performance

| Weights | Pass /120 | Cold input, 8 | Output, 1 | Output, 8 | KV tokens | Full-depth estimate |
|---|---:|---:|---:|---:|---:|---:|
| NVFP4 | 106 | 1,932 | 190 | 551 | 2,168,225 | 8.27× |
| INT4 GPTQ | 104 | 1,960 | 171 | 540 | 1,846,024 | 7.04× |
| INT8 W8A8 | 108 | 2,300 | 112 | 460 | 1,167,506 | 4.45× |
| BF16 | 107 | 1,921 | 101 | 450 | 511,731 | 1.95× |

Rates are median aggregate tokens per second, not per-user rates. The output columns include prompt time. The cold estimate divides total input tokens by time until the last client received its first token. Reported KV capacity divided by 262,144 gives the full-depth estimate. It does not guarantee that many concurrent sessions. The scheduler limit was 16 sequences.

[Quality ledger](../data/precision-quality.csv) · [Loopback timings](../data/precision-speed.jsonl) · [Typed calls](../data/precision-tools.csv)

| Weights | Workflows /24 | Coding /12 | Thai JSON /12 | MMLU-Pro /18 | Facts /9 | Vision /24 | Reasoning /9 | Memory /12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| NVFP4 | 24 | 12 | 12 | 15 | 2 | 20 | 9 | 12 |
| INT4 | 24 | 12 | 12 | 12 | 1 | 22 | 9 | 12 |
| INT8 | 24 | 12 | 12 | 15 | 1 | 23 | 9 | 12 |
| BF16 | 24 | 12 | 12 | 15 | 1 | 22 | 9 | 12 |

We chose 40 tasks before sampling and repeated each three times. All rows marked matched used identical fixtures. Memory required all four facts or all eight consolidation decisions in a case. Coding includes two short custom tasks and two upstream tasks, not full repositories. Facts uses three Omniscience items. The public questions used strict scoring at 8,192 output tokens. No attempt reached its work or length limit. Identical prompts across repetitions do not give 120 independent questions.

## Tool parser validation

The [original NVFP4 setup](nvfp4.md) passed 51/60 workflows. Its Glimmer parser converted a numeric-looking version string into a number. In the isolated vLLM installation, we changed only the Glimmer parser's `_preserve_string_parameters` flag from false to true relative to that setup. We retained Glimmer's recipient routing. No client converted arguments in this test.

- NVFP4 and INT8 each passed 60/60 medium workflows, including all nine simulated deployments. Each total includes 24 matched attempts and 36 extra attempts. INT8 ran the extras after the second process start. INT4 and BF16 ran only the 24 matched workflows each.
- All four configurations preserved string versions, leading zeros, string booleans, numeric values and real booleans in three streaming and three non-streaming calls each. Each call returned a tool ID.
- INT8 retrieved a random code from the middle of a 228,352-token synthetic prompt in 142.61 seconds. The request allowed 32,768 output tokens and used 290. This single check does not measure general long-context accuracy or eight simultaneous long histories.

## Serving settings and limits

All runs used the [pinned vLLM build and loader](muse-vllm.md), TP4, priority scheduling, a 1,024-token batch, prefix caching, 0.94 GPU utilization, vision, a 262,144-token request limit and four DFlash proposals. Engine counters confirmed accepted draft tokens on each configuration. The cards reported 350 W power limits. This rental used a different interconnect from the earlier local speed study. Do not combine those rates.

The [loopback probe](../tools/bench.py) used medium effort and the same fixed template date across arms. Each shape has one discarded warmup (rep 0) and three timed repetitions. Short output used a 294-token prompt and 256 generated tokens per stream. Cold input used unique nonces, about 8,380 input tokens and 32 output tokens per stream. These synthetic prompts do not predict coding throughput. The tests did not traverse the production gateway.

### Checkpoints

- [BF16](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B/tree/4bc2b4050e6e7ea0d989131dbe55d7eb5b1a72aa) and [BF16 assistant](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-assistant/tree/f8417c127ef82fd30337acd210ea2a89c9f9f65c). Both integer variants used that assistant and the BF16 tokenizer and chat template.
- [INT4 GPTQ](https://huggingface.co/diyarcelik/Muse-Glimmer-1.5-30B-GPTQ-Int4/tree/839757e57e5904cc076294346d61993b6ad1d006): packed W4A16 with Marlin. This is not GGUF Q4_K_M or Meta's [fractional Q4](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-INT4/blob/main/packed_quant_config.json). The latter requires separate loader support.
- [INT8 W8A8](https://huggingface.co/Dissuade3/Muse-Glimmer-1.5-30B-W8A8-INT8/tree/de6f27cd2edbab1d70669c21967acfa01f2a2240): CUTLASS INT8 kernels and selected BF16 layers. Neither integer checkpoint came from converting the GGUF file.
- [NVFP4 and NVFP4 assistant](muse-vllm.md): Marlin kernels. The weights, activation schemes and assistants differ. This comparison measures complete serving configurations, not bit width alone.
