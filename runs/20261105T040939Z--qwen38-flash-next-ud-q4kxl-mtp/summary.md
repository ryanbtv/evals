# unsloth/Qwen3.8-Flash-Next-GGUF:UD-Q4_K_XL — 20261105T040939Z--qwen38-flash-next-ud-q4kxl-mtp

> **Note:** Depth 65536 was re-run on 2026-11-05T17:36:47+00:00 with `--rerun-perf-depth` (rerun-20261105T163602Z/) and merged here. It replaces depth(s) [65536]; their raw data is kept under superseded/.

> **Note:** Depth 259840 was re-run on 2026-11-05T22:23:25+00:00 with `--rerun-perf-depth` (rerun-20261105T173649Z/) and merged here. It replaces depth(s) [259840]; their raw data is kept under superseded/.

- Recipe: `qwen38-flash-next-ud-q4kxl-mtp.yml`
- Container: `dgx-stacks/llama-cpp-qwen4exp-mtp:6fcaa16f4b36`
- sparkrun: 0.4.1; harness commit: 291f18a9b507218342077c38169c1d68de70466c-dirty

## Phases

| Phase | Status | Duration (s) | Error |
|---|---|---:|---|
| performance | ok | 24507 |  |
| tools | ok | 7267 |  |
| performance (rerun-20261105T163602Z, depth 65536) | ok | 3636 |  |
| performance (rerun-20261105T173649Z, depth 259840) | ok | 17188 |  |

## Resources

Unified memory (GiB, from /proc/meminfo; GB10 shares CPU/GPU memory, so this is the true headroom).

| Total | Baseline used | After load | Model footprint | Peak used | Min available |
|---:|---:|---:|---:|---:|---:|
| 121.7 | 3.7 | 92.4 | 88.8 | 104.7 | 17.0 |

| Phase | Peak used | Min available | Container peak | GPU util mean % | Power max W | Temp max °C | Samples |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | 3.7 | 118.0 | — | 0.0 | 11.6 | 47 | 3 |
| preflight | 3.7 | 118.0 | — | 0.0 | 4.9 | 46 | 1 |
| performance | 101.6 | 20.1 | 48.1 | 93.0 | 80.5 | 84 | 2433 |
| tools | 104.7 | 17.0 | 26.9 | 86.9 | 80.5 | 79 | 721 |
| teardown | 5.5 | 116.2 | — | 0.0 | 15.6 | 68 | 1 |
| after-stop | 3.7 | 118.0 | — | 0.0 | 15.6 | 67 | 1 |

Server log: preemptions=0, retractions=0

Config: `runtime`=llama-cpp, `container`=dgx-stacks/llama-cpp-qwen4exp-mtp:6fcaa16f4b36

## At a glance

| metric, depth | c1 | c2 | c4 |
|---|---:|---:|---:|
| Aggregate decode tok/s, 65536 | 19.3 | 23.5 | 18.4 |
| Aggregate decode tok/s, 259840 | 9.0 | 10.3 | 7.7 |
| Per-request decode tok/s, 65536 | 19.3 | 12.3 | 6.2 |
| Per-request decode tok/s, 259840 | 9.0 | 5.4 | 2.5 |
| Prefill tok/s, 65536 | 307 | 258 | 295 |
| Prefill tok/s, 259840 | 200 | 194 | 165 |

Aggregate decode counts the whole batch window, including time requests spend queued or prefilling; per-request decode is the speed one user sees once tokens flow.

## Prefill pp tok/s (aggregate)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 307 | 258 | 295 |
| 259840 | 200 | 194 | 165 |

## Decode tg tok/s (aggregate across concurrent requests)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 19.3 | 23.5 | 18.4 |
| 259840 | 9.0 | 10.3 | 7.7 |

## Decode tg tok/s per request

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 19.3 | 12.3 | 6.2 |
| 259840 | 9.0 | 5.4 | 2.5 |

## TTFT (ttfr, ms)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 6744 | 16003 | 24960 |
| 259840 | 10268 | 21609 | 42634 |

† context-load row only: every measured request in the cell failed, so the value is llama-benchy's context-load phase (prefill of the full depth, decode on that context).
\* some requests in the cell failed; the value averages only the requests that succeeded.

## Tool calling (tool-eval-bench)

| Score | Rating | Deployability | Responsiveness | Points | Scenarios | Pass | Partial | Fail | Trials |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 87 | ★★★★ Good | 70 | 30 | 160/184 | 97 | 74 | 12 | 11 | 3 |

Pass/partial/fail count the scenario rows of the last trial; the score aggregates all trials.

Trials: 3; final score mean 87.7 ± 0.6 (median 88.0, 95% CI [87.0, 88.0]); points mean 161 ± 1.0; pass@k 83.7%, pass^k 78.3%, reliability gap 5.4.
