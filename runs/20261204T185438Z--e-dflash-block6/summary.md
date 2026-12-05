# RadixArk/Qwen4-35B-A3B-NVFP4 — 20261204T185438Z--e-dflash-block6

- Recipe: `E-dflash-block6.yml`
- Container: `lmsysorg/sglang@sha256:ee7b5f2e97a68a122f172f26bbb6bc76f7f3e505999f302059364fd4d44eefaf`
- sparkrun: 0.4.1; harness commit: 291f18a9b507218342077c38169c1d68de70466c-dirty

## Phases

| Phase | Status | Duration (s) | Error |
|---|---|---:|---|
| performance | ok | 2855 |  |
| tools | ok | 2131 |  |

## Resources

Unified memory (GiB, from /proc/meminfo; GB10 shares CPU/GPU memory, so this is the true headroom).

| Total | Baseline used | After load | Model footprint | Peak used | Min available |
|---:|---:|---:|---:|---:|---:|
| 121.7 | 3.3 | 101.9 | 98.6 | 105.5 | 16.2 |

| Phase | Peak used | Min available | Container peak | GPU util mean % | Power max W | Temp max °C | Samples |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | 3.4 | 118.3 | — | 0.0 | 4.7 | 46 | 3 |
| preflight | 3.4 | 118.3 | — | 0.0 | 4.7 | 46 | 1 |
| performance | 105.5 | 16.2 | 59.3 | 90.0 | 67.7 | 81 | 282 |
| tools | 105.3 | 16.4 | 33.3 | 95.5 | 50.2 | 70 | 211 |
| teardown | 97.9 | 23.8 | 26.1 | 0.0 | 14.6 | 61 | 1 |
| after-stop | 3.4 | 118.3 | — | 0.0 | 14.1 | 60 | 1 |

Server log: kv_tokens=1977920, max_running_requests=8, weights_gib=45.6, kv_cache_gib=18.86, kv_usage_peak_pct=48.0, preemptions=0, retractions=0, max_waiting_requests=3

Config: `runtime`=sglang, `container`=lmsysorg/sglang@sha256:ee7b5f2e97a68a122f172f26bbb6bc76f7f3e505999f302059364fd4d44eefaf, `gpu_memory_utilization`=0.75, `context_length`=262144, `tensor_parallel`=1, `speculative_algorithm`=DFLASH, `--mem-fraction-static`=0.75, `--max-running-requests`=8, `--chunked-prefill-size`=16384, `--context-length`=262144, `--cuda-graph-max-bs-decode`=4

## At a glance

| metric, depth | c1 | c2 | c4 |
|---|---:|---:|---:|
| Aggregate decode tok/s, 65536 | 67.3 | 94.8 | 76.1 |
| Aggregate decode tok/s, 259840 | 65.5 | 62.5 | 4.1 |
| Per-request decode tok/s, 65536 | 67.3 | 50.0 | 35.7 |
| Per-request decode tok/s, 259840 | 65.5 | 43.8 | 11.6 |
| Prefill tok/s, 65536 | 1253 | 3728 | 350 |
| Prefill tok/s, 259840 | 957 | 980 | 59 |

Aggregate decode counts the whole batch window, including time requests spend queued or prefilling; per-request decode is the speed one user sees once tokens flow.

## Prefill pp tok/s (aggregate)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 1253 | 3728 | 350 |
| 259840 | 957 | 980 | 59 |

## Decode tg tok/s (aggregate across concurrent requests)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 67.3 | 94.8 | 76.1 |
| 259840 | 65.5 | 62.5 | 4.1 |

## Decode tg tok/s per request

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 67.3 | 50.0 | 35.7 |
| 259840 | 65.5 | 43.8 | 11.6 |

## TTFT (ttfr, ms)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 9946 | 1084 | 23661 |
| 259840 | 41264 | 52947 | 81691 |

† context-load row only: every measured request in the cell failed, so the value is llama-benchy's context-load phase (prefill of the full depth, decode on that context).
\* some requests in the cell failed; the value averages only the requests that succeeded.

## Tool calling (tool-eval-bench)

| Score | Rating | Deployability | Responsiveness | Points | Scenarios | Pass | Partial | Fail | Trials |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 89 | ★★★★ Good | 82 | 67 | 172/194 | 97 | 83 | 6 | 8 | 3 |

Pass/partial/fail count the scenario rows of the last trial; the score aggregates all trials.

Trials: 3; final score mean 88.3 ± 1.2 (median 89.0, 95% CI [87.0, 89.0]); points mean 171 ± 1.7; pass@k 87.6%, pass^k 79.4%, reliability gap 8.2.
