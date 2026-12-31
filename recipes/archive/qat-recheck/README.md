# Archived QAT-recheck recipe (historical snapshot)

Recovered 2026-12-30 from dgx01 `~/qwen4-matrix-H83iJiuM/qat-recheck/recipe.yaml`
(read-only). Historical snapshot of the QAT re-check launch configuration;
not an active launcher.

## File and source hash (sha256, verified after copy)

| File | Source on dgx01 | sha256 |
| --- | --- | --- |
| `recipe.yaml` | `~/qwen4-matrix-H83iJiuM/qat-recheck/recipe.yaml` | `52fe1a8a59ed063c4d84c11a452509ed53769eea3975ac4c420ea397cd5c5edf` |

## Provenance notes

- The same bytes also exist in the GameAsset-Infer clone on dgx01 at
  `~/qwen4-matrix-H83iJiuM/GameAsset-Infer-c4e6e56648142e397705c667493fe8f934f00e8e/recipes/spark-arena/gameasset-qwen4-35b-a3b-nvfp4-qat-gb10.yaml`
  (identical sha256). The clone is a third-party Apache-2.0 fork; only this
  recipe yaml is archived here, no clone code is vendored.
- No `mods:` references; the recipe is self-contained.
- Container `gameasset-infer-gb10-v11:local` is a locally built image (not a
  pinned public digest). Model and draft ids are public Hugging Face ids
  (`GameAsset-dev/Qwen4-35B-A3B-NVFP4-QAT`,
  `eugene-kamenev/Qwen4-35B-A3B-DFlash2-Infernix`). `/models/...` paths are
  container-internal mount paths, not host paths.
- The build command comment pins the upstream source
  (`github.com/studie-tech/GameAsset-Infer`, Apache-2.0) and the draft model;
  no invented commands.

## Public-safety check

Grep for host paths (`/home/`, `/Users/`), passwords, API keys, secrets and
private keys: no matches. The `INFERNIX_Q8_A8_MIN_TOKENS` entry is an
environment-variable name, not a credential.
