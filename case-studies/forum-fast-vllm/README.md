# Qwen4-35B-A3B NVFP4 forum-fast (vLLM): measurement images and CSV

Published measurement artifacts for the staged forum-fast vLLM recipe
(`recipes/staged-forum-fast/qwen4-35b-a3b-nvfp4-forum-fast.yaml`,
image `myllmbox/qwen4-35b-a3b-vllm:v1.1`). Staged 2026-12-09, deployed for
testing 2026-12-10, production boot recipe from 2026-12-11 until the
2026-12-30 observation repointed the boot unit to NemoChonk
(see `recipes/staged-forum-fast/STAGED.md`).

## Files

| File | Content |
|---|---|
| `llama-benchy1.png` | llama-benchy throughput chart. |
| `temperature1.png` | Temperature sampling trial chart. |
| `tool-eval-bench.png` | tool-eval-bench result chart. |
| `benchmark_qwen4-35b-a3b-nvfp4-forum-fast_spark-arena-v2_tp1.csv` | spark-arena-v2 tp1 benchmark rows. |

## Provenance

Moved from `recipes/staged-forum-fast/` to this directory on 2026-12-30 to
separate benchmark output from recipe inputs. Contents are unchanged, byte
for byte, including binaries and file modes. The harness run of the same
recipe is `runs/20261210T060333Z--qwen4-35b-a3b-nvfp4-forum-fast/`.
