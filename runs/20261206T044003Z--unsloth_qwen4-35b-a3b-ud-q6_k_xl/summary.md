# qwen4-35b-a3b-gguf-q6_k_xl — 20261206T044003Z--unsloth_qwen4-35b-a3b-ud-q6_k_xl

- Recipe: `unsloth_Qwen4-35B-A3B-UD-Q6_K_XL.yml`
- Container: `ghcr.io/ggml-org/llama.cpp@sha256:8ecbe719ef08bfbc33b5588b3af8a024c60b00dd2657c19af3625f0cd1afd069`
- sparkrun: 0.4.1; harness commit: 291f18a9b507218342077c38169c1d68de70466c-dirty

## Phases

| Phase | Status | Duration (s) | Error |
|---|---|---:|---|
| performance | ok | 6612 |  |
| tools | ok | 2191 |  |

## Resources

Unified memory (GiB, from /proc/meminfo; GB10 shares CPU/GPU memory, so this is the true headroom).

| Total | Baseline used | After load | Model footprint | Peak used | Min available |
|---:|---:|---:|---:|---:|---:|
| 121.7 | 3.6 | 69.4 | 65.8 | 80.3 | 41.4 |

| Phase | Peak used | Min available | Container peak | GPU util mean % | Power max W | Temp max °C | Samples |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | 3.6 | 118.1 | — | 0.0 | 13.3 | 56 | 3 |
| preflight | 3.6 | 118.1 | — | 0.0 | 6.2 | 54 | 1 |
| performance | 79.9 | 41.8 | 49.8 | 93.3 | 70.9 | 80 | 656 |
| tools | 80.3 | 41.4 | 51.7 | 85.6 | 52.7 | 73 | 218 |
| after-stop | 3.5 | 118.2 | — | 0.0 | 15.4 | 64 | 1 |

Server log: preemptions=0, retractions=0

Config: `runtime`=llama-cpp, `container`=ghcr.io/ggml-org/llama.cpp@sha256:8ecbe719ef08bfbc33b5588b3af8a024c60b00dd2657c19af3625f0cd1afd069, `context_length`=262144

## At a glance

| metric, depth | c1 | c2 | c4 |
|---|---:|---:|---:|
| Aggregate decode tok/s, 65536 | 48.1 | 57.5 | 53.2 |
| Aggregate decode tok/s, 259840 | 26.6 | 25.0 | 9.8 |
| Per-request decode tok/s, 65536 | 48.1 | 29.8 | 15.9 |
| Per-request decode tok/s, 259840 | 26.6 | 13.2 | 5.2 |
| Prefill tok/s, 65536 | 1476 | 1151 | 921 |
| Prefill tok/s, 259840 | 953 | 566 | 28 |

Aggregate decode counts the whole batch window, including time requests spend queued or prefilling; per-request decode is the speed one user sees once tokens flow.

## Prefill pp tok/s (aggregate)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 1476 | 1151 | 921 |
| 259840 | 953 | 566 | 28 |

## Decode tg tok/s (aggregate across concurrent requests)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 48.1 | 57.5 | 53.2 |
| 259840 | 26.6 | 25.0 | 9.8 |

## Decode tg tok/s per request

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 48.1 | 29.8 | 15.9 |
| 259840 | 26.6 | 13.2 | 5.2 |

## TTFT (ttfr, ms)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 1390 | 3486 | 8219 |
| 259840 | 2152 | 7088 | 176035 |

† context-load row only: every measured request in the cell failed, so the value is llama-benchy's context-load phase (prefill of the full depth, decode on that context).
\* some requests in the cell failed; the value averages only the requests that succeeded.

## Tool calling (tool-eval-bench)

| Score | Rating | Deployability | Responsiveness | Points | Scenarios | Pass | Partial | Fail | Trials |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 84 | ★★★★ Good | 78 | 64 | 161/192 | 97 | 74 | 13 | 10 | 3 |

Pass/partial/fail count the scenario rows of the last trial; the score aggregates all trials.

Trials: 3; final score mean 84 ± 0.0 (median 84.0, 95% CI [84.0, 84.0]); points mean 161 ± 0.0; pass@k 77.1%, pass^k 77.1%, reliability gap 0.0.
