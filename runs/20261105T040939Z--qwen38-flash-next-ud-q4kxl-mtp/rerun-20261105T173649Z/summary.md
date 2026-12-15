# unsloth/Qwen3.8-Flash-Next-GGUF:UD-Q4_K_XL — 20261105T040939Z--qwen38-flash-next-ud-q4kxl-mtp/rerun-20261105T173649Z

- Recipe: `qwen38-flash-next-ud-q4kxl-mtp.yml`
- Container: `dgx-stacks/llama-cpp-qwen4exp-mtp:6fcaa16f4b36`
- sparkrun: 0.4.1; harness commit: 291f18a9b507218342077c38169c1d68de70466c-dirty

## Phases

| Phase | Status | Duration (s) | Error |
|---|---|---:|---|
| performance | ok | 17188 |  |

## Resources

Unified memory (GiB, from /proc/meminfo; GB10 shares CPU/GPU memory, so this is the true headroom).

| Total | Baseline used | After load | Model footprint | Peak used | Min available |
|---:|---:|---:|---:|---:|---:|
| 121.7 | 3.6 | 107.8 | 104.2 | 119.5 | 2.2 |

| Phase | Peak used | Min available | Container peak | GPU util mean % | Power max W | Temp max °C | Samples |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | 3.6 | 118.1 | — | 0.0 | 7.0 | 62 | 3 |
| preflight | 3.6 | 118.1 | — | 0.0 | 5.9 | 61 | 1 |
| performance | 119.5 | 2.2 | 57.4 | 89.5 | 79.8 | 82 | 1701 |
| after-stop | 3.8 | 117.9 | — | 0.0 | 14.0 | 61 | 1 |

Server log: preemptions=0, retractions=0

Config: `runtime`=llama-cpp, `container`=dgx-stacks/llama-cpp-qwen4exp-mtp:6fcaa16f4b36

## At a glance

| metric, depth | c1 | c2 | c4 |
|---|---:|---:|---:|
| Aggregate decode tok/s, 259840 | 9.0 | 10.3 | 7.7 |
| Per-request decode tok/s, 259840 | 9.0 | 5.4 | 2.5 |
| Prefill tok/s, 259840 | 200 | 194 | 165 |

Aggregate decode counts the whole batch window, including time requests spend queued or prefilling; per-request decode is the speed one user sees once tokens flow.

## Prefill pp tok/s (aggregate)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 259840 | 200 | 194 | 165 |

## Decode tg tok/s (aggregate across concurrent requests)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 259840 | 9.0 | 10.3 | 7.7 |

## Decode tg tok/s per request

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 259840 | 9.0 | 5.4 | 2.5 |

## TTFT (ttfr, ms)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 259840 | 10268 | 21609 | 42634 |

† context-load row only: every measured request in the cell failed, so the value is llama-benchy's context-load phase (prefill of the full depth, decode on that context).
\* some requests in the cell failed; the value averages only the requests that succeeded.
