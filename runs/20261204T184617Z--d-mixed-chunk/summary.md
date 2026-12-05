# RadixArk/Qwen4-35B-A3B-NVFP4 — 20261204T184617Z--d-mixed-chunk

- Recipe: `D-mixed-chunk.yml`
- Container: `?`
- sparkrun: 0.4.1; harness commit: 291f18a9b507218342077c38169c1d68de70466c-dirty

## Phases

| Phase | Status | Duration (s) | Error |
|---|---|---:|---|
| performance | failed | 395 | BenchmarkFailed: Benchmark incomplete; schedule did not complete; cells: d65536c2:fail, d65536c4:fail, d259840c1:fail, d259840c2:fail, d259840c4:fail |
| tools | crashed | 44 | SystemExit: 143 |

## Resources

Unified memory (GiB, from /proc/meminfo; GB10 shares CPU/GPU memory, so this is the true headroom).

| Total | Baseline used | After load | Model footprint | Peak used | Min available |
|---:|---:|---:|---:|---:|---:|
| 121.7 | 3.3 | 104.6 | 101.3 | 105.1 | 16.6 |

| Phase | Peak used | Min available | Container peak | GPU util mean % | Power max W | Temp max °C | Samples |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | 3.3 | 118.4 | — | 0.0 | 4.3 | 38 | 3 |
| preflight | 3.3 | 118.4 | — | 0.0 | 4.3 | 38 | 1 |
| performance | 105.1 | 16.6 | 58.7 | 55.7 | 66.2 | 75 | 39 |
| tools | 7.1 | 114.6 | 4.6 | 48.0 | 20.1 | 60 | 4 |
| after-stop | 3.5 | 118.2 | — | 0.0 | 12.9 | 54 | 1 |

Server log: preemptions=0, retractions=0

Config: `runtime`=sglang, `container`=lmsysorg/sglang@sha256:ee7b5f2e97a68a122f172f26bbb6bc76f7f3e505999f302059364fd4d44eefaf, `gpu_memory_utilization`=0.75, `context_length`=262144, `tensor_parallel`=1, `speculative_algorithm`=DFLASH, `--mem-fraction-static`=0.75, `--max-running-requests`=8, `--chunked-prefill-size`=16384, `--context-length`=262144, `--cuda-graph-max-bs-decode`=4

## At a glance

| metric, depth | c1 | c2 | c4 |
|---|---:|---:|---:|
| Aggregate decode tok/s, 65536 | 69.7 | FAIL | FAIL |
| Aggregate decode tok/s, 259840 | FAIL | FAIL | FAIL |
| Per-request decode tok/s, 65536 | 69.7 | FAIL | FAIL |
| Per-request decode tok/s, 259840 | FAIL | FAIL | FAIL |
| Prefill tok/s, 65536 | 3529 | FAIL | FAIL |
| Prefill tok/s, 259840 | FAIL | FAIL | FAIL |

Aggregate decode counts the whole batch window, including time requests spend queued or prefilling; per-request decode is the speed one user sees once tokens flow.

## Prefill pp tok/s (aggregate)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 3529 | FAIL | FAIL |
| 259840 | FAIL | FAIL | FAIL |

## Decode tg tok/s (aggregate across concurrent requests)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 69.7 | FAIL | FAIL |
| 259840 | FAIL | FAIL | FAIL |

## Decode tg tok/s per request

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 69.7 | FAIL | FAIL |
| 259840 | FAIL | FAIL | FAIL |

## TTFT (ttfr, ms)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 584 | FAIL | FAIL |
| 259840 | FAIL | FAIL | FAIL |

† context-load row only: every measured request in the cell failed, so the value is llama-benchy's context-load phase (prefill of the full depth, decode on that context).
\* some requests in the cell failed; the value averages only the requests that succeeded.

## Tool calling (tool-eval-bench)

| Score | Rating | Deployability | Responsiveness | Points | Scenarios | Pass | Partial | Fail | Trials |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| None | None | None | None | None/None | 0 | 0 | 0 | 0 | 1 |

Pass/partial/fail count the scenario rows of the last trial; the score aggregates all trials.
