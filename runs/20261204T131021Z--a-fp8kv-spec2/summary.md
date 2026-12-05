# RadixArk/Qwen4-35B-A3B-NVFP4 — 20261204T131021Z--a-fp8kv-spec2

- Recipe: `A-fp8kv-spec2.yml`
- Container: `lmsysorg/sglang@sha256:ee7b5f2e97a68a122f172f26bbb6bc76f7f3e505999f302059364fd4d44eefaf`
- sparkrun: 0.4.1; harness commit: 291f18a9b507218342077c38169c1d68de70466c-dirty

## Phases

| Phase | Status | Duration (s) | Error |
|---|---|---:|---|
| performance | ok | 3068 |  |
| tools | ok | 2796 |  |

## Resources

Unified memory (GiB, from /proc/meminfo; GB10 shares CPU/GPU memory, so this is the true headroom).

| Total | Baseline used | After load | Model footprint | Peak used | Min available |
|---:|---:|---:|---:|---:|---:|
| 121.7 | 3.3 | 97.6 | 94.2 | 99.7 | 22.0 |

| Phase | Peak used | Min available | Container peak | GPU util mean % | Power max W | Temp max °C | Samples |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | 3.4 | 118.3 | — | 0.0 | 4.5 | 39 | 3 |
| preflight | 3.4 | 118.3 | — | 0.0 | 4.5 | 39 | 1 |
| performance | 99.7 | 22.0 | 59.3 | 89.7 | 66.8 | 82 | 303 |
| tools | 99.6 | 22.1 | 30.5 | 95.5 | 41.1 | 71 | 278 |
| after-stop | 3.5 | 118.2 | — | 0.0 | 13.9 | 60 | 1 |

Server log: kv_tokens=2314304, max_running_requests=8, weights_gib=45.59, kv_cache_gib=22.08, kv_usage_peak_pct=41.0, preemptions=0, retractions=0, max_waiting_requests=3

Config: `runtime`=sglang, `container`=lmsysorg/sglang@sha256:ee7b5f2e97a68a122f172f26bbb6bc76f7f3e505999f302059364fd4d44eefaf, `gpu_memory_utilization`=0.75, `context_length`=262144, `tensor_parallel`=1, `speculative_algorithm`=NEXTN, `--mem-fraction-static`=0.75, `--max-running-requests`=8, `--chunked-prefill-size`=8192, `--context-length`=262144, `--cuda-graph-max-bs-decode`=4

## At a glance

| metric, depth | c1 | c2 | c4 |
|---|---:|---:|---:|
| Aggregate decode tok/s, 65536 | 49.5 | 62.0 | 58.7 |
| Aggregate decode tok/s, 259840 | 41.8 | 57.0 | 3.8 |
| Per-request decode tok/s, 65536 | 49.5 | 37.7 | 20.5 |
| Per-request decode tok/s, 259840 | 41.8 | 35.8 | 12.4 |
| Prefill tok/s, 65536 | 2327 | 1331 | 304 |
| Prefill tok/s, 259840 | 31 | 984 | 55 |

Aggregate decode counts the whole batch window, including time requests spend queued or prefilling; per-request decode is the speed one user sees once tokens flow.

## Prefill pp tok/s (aggregate)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 2327 | 1331 | 304 |
| 259840 | 31 | 984 | 55 |

## Decode tg tok/s (aggregate across concurrent requests)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 49.5 | 62.0 | 58.7 |
| 259840 | 41.8 | 57.0 | 3.8 |

## Decode tg tok/s per request

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 49.5 | 37.7 | 20.5 |
| 259840 | 41.8 | 35.8 | 12.4 |

## TTFT (ttfr, ms)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 5524 | 8791 | 21573 |
| 259840 | 65688 | 55664 | 90172 |

† context-load row only: every measured request in the cell failed, so the value is llama-benchy's context-load phase (prefill of the full depth, decode on that context).
\* some requests in the cell failed; the value averages only the requests that succeeded.

## Tool calling (tool-eval-bench)

| Score | Rating | Deployability | Responsiveness | Points | Scenarios | Pass | Partial | Fail | Trials |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 88 | ★★★★ Good | 79 | 58 | 170/194 | 97 | 80 | 10 | 7 | 3 |

Pass/partial/fail count the scenario rows of the last trial; the score aggregates all trials.

Trials: 3; final score mean 88.7 ± 1.2 (median 88.0, 95% CI [88.0, 90.0]); points mean 171.3 ± 2.3; pass@k 88.7%, pass^k 79.4%, reliability gap 9.3.
