# RadixArk/Qwen4-35B-A3B-NVFP4 — 20261204T164606Z--c-dflash2-chunk16k

- Recipe: `C-dflash2-chunk16k.yml`
- Container: `lmsysorg/sglang@sha256:ee7b5f2e97a68a122f172f26bbb6bc76f7f3e505999f302059364fd4d44eefaf`
- sparkrun: 0.4.1; harness commit: 291f18a9b507218342077c38169c1d68de70466c-dirty

## Phases

| Phase | Status | Duration (s) | Error |
|---|---|---:|---|
| performance | ok | 2830 |  |
| tools | ok | 2045 |  |

## Resources

Unified memory (GiB, from /proc/meminfo; GB10 shares CPU/GPU memory, so this is the true headroom).

| Total | Baseline used | After load | Model footprint | Peak used | Min available |
|---:|---:|---:|---:|---:|---:|
| 121.7 | 3.3 | 101.6 | 98.3 | 105.3 | 16.4 |

| Phase | Peak used | Min available | Container peak | GPU util mean % | Power max W | Temp max °C | Samples |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | 3.3 | 118.4 | — | 0.0 | 4.4 | 39 | 3 |
| preflight | 3.3 | 118.4 | — | 0.0 | 4.2 | 39 | 1 |
| performance | 105.3 | 16.4 | 58.8 | 89.9 | 66.8 | 82 | 280 |
| tools | 105.1 | 16.5 | 27.7 | 95.5 | 42.2 | 70 | 202 |
| teardown | 100.7 | 21.0 | 22.1 | 0.0 | 14.9 | 62 | 1 |
| after-stop | 3.4 | 118.3 | — | 0.0 | 14.1 | 61 | 1 |

Server log: kv_tokens=2012032, max_running_requests=8, weights_gib=45.75, kv_cache_gib=19.18, kv_usage_peak_pct=47.0, preemptions=0, retractions=0, max_waiting_requests=3

Config: `runtime`=sglang, `container`=lmsysorg/sglang@sha256:ee7b5f2e97a68a122f172f26bbb6bc76f7f3e505999f302059364fd4d44eefaf, `gpu_memory_utilization`=0.75, `context_length`=262144, `tensor_parallel`=1, `speculative_algorithm`=DFLASH, `--mem-fraction-static`=0.75, `--max-running-requests`=8, `--chunked-prefill-size`=16384, `--context-length`=262144, `--cuda-graph-max-bs-decode`=4

## At a glance

| metric, depth | c1 | c2 | c4 |
|---|---:|---:|---:|
| Aggregate decode tok/s, 65536 | 67.7 | 16.7 | 22.7 |
| Aggregate decode tok/s, 259840 | 62.5 | 66.0 | 46.1 |
| Per-request decode tok/s, 65536 | 67.7 | 26.4 | 20.2 |
| Per-request decode tok/s, 259840 | 62.5 | 41.2 | 18.6 |
| Prefill tok/s, 65536 | 3546 | 228 | 292 |
| Prefill tok/s, 259840 | 1829 | 1022 | 87 |

Aggregate decode counts the whole batch window, including time requests spend queued or prefilling; per-request decode is the speed one user sees once tokens flow.

## Prefill pp tok/s (aggregate)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 3546 | 228 | 292 |
| 259840 | 1829 | 1022 | 87 |

## Decode tg tok/s (aggregate across concurrent requests)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 67.7 | 16.7 | 22.7 |
| 259840 | 62.5 | 66.0 | 46.1 |

## Decode tg tok/s per request

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 67.7 | 26.4 | 20.2 |
| 259840 | 62.5 | 41.2 | 18.6 |

## TTFT (ttfr, ms)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 580 | 13590 | 25298 |
| 259840 | 20855 | 52617 | 59875 |

† context-load row only: every measured request in the cell failed, so the value is llama-benchy's context-load phase (prefill of the full depth, decode on that context).
\* some requests in the cell failed; the value averages only the requests that succeeded.

## Tool calling (tool-eval-bench)

| Score | Rating | Deployability | Responsiveness | Points | Scenarios | Pass | Partial | Fail | Trials |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 87 | ★★★★ Good | 81 | 68 | 169/194 | 97 | 79 | 11 | 7 | 3 |

Pass/partial/fail count the scenario rows of the last trial; the score aggregates all trials.

Trials: 3; final score mean 88 ± 1.0 (median 88.0, 95% CI [87.0, 89.0]); points mean 169.3 ± 1.5; pass@k 87.6%, pass^k 76.3%, reliability gap 11.3.
