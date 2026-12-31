# Unsloth Qwen4-35B-A3B GGUF vs RadixArk NVFP4: published quality aggregates

Published qeval quality aggregates for the Unsloth GGUF recipes
(`recipes/unsloth_Qwen4-35B-A3B-GGUF/`) against the RadixArk NVFP4 target.
These are the committed summary scores; raw completions stay on the Spark
and are not in this repository.

## Files

| File | Content |
|---|---|
| `nvfp4/` | RadixArk NVFP4: `scores.json`, `ifeval_scores.json`, `meta.json`, `DONE`. |
| `q4/` | UD-Q4_K_XL: same four files. |
| `q6/` | UD-Q6_K_XL: same four files. |
| `compare.txt` | Full paired-comparison table (`compare.py out/nvfp4 out/<name>` output). |

## Provenance

Moved from `recipes/unsloth_Qwen4-35B-A3B-GGUF/quality/out/` and
`recipes/unsloth_Qwen4-35B-A3B-GGUF/quality/compare.txt` to this directory
on 2026-12-30 to separate published benchmark output from recipe inputs.
Contents are unchanged, byte for byte.

The quality harness itself stays at its consumer path:
`recipes/unsloth_Qwen4-35B-A3B-GGUF/quality/` keeps `qeval.py`,
`compare.py`, `status.sh`, `wait.sh`, `ifeval_score.sh`, and the committed
`data/` datasets. `bench/opencode_runner.py` hardcodes that directory as
`QUALITY_DIR`. New working runs write to a fresh `out/<name>/` directory
there; that directory is gitignored as generated working output. This
directory holds only the published copies and is safe to read offline
without writing over it.
