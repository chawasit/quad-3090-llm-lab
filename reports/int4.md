# Muse INT4: full quality suite, and speed against Flash-Next on the same rented cards

2026-12-23 · 5,856 matched quality trials, 18 repository tasks without a budget, 430 timed requests and 36 filler batches

**INT4 keeps the quality of NVFP4 and avoids its long-context failure.** On one rented four-RTX-3090 machine, Flash-Next read long prompts about five times faster. Muse INT4 produced more text when four or eight users wrote at once. That machine has no direct GPU-to-GPU transfers, and Muse depends on them more than Flash-Next does.

## Quality: INT4 against NVFP4

Both arms ran the same prompts, seeds and graders, three times per task, at low and medium effort.

| Panel | INT4 low | NVFP4 low | INT4 medium | NVFP4 medium |
|---|---:|---:|---:|---:|
| Coding | 15/15 | 15/15 | 15/15 | 15/15 |
| Upstream coding | 18/18 | 18/18 | 18/18 | 18/18 |
| Tool workflows¹ | 60/60 | 51/60 | 60/60 | 51/60 |
| Thai JSON | 54/60 | 57/60 | 57/60 | 57/60 |
| ARC | 136/144 | 135/144 | 143/144 | 141/144 |
| MMLU-Pro | 117/144 | 111/144 | 119/144 | 123/144 |
| Omniscience facts | 7/60 | 3/60 | 3/60 | 3/60 |
| Repository tasks, with budget | 0/9 | 2/9 | 2/9 | 1/9 |
| Memory extraction | 285/288 | 285/288 | 285/288 | 286/288 |
| Memory consolidation | 288/288 | 288/288 | 288/288 | 288/288 |
| Public 340, 8,192 output, strict | 846/1,020 | 849/1,020 | 873/1,020 | 878/1,020 |
| Public 340, 8,192 output, with units | 888 | 892 | 921 | 924 |
| Public 340, 2,048 output, strict | 833/1,020 | 843/1,020 | 824/1,020 | 845/1,020 |

¹ The INT4 server has the [string-preserving tool parser](precision.md). The original NVFP4 server did not. With that parser NVFP4 also passed 60/60 at medium effort. We did not repeat the low-effort workflows, so do not read this row as a difference between the weights.

At 8,192 output tokens the paired difference between INT4 and NVFP4 is −0.5 points at medium effort (95% interval −2.1 to +1.0) and −0.3 points at low effort (−2.4 to +1.8). At 2,048 output tokens it is −1.0 points at low effort (−3.1 to +1.1) and −2.1 points at medium effort (−4.0 to −0.2). At medium effort INT4 reached that limit in 81 answers against 61. Each interval uses 10,000 bootstrap samples of the 20 questions within each of 17 groups, with all three attempts kept together, and the 2.5th and 97.5th percentiles. There is no correction for the four comparisons.

**Thai text.** 270 generations per effort had no misplaced or orphan Thai marks. Chinese characters appeared in 11 answers at each effort. NVFP4 had 4 at low and 13 at medium effort.

**Repository tasks without a budget.** INT4 submitted all 18 attempts. Medium effort passed 5 of 9 (cattrs 3/3, Vulture 2/3, TOML Kit 0/3). Low effort passed 1 of 9 (cattrs 1/3). In the [earlier study](completion.md) Muse Q4_K_M passed 3 of 9 at medium and 4 of 9 at low effort. Nine attempts per setting do not support a ranking.

**Memory worker.** A real Hindsight 1.3.1 worker stored, merged and recalled nine facts in three empty banks. The facts include a Thai amount and a correction. All 19 of its strict-schema calls were valid. A replay of 72 larger strict-schema requests also gave 72 valid answers. Reranking was off.

## Speed on the same machine

| Workload | Flash-Next | Muse INT4 |
|---|---:|---:|
| Writing, 1 user: code / English / Thai, tok/s | 92 / 75 / 80 | 83 / 79 / 69 |
| Writing, 4 users, total tok/s | 146 / 154 / 155 | 206 / 194 / 169 |
| Writing, 8 users, total tok/s | 211 / 223 / 228 | 285 / 271 / 246 |
| Cold read, 880,000 characters (about 230,000 tokens), first token | 44 s | 225 s |
| Cold read rate at that size, tok/s | 5,414 | 986 |
| 1 agent, later turns: first token / first answer text | 2.1 s / 10.7 s | 3.1 s / 10.6 s |
| 8 agents, first turn: median first answer text | 199 s | 570 s |
| 8 agents, later turns: first token / first answer text | 17 s / 60 s | 14 s / 34 s |
| 8 agents, later turns: turn finished | 76 s | 41 s |
| 8 agents, median output per later turn, tokens | 1,145 | 433 |
| One agent on a prompt of about 100,000 tokens, tok/s | 79 | 31 |

Writing stops at 1,024 output tokens. Each agent opens with about 370,000 characters of public Python source, 92,000 tokens for Muse and 100,000 for Flash-Next. It then takes four more turns with 9,000 new characters each. All agent turns stopped before their limit. Muse finished later turns sooner mainly because it wrote less than half as much, reasoning included.

The older [filler-text probe](../data/rental-bench.jsonl) gives a different picture. With eight users it shows 184 tok/s for Flash-Next and 335 for INT4. Repeated filler favors drafted tokens, so prefer the writing results.

## Why this does not predict a server with direct GPU transfers

- The rented cards could not copy data to each other directly, and three of them reported eight PCIe lanes in use. Muse splits every layer over four cards and exchanges data in each step. Flash-Next runs layers in sequence and exchanges data three times per pass.
- On our [reference machine](same-machine.md) all four cards have direct access. Muse NVFP4 read cold prompts there at about 4,000 tok/s and reached 1,134 tok/s with eight users on the filler probe. A [rented machine without direct access](precision.md) gave 1,932 and 551.
- Flash-Next also ran slower here than on the reference machine: 111 against 170 tok/s for one user, and 184 against 268 for eight users, on the filler probe.
- We did not run INT4 on the reference machine.

## Method and limits

- Speed machine: EPYC 7K62, PCIe 4.0, cards limited to 250 W, 251 GiB of RAM. Another tenant used the same host. The two engines ran one after the other.
- Muse INT4: the vLLM build, weights, draft model and settings of the [low-effort study](low-effort.md). Flash-Next: Qwen 3.8 Flash-Next UD-IQ4_XS on Strata engine 0.1.69 with eight slots, vision loaded and 262,144 context tokens.
- **We discarded the first Flash-Next run.** Another tenant kept the shared disk busy, and Strata reads a 26.8 GiB lookup table from disk by default. Requests with a cached prompt waited 22 to 47 seconds for the first token. The published run holds that table in RAM. This removes the disk from the comparison.
- The vLLM server allowed priority requests. Only the filler probe used them, for one short question behind six long prompts. Writing and agent requests had equal priority on both servers.
- We planned two rounds with eight agents and two passes per cold size. Rental time allowed one of each. The Muse eight-agent test started a second round, and we excluded it.
- The quality trials ran on a second rented machine with cards at 350 W. Some agent and memory trials ran at the same time as other quality trials. This does not change prompts or graders.
- One repository patch returned no verdict twice in the standard verifier. The extended verifier graded it as a failure.
- The two rentals cost USD 6.19.
- In the timing ledger, repetition, stream and turn start at 1. The load client prints them from 0.
- Flash-Next was not part of this quality run. See the [earlier study](quality.md).

Data: [work](../data/int4-work.csv) · [public questions](../data/int4-public.csv) · [Thai](../data/int4-thai.csv) · [repository tasks without a budget](../data/int4-natural.csv) · [agent and writing requests](../data/agent-load.csv) · [filler probe](../data/rental-bench.jsonl) · [load client](../tools/agentload.py)
