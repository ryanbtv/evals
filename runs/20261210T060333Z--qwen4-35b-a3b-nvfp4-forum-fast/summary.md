# RadixArk/Qwen4-35B-A3B-NVFP4 — 20261210T060333Z--qwen4-35b-a3b-nvfp4-forum-fast

- Recipe: `qwen4-35b-a3b-nvfp4-forum-fast.yaml`
- Container: `myllmbox/qwen4-35b-a3b-vllm:v1.1@sha256:1165ebc90b8e0b4aadcf381649a51fc00723a58168e7f31b7bd1373b69ee9e6b`
- sparkrun: 0.4.1; harness commit: 291f18a9b507218342077c38169c1d68de70466c-dirty

## Phases

| Phase | Status | Duration (s) | Error |
|---|---|---:|---|
| performance | ok | 1476 |  |
| tools | ok | 2287 |  |

## Resources

Unified memory (GiB, from /proc/meminfo; GB10 shares CPU/GPU memory, so this is the true headroom).

| Total | Baseline used | After load | Model footprint | Peak used | Min available |
|---:|---:|---:|---:|---:|---:|
| 121.7 | 3.4 | 94.3 | 90.9 | 94.5 | 27.2 |

| Phase | Peak used | Min available | Container peak | GPU util mean % | Power max W | Temp max °C | Samples |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | 3.4 | 118.3 | — | 0.0 | 4.8 | 42 | 3 |
| preflight | 3.4 | 118.3 | — | 0.0 | 4.5 | 42 | 1 |
| performance | 94.5 | 27.2 | 51.1 | 77.4 | 96.6 | 84 | 146 |
| tools | 94.5 | 27.2 | 32.5 | 95.6 | 71.6 | 75 | 227 |
| after-stop | 3.4 | 118.3 | — | 0.0 | 15.2 | 64 | 1 |

Server log: kv_tokens=4825683, kv_max_concurrency={'tokens_per_request': 512000, 'x': 9.43}, weights_gib=41.84, preemptions=0, retractions=0, max_waiting_requests=3

Config: `container`=myllmbox/qwen4-35b-a3b-vllm:v1.1@sha256:1165ebc90b8e0b4aadcf381649a51fc00723a58168e7f31b7bd1373b69ee9e6b, `gpu_memory_utilization`=0.72, `kv_cache_dtype`=nvfp4, `max_model_len`=512000, `max_num_seqs`=16, `max_num_batched_tokens`=32768, `num_speculative_tokens`=7, `--gpu-memory-utilization`=0.72, `--max-num-seqs`=16, `--max-model-len`=512000

## At a glance

| metric, depth | c1 | c2 | c4 |
|---|---:|---:|---:|
| Aggregate decode tok/s, 65536 | 80.8 | 132.0 | 189.6 |
| Aggregate decode tok/s, 259840 | 89.7 | 118.6 | 181.3 |
| Per-request decode tok/s, 65536 | 80.8 | 68.8 | 53.3 |
| Per-request decode tok/s, 259840 | 89.7 | 63.3 | 51.2 |
| Prefill tok/s, 65536 | 4710 | 4803 | 5311 |
| Prefill tok/s, 259840 | 4079 | 4100 | 4333 |

Aggregate decode counts the whole batch window, including time requests spend queued or prefilling; per-request decode is the speed one user sees once tokens flow.

## Prefill pp tok/s (aggregate)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 4710 | 4803 | 5311 |
| 259840 | 4079 | 4100 | 4333 |

## Decode tg tok/s (aggregate across concurrent requests)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 80.8 | 132.0 | 189.6 |
| 259840 | 89.7 | 118.6 | 181.3 |

## Decode tg tok/s per request

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 80.8 | 68.8 | 53.3 |
| 259840 | 89.7 | 63.3 | 51.2 |

## TTFT (ttfr, ms)

| depth \ conc | 1 | 2 | 4 |
|---:|---:|---:|---:|
| 65536 | 437 | 838 | 1521 |
| 259840 | 506 | 982 | 1849 |

† context-load row only: every measured request in the cell failed, so the value is llama-benchy's context-load phase (prefill of the full depth, decode on that context).
\* some requests in the cell failed; the value averages only the requests that succeeded.

## Tool calling (tool-eval-bench)

| Score | Rating | Deployability | Responsiveness | Points | Scenarios | Pass | Partial | Fail | Trials |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 88 | ★★★★ Good | 80 | 63 | 170/194 | 97 | 77 | 16 | 4 | 3 |

Pass/partial/fail count the scenario rows of the last trial; the score aggregates all trials.

Trials: 3; final score mean 86.3 ± 2.1 (median 87.0, 95% CI [84.0, 88.0]); points mean 166.7 ± 4.2; pass@k 86.6%, pass^k 70.1%, reliability gap 16.5.
