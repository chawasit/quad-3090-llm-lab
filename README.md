# Quad 3090 LLM lab

Which local model finishes agent work, and which server keeps chat responsive while other users send long prompts? This archive records December 2026 experiments on four 24 GiB RTX 3090s, with separate workstation and hosted controls.

**Muse NVFP4 led on output speed. Nano led on cold input.** On the same four cards, Muse with eight draft tokens gave the fastest visible reply. Four draft tokens won the eight-caller output test. Two copies processed the most cold input among the Muse vLLM layouts. These are synthetic speed tests. The original quality study used Q4_K_M. The [NVFP4 follow-up](reports/nvfp4.md) tests the four-draft configuration.

## Experiments

| Question | Evidence |
|---|---|
| Should we trade GPU capacity for a second model, more RAM or a larger quant? | [Candidate screen, three versus four cards, image controls](reports/screening.md) |
| How did hosted and local models answer the same questions? | [340-item panel and reasoning effort](reports/public-benchmarks.md) |
| Did a model retrieve facts and combine memories safely? | [Retrieval, extraction and consolidation](reports/memory.md) |
| Which engine supports real concurrency, long sessions and prompt reuse? | [Serving history, disaggregation, P2P and host KV](reports/serving-history.md) |
| Which model completed work under a fixed budget? | [206 tasks × 11 configurations × 3 repetitions](reports/quality.md) · [6,798 scores](data/primary.csv) |
| Did the fast Muse configuration preserve quality? | [NVFP4 vs Q4_K_M, tool parsing and memory](reports/nvfp4.md) |
| Which precision should we test next for shared agents? | [INT4, INT8, BF16 and NVFP4: quality, speed, capacity and the server-side parser fix](reports/precision.md) |
| Does low effort fix unfinished answers, and which precision survives long context? | [NVFP4, INT8 and INT4 at low effort, plus kernel error](reports/low-effort.md) · [228 requests](data/low-effort.csv) |
| Is INT4 good enough, and how fast is it next to Flash-Next on the same cards? | [Full INT4 suite, agent sessions and long prompts](reports/int4.md) · [430 timed requests](data/agent-load.csv) |
| What changed without per-task limits? | [Natural completion and unfinished patches](reports/completion.md) · [1,010 starts](data/natural.csv) |
| Which answers were unstable? | [Targeted repeats](reports/repeats.md) · [Attempts 4 and 5](data/followups.csv) · [Per-task stability](data/stability.csv) |
| Which Muse layout worked best on vLLM? | [Eight layouts](reports/muse-vllm.md) · [144 trials](data/muse-vllm.jsonl) · [counters](data/muse-counters.json) |
| Which model wins on identical cards? | [24 configurations, 432 trials](reports/same-machine.md) · [288 additional trials](data/matched.jsonl) |

The 340-question panel and the 206-task experiment are different samples. Do not add their scores. The three repository tasks are a subset of unLAP MaxxBench. The 20 factual questions do **not** produce an Artificial Analysis Intelligence Index score.

## Reproduce the calculations

Use Python 3.11 or newer from the repository root. No model, API key or third-party package is needed for these checks.

```sh
python tools/verify.py
python tools/bench.py --selftest
python tools/report.py data/muse-vllm.jsonl data/matched.jsonl
```

The verifier checks each primary trial key, score limits and the repository submission rule. It checks repeat pairs and separates lease interruptions from scored responses. It prints primary credit by panel and recomputes aggregate wall-clock output rates. The self-test uses a synthetic HTTP server on loopback. It checks the client, not a model.

The reporter flags the decode prompts because the servers counted different numbers of input tokens: 154 for Flash-Next, 157 for Nano and 294 for Muse. Each stream still generated 256 tokens. See the generation-only table for rates that exclude the initial prompt processing.

## Run the serving probe

Start an OpenAI-compatible server on loopback first. Use a dedicated test server: eight simultaneous cold prompts can delay other callers. This example assumes the server exposes the alias `muse-vllm` on TCP port 8000 and supports priority scheduling.

```sh
python tools/bench.py --engine vllm --model muse-vllm --arm my-run --ports 8000 --priority --reps 3 --depth 8192 --timeout 360 > run.jsonl
python tools/report.py run.jsonl
```

Omit `--priority` for a FIFO server. The alias `nemochonk-nano` selects the Mistral tokenizer request format. For separate replicas, pass comma-separated local ports. If a trusted local server needs authentication, use `--auth` with `BENCH_KEY` in the environment. Do not commit credentials, payloads or unfiltered errors.

## Data dictionary

- `model` and `effort` identify a serving configuration. Identical effort names do not imply identical compute. `task` is a stable, one-based ordinal within a panel, not an upstream dataset ID. `rep` is the attempt number.
- `coding`, `upstream`, `ops` and `thai` cover custom code, upstream code, tool workflows and strict Thai JSON. `arc`, `mmlu` and `aa` cover ARC, MMLU-Pro and an Omniscience sample. The `maxx` ordinals are 1: cattrs, 2: TOML Kit, 3: Vulture.
- `stop` records the observed end condition. `submitted` means a one-shot response stopped normally or an agent explicitly finished. `credit` is out of `possible`. Extraction scores four planted values per document. Consolidation scores eight decisions per batch. Other tasks are binary.
- A patch can pass after interruption. `patch_pass` records that independent verifier result. Repository credit requires both a submission and a passing patch. `tokens` and `calls` are reported output tokens and agent calls. Missing fields are not zero.
- Throughput JSONL contains numeric stream timings, prompt and completion counts, and configuration labels. `e2e_tps` includes the prompt phase. `decode_sum_tps` sums individual rates, not aggregate wall throughput. `cold_est_tps` is a first-token estimate. See the [client contract](tools/bench.py) for definitions.

## Scope and reuse

The archive contains measurements, protocols and the original synthetic serving client. It does not redistribute model weights, benchmark questions, private fixtures, model responses, hidden tests or operational scripts. The numeric ledgers let readers reproduce totals, not independently regrade withheld answers. Follow each upstream project's terms to obtain its data and models. Results apply to the tested settings and workloads, not every model release or GPU topology.
