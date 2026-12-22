# Same host, four RTX 3090s: 24 serving configurations

Each row uses the same four 24 GiB cards at 260 W per card. The driver reported peer access in all 12 directions. Each configuration produced three valid repetitions of six workloads. The 432 trials include the [144 Muse vLLM trials](muse-vllm.md), not another copy of those trials.

## Best observed medians

| Family | Output 1 | Output 8 | Cold 8 | Visible (s) |
|---|---:|---:|---:|---:|
| All | muse-vllm-t4-b1024-prio-d8 (358.04) | muse-vllm-t4-b1024-prio-d4 (1133.68) | nano-t4p1-b4096-m3 (6094.28) | muse-vllm-t4-b1024-prio-d8 (2.63) |
| Muse Q4_K_M | muse-layer4-b1024-draft (96.49) | muse-layer2-b1024-draft (407.9) | muse-none1 (4573.59) | muse-none1 (7.4) |
| Nano | nano-t4p1-b4096-m3-prio (116.44) | nano-t4p1-b4096-m3 (294.76) | nano-t4p1-b4096-m3 (6094.28) | nano-t4p1-b1024-m3-prio (4.31) |

Output is total generated tokens divided by batch time, including initial processing and drain. Higher is better. Cold is an input-rate estimate through the last first token, not a GPU kernel rate. Visible is time to the first nonblank answer text for one short question behind six long prompts. Lower is better. It excludes the one-second head start for the long prompts. The probe required the answer 42.

## Wall-clock throughput and chat delay

| Arm | Output 1 | Output 4 | Output 8 | Cold 1 | Cold 8 | Visible (s) |
|---|---:|---:|---:|---:|---:|---:|
| flash-live-shape | 169.95 | 195.63 | 267.65 | 2541.2 | 2229.45 | 9.04 |
| muse-none1 | 31.4 | 113.44 | 196.69 | 1241.02 | 4573.59 | 7.4 |
| muse-tensor4 | 40.32 | 114.57 | 163.49 | 755.83 | 727.39 | 69.39 |
| muse-tensor2 | 54.51 | 188.25 | 303.69 | 1703.53 | 3260.48 | 15.18 |
| muse-layer2-b512 | 39.74 | 148.32 | 258.95 | 2039.99 | 2693.21 | 17.45 |
| muse-layer2-b2048 | 39.71 | 148.41 | 256.49 | 2028.52 | 3719.03 | 12.63 |
| muse-layer4-b1024-draft | 96.49 | 218.16 | 174.72 | 1400.54 | 1379.08 | 33.54 |
| muse-layer2-b1024-draft | 96.33 | 186.96 | 407.9 | 1533.29 | 2966.6 | 15.67 |
| muse-layer2 | 39.74 | 148.48 | 259.56 | 2054.39 | 3331.92 | 14.28 |
| muse-layer4 | 39.86 | 131.79 | 223.97 | 3152.35 | 2040.58 | 24.04 |
| nano-t2p2-b1024-m3-prio | 99.79 | 210.2 | 272.52 | 5391.26 | 4995.91 | 5.41 |
| nano-t4p1-b1024-m0-prio | 98.33 | 214.19 | 280.51 | 3894.4 | 4385.41 | 5.41 |
| nano-t4p1-b1024-m3-prio | 115.34 | 233.84 | 294.15 | 3807.72 | 4178.69 | 4.31 |
| nano-t4p1-b2048-m3-prio | 115.19 | 221.7 | 289.74 | 4600.1 | 5834.82 | 4.72 |
| nano-t4p1-b4096-m3-prio | 116.44 | 237.05 | 290.8 | 4729.38 | 6089.76 | 6.87 |
| nano-t4p1-b4096-m3 | 115.78 | 241.69 | 294.76 | 4716.99 | 6094.28 | 7.31 |
| muse-vllm-t4-b8192 | 92.76 | 350.99 | 639.48 | 4091.18 | 4284.66 | 11.15 |
| muse-vllm-t4-b8192-prio | 92.75 | 351.39 | 639.6 | 4088.42 | 4261.56 | 11.18 |
| muse-vllm-t4-b1024-prio | 95.28 | 361.26 | 657.08 | 4006.22 | 4149.01 | 9 |
| muse-vllm-t2-b1024-prio | 66.59 | 255.6 | 497.53 | 2637.96 | 5107.82 | 8.66 |
| muse-vllm-t4-b1024-prio-d8 | 358.04 | 850.71 | 1000.83 | 3924.32 | 3994.31 | 2.63 |
| muse-vllm-t4-b4096-prio | 92.58 | 351.66 | 640.04 | 4109.17 | 4279.63 | 11.07 |
| muse-vllm-t2-b4096-prio | 66.72 | 255.91 | 499.62 | 2665.71 | 5158.43 | 8.79 |
| muse-vllm-t4-b1024-prio-d4 | 288.26 | 803.58 | 1133.68 | 3912.15 | 4002.5 | 3.15 |

## Generation interval only

For each batch, subtract one token per stream from total output. Divide by time from the earliest first token to the latest last token. This is not the sum of individual stream rates. First includes reasoning. Drain measures the entire mixed batch from initial launch.

| Arm | Gen 1 | Gen 4 | Gen 8 | First (s) | Drain (s) |
|---|---:|---:|---:|---:|---:|
| flash-live-shape | 206.75 | 205.72 | 276.75 | 9.04 | 23.7 |
| muse-none1 | 32.86 | 118.2 | 209.06 | 6.34 | 14.99 |
| muse-tensor4 | 44.52 | 144.79 | 228.76 | 68.28 | 70.42 |
| muse-tensor2 | 58.43 | 210.79 | 353.65 | 14.54 | 16.21 |
| muse-layer2-b512 | 41.93 | 161.64 | 293.9 | 16.67 | 18.85 |
| muse-layer2-b2048 | 41.9 | 161.75 | 294.82 | 11.83 | 14.38 |
| muse-layer4-b1024-draft | 109.37 | 275.15 | 205.84 | 31.33 | 36.93 |
| muse-layer2-b1024-draft | 109.81 | 208.25 | 509.66 | 15.47 | 17.1 |
| muse-layer2 | 41.91 | 161.81 | 296.93 | 13.49 | 15.74 |
| muse-layer4 | 41.87 | 149.01 | 261.23 | 23.22 | 25.06 |
| nano-t2p2-b1024-m3-prio | 142.66 | 344.99 | 620.42 | 3.79 | 11.05 |
| nano-t4p1-b1024-m0-prio | 135.96 | 354.52 | 591.75 | 3.57 | 11.62 |
| nano-t4p1-b1024-m3-prio | 173.67 | 416.87 | 625.31 | 3.68 | 12.43 |
| nano-t4p1-b2048-m3-prio | 174.13 | 378.41 | 680.07 | 3.79 | 8.95 |
| nano-t4p1-b4096-m3-prio | 176.74 | 431.87 | 682 | 5.02 | 8.75 |
| nano-t4p1-b4096-m3 | 175.26 | 445.1 | 737.69 | 7.03 | 8.56 |
| muse-vllm-t4-b8192 | 95.44 | 365.53 | 672.09 | 10.75 | 12.16 |
| muse-vllm-t4-b8192-prio | 95.28 | 365.75 | 671.91 | 8.77 | 12.25 |
| muse-vllm-t4-b1024-prio | 98.1 | 376.41 | 691.24 | 2.01 | 12.53 |
| muse-vllm-t2-b1024-prio | 68.13 | 262.38 | 513.79 | 3.64 | 10.43 |
| muse-vllm-t4-b1024-prio-d8 | 385.37 | 889.59 | 1029.32 | 1.59 | 12.79 |
| muse-vllm-t4-b4096-prio | 95.19 | 366.1 | 673.13 | 4.85 | 12.2 |
| muse-vllm-t2-b4096-prio | 68.23 | 262.95 | 516.08 | 8.21 | 10.34 |
| muse-vllm-t4-b1024-prio-d4 | 303.68 | 834.56 | 1169.32 | 1.59 | 12.78 |

## What varied

- Flash-Next: Strata, deployed UD-IQ4_XS configuration, eight slots, thinking disabled for this probe. This row is an incumbent reference, not a retuning sweep.
- Muse GGUF: llama.cpp b13523, Q4_K_M with Q8 projector, eight slots total. A suffix of 1, 2 or 4 gives GPUs per copy. Copies occupy disjoint devices. One-card copies have 32,768 tokens per slot. Others have 98,304. Split mode is none, layer or tensor. Batch defaults to 1,024, microbatch 512. K and V are FP16. Flash attention is enabled, prompt caching and context shift disabled. Draft arms use a Q8 DFlash2 assistant with up to eight tokens. Logs recorded 8,742 accepted of 22,385 generated proposals across the two copies and 8,733 of 21,747 on four cards. These are log totals, not isolated kernel counters.
- Muse vLLM: [NVFP4 weights, assistant revisions, engine and counters](muse-vllm.md). The original quality study used GGUF. The [follow-up](nvfp4.md) tests NVFP4 with four draft tokens. The largest server has 16 sequence slots. Two TP2 copies each have eight.
- Nano: [patched vLLM](https://github.com/tonyd2wild/Mistral5-NemoChonk-Nano-4x-RTX3090), Mistral tokenizer, MXFP4 routed experts, INT8 trunk, BF16 compute, FP8 MLA cache. Max length 262,144, 16 sequence slots, memory target 0.97, prefix caching and a 40 GiB host OffloadingConnector. The connector was configured. These short probes do not prove a host-cache hit or sustained long-context capacity. t and p denote tensor and pipeline widths. m3 requests three speculative tokens. m0 disables them.
- For vLLM, b is the batched-token limit. Priority arms give the short request priority -1. Other requests use the normal queue. The models use different tokenizers and reasoning controls. The benchmark is sequential, not randomized or thermally matched.

### Nano counters

| Arm | GPU token pool | Accepted | Proposed | Preemptions |
|---|---:|---:|---:|---:|
| nano-t2p2-b1024-m3-prio | 1840344 | 5813 | 17034 | 0 |
| nano-t4p1-b1024-m0-prio | 1352071 | — | — | 0 |
| nano-t4p1-b2048-m3-prio | 1040372 | 5896 | 16755 | 0 |
| nano-t4p1-b4096-m3 | 968403 | n/a | n/a | n/a |
| nano-t4p1-b4096-m3-prio | 968403 | n/a | n/a | n/a |
| nano-t4p1-b1024-m3-prio | 1062745 | n/a | n/a | n/a |

The first three rows show differences between two server snapshots. A dash means speculation was off. The last three launches logged speculative acceptance but did not preserve counter snapshots (n/a). A token pool is not a guarantee that a particular mix of long requests fits.

## Rejected attempts and corrections

1. A CUDA 12 dependency was missing on the CUDA 13 host. Two layer-split launches printed 53/53 layers offloaded despite CPU buffers and negligible GPU allocation. They do not count. The isolated runtime used CUDA runtime 12.4.127 and cuBLAS 12.4.5.8. The corrected checks required all four GPUs, per-process memory on each assigned card and disjoint placements.
2. The Mistral tokenizer rejected chat template overrides with HTTP 400. The corrected client sends top-level reasoning effort low. Three servers completed the corrected measurements before shutdown. Three configurations needed fresh launches. Rejected probes are not zero-speed measurements.
3. Each valid row needs three complete streams or bursts for each load. The full output loads pin 256 tokens per stream. Cold loads target 8,192 input tokens per stream and generate 32 tokens. The repeated synthetic output can favor speculation. Do not extrapolate these rates to repository work, Thai answers, or million-token sessions.

[288 additional trials](../data/matched.jsonl) · [144 Muse vLLM trials](../data/muse-vllm.jsonl) · [Client and reproduction](../README.md#run-the-serving-probe)
