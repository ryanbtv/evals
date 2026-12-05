# RadixArk/Qwen4-35B-A3B-NVFP4 — 20261204T145159Z--b-dflash2

- Recipe: `B-dflash2.yml`
- Container: `lmsysorg/sglang@sha256:ee7b5f2e97a68a122f172f26bbb6bc76f7f3e505999f302059364fd4d44eefaf`
- sparkrun: 0.4.1; harness commit: 291f18a9b507218342077c38169c1d68de70466c-dirty

## Phases

| Phase | Status | Duration (s) | Error |
|---|---|---:|---|
| performance | ok | 3461 |  |
| tools | ok | 2003 |  |

## Resources

Unified memory (GiB, from /proc/meminfo; GB10 shares CPU/GPU memory, so this is the true headroom).

| Total | Baseline used | After load | Model footprint | Peak used | Min available |
|---:|---:|---:|---:|---:|---:|
| 121.7 | 3.3 | 99.5 | 96.1 | 101.4 | 20.3 |

| Phase | Peak used | Min available | Container peak | GPU util mean % | Power max W | Temp max °C | Samples |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | 3.4 | 118.3 | — | 0.0 | 4.5 | 44 | 3 |
| preflight | 3.4 | 118.3 | — | 0.0 | 4.5 | 44 | 1 |
| performance | 101.4 | 20.3 | 58.9 | 90.9 | 67.9 | 80 | 343 |
| tools | 101.2 | 20.5 | 30.5 | 95.4 | 40.1 | 64 | 198 |
| after-stop | 3.4 | 118.3 | — | 0.0 | 13.2 | 54 | 1 |

Server log: kv_tokens=2026176, max_running_requests=8, weights_gib=45.78, kv_cache_gib=19.32, kv_usage_peak_pct=47.0, preemptions=0, retractions=0, max_waiting_requests=3

Config: `runtime`=sglang, `container`=lmsysorg/sglang@sha256:ee7b5f2e97a68a122f172f26bbb6bc76f7f3e505999f302059364fd4d44eefaf, `gpu_memory_utilization`=0.75, `context_length`=262144, `tensor_parallel`=1, `speculative_algorithm`=DFLASH, `--mem-fraction-static`=0.75, `--max-running-requests`=8, `--chunked-prefill-size`=8192, `--context-length`=262144, `--cuda-graph-max-bs-decode`=4

## At a glance

| metric, depth | c1 | c2 | c4 |
|---|---:|---:|---:|
| Aggregate decode tok/s, 65536 | 67.2 | 40.9 | 49.3 |
| Aggregate decode tok/s, 259840 | 58.0 | 35.8 | 4.1 |
| Per-request decode tok/s, 65536 | 67.2 | 33.2 | 19.5 |
| Per-request decode tok/s, 259840 | 58.0 | 36.1 | 15.1 |
| Prefill tok/s, 65536 | 1264 | 1333 | 295 |
| Prefill tok/s, 259840 | 933 | 1016 | 47 |

Aggregate decode counts the whole batch window, including time requests spend queued or prefilling; per-request decode is the speed one user sees once tokens flow.

## Prefill pp tok/s (aggregate)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 1264 | 1333 | 295 |
| 259840 | 933 | 1016 | 47 |

## Decode tg tok/s (aggregate across concurrent requests)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 67.2 | 40.9 | 49.3 |
| 259840 | 58.0 | 35.8 | 4.1 |

## Decode tg tok/s per request

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 67.2 | 33.2 | 19.5 |
| 259840 | 58.0 | 36.1 | 15.1 |

## TTFT (ttfr, ms)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 9945 | 15770 | 23894 |
| 259840 | 41196 | 45370 | 123345 |

† context-load row only: every measured request in the cell failed, so the value is llama-benchy's context-load phase (prefill of the full depth, decode on that context).
\* some requests in the cell failed; the value averages only the requests that succeeded.

## Tool calling (tool-eval-bench)

| Score | Rating | Deployability | Responsiveness | Points | Scenarios | Pass | Partial | Fail | Trials |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 89 | ★★★★ Good | 82 | 67 | 170/192 | 97 | 81 | 8 | 8 | 3 |

Pass/partial/fail count the scenario rows of the last trial; the score aggregates all trials.

Trials: 3; final score mean 89 ± 1.0 (median 89.0, 95% CI [88.0, 90.0]); points mean 171.3 ± 2.3; pass@k 87.6%, pass^k 79.4%, reliability gap 8.2.
