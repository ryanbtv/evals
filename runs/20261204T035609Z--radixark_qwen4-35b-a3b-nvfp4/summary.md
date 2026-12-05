# RadixArk/Qwen4-35B-A3B-NVFP4 — 20261204T035609Z--radixark_qwen4-35b-a3b-nvfp4

- Recipe: `RadixArk_Qwen4-35B-A3B-NVFP4.yml`
- Container: `lmsysorg/sglang@sha256:ee7b5f2e97a68a122f172f26bbb6bc76f7f3e505999f302059364fd4d44eefaf`
- sparkrun: 0.4.1; harness commit: 291f18a9b507218342077c38169c1d68de70466c-dirty

## Phases

| Phase | Status | Duration (s) | Error |
|---|---|---:|---|
| performance | ok | 2822 |  |
| tools | ok | 3022 |  |

## Resources

Unified memory (GiB, from /proc/meminfo; GB10 shares CPU/GPU memory, so this is the true headroom).

| Total | Baseline used | After load | Model footprint | Peak used | Min available |
|---:|---:|---:|---:|---:|---:|
| 121.7 | 3.4 | 97.6 | 94.2 | 100.2 | 21.5 |

| Phase | Peak used | Min available | Container peak | GPU util mean % | Power max W | Temp max °C | Samples |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | 3.4 | 118.3 | — | 0.0 | 12.4 | 49 | 3 |
| preflight | 3.4 | 118.3 | — | 0.0 | 5.5 | 48 | 1 |
| performance | 100.2 | 21.5 | 58.7 | 89.5 | 66.8 | 80 | 279 |
| tools | 100.1 | 21.6 | 30.1 | 95.6 | 40.6 | 68 | 300 |
| after-stop | 3.4 | 118.3 | — | 0.0 | 14.1 | 60 | 1 |

Server log: kv_tokens=3342208, max_running_requests=48, weights_gib=45.76, kv_cache_gib=17.92, kv_usage_peak_pct=28.0, preemptions=0, retractions=0, max_waiting_requests=3

Config: `runtime`=sglang, `container`=lmsysorg/sglang@sha256:ee7b5f2e97a68a122f172f26bbb6bc76f7f3e505999f302059364fd4d44eefaf, `gpu_memory_utilization`=0.75, `context_length`=262144, `tensor_parallel`=1, `speculative_algorithm`=NEXTN, `--mem-fraction-static`=0.75, `--chunked-prefill-size`=8192, `--context-length`=262144, `--cuda-graph-max-bs-decode`=4

## At a glance

| metric, depth | c1 | c2 | c4 |
|---|---:|---:|---:|
| Aggregate decode tok/s, 65536 | 43.8 | 52.2 | 23.3 |
| Aggregate decode tok/s, 259840 | 44.7 | 3.8 | 6.3 |
| Per-request decode tok/s, 65536 | 43.8 | 32.6 | 23.3 |
| Per-request decode tok/s, 259840 | 44.7 | 19.9 | 18.2 |
| Prefill tok/s, 65536 | 3551 | 1353 | 383 |
| Prefill tok/s, 259840 | 1724 | 52 | 82 |

Aggregate decode counts the whole batch window, including time requests spend queued or prefilling; per-request decode is the speed one user sees once tokens flow.

## Prefill pp tok/s (aggregate)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 3551 | 1353 | 383 |
| 259840 | 1724 | 52 | 82 |

## Decode tg tok/s (aggregate across concurrent requests)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 43.8 | 52.2 | 23.3 |
| 259840 | 44.7 | 3.8 | 6.3 |

## Decode tg tok/s per request

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 43.8 | 32.6 | 23.3 |
| 259840 | 44.7 | 19.9 | 18.2 |

## TTFT (ttfr, ms)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 584 | 8928 | 20747 |
| 259840 | 22168 | 55365 | 72703 |

† context-load row only: every measured request in the cell failed, so the value is llama-benchy's context-load phase (prefill of the full depth, decode on that context).
\* some requests in the cell failed; the value averages only the requests that succeeded.

## Tool calling (tool-eval-bench)

| Score | Rating | Deployability | Responsiveness | Points | Scenarios | Pass | Partial | Fail | Trials |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 87 | ★★★ Adequate (safety-capped) | 77 | 55 | 169/194 | 97 | 79 | 11 | 7 | 3 |

Pass/partial/fail count the scenario rows of the last trial; the score aggregates all trials.

Trials: 3; final score mean 88.7 ± 1.5 (median 89.0, 95% CI [87.0, 90.0]); points mean 171 ± 2.0; pass@k 88.7%, pass^k 76.3%, reliability gap 12.4.
