# Temperature 0.9 sensitivity study · QualityBench v0.4.0

24–25 December 2026 · Paid evaluation context. Tencent provided evaluation access. These are measurements of two named API routes. No weight revision was returned, so these results cannot establish which public checkpoints were served or whether an alias changed.

**Baseline** `hy4-flash` · **Candidate** `hy4-flash-dev-1215` · **Partial coverage, 3,994 of 3,997 pairs.** Seven suites completed. Three baseline LiveCodeBench prompts repeatedly failed. The candidate returned all 3,997 answers. Every between-route paired interval at 0.9 includes zero. Intervals and p values are unadjusted for multiple comparisons.

This is a sampling experiment outside the standard greedy protocol. At the final HTTPS request boundary, the adapter replaced only temperature and top_p with 0.9 and 1.0 after the same high-thinking translation as in the [greedy run](../qualitybench/). A check on each serialized request verified the two fields and equality of all other payload fields before transmission. The original harness requested temperature zero with top_p absent or 0.95. The observed model fields matched both requested routes. No provider-side sampling implementation can be verified from the response.

## Quality

Delta is candidate minus baseline in percentage points. Wins and losses count items where just one route was correct.

| Task | Baseline | Candidate | Delta | Paired 95% CI | Wins / losses | Exact McNemar p |
|---|---:|---:|---:|---:|---:|---:|
| BFCL | 341/400 (85.25%) | 332/400 (83.00%) | -2.25 | -5.75 to +1.25 | 20 / 29 | 0.2529 |
| IFEval strict | 516/541 (95.38%) | 513/541 (94.82%) | -0.55 | -2.03 to +0.92 | 7 / 10 | 0.6291 |
| GSM8K | 1257/1319 (95.30%) | 1250/1319 (94.77%) | -0.53 | -1.44 to +0.38 | 16 / 23 | 0.3368 |
| MMLU-Pro | 852/1000 (85.20%) | 861/1000 (86.10%) | +0.90 | -0.30 to +2.20 | 25 / 16 | 0.2110 |
| Needle | 20/20 (100.00%) | 20/20 (100.00%) | +0.00 | +0.00 to +0.00 | 0 / 0 | 1.0000 |
| HumanEval+ | 157/164 (95.73%) | 157/164 (95.73%) | +0.00 | -1.83 to +1.83 | 1 / 1 | 1.0000 |
| MBPP+ | 299/378 (79.10%) | 309/378 (81.75%) | +2.65 | +0.00 to +5.29 | 19 / 9 | 0.0872 |
| LiveCodeBench v6 (partial) | 132/172 (76.74%) | 130/172 (75.58%) | -1.16 | -6.40 to +4.07 | 10 / 12 | 0.8318 |

Six complete scored tasks match upstream compare exactly. LiveCodeBench uses only the 172 shared items. Needle is a separate retrieval diagnostic. The same paired function was applied by length and depth. Its all-correct sample gives a zero-width bootstrap interval, with only 20 observations. Wilson intervals for each score are in [scores.json](scores.json). Bootstrap uses 10,000 paired resamples with seed 608. GSM8K uses the upstream QualityBench grader. The stock lm-eval extraction scored 1,159/1,319 and 1,139/1,319 respectively.

## Request performance

Each cell lists baseline then candidate. Timing includes all successful nonwarmup calls (3,994 baseline and 3,997 candidate), including three unmatched candidate calls. Failed attempts and local replays are excluded. Output tokens include thinking. The rate divides output tokens by summed client request seconds, including network and generation time. Nonstreaming requests provide neither raw decode speed nor time to first token. Latency uses the median and nearest-rank p95.

| Task | Median s | p95 s | Output tok/s | Input tokens | Output tokens | Implied USD |
|---|---:|---:|---:|---:|---:|---:|
| BFCL | 2.45 / 2.08 | 7.13 / 6.75 | 124.0 / 152.2 | 179,371 / 179,371 | 159,421 / 168,638 | 0.0573 / 0.0507 |
| IFEval strict | 18.83 / 14.23 | 59.14 / 49.90 | 160.8 / 201.1 | 36,368 / 36,368 | 2,035,515 / 2,077,208 | 0.5745 / 0.5862 |
| GSM8K | 3.14 / 2.64 | 13.44 / 12.02 | 138.0 / 176.9 | 111,162 / 111,162 | 879,866 / 940,342 | 0.2550 / 0.2720 |
| MMLU-Pro | 12.30 / 9.21 | 87.12 / 66.12 | 136.0 / 193.7 | 251,117 / 251,117 | 3,376,407 / 3,572,208 | 0.9662 / 1.0144 |
| Needle | 8.35 / 4.71 | 12.39 / 5.76 | 29.5 / 59.2 | 1,635,539 / 1,635,539 | 5,153 / 5,327 | 0.1159 / 0.0066 |
| HumanEval+ | 10.29 / 7.34 | 48.32 / 27.85 | 138.8 / 202.9 | 30,296 / 30,296 | 385,420 / 387,543 | 0.1104 / 0.1106 |
| MBPP+ | 9.09 / 7.60 | 41.87 / 34.02 | 156.2 / 204.2 | 37,998 / 37,998 | 851,927 / 896,829 | 0.2421 / 0.2547 |
| LiveCodeBench v6 (partial) | 44.51 / 34.98 | 240.71 / 181.68 | 145.6 / 189.4 | 101,531 / 103,620 | 1,916,381 / 1,958,627 | 0.5455 / 0.5521 |
| All successful nonwarmups | 6.81 / 5.39 | 64.87 / 49.89 | 144.1 / 192.7 | 2,383,382 / 2,385,471 | 9,610,090 / 10,006,722 | 2.8670 / 2.8473 |

The observed cost including warmups is $5.7146. Actual evaluation billing and usage on failed attempts are unknown. At [public rates](https://indonesia.tencentcloud.com/document/product/1300/78937) per million tokens we applied $0.07 to uncached input, $0.003 to explicitly reported cache hits and $0.281 to output. The candidate reported 1,963,776 cached input tokens across 976 calls versus just 3,968 across 15 for the baseline. This difference affects cost and may affect timing. We treat missing cache data as uncached.

## Change from the earlier greedy run

Each entry is the change at 0.9 minus 0.0 in percentage points with a paired 95% bootstrap interval. The same 172 shared LiveCodeBench IDs are used in all four cells. [Detailed comparisons](temperature_changes.json) include discordant counts and exact p values.

| Task | Baseline change [95% CI] | Candidate change [95% CI] |
|---|---:|---:|
| BFCL | +1.75 [-1.75, +5.25] | -1.00 [-4.25, +2.25] |
| IFEval strict | +17.19 [+13.86, +20.52] | +20.70 [+17.19, +24.40] |
| GSM8K | -0.30 [-1.21, +0.61] | -0.91 [-1.90, +0.08] |
| MMLU-Pro | -0.20 [-1.70, +1.20] | +1.10 [-0.20, +2.40] |
| Needle | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| HumanEval+ | +7.32 [+3.05, +11.59] | +7.32 [+3.66, +11.59] |
| MBPP+ | +3.44 [+0.26, +6.61] | +5.29 [+2.38, +8.20] |
| LiveCodeBench v6 (partial) | +1.74 [-4.07, +7.56] | +5.23 [+0.00, +10.47] |

IFEval had the largest increase. Neither route reached the token cap on that task at 0.9, compared with 104 baseline and 123 candidate cap stops at 0.0. Across all successful nonwarmup tasks there were 26 and 23 length stops respectively at 0.9. These are single draws at different times. Changes can reflect sampling variation, service conditions or route changes. They do not establish a causal temperature effect or seed-level reproducibility.

## Coverage and recovery

- Both workers began at 21:08 UTC on December 24 with concurrency eight per route where supported, separate ports and fresh private checkpoints. Needle runs serially. Worker requests used shared error backoff. Docker invocations were serialized for disk space. Generation and scoring ended around 00:52 UTC on December 25.
- 8,067 recorded upstream attempts included 7,991 successful item responses, 16 live warmups and 60 errors. All 8,007 successes reported input, output and reasoning tokens. The baseline recorded 26 HTTP 500s, 10 HTTP 503s and 22 local 499 disconnects. The candidate recorded two HTTP 503s. Three baseline warmups replayed locally with zero additional calls. No prior greedy response was used. A repeated prompt flag can also reflect distinct benchmark items.
- Baseline LiveCodeBench resumed after 94, 158 and 172 saved answers. The last cycle recovered none. Three unanswered IDs (abc396_g, arc191_d and arc196_c) accounted for 33 failed attempts across the cycles. Their [candidate-only outcomes](unpaired.json) bring the full candidate result to 131/175. The pinned Docker scorer used upstream padding for missing problems and discarded those rows before comparison. Missing responses do not count as incorrect. The incomplete slice may be biased toward shorter responses.
- [Item flags](items.csv), [paired scores](scores.json), [sanitized request telemetry](requests.csv) and [usage and timing](metrics.json) exclude private text and credentials. Request order is grouped by worker. Use started_utc for chronology. original_session and prior_lost are reserved fields set to zero. The nonwarmup_retained_usage section gives successful nonwarmup measurements. Counters outside it include observed warmup usage.
- [Pinned benchmark](https://github.com/launch80/QualityBench/tree/2f4f3379ed9a452d9cb313b85fa6700b010c3dc7), non-quick, 32,768 completion cap, reasoning_effort high. The adapter uses https://eval.hunyuan.tencent.com/openapi/v2/data/chat/completions. Task prompts, seeds (1234 on lm-eval and otherwise absent), item selection and grading were preserved. Message digest and seed sets matched the previous run per route and task including failed attempts. Both public tokenizer files and configs had matching SHA-256 hashes. We used the shared Hy4.1-flash tokenizer without downloading weights. Teacher-forced logprobs require an undocumented completions feature and were omitted.
- Code scoring used unprivileged Docker with networking disabled. The LiveCodeBench build used the host CA bundle and readable source permissions. BFCL used CPU PyTorch 2.15.0 with CUDA dependencies omitted. Both pinned environments included socksio 1.0.0 and lm-eval used NLTK punkt_tab.

## Reproduce

From a checkout retaining the sibling qualitybench directory, clone the pinned QualityBench revision as shown in [setup.sh](setup.sh) and run `python3 verify.py` here for offline verification. The script checks paired scores, within-route changes, token counts, pricing, timing and sampling fields.

For a new live experiment use Linux with Python 3.12, NumPy, uv, Git and Docker. Run `bash setup.sh` in a fresh directory with these scripts and enough disk for container layers. Set up trusted certificates as required by your network. Supply tokenizer assets in `tokenizers/Hy4.1-flash/`. [run.py](run.py) checks both hashes. Use authorized HY_API_KEY process environments in two terminals. New requests may incur charges.

```sh
python3 run.py hy4-flash
python3 run.py hy4-flash-dev-1215
```

Keep private-run-temp09 local. These scripts cover a fresh run. The incomplete LiveCodeBench recovery and local disk guards were specific to this execution.
