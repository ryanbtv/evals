# Qwen4-35B-A3B NVFP4 recipe tuning (2026-12-04)

Harness: ~/evals/bench/run (same config.yaml for every run). Tool eval forces temperature 0, so recipe sampling defaults do not affect the tools score.

| Run | Change vs baseline | tg c1 64K | tg c1 254K | pp c1 64K | pp c1 254K | Agg tg c2 64K | MTP accept len | Tools (mean of 3) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| baseline 20261204T035609Z | MTP 3/1/4, auto KV (fp4), max-running 48 | 43.8 | 44.7 | 3551 | 1724 | 52.2 | 2.62 | 87 (88.7) |
| A 20261204T131021Z | fp8 KV, MTP 2/1/3, max-running 8 | 49.5 | 41.8 | 2327 | 31 (anomaly) | 62.0 | 2.40 | 88 (88.7) |

## Notes
- A: decode +13% at 64K c1, tools score identical within noise; prefill numbers noisy (254K c1 pp=31 looks like a measurement artefact, c2 cell shows 984).
- B (running): A + DFlash2 draft RadixArk/Qwen4-35B-A3B-Dflash2 (block 8, block verification, bf16 draft KV).
| B 20261204T145159Z | A + DFlash2 draft (block 8, block verify), no MTP | 67.2 | 58.0 | 1264 | 933 | 40.9 | 3.38 (DFlash) | 89 (89.0) |

- B: decode +53% vs baseline at 64K c1, +30% at 254K; tools best so far (89, deployability 82, responsiveness 67). Prefill c1 64K drops to 1264 (draft adds prefill work); TTFT 64K c1 9.9 s vs 0.6 s baseline.
- C (running): B + --chunked-prefill-size 16384 to recover prefill.
| C 20261204T164606Z | B + chunked-prefill 16384 | 67.7 | 62.5 | 3546 | 1829 | 16.7 | 3.37 (DFlash) | 87 (88.0) |

- C: recovers baseline prefill (3546 / 1829) and TTFT 0.58 s at 64K c1 while keeping DFlash decode. Tools 88 mean, same as B within CI. c2/c4 cells swing a lot run to run (prefill contention), so treat them as noisy.
- D (running): C + --enable-mixed-chunk, aimed at the c2/c4 prefill collapse.
| D 20261204T184617Z | C + --enable-mixed-chunk | FAIL | | | | | | |

- D: server crashed at the first c4 cell (CUDA device-side assert in TensorCompare). --enable-mixed-chunk is not usable with DFLASH in this SGLang build. Dropped.
- E (running): C with DFlash block size 6 instead of 8 (accept len ~3.4, so a shorter block wastes less verify work).
| E 20261204T185438Z | C + DFlash block 6 | 67.3 | 65.5 | 1253 | 957 | 94.8 | 3.18 (DFlash) | 89 (88.3) |

- E: equal to C within noise (c1 decode 67 both; tools 88.3 vs 88.0 mean). Lower accept len (3.18 vs 3.37).
- Prefill c1 flips between ~1250 and ~3550 across identical-prefill configs (B 1264, C 3546, E 1253; E c2 3728 vs C c2 228): prefix-cache/scheduling noise in llama-benchy, not a config effect. Decode tok/s and tools score are the reliable signals.

## Decision
Installed C (DFlash2 block 8 = model-card default, fp8 KV, max-running 8, chunked prefill 16384) as recipes/RadixArk_Qwen4-35B-A3B-NVFP4/RadixArk_Qwen4-35B-A3B-NVFP4.yml (served name: qwen4-35b-a3b). The original recipe is tuning/baseline.yml.
Not pursued: mixed-chunk (crashes with DFLASH), MTP tuning (DFlash beats it by ~35% decode), sampling defaults (tool eval runs at temperature 0).

## C vs E decode-only check (2026-12-04, live server, case-studies/radixark-qwen4-c-vs-e/decode_test.py)
Single request, temperature 0, thinking off, 512 output tokens, 3 reps x 4 prompts (2 no-context, ~51-63K, ~188-191K). Raw rows: case-studies/radixark-qwen4-c-vs-e/C-run1.json, case-studies/radixark-qwen4-c-vs-e/E-run1.json.

| | no-ctx tg | ~57K tg | ~190K tg | all-12 mean tg | ~57K pp | ~190K pp |
|---|---:|---:|---:|---:|---:|---:|
| C (block 8) | 86.7 | 61.1 | 61.4 | 74.0 | ~4110 | ~3885 |
| E (block 6) | 84.0 | 65.9 | 64.7 | 74.7 | ~4080 | ~3875 |

Result: tie (0.9% overall; per-cell spread +/-10 tok/s within a config). Kept C installed. Prefill here is stable (~4.1K / ~3.9K), so the llama-benchy c1 prefill swings were harness noise.
