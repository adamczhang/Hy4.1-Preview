# QualityBench v0.4.0 · Tencent evaluation API

24 December 2026 · Paid evaluation context. Tencent provided evaluation access. These are measurements of two named API routes. No weight revision was returned, so these results cannot establish which public checkpoints were served or whether an alias changed.

**Baseline** `hy4-flash` · **Candidate** `hy4-flash-dev-1215` · 3,997 matched items per route. The candidate answered faster and used more output tokens. IFEval was the only task whose paired 95% interval excluded zero. It also failed QualityBench’s default T5 rule. The intervals and p values are per task, without correction for multiple comparisons.

## Quality

Delta is candidate minus baseline in percentage points. Wins and losses count items where just one route was correct.

| Task | Baseline | Candidate | Delta | Paired 95% CI | Wins / losses | Exact McNemar p |
|---|---:|---:|---:|---:|---:|---:|
| BFCL | 334/400 (83.50%) | 336/400 (84.00%) | +0.50 | -2.75 to +3.75 | 23 / 21 | 0.8804 |
| IFEval strict | 423/541 (78.19%) | 401/541 (74.12%) | -4.07 | -7.21 to -0.92 | 27 / 49 | 0.0154 |
| GSM8K | 1261/1319 (95.60%) | 1262/1319 (95.68%) | +0.08 | -0.83 to +0.99 | 18 / 17 | 1.0000 |
| MMLU-Pro | 854/1000 (85.40%) | 850/1000 (85.00%) | -0.40 | -1.70 to +0.90 | 20 / 24 | 0.6516 |
| Needle | 20/20 (100.00%) | 20/20 (100.00%) | +0.00 | +0.00 to +0.00 | 0 / 0 | 1.0000 |
| HumanEval+ | 145/164 (88.41%) | 145/164 (88.41%) | +0.00 | -4.27 to +4.27 | 7 / 7 | 1.0000 |
| MBPP+ | 286/378 (75.66%) | 289/378 (76.46%) | +0.79 | -2.38 to +3.97 | 22 / 19 | 0.7552 |
| LiveCodeBench v6 | 129/175 (73.71%) | 121/175 (69.14%) | -4.57 | -10.29 to +1.14 | 10 / 18 | 0.1849 |

The seven scored tasks match the upstream compare output exactly. Needle is a separate retrieval diagnostic. The same paired function was applied by length and depth. Its all-correct sample gives a zero-width bootstrap interval, with only 20 observations. Wilson intervals for each score are in [scores.json](scores.json). Bootstrap uses 10,000 paired resamples with seed 608. GSM8K uses the upstream QualityBench grader. The stock lm-eval extraction scored 1,161/1,319 on both routes.

## Request performance

Each cell lists baseline then candidate. The matched set excludes warmups, superseded responses, failed attempts and local replays. Output tokens include thinking. The rate divides output tokens by summed client request seconds, including network and generation time. Nonstreaming requests provide neither raw decode speed nor time to first token. Latency uses the median and nearest-rank p95.

| Task | Median s | p95 s | Output tok/s | Input tokens | Output tokens | Implied USD |
|---|---:|---:|---:|---:|---:|---:|
| BFCL | 2.93 / 2.40 | 7.21 / 6.57 | 97.7 / 148.6 | 179,371 / 179,371 | 139,905 / 194,411 | 0.0518 / 0.0672 |
| IFEval strict | 22.39 / 17.05 | 126.82 / 87.48 | 227.0 / 332.1 | 36,368 / 36,368 | 4,979,499 / 5,461,314 | 1.4018 / 1.5372 |
| GSM8K | 3.29 / 2.59 | 12.84 / 10.45 | 133.7 / 178.5 | 111,162 / 111,162 | 839,874 / 898,061 | 0.2438 / 0.2601 |
| MMLU-Pro | 10.59 / 8.16 | 72.08 / 56.26 | 157.4 / 201.5 | 251,117 / 250,975 | 3,234,410 / 3,204,994 | 0.9264 / 0.9182 |
| Needle | 8.98 / 7.47 | 18.81 / 8.66 | 22.3 / 35.9 | 1,635,539 / 1,635,539 | 4,655 / 4,606 | 0.1158 / 0.1114 |
| HumanEval+ | 8.75 / 7.69 | 93.50 / 67.06 | 223.3 / 287.0 | 30,296 / 30,296 | 690,159 / 689,861 | 0.1961 / 0.1960 |
| MBPP+ | 8.68 / 7.81 | 84.34 / 72.42 | 208.8 / 281.7 | 37,998 / 37,998 | 1,419,224 / 1,590,265 | 0.4015 / 0.4495 |
| LiveCodeBench v6 | 37.58 / 30.88 | 228.88 / 170.24 | 158.3 / 210.0 | 103,620 / 103,620 | 1,906,538 / 1,976,351 | 0.5430 / 0.5626 |
| All requests in matched set | 6.45 / 5.27 | 91.99 / 69.13 | 182.7 / 249.1 | 2,385,471 / 2,385,329 | 13,214,264 / 14,019,863 | 3.8801 / 4.1022 |

These estimates apply [Tencent’s public rates](https://indonesia.tencentcloud.com/document/product/1300/78937) to both routes at $0.07 per million uncached input tokens, $0.003 for explicit cache hits and $0.281 for output. Unreported cache hits are priced as uncached. They were explicitly reported on only four requests per route. Actual evaluation billing is unknown. The matched estimate totals $7.9823. Including every reported usage record raises it to $8.0359 ($3.8818 baseline, $4.1542 candidate). Unobserved usage from disconnected or interrupted calls is unknown.

## Method and recovery

- [Launch80 QualityBench v0.4.0](https://github.com/launch80/QualityBench/tree/2f4f3379ed9a452d9cb313b85fa6700b010c3dc7), full non-quick tasks, pinned harnesses, high thinking, temperature zero, 32,768 completion token limit. The local adapter maps the OpenAI-compatible chat route to `https://eval.hunyuan.tencent.com/openapi/v2/data/chat/completions` and translates thinking to `reasoning_effort=high`. Seed 1234 was supplied for lm-eval tasks and omitted elsewhere. Response model fields matched the requested IDs. The message digest multisets matched across routes for every task.
- Shared Hy4.1-flash tokenizer. Both public tokenizer JSON files and their respective configs matched byte for byte by SHA-256. No weights were used locally. Teacher-forced logprobs (592 windows) require a completions route with prompt logprobs, undocumented for this evaluation endpoint. No KLD, perplexity or top-1 agreement claim is possible.
- Eight concurrent requests per worker where supported. BFCL ran sequentially by route. A second worker began during candidate IFEval at 17:59 UTC. Remaining tasks ran independently, up to 16 concurrent requests combined. Needle sends requests serially. Tests ran from around 17:19 to 20:59 UTC. Timing includes different service loads and two client environments for the recovered baseline BFCL run.
- Both harnesses added socksio 1.0.0. The first two BFCL setup failures preceded scoring. Recovery retained 128 baseline BFCL item records. Candidate IFEval lost 16 early answers and regenerated them. After installing NLTK punkt_tab the scorer replayed all 541 answers and one warmup offline. Five other warmups replayed from private exact-payload checkpoints. No replay adds an API attempt or a scored item.
- Code scoring ran unprivileged in Docker with networking disabled. LiveCodeBench used the host CA bundle and readable package permissions in its image. Temporary scheduling guards delegated baseline stages and avoided competing container starts. Docker disk exhaustion delayed candidate code scoring. HumanEval+ reused its 164 generated answers. Baseline LiveCodeBench resumed from 103 saved answers after repeated disconnects. No scoring rules changed.
- The 8,056 recorded live attempts include 7,994 retained successes, 19 warmups, 16 superseded successes and 27 baseline errors. Errors comprise 20 HTTP 500s, six local 499 disconnects and one local 502 with usage during checkpoint storage failure. The 502 usage counts toward observed cost. 8,030 attempts reported token counts. Repeated prompts can be distinct benchmark items. A repeat flag alone does not identify a retry. One candidate MMLU-Pro response reported content filtering and zero tokens, accounting for the 142-token input difference. Length stops in the matched samples totaled 171 baseline and 190 candidate.
- [items.csv](items.csv) provides paired correctness flags. [requests.csv](requests.csv) provides sanitized telemetry, with worker-local ordering concatenated and UTC start times for chronology. `original_session` marks the first 149 records. `prior_lost` marks the 16 superseded responses. [metrics.json](metrics.json) gives all observed usage and the separate matched set in `nonwarmup_retained_usage`. Raw reasoning, generated answers, prompts, access credentials and personal correspondence are excluded.

## Reproduction

For offline verification, clone the pinned benchmark as shown in [setup.sh](setup.sh) into this directory and run `python3 verify.py`. No API is needed. For an independent live run, use Linux with Python 3.12, NumPy, uv, Git, Docker and sufficient disk for container layers. Run `bash setup.sh` from a fresh checkout. Supply only tokenizer assets in `tokenizers/Hy4.1-flash/`. The runner checks the two hashes. On a managed network the image may need the local trusted CA and read permissions on the copied source. Use a private environment with an authorized HY_API_KEY and run these commands in two terminals. New API requests may incur charges.

```sh
python3 run.py hy4-flash
python3 run.py hy4-flash-dev-1215
```

The supplied runner consolidates the two workers for a fresh run. It omits the interruption-specific orchestration. Keep private-run local. To compare, run the following from this directory.

```sh
PYTHONPATH=qb-hy41 python3 -m qualitybench compare private-run/results/hy4-flash.json private-run/results/hy4-flash-dev-1215.json --out private-run/compare.json
```
