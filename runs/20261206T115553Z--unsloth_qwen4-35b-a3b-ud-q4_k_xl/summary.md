# qwen4-35b-a3b-gguf-q4_k_xl — 20261206T115553Z--unsloth_qwen4-35b-a3b-ud-q4_k_xl

- Recipe: `unsloth_Qwen4-35B-A3B-UD-Q4_K_XL.yml`
- Container: `ghcr.io/ggml-org/llama.cpp@sha256:8ecbe719ef08bfbc33b5588b3af8a024c60b00dd2657c19af3625f0cd1afd069`
- sparkrun: 0.4.1; harness commit: 291f18a9b507218342077c38169c1d68de70466c-dirty

## Phases

| Phase | Status | Duration (s) | Error |
|---|---|---:|---|
| performance | ok | 6216 |  |
| tools | ok | 1933 |  |

## Resources

Unified memory (GiB, from /proc/meminfo; GB10 shares CPU/GPU memory, so this is the true headroom).

| Total | Baseline used | After load | Model footprint | Peak used | Min available |
|---:|---:|---:|---:|---:|---:|
| 121.7 | 3.5 | 65.7 | 62.2 | 75.0 | 46.6 |

| Phase | Peak used | Min available | Container peak | GPU util mean % | Power max W | Temp max °C | Samples |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | 3.5 | 118.1 | — | 0.0 | 13.4 | 56 | 3 |
| preflight | 3.5 | 118.2 | — | 0.0 | 5.8 | 55 | 1 |
| performance | 74.8 | 46.9 | 43.9 | 92.8 | 72.9 | 82 | 617 |
| tools | 75.0 | 46.6 | 45.4 | 84.2 | 47.4 | 72 | 192 |
| after-stop | 3.5 | 118.2 | — | 0.0 | 15.3 | 63 | 1 |

Server log: preemptions=0, retractions=0

Config: `runtime`=llama-cpp, `container`=ghcr.io/ggml-org/llama.cpp@sha256:8ecbe719ef08bfbc33b5588b3af8a024c60b00dd2657c19af3625f0cd1afd069, `context_length`=262144

## At a glance

| metric, depth | c1 | c2 | c4 |
|---|---:|---:|---:|
| Aggregate decode tok/s, 65536 | 52.6 | 62.5 | 56.5 |
| Aggregate decode tok/s, 259840 | 27.3 | 25.7 | 8.2 |
| Per-request decode tok/s, 65536 | 52.6 | 33.5 | 17.1 |
| Per-request decode tok/s, 259840 | 27.3 | 13.3 | 5.3 |
| Prefill tok/s, 65536 | 1633 | 1230 | 999 |
| Prefill tok/s, 259840 | 991 | 588 | 29 |

Aggregate decode counts the whole batch window, including time requests spend queued or prefilling; per-request decode is the speed one user sees once tokens flow.

## Prefill pp tok/s (aggregate)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 1633 | 1230 | 999 |
| 259840 | 991 | 588 | 29 |

## Decode tg tok/s (aggregate across concurrent requests)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 52.6 | 62.5 | 56.5 |
| 259840 | 27.3 | 25.7 | 8.2 |

## Decode tg tok/s per request

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 52.6 | 33.5 | 17.1 |
| 259840 | 27.3 | 13.3 | 5.3 |

## TTFT (ttfr, ms)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 1255 | 3265 | 7573 |
| 259840 | 2070 | 6816 | 194491 |

† context-load row only: every measured request in the cell failed, so the value is llama-benchy's context-load phase (prefill of the full depth, decode on that context).
\* some requests in the cell failed; the value averages only the requests that succeeded.

## Tool calling (tool-eval-bench)

| Score | Rating | Deployability | Responsiveness | Points | Scenarios | Pass | Partial | Fail | Trials |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 88 | ★★★★ Good | 82 | 69 | 170/194 | 97 | 77 | 16 | 4 | 3 |

Pass/partial/fail count the scenario rows of the last trial; the score aggregates all trials.

Trials: 3; final score mean 88 ± 0.0 (median 88.0, 95% CI [88.0, 88.0]); points mean 170 ± 0.0; pass@k 79.4%, pass^k 79.4%, reliability gap 0.0.
