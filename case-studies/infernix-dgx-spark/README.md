# Infernix on DGX Spark: Qwen4 and NemoChonk

**December 30, 2026.** On one GB10, Qwen4 V7-style led aggregate decode in all 17 workloads. Upstream Qwen4 returned the first token sooner in 16 and loaded fresh documents faster in all 12 cold tests. For NemoChonk, adaptive MTP beat DFlash2 on aggregate decode in all 17.

At 65,536 tokens, V7-style delivered **342.94 tokens/s** across four requests, averaging **92.69 tokens/s per stream** and **1.20 s to first token**. At eight requests the batch reached **454.12 tokens/s**, but each stream fell to **64.13 tokens/s** and the first token took **2.37 s**. Choose the column that matches the wait you care about.

## Inference leaderboard by workload

Each entry is **aggregate decode in tokens/s ↑ / mean end-to-end time to first token in ms ↓**. Bold marks the best value for each metric within the row. **U** and **V** are Qwen4 upstream and V7-style. **M** and **D** are NemoChonk MTP and DFlash2. **c** is offered concurrency, not the number of active server lanes.

Depth zero is a standalone 2,048-token prompt. At other depths, the timer starts with a follow-up after the separate context load. Every optimized follow-up reused some prefix tokens, sometimes only part of the prefix.

| Depth | c | U | V | M | D |
|---:|---:|---:|---:|---:|---:|
| 0 | 1 | 140.31 / **254.72** | **175.26** / 273.01 | 102.51 / 482.75 | 97.26 / 480.76 |
| 0 | 2 | 209.28 / **513.14** | **250.48** / 551.71 | 175.84 / 937.93 | 160.58 / 938.51 |
| 0 | 4 | 302.17 / **1,018.12** | **379.16** / 1,087.21 | 259.04 / 1,846.09 | 223.25 / 1,843.94 |
| 0 | 8 | 359.38 / **2,054.35** | **576.92** / 2,153.98 | 358.45 / 3,712.51 | 295.90 / 3,677.23 |
| 0 | 10 | 290.59 / **2,680.25** | **609.74** / 2,706.48 | 245.25 / 4,390.20 | 207.31 / 4,569.77 |
| 65,536 | 1 | 138.52 / **298.53** | **169.28** / 317.96 | 103.11 / 552.78 | 82.25 / 569.73 |
| 65,536 | 2 | 214.41 / **579.20** | **217.45** / 718.70 | 162.24 / 1,095.48 | 123.05 / 1,103.81 |
| 65,536 | 4 | 256.87 / **1,140.30** | **342.94** / 1,204.97 | 238.45 / 2,100.95 | 169.78 / 2,194.66 |
| 65,536 | 8 | 319.76 / **2,293.90** | **454.12** / 2,374.51 | 327.87 / 4,164.66 | 253.10 / 4,263.36 |
| 65,536 | 10 | 266.15 / **2,915.89** | **478.31** / 2,981.97 | 224.08 / 4,883.29 | 179.20 / 5,244.89 |
| 128,768 | 1 | 141.53 / **327.49** | **169.13** / 343.69 | 100.09 / 607.58 | 77.80 / 629.70 |
| 128,768 | 2 | 180.11 / **636.92** | **194.65** / 646.57 | 161.85 / 1,124.23 | 114.16 / 1,206.58 |
| 128,768 | 4 | 253.72 / **1,217.21** | **303.55** / 1,271.21 | 219.30 / 2,208.83 | 147.53 / 2,321.60 |
| 128,768 | 8 | 237.20 / 4,659.27 | **422.57** / **2,503.51** | 303.09 / 4,386.98 | 236.66 / 4,603.84 |
| 259,840 | 1 | 135.24 / **372.58** | **147.66** / 480.35 | 99.79 / 661.89 | 63.79 / 767.22 |
| 259,840 | 2 | 164.67 / **686.07** | **192.64** / 706.93 | 153.23 / 1,278.86 | 88.66 / 1,419.93 |
| 259,840 | 4 | 246.00 / **1,312.15** | **281.56** / 1,356.23 | 207.51 / 2,517.48 | 117.29 / 2,730.42 |

Aggregate decode spans the first token in the batch to the last, including gaps between streams. Per-request decode averages individual stream rates. End-to-end TTFT measures the wait for the first content token without subtracting API latency.

Only at 128,768 tokens and c8 did V lead on both metrics. At 65,536 and c10, U had a slightly lower mean TTFT than V but a higher p95 (5,633 vs. 3,007 ms). Ten requests compete for eight lanes on U, M and D.

## Cold context load

**Aggregate prefill in tokens/s ↑**, with zero cached tokens on every load. Bold marks the row leader. These requests load the document before the follow-up. The follow-up's incremental prefill rate uses a nominal 2,048 tokens and includes waiting, so it cannot measure physical prefill work on a partial hit.

| Depth | c | U | V | M | D |
|---:|---:|---:|---:|---:|---:|
| 65,536 | 1 | **9,507.64** | 8,557.10 | 6,594.20 | 6,574.80 |
| 65,536 | 2 | **9,464.28** | 8,451.77 | 6,612.16 | 6,571.66 |
| 65,536 | 4 | **9,445.44** | 8,280.75 | 6,579.20 | 6,573.31 |
| 65,536 | 8 | **9,188.48** | 8,583.49 | 6,602.69 | 6,591.06 |
| 65,536 | 10 | **8,951.46** | 8,550.34 | 6,403.11 | 6,340.17 |
| 128,768 | 1 | **9,389.96** | 8,578.65 | 6,588.82 | 6,581.70 |
| 128,768 | 2 | **9,381.64** | 8,481.46 | 6,621.74 | 6,590.21 |
| 128,768 | 4 | **9,383.44** | 8,560.27 | 6,624.38 | 6,599.66 |
| 128,768 | 8 | **9,333.00** | 8,726.43 | 6,722.55 | 6,595.72 |
| 259,840 | 1 | **9,281.68** | 8,576.73 | 6,638.58 | 6,504.41 |
| 259,840 | 2 | **9,289.42** | 8,669.03 | 6,631.70 | 6,504.13 |
| 259,840 | 4 | **9,291.76** | 8,669.20 | 6,634.89 | 6,518.19 |

Compared with U, V gained a median **22.2%** in aggregate inference decode but lost **8.1%** in cold prefill. Compared with D, M gained **28.7%** in aggregate inference decode and **0.55%** in cold prefill. M had lower mean inference TTFT in 14 of 17 pairs. These are medians of matched percentage changes, with one vote per workload, not pooled rates or significance tests.

## Serving profiles

| Key | Model and preset | Lanes | Context limit | Requested shared FP8 KV tokens |
|---|---|---:|---:|---:|
| U | Qwen4-35B-A3B NVFP4 FastQ-RHT16, upstream DFlash2 | 8 | 262,144 | 524,288 or 1,572,864 |
| V | Same Qwen4, GameAsset-Infer V7-style DFlash2 | 10 | 262,144 | 1,572,864 |
| M | NemoChonk Preview NVFP4, adaptive MTP | 8 | 524,288 | 2,097,152 |
| D | Same NemoChonk, DFlash2 | 8 | 524,288 | 2,097,152 |

- **Qwen4:** U used upstream `ea9ad3e0` with 4 GiB of host cache. Only 65,536 c8/c10, 128,768 c8 and 259,840 c4 used its larger pool. V used fork `c4e6e566`, 16 GiB of host cache and FP16 GDN state. Both used the IncoAI draft, a 63-token n-gram, A4/A8 and 4,096-token chunks. Physical KV included an extra 64-token page per lane.
- **NemoChonk:** Both used a **non-stock** build of upstream `ea9ad3e0`. Two stock attempts stopped when telemetry timed out during the 53.5 GiB allocation. The replacement mapped 428 resident 128 MiB device chunks into one contiguous weight region, without offload or kernel changes. Both used 20,480-token prefill and automatic n-grams. M used no companion and the model's default DRY setting. D used a five-layer 717.4 MiB companion, automatic trees and DRY multiplier zero.
- **Scope:** All four used a 600 s pending timeout. Checkpoints, tokenizers, tuning, lane counts and cache budgets differ. These results compare serving presets, not individual kernels or speculation algorithms in isolation.

## Coverage and exclusions

[Aggregates](measurements.json) follow the same column order for each phase. U, V, M and D map to `upstream`, `v7`, `mtp` and `dflash`. [llama-benchy 0.4.0](https://github.com/eugr/llama-benchy) used API latency, adaptive prompts, prefix caching, pp2048 and tg128. Corpus slices and seeds varied. Depth and prompt sizes are nominal. Each phase has three batch runs and 3 × c request samples per profile. Nearest-rank p95 is the maximum for fewer than 20 samples. Treat tails as descriptive.

The 68 optimized cells contain 68 inference and 48 cold rows: **1,428 measured requests** excluding warmups. All inference outputs reached 128 tokens. Four cold requests ended normally before 128: V at 65,536 c2/c8/c10 (82/83/89 tokens) and U at 259,840 c4 (73). No retained request failed.

Three Qwen4 attempts stopped before measurement during allocation checks, readiness or monitoring. At 128,768 c8, an MTP stream returned HTTP 500 despite apparent client success. We discarded the entire cell and used a complete independent rerun of both phases. The 17 planned [QAT workloads](https://github.com/ryanbtv/evals/issues/22) remain unscored because the matching artifacts were unavailable.

### Memory, temperature and smoke checks

These are observed extrema across measured attempts, including both MTP attempts. Available memory is unified-memory headroom, not model footprint. No thermal trip or throttling was observed. D came within 0.459 GiB of the 14 GiB runtime floor at 259,840 c4.

| Preset | Minimum available GiB | Peak board °C | Peak GPU °C |
|---|---:|---:|---:|
| U, smaller pool | 54.94 | 81.7 | 73 |
| U, larger pool | 44.03 | 82.8 | 74 |
| V | 31.98 | 84.2 | 75 |
| M | 21.674 | 80.3 | 73 |
| D | 14.459 | 80.7 | 76 |

At temperature zero, each Qwen4 preset passed 4/6 strict answers (two formatting misses) and each NemoChonk preset passed 6/6. All four passed two typed tool-call checks and two static result turns. No tool ran. This small smoke test cannot establish general quality.

Across 357 measured requests per NemoChonk preset, M accepted 17,817 of 32,088 draft tokens (55.53%) and D accepted 9,607 of 31,101 (30.89%). These pooled counts exclude n-gram tokens from both numerator and denominator.

## Earlier single-lane trial (unranked)

The original Qwen4 FastQ MTP trial used one lane, INT8 KV, a 131,072-token context limit and a different request path. Its four completed workloads add 36 measured requests outside the optimized matrix. Both c4 context warmups (65,536 and 128,768) timed out in the queue (HTTP 503), so neither has a rate. The deepest optimized workload would not fit.

The table shows follow-ups. The JSON also contains the cold loads. A null pool size means automatic allocation. Null draft counts mean unavailable, not zero.

| Depth | c | Aggregate decode (tokens/s) | Per stream (tokens/s) | Mean TTFT (ms) |
|---:|---:|---:|---:|---:|
| 65,536 | 1 | 150.30 | 150.30 | 373.00 |
| 65,536 | 2 | 85.13 | 145.19 | 1,465.85 |
| 128,768 | 1 | 143.92 | 143.92 | 400.50 |
| 128,768 | 2 | 11.55 | 144.08 | 17,581.44 |

At 128,768 c2, four of six follow-ups missed the prefix cache. Individual streams still averaged 144.08 tokens/s, but the batch delivered just 11.55 tokens/s.

For the earlier serving systems, see [Four models on DGX Spark](../dgx-four-models/README.md). This study keeps its own workload grid rather than collapsing different depths and cache conditions into the general leaderboard.
