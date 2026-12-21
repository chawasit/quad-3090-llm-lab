# Hindsight: retrieval, extraction and consolidation

Qwen3.8-Flash-Next preserved 23 of 24 Thai values after a language instruction, up from 12. Retrieval did not improve. Claude Haiku 5.5 made 96/96 consolidation decisions correctly but missed both duplicate pairs. Muse and Nano passed both checks in a synthetic replay.

[Hindsight](https://github.com/vectorize-io/hindsight) separates three operations:

- **Extraction** converts documents into facts. A valid response need not preserve the source values or language.
- **Consolidation** uses new facts to create, update or remove observations. One fact can affect more than one observation.
- **Retrieval** returns ranked material for a query. A stored fact can fall outside the returned results.

The live audit reports only aggregates. Model comparisons used synthetic data. September and October trials wrote to disposable banks and measured retrieval. December trials tested model requests without writes.

## Stored facts and retrieval, 2026-09-04 to 2026-10-13

Each run used 24 documents with 96 planted values: 14 English documents, six Thai and four mixed. The banks used hybrid retrieval without reranking or automatic consolidation. Each query requested up to 2,000 tokens. The harness checked the model, bank settings, a scratch write and erasure before scoring.

**Capture** counts literal values, not semantic equivalents. **Hit@k** counts positive questions with a literal match among the first *k* returned results. A blinded MiniMax M3 judge separately checked whether the results contained the answer. The 30 positive questions included 12 Thai questions and six cross-language questions. The judge checked six unanswerable controls separately. Returning a nearest neighbor does not count as a false positive by itself.

### September correction: a dry run was not a write

The extraction preview forced the corpus language. The actual write supplied no language. Flash-Next on vLLM produced 36/40 Thai-script facts from Thai documents in preview but stored **0/42** in Thai. DeepSeek V4 Flash stored 40/40 in Thai. The preview captured 89/96 and 94/96 values respectively. Those counts do not describe the stored data.

| September bank | Hit@1 | @3 | @5 | @10 | @20 | All returned | Judge |
|---|---:|---:|---:|---:|---:|---:|---:|
| DeepSeek V4 Flash | 4 | 11 | 15 | 18 | 19 | 19 | 15/30 |
| Flash-Next W4A16 | 0 | 5 | 9 | 16 | 18 | 24 | 10/29 |

Only 29 local judge verdicts were available. Both banks had zero false positives on six controls. Median retrieval took 147 ms for each. The top-five difference had an unadjusted exact McNemar p-value of 0.031 across seven tested cutoffs. Five of six DeepSeek-only wins at five came from facts the local bank already held. The order reversed across all returned results.

Both banks scored 1/8 at five on the Thai subset in the ranking analysis. The DeepSeek bank held all eight target facts. The local preview also classified only 0.6% of facts as experiences, against 46.5% for DeepSeek. A separate sweep of instructions, mission and extraction modes yielded 0% experiences throughout. That difference does not by itself prove a retrieval defect without a type filter.

### October: measure the stored facts

The table separates repeated DeepSeek V4 controls by session. Thai script counts only facts from Thai documents. Time covers actual writes for all 24 documents, not previews. Hit and judge columns count successes out of 30.

| Session and model | Values /96 | Thai values /24 | Thai script | Write, s | Hit@5 | Judge |
|---|---:|---:|---:|---:|---:|---:|
| Oct 12 · DeepSeek V4 Flash | 93 | 23 | 43/43 | 733 | 13 | 13 |
| Oct 12 · Flash-Next, Strata | 82 | 12 | 0/42 | 316 | 14 | 15 |
| Oct 13 · DeepSeek V4 Flash | 94 | 23 | 39/39 | 910 | 14 | 14 |
| Oct 13 · DeepSeek V4.1 Flash | 94 | 23 | 44/44 | 889 | 13 | 13 |
| Oct 13 · Flash-Next + language instruction | 93 | 23 | 40/40 | 236 | 11 | 11 |
| Claude comparison · DeepSeek V4 Flash | 94 | 23 | 41/41 | 595 | 15 | 15 |
| Claude Haiku 5.5 | 92 | 22 | 38/38 | 335 | 12 | 12 |
| Claude Sonnet 5.5 | 94 | 23 | 36/36 | 349 | 18 | 18 |
| Claude Opus 5.5 | 94 | 23 | 36/36 | 400 | 14 | 14 |

All October runs had zero false positives on six controls. The three V4 controls varied by two judged answers. Sonnet versus its V4 control gave six versus three discordant wins (exact McNemar p = 0.51). Sonnet led 22 to 16 at ten, but p = 0.031 did not survive correction for seven cutoffs and four comparisons.

The Claude extraction pilot rejected explicit temperature settings. Removing temperature alone left forced tool selection failures for Sonnet and Opus and one double-encoded Haiku result. The scored runs used Anthropic's OpenAI-compatible interface without temperature.

**Language controls.** The October 12 Flash-Next preview kept 32/46 Thai facts in Thai and captured 88/96 values. The stored result above was worse. A separate replay varied one setting across six Thai documents, with two repetitions for Flash-Next.

| Replay variant | Thai script | Thai values | Median, s |
|---|---:|---:|---:|
| Baseline, thinking off | 21/85 | 33/48 | 10.5 |
| Thinking on | 76/76 | 43/44 | 112.5 |
| JSON object without strict schema | 14/81 | 29/48 | 17.9 |
| Repeat language rule at end of system message | 20/81 | 30/48 | 23.1 |
| Thai instruction in document context | 88/88 | 43/44 | 22.3 |
| English instruction naming Thai in context | 82/88 | 41/48 | 10.3 |
| DeepSeek V4 control, one pass | 42/42 | 23/24 | 36.4 |

The 44-value denominators cover fewer completed cases. One thinking-enabled request timed out. A separate forced-Thai preview produced 45/45 Thai facts but also forced the language on mixed material.

The bank-level `retain_mission` instruction preserved Thai without switching English documents to Thai (0/103). Flash-Next still classified all stored facts as world facts. The judge difference against plain Flash-Next was not significant (p = 0.34). Neither the language probe nor this small retrieval set establishes a general model ranking.

## Live audit, 2026-12-18

A separate 55-question audit used a live bank, its usual filters, a medium retrieval budget and a 1,024-token limit. The figures are cumulative matches under the original reference matcher, not assistant answer grades.

| First matching result | Questions /55 |
|---|---:|
| Rank 1 | 33 |
| Ranks 1–3 | 43 |
| Ranks 1–5 | 46 |
| Anywhere returned | 50 |

Median retrieval took 1.93 s and the maximum was 3.89 s. Review found two missed paraphrases and a stored answer excluded by missing metadata. One query returned a conflicting result before a match. The table retains the original scores.

In a 24-hour sample, all 68 extraction calls returned nonempty arrays. This does not establish factual accuracy. Of 76 consolidation calls, 74 succeeded. Two failures on the same input lacked the required `deletes` field. A later attempt outside the sample timed out. Splitting eight facts into two groups of four preceded two successful calls. These are call counts, not counts of lost facts.

Hindsight 1.3.1 supports a separate consolidation model through `HINDSIGHT_API_CONSOLIDATION_LLM_MODEL`. The setting also covers consolidation deduplication and applies across banks in the instance. It defaults to the shared model. The comparison below isolated the model step rather than changing a live instance.

## Flash-Next versus Haiku, 2026-12-18

The primary set comprised 12 batches of eight invented facts: 40 Thai and 56 English. Both models received the original Hindsight 1.3.1 field order, schema, system text and UTC input format. Requests ran sequentially with an 8,192-token output limit.

Flash-Next UD-IQ4_XS used Strata, temperature zero and thinking off. Haiku 5.5 used [native structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) and its own sampler. The comparison covers these configurations, not just weights. Shared traffic affected timing.

### Decision scoring

1. Check schema and completeness. Missing or repeated fact identifiers and failed requests cannot shrink the denominator.
2. Compare each action, target and required terms with the reference. Cases include new facts, transient information, repeats, changes, older information and endings across related observations.
3. Check obsolete values lexically. A historical mention can trigger a failure even when the model identifies the current value correctly.
4. Count decisions with missing subjects, missing closest observations, inaccurate quotations or inconsistent fields separately from action errors.
5. Credit only the planted duplicate merges. Count other deletions as unsafe. A perfect batch must pass all checks, including evidence and merges.

| Primary set | Flash-Next | Haiku 5.5 |
|---|---:|---:|
| Complete, valid batches | 12/12 | 12/12 |
| Correct fact decisions | 89/96 | 96/96 |
| Decisions with evidence defects | 5 | 9 |
| Duplicate pairs merged | 2/2 | 0/2 |
| Unsafe deletions | 0 | 0 |
| Perfect batches | 6/12 | 4/12 |
| Median response, s | 29.25 | 13.94 |

Hindsight's `to_actions` converted all 24 responses in memory. Both models preserved all eight newer values and proposed 59 updates and nine skips each. Flash-Next proposed 29 creations versus 24 for Haiku. Five extra creations repeated changes or endings. Flash-Next twice used the prior observation's language instead of the incoming language. This did not test the later deduplication worker or actual database mutations.

### Stress repeats and corrections

Four batches covering Thai, state changes, stale information with distractors and duplicates ran three times **including the primary pass**. These are 32 distinct facts, not another 96 independent cases.

| Stress totals | Flash-Next | Haiku 5.5 |
|---|---:|---:|
| Complete, valid batches | 12/12 | 12/12 |
| Correct decisions | 93/96 | 96/96 |
| Evidence defects | 8 | 9 |
| Merges | 6/6 | 0/6 |
| Unsafe deletions | 0 | 0 |
| Perfect batches | 6/12 | 2/12 |
| Median response, s | 27.73 | 13.79 |

Flash-Next added an extra removal record in each repetition. Haiku missed both pairs every time.

- Excluded pilots reconstructed the schema from JSONB, which reordered fields and lost annotations. Haiku returned only 1/8 and 2/8 decisions. Restoring the original schema restored coverage. Both models reran after corrections to two date markers.
- Two of 14 separate shared-service controls timed out at 190 s during competing retries. The primary local results use direct requests only. Transport failures do not establish model errors.
- Rescoring accepted a valid Thai paraphrase. A positive creation flag with an empty list counts as a field defect, not a write. Flash-Next rose from 87 to 89 correct decisions without regenerating answers. Both models still missed the all-checks criterion.

## Muse and Nano: synthetic replay, 2026-12-20

The first four-RTX-3090 comparison used identical source requests, low effort, up to four callers and an 8,192-token cap. Extraction used the 24 documents with the Hindsight 1.3.1 schema and language instruction. Consolidation used the same 12 batches as above. The two 96-item denominators measure different things.

Muse Glimmer 1.5 30B used Q4_K_M on llama.cpp b13523 without a draft model. Mistral 5 Nano Compact used four independent [Strata 0.2.35](https://github.com/Niko1221/Strata/releases/tag/v0.2.35) workers. Official [Nano](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview) used MXFP4 on vLLM with four-way tensor parallelism (TP4).

| Model | Values /96 | Thai script | Extraction median / p95, s | Consolidation median / p95, s |
|---|---:|---:|---:|---:|
| Muse Q4_K_M | 95 | 44/44 | 60.0 / 75.6 | 63.2 / 101.2 |
| Nano Compact | 95 | 39/39 | 42.7 / 82.6 | 82.2 / 97.6 |
| Nano MXFP4 | 94 | 34/34 | 33.4 / 54.8 | 33.7 / 56.4 |

All three returned 24 valid extractions. All normalized a hyphen to a space. Official Nano also expanded a Thai unit abbreviation. Review confirmed the underlying values. Each model passed all 12 consolidation batches with 96/96 decisions, both merges, no evidence defects and no unsafe deletions. The same scorer reproduced the earlier 89 and 96 decisions for Flash-Next and Haiku.

### Muse on vLLM: schema delivery mattered

A separate TP4 trial used official Muse NVFP4 weights without DFlash-2 and the loader from [vLLM PR 75696](https://github.com/vllm-project/vllm/pull/75696). The test used four callers and low effort.

| Schema delivery | Valid extraction | Valid consolidation |
|---|---:|---:|
| Standard `response_format` only | 0/24 | 11/12 |
| Also forward through `chat_template_kwargs.response_format` | 24/24 | 12/12 |

Sixteen failed extractions returned arrays instead of objects. Eight violated required or extra field constraints. Template forwarding added 952 input tokens in each of four pilot cases. The second run preserved 95/96 literals and 44/44 Thai-script facts. It passed all consolidation checks. Median and p95 were 21.57/28.55 s for extraction and 56.53/77.19 s for consolidation. This demonstrates the need for independent validation, not proof of grammar enforcement.

### Thai, tools and small agent screens

The Thai screen used 15 prompts across six seeds. It detected Chinese characters, not meaning or fluency. The tool screen repeated 15 synthetic cases three times. A separate coding screen used three in-memory read/edit/test tasks with eight calls at most per task. The 22 hidden checks are assertions, not 22 independent tasks.

| Configuration | Answers with Chinese characters | Tool passes | Hidden checks |
|---|---:|---:|---:|
| Official Nano, earlier standalone screen | 0/90 | 45/45 | Not run |
| Muse Q4_K_M | 4/90 | 45/45 | 22/22 |
| Nano Compact | 0/90 | 45/45 | 22/22 |
| Official Nano, first replay | Not repeated | Not repeated | 22/22 |
| Muse NVFP4, vLLM | 1/90 | 45/45 | 22/22 |

Compact and Muse on vLLM also passed named and required function selection. The named Muse call was valid despite a `stop` finish reason. A separate single-card native Muse vector build passed 45/45 tool trials and 22/22 coding checks but rejected strict `response_format` with HTTP 400. Flash-Next passed a separate 15/15 hard tool screen and 8/8 short checks. The screens do not establish broader agent reliability.

## Nano follow-up, 2026-12-21

The same 36 synthetic requests compared [Mistral vLLM](https://github.com/mistral/Mistral5-NemoChonk-Preview) with host prefix caching and two native TP4 configurations. The native pair shared weights. One applied a runtime vector at scale 0.7 on 28/40 blocks. vLLM used four callers and structured output. Native runs sent the schema in the prompt, validated independently and ran serially. Do not compare these latencies as equal-load measurements.

| Configuration | Valid extracts | Values /96 | Decisions /96 | Perfect batches | Median extract / consolidate, s |
|---|---:|---:|---:|---:|---:|
| vLLM + host cache | 24/24 | 94 | 94 | 11/12 | 34.83 / 44.81 |
| Native stock | 24/24 | 94 | 94 | 11/12 | 17.53 / 23.23 |
| Native vector | 23/24 | 91 | 96 | 12/12 | 25.54 / 28.36 |

The vector run exhausted 8,192 tokens on one English document. All configurations parsed all 12 consolidation batches, merged both pairs and avoided unsafe deletions and evidence failures.

The strict grader penalized two historical mentions in mixed-language updates despite correct current values. Replaying that batch scored 8/8 from GPU cache, 6/8 from host memory and 8/8 after a fresh read. Wording varied. The stock native output also mentioned old values. The table retains the strict scores. This does not establish a cache defect.

Each configuration passed 45/45 tool trials and 22/22 hidden checks. vLLM used streamed and nonstreamed calls across three greedy passes. Native tests used nonstreaming calls with one greedy pass and two sampled seeds. Equal counts do not establish equivalent API support.
