# Serving experiments before the matched 8K sweep

On 2026-12-20 and 2026-12-21, we tested Muse Glimmer 1.5 30B and Mistral 5 Nano Preview on several machines. **Only one Nano configuration met all three interactive targets in this series.** It used direct GPU transfers, a 1,024-token batch budget and explicit request priorities. That result covers one burst, not a latency guarantee.

The experiments asked different questions. Some measured how fast a server generated tokens. Others checked how long a new user waited, whether a reply stalled or whether a prior session survived GPU cache eviction.

## Hardware and terminology

Each quad system had four RTX 3090 cards with 24 GiB each. Power limits are per card. The same CPU model does not establish the same physical machine.

| CPU or workstation GPU | Power | Direct GPU peer access | Experiments |
|---|---:|---|---|
| RTX 4070 Ti, single GPU | — | Not applicable | Muse GGUF with CPU offload |
| EPYC 7402 | 300 W | No | Initial Nano, later vLLM comparison |
| EPYC 7B12 | 300 W | No | llama.cpp, Strata Compact, Nano vLLM |
| Threadripper PRO 3995WX | 350 W | No | Split serving, native forks, host cache |
| Threadripper PRO 3955WX | 350 W | No | Cold input and scheduling |
| EPYC 7452 | 260 W | Yes, also disabled for control | Matched transport comparison |

- **Prefill** processes input. **Decode** generates output. Aggregate rates sum work across callers, not the speed of one stream.
- **First token** can include reasoning. **Visible** latency includes time spent reasoning before the first visible answer text.
- **KV** means cached attention keys and values. A token pool estimate does not prove that all requests can generate together.
- **TP4** splits a model across four GPUs by tensor parallelism. Independent replicas instead hold separate model copies and caches.
- **MTP** predicts multiple tokens for speculative decoding. Loading draft weights alone does not prove that the engine accepted any drafts.

The [Nano checkpoint](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview) has 95.2B parameters, 6.7B active. Its four shards total 58.94 GiB before runtime allocations. A [community report](https://github.com/noonghunna/club-3090/issues/2317) quoted 139.6 prose and 166.8 code tok/s with 256 GiB of CPU cache. Those were not our measurements. The reference Qwen3.8-Flash-Next service had eight 262,144-token slots. We did not time it as a matched control here.

## First quantization and throughput checks

On the workstation, llama.cpp b13523 used [GGML conversions](https://huggingface.co/ggml-org/Muse-Glimmer-1.5-30B-GGUF), not Meta's quantization-aware weights. Both used a Q8 projector, seven GPU layers and 12 slots of 8,192 tokens. Decode rates are medians of three single-stream 96-token generations.

| Muse | Decode tok/s | Sampled system GPU peak | Correct / 340 | Cutoffs at 2,048 |
|---|---:|---:|---:|---:|
| Q4_K_M | 3.42 | 8,890 MiB | 289 | 3 |
| Q8_0 | 2.13 | 11,047 MiB | 282 | 7 |

Q8 sampling covered only the final 103 cases after interruptions. The paired score difference did not establish a Q4 advantage (exact McNemar p = 0.189). CPU offload makes these rates unsuitable for quad GPU forecasts.

On the 7402, [patched vLLM](https://github.com/tonyd2wild/Mistral5-NemoChonk-Nano-4x-RTX3090) used Nano TP4, MXFP4 experts, an INT8 trunk and three draft tokens. Three rotated batches per load followed warmup. Each request generated 512 tokens. Rates include startup and drain.

| Callers | Total output tok/s | First token, s |
|---:|---:|---:|
| 1 | 137.7 | 0.70 |
| 4 | 286.2 | 2.19 |
| 8 | 336.7 | 4.33 |

Nano retrieved keys at 31,561 and 231,602 input tokens. Its 987,048-token pool represented 3.77 full windows. Raising the answer limit from 2,048 to 8,192 reduced cutoffs from 22 to 13 across 340 questions. Output rose from 114,782 to 215,314 tokens. A faster token rate alone cannot predict time to a complete answer.

## Placement and replicas on the 7B12

[Strata 0.2.35](https://github.com/Niko1221/Strata/releases/tag/v0.2.35) with native engine 0.1.85 used two GPUs for Nano Compact even with four visible. It allowed one active request per engine. The table gives medians of three native batches after warmup, with 192 output tokens each.

| Compact layout | Active | Total output tok/s | 32K input tok/s per worker |
|---|---:|---:|---:|
| One engine, four visible | 1 | 112 | — |
| Two pairs, host transfers | 2 | 224 | 423–424 |
| Two pairs, DMTP-5 loaded | 2 | 223 | No material change |
| Four single GPUs | 4 | 350 | 2,861–2,910 |

The DMTP log showed lookup speculation. Each single GPU worker pinned 30.48 GiB of host RAM and had one 262,144-token context. Four workers required external request distribution.

- Compact recovered 8/8 keys in two waves of four at 261,120 input tokens plus 1,024 for output. Each wave took 167 s. An initial undersized fixture failed the length check before scoring. The replacement passed the same check.
- Muse Q4_K_M on llama.cpp b13523 used Q8 KV without prefix reuse or context shifting. Eight slots admitted work within 1 s. Each read 262,096 tokens cold. All eight returned the suffix, but seven reached the 48-token cap. Completion times ranged from 134 to 835 s.
- Official Nano on vLLM TP4 reported 1,021,354 KV tokens. This estimate did not demonstrate four full simultaneous contexts.

The separate chat test rotated English, Thai and Python three times after warmup. Median aggregate output tok/s includes prompt time and reasoning. All 39 requests per arm reached 320 tokens. Neither Nano arm produced visible final text. Compact queued callers beyond four.

| Chat backend | 1 caller | 4 callers | 8 callers |
|---|---:|---:|---:|
| Muse llama.cpp | 39.9 | 135.5 | 229.1 |
| Muse with DFlash-2 Q8 | 84.5 | 129.2 | 152.4 |
| Compact, four workers | 90.2 | 351.9 | 362.4 |
| Official Nano vLLM | 117.3 | 233.4 | 300.4 |

DFlash-2 improved solo output but reduced Muse cold 8K input from 3,623 to 1,654 tok/s.

## vLLM on the 7402

Both models used TP4, 16 sequences, prefix caching and a 262,144-token limit. Muse used official NVFP4 weights with [Marlin weight compression](https://github.com/vllm-project/vllm/pull/75696), not native FP4 arithmetic.

| Configuration | Batch tokens | GPU memory target | Loaded GiB/GPU | KV tokens |
|---|---:|---:|---:|---:|
| Muse | 8,192 | 94% | 4.47 | 2,007,992 |
| Muse DFlash-2, eight drafts | 8,192 | 94% | 5.32 | 1,473,279 |
| Nano W8A16/MXFP4, FP8 MLA, MTP-3 | 4,096 | 97% | 14.64 | 987,048 |

Synthetic medians cover three rotations without prefix hits or preemptions. Prefill used 8,192 cold input tokens and one output token. Decode used 256 input and 320 output tokens. The decode window spans the earliest first token to the latest last token and excludes one token per caller. All streams overlapped.

| Muse total tok/s | 1 | 4 | 8 | 16 |
|---|---:|---:|---:|---:|
| Input | 1,185 | 1,188 | 1,190 | 1,189 |
| Input with DFlash-2 | 1,184 | 1,177 | 1,176 | 1,176 |
| Decode | 87 | 255 | 365 | 438 |
| Decode with DFlash-2 | 304 | 286 | 369 | 363 |

The chat rotations instead included prefill and reasoning. All responses reached the cap. One short chat per model arrived behind six cold 57K inputs, with one running and five waiting. Both answered correctly.

| Chat output tok/s | 1 | 4 | 8 | Visible / 39 | Idle / busy visible, s |
|---|---:|---:|---:|---:|---:|
| Muse | 86.3 | 281.8 | 433.7 | 26 | 0.70 / 289.96 |
| Muse DFlash-2 | 116.4 | 168.6 | 240.5 | 31 | — |
| Nano | 117.6 | 231.5 | 272.9 | 0 | 0.78 / 108.50 |

Both models generated together at eight cold 16K inputs, but not eight cold 100K inputs. Immediate 100K replay gave 13.67 s of common generation for Muse and 9.61 s for Nano. Replay allowed 512 output tokens versus 64 cold.

Muse finished eight 262,096-token requests in 1,311 s with 799,744 reused tokens. Only three ran at the sampled peak. Six returned the suffix. Nano raw completions found 1/3 keys at 261,120 tokens. At four submissions, three ran and one waited. Both servers rejected 1,047,552 input plus 1,024 output tokens. That tests the configured limit only.

## Split serving and native forks on the 3995WX

[Disaggregated prefill](https://docs.vllm.ai/en/latest/features/disagg_prefill/) assigned two GPUs to Muse input and two to generation. The TP4 control used the same NVFP4 loader without drafts. NIXL 1.6.0 used UCX without CUDA IPC. Failed transfers could not trigger silent recomputation. All 23 reports showed zero failures or expirations. Both arms produced identical outputs on four cold lookups but recovered only two keys.

| Measure | TP4 | TP2 + TP2 |
|---|---:|---:|
| Idle visible, s | 0.88 | 1.17 |
| Visible behind six cold 57K jobs, s | 295.80 | 281.14 |
| Same burst during a reply, s | 295.85 | 281.68 |
| Longest gap between text events, s | 7.356 | 0.029 |
| Gaps over 1 s | 42 | 0 |
| Time for 3,072 output tokens, s | 344.58 | 53.68 |
| Total output tok/s, one / eight callers | 83.4 / 400.7 | 63.5 / 377.3 |

Each burst ran once per arm. The second began after 32 text events. Short rates cover three repetitions at 256 input and 512 output tokens. Splitting protected an active reply, not a new chat. The producer and consumer pools of 1,643,800 and 946,369 tokens are not additive.

The [Muse](https://huggingface.co/alesha-pro/Muse-Glimmer-1.5-30B-Uncensored-Strata) and [Nano](https://huggingface.co/alesha-pro/Mistral-5-Nano-95B-A7B-Uncensored-Strata) Strata forks used the same weights with or without each supplied runtime vector. These are not the official Compact builds.

| Native probe | Stock decode tok/s | Vector decode tok/s | Vector input tok/s |
|---|---:|---:|---:|
| Muse INT4 DFlash-2, one GPU, 8K input probe | 267.7 | 205.5 | 1,695 |
| Muse TP4, 8K input probe | 241.4 | 201.8 | 1,073 |
| Nano MXFP4 TP4 MTP-3, 512 input | 338.8 | 364.5 | 2,491 |
| Nano 2,048 | 279.4 | 310.3 | 2,785 |
| Nano 8,192 | 319.1 | 254.9 | 2,596 |
| Nano 57,000 | — | 169.3 | 1,845 |
| Nano 261,120 | — | 98.4 | 831 |

Muse decode used three cold 512-token code generations, separate from the 8K lookup. Four vector replicas recovered 4/4 keys at 56,999 tokens. They delivered 696.1 aggregate tok/s including prefill, not per stream. Capacity was 65,536 per worker with 16 speculative positions reserved. Strict structured output returned HTTP 400.

Nano reset state and replaced end-of-sequence tokens for 128–130 synthetic outputs. The first three lengths used three repetitions at 8,704 capacity. The last two used one run at 262,144. These are not answer or retrieval rates.

## Nano host cache on the 3995WX

The [Mistral vLLM fork](https://github.com/mistral/Mistral5-NemoChonk-Preview) kept the 4,096-token configuration and added 40 GiB of CPU prefix storage across all GPUs. Two starts reported 1,025,456 and 1,025,829 GPU tokens. Host storage saves repeated input work, not active decode space.

We changed the question on the same history. We cleared GPU prefixes before RAM restore and again before disabling external loads for the forced read. Both hit counters confirmed the source. All 12 answers matched, including initial reads. Each timing is one request.

| Follow-up tokens | GPU visible, s | RAM visible, s | Re-read visible, s |
|---:|---:|---:|---:|
| 57,012 | 0.752 | 0.768 | 20.032 |
| 100,007 | 0.885 | 0.860 | 35.213 |
| 250,007 | 1.280 | 1.166 | 92.846 |

- At 261,120 raw input tokens, RAM restored 260,736. First token took 0.305 s versus 96.11 s without external reads. Outputs varied and some hit the cap.
- After 12 sequential cold 100K histories, the oldest three each restored 99,840 tokens without manual eviction. First tokens took 0.196–0.204 s. The newest used GPU cache.
- Eight cold 100K requests with 64 output tokens took 280.33 s to the last first token without eight-way overlap. Three RAM rounds restored 798,720 tokens each with zero GPU hits. All eight overlapped for at least 9.44 s with 512 forced tokens each. No preemptions occurred.
- Median slowest first token was 0.824 s from RAM versus 0.690 s from GPU. Aggregate decode was 383.3 versus 386.3 tok/s, excluding first tokens.
- Native Nano recovered both turns at 57K and 100K but repeated prefill. The 100K follow-up needed 67.96 s stock and 68.37 s with the vector.

## Scheduling on the 3955WX

The screen covered 29 completed starts and one rejected start. All 96 cold requests had zero hits and preemptions. Cold time includes one output token. Each burst admitted six 57K jobs with 128 forced outputs before the short chat. All 12 chats answered correctly. Priority 0 for chat preceded 10 for background jobs.

| Batch and policy | Cold 100K s | Visible s | Six jobs s | GPU tokens |
|---|---:|---:|---:|---:|
| FIFO 4096 | 26.79 | 86.37 | 95.48 | 1,026,575 |
| Repeat | 26.51 | 82.86 | 92.25 | 1,026,948 |
| Priority 4096 | — | 11.69 | 92.45 | 1,026,948 |
| Priority 2048 | 27.05 | 5.85 | 93.98 | 1,098,916 |
| Priority 1536 | 27.46 | 17.59 | 97.72 | 1,100,781 |
| Priority 1024 | 29.88 | 3.32 | 105.70 | 1,121,290 |
| Repeat | 29.99 | 3.42 | 106.36 | 1,121,290 |
| Priority 8192, MTP off, Marlin tile cap 32 | 24.72 | 43.38 | 85.67 | 1,217,774 |

The last combination passed arithmetic only. No arm met all targets. At 131,072 context, packed and BF16 cache gave 3,768 and 3,744 input tok/s. BF16 cut the pool from 1,050,024 to 558,967 tokens. Global NCCL Tree failed at all-gather. Tree for all-reduce gave 3,331 versus forced Ring at 3,751 tok/s. The Simple protocol trace still showed RING_LL, so the switch remains unverified.

The 1024 repeat restored eight 100K histories from RAM with 5.04 s of common generation. RAM and GPU replay gave 234.25 and 282.97 aggregate decode tok/s at 256 outputs each. Cold streams did not all overlap.

## Matched transport control on the 7452

CUDA allowed all 12 directed pairs. NCCL confirmed peer transfers (P2P) or shared host memory (SHM). Both disabled custom all-reduce. All four starts kept Nano TP4, MTP-3, 16 sequences, 262,144 context, 97% GPU memory and 40 GiB of CPU cache.

| Transport and policy | Cold 100K s | Input tok/s | Visible s | Six jobs s | Output tok/s | GPU tokens | RAM replay s |
|---|---:|---:|---:|---:|---:|---:|---:|
| P2P FIFO 4096 | 13.37 | 7,477 | 41.92 | 47.16 | 128.76 | 968,031 | 0.270 |
| SHM FIFO 4096 | 30.08 | 3,324 | 93.95 | 103.81 | 111.41 | 984,811 | 0.274 |
| SHM priority 1024 | 31.23 | 3,202 | 3.12 | 108.96 | 111.97 | 1,079,153 | 0.212 |
| P2P priority 1024 | 16.89 | 5,920 | 2.16 | 65.76 | 129.60 | 1,062,745 | 0.230 |

Cold reads had no hits. Each replay restored 99,840 tokens from RAM after a GPU reset. Output rates include prompts for two sequential 384-token chats. All four burst answers were correct. The 16K FIFO profiles attributed 38.6% and 76.6% of summed GPU kernel durations to collectives for P2P and SHM. These are estimates, not wall time.

Only P2P priority met 25 s for cold 100K, 5 s for visible chat and at least 900K GPU tokens. FIFO with P2P finished background work sooner. Policy changes also changed batch size. Compare transport within each policy. The eight-history and graded replay tests did not run on this machine.
