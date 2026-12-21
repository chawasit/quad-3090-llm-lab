# Candidate screening and controls

These tests answer different questions. A capacity estimate is not measured throughput, and an API result is not a local quantization test.

## DeepSeek V4.1 Flash 1214 and host memory

In a hosted DeepInfra test, 13/90 Thai answers included Chinese characters at top-p 0.5. At top-p 1.0, 20/90 did. The Flash-Next comparison had 3/90. This script check is not a general translation or spelling score. The local 1214 speed experiment did not proceed.

A [community report](https://github.com/mw00/project-maya/issues/1783) used 96 GB DDR5, a 16 GB RTX 4060 Ti and NVMe. The agent made 95 requests in three hours at 12–13 output tokens/s. It timed out. The leftover patch passed 10 tests. This is one external observation, not a hardware minimum. See [Maya weights](https://huggingface.co/peasantsmith/DeepSeek-V4.1-Flash-1214-Maya-GGUF) and [another system](https://github.com/mw00/project-maya/issues/1809).

A separate four-3090 test with 251 GiB of available system RAM compared larger Flash-Next quants to the smaller reference under Strata engine 0.1.69. The engine reported zero expert reads from files on both larger arms. Each ran 90 Thai prompts. No Thai improvement was apparent on this screen.

| Quant | Extra host memory | One stream | 4–8 streams |
|---|---:|---:|---:|
| UD-Q6_K_XL | 32 GiB | −26% | −50 to −54% |
| Q8_0 | 50 GiB | −33% | −69 to −72% |

## Three cards versus four

Historical Flash-Next measurement, before engine 0.1.69. Rates are tokens/s. It did not run a second model on the fourth GPU.

| Probe | 4 GPUs | 3 GPUs |
|---|---:|---:|
| Code generation | 135.4 | 117.8 |
| Thai generation | 95.1 | 93.8 |
| Eight outputs, aggregate | 233.3 | 191.8 |
| Long prompt | 4,693 | 3,979 |

The experimental prompt-overlap implementation needed fully resident experts and no borrowed slots. Four cards alone did not guarantee this. With the image encoder on CPU, one patched test reduced the worst streaming gap during a 65K read from 13.72 s to 0.08 s. This was not the configuration for the later comparison. See [Strata batching](https://github.com/Niko1221/Strata/blob/v0.2.23/docs/BATCHING.md).

Qwen4-35B-A3B was a research candidate, not a measured replacement in this campaign. [QEngine short-stream data](https://github.com/sayomiyori/qwen4-35b-a3b-lab/blob/main/docs/multi-card-3x3090.md) do not establish throughput at full context. A [45-task community comparison](https://www.reddit.com/r/LocalLLaMA/comments/1ydjmg7/qwen4_35b_vs_qwen38_flash_next_preliminary_results/) used different quantizations. No joint three-plus-one test or release forecast follows from either source.

## Early negative controls

Before the full public panel, the harness decoded 220 images and checked 16 datasets. The small Flash-Next control used temperature 0, top-p 1, thinking off and a 2,048-token output cap.

| Probe | Exact | Wrong | Length stop |
|---|---:|---:|---:|
| With images | 8/16 | 6 | 2 |
| Same questions without images | 4/16 | 11 | 1 |
| Text reasoning | 17/18 | 0 | 1 |

The scorer counted length stops as misses. Replaying all 50 responses did not change any decisions. This was a harness check. The original six-task MaxxBench integration verified 968 file entries and task isolation, not rewards. The later [quality experiment](quality.md) ran verifiers on a three-task subset.
