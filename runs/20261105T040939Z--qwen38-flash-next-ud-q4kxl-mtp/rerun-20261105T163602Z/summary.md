# unsloth/Qwen3.8-Flash-Next-GGUF:UD-Q4_K_XL — 20261105T040939Z--qwen38-flash-next-ud-q4kxl-mtp/rerun-20261105T163602Z

- Recipe: `qwen38-flash-next-ud-q4kxl-mtp.yml`
- Container: `dgx-stacks/llama-cpp-qwen4exp-mtp:6fcaa16f4b36`
- sparkrun: 0.4.1; harness commit: 291f18a9b507218342077c38169c1d68de70466c-dirty

## Phases

| Phase | Status | Duration (s) | Error |
|---|---|---:|---|
| performance | ok | 3636 |  |

## Resources

Unified memory (GiB, from /proc/meminfo; GB10 shares CPU/GPU memory, so this is the true headroom).

| Total | Baseline used | After load | Model footprint | Peak used | Min available |
|---:|---:|---:|---:|---:|---:|
| 121.7 | 3.5 | 107.8 | 104.3 | 115.8 | 5.8 |

| Phase | Peak used | Min available | Container peak | GPU util mean % | Power max W | Temp max °C | Samples |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | 3.6 | 118.1 | — | 0.0 | 4.6 | 45 | 3 |
| preflight | 3.6 | 118.1 | — | 0.0 | 4.6 | 45 | 1 |
| performance | 115.8 | 5.8 | 56.9 | 82.8 | 77.7 | 84 | 360 |
| teardown | 71.8 | 49.9 | — | 0.0 | 15.1 | 64 | 1 |
| after-stop | 3.5 | 118.2 | — | 0.0 | 15.1 | 64 | 1 |

Server log: preemptions=0, retractions=0

Config: `runtime`=llama-cpp, `container`=dgx-stacks/llama-cpp-qwen4exp-mtp:6fcaa16f4b36

## At a glance

| metric, depth | c1 | c2 | c4 |
|---|---:|---:|---:|
| Aggregate decode tok/s, 65536 | 19.3 | 23.5 | 18.4 |
| Per-request decode tok/s, 65536 | 19.3 | 12.3 | 6.2 |
| Prefill tok/s, 65536 | 307 | 258 | 295 |

Aggregate decode counts the whole batch window, including time requests spend queued or prefilling; per-request decode is the speed one user sees once tokens flow.

## Prefill pp tok/s (aggregate)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 307 | 258 | 295 |

## Decode tg tok/s (aggregate across concurrent requests)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 19.3 | 23.5 | 18.4 |

## Decode tg tok/s per request

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 19.3 | 12.3 | 6.2 |

## TTFT (ttfr, ms)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 6744 | 16003 | 24960 |

† context-load row only: every measured request in the cell failed, so the value is llama-benchy's context-load phase (prefill of the full depth, decode on that context).
\* some requests in the cell failed; the value averages only the requests that succeeded.
