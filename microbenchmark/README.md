# Hy4 flash vs Hy4.1 flash on microBenchmark Extreme

Hy4.1 flash minus Hy4 flash was **-9.6 percentage points** across 52 paired tasks. Hy4.1 flash alone passed 3, Hy4 flash alone passed 8, and 41 outcomes tied. The two-sided exact McNemar p-value is 0.227. The sample includes related variants and a single draw per item, so this paired test is descriptive and may overstate precision.

Hy4.1 flash delivered 18.4% more effective output tokens per second and used 1.6% more output tokens. The creative category accounts for 11.11 points of the 17.59-point macro score gap because its two tasks carry the same combined weight as all ten coding tasks.

## All items

| Metric | Hy4 flash | Hy4.1 flash |
|---|---:|---:|
| All-item task accuracy | 48/52 (92.3%) | 43/52 (82.7%) |
| Items with output cutoff | 0 | 0 |
| Overall Score (category macro, /100) | 90.83 | 73.24 |
| Completed API calls | 68 | 68 |
| HTTP retries | 0 | 0 |
| Input tokens | 130535 | 129858 |
| Output tokens | 958149 | 973455 |
| Reasoning tokens within output | 937067 (67/68 calls) | 951543 (65/68 calls) |
| Reported cache hits (tokens) | 13824 | 12032 |
| Implied USD | $0.27745 | $0.28182 |
| Sum of call durations (s) | 5021.37 | 4307.8 |
| Mean call latency (s) | 73.84 | 63.35 |
| Median call latency (s) | 36.25 | 35.93 |
| Median time to first nonempty delta (s) | 1.3 | 1.17 |
| Effective output tokens/s | 190.81 | 225.98 |

Task accuracy weights all items equally. Overall Score averages the nine category accuracies with equal weight. A cutoff counts as a failure.

| Metric | Hy4 flash | Hy4.1 flash |
|---|---:|---:|
| agentic_tools | 8/8 (100.0%) | 7/8 (87.5%) |
| coding_exec | 8/10 (80.0%) | 8/10 (80.0%) |
| creative | 2/2 (100.0%) | 0/2 (0.0%) |
| grounding | 7/8 (87.5%) | 8/8 (100.0%) |
| math_science | 6/6 (100.0%) | 6/6 (100.0%) |
| multilingual | 1/2 (50.0%) | 1/2 (50.0%) |
| multimodal | 4/4 (100.0%) | 3/4 (75.0%) |
| reasoning | 6/6 (100.0%) | 5/6 (83.3%) |
| safety | 6/6 (100.0%) | 5/6 (83.3%) |

## Matched completions

After excluding any pair with a cutoff, 52 pairs remain. Hy4 flash scored 48/52 (92.3%) and Hy4.1 flash scored 43/52 (82.7%).

## Method

Run date 2026-12-24 UTC. Both models completed the entire suite. The four coding misses across the two arms included one oversized answer, one blocked Python attribute and two SQL failures under the upstream grader.

- [microBenchmark at 9463b67](https://github.com/Code000-211/microBenchmark/tree/9463b672f3bd11eef49993cbacad784bb404f630). Python 3.12.14. Generate with `python -m microbenchmark generate extreme extreme.jsonl --seed 42`. Manifest SHA-256 `bc8f9cf525c9dae39a6c396eaaedad564a20291ced959b719a414257f0adac1c`.
- Requested Hy4 flash `hy4-flash` and Hy4.1 flash `hy4-flash-dev-1215`. Returned IDs respectively hy4-flash and hy4-flash-dev-1215. These are API labels. Underlying weight revisions and server-side seed handling are unverified.
- Tencent evaluation API, streaming chat, high reasoning effort, temperature 1.0, 131072 max tokens per call. Single sampling seed 42 with upstream per-turn derivation, versus five seeds in the default runner. One worker per model for the first eight pairs, then up to two per model. Includes four image items and simulated tool interactions. Upstream rollout and graders with additional syscall isolation for executable answers.
- Client timing spans sending a successful request through stream completion, including network, queueing and reasoning. Excludes retries, backoff and grading. First delta can contain reasoning, text or a tool call. Effective throughput divides reported completion tokens by summed successful request time. It does not isolate server decode speed. Different numbers of turns and shared server load affect comparisons.
- Costs use supplied USD rates per million tokens of 0.07 input, 0.003 explicitly cached input and 0.281 output. Unreported hits receive no discount. Actual evaluation billing is unknown.
- [Per-item data](results.jsonl) includes item IDs, correctness and per-turn measurements. No prompts, answers or reasoning text are included.
