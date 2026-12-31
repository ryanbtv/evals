# Archived installed-C recipe (historical snapshot)

Recovered 2026-12-30 from dgx01 `~/evals/recipes/qwen4-tuning/ce/installed-C.yml`
(read-only). This is the recipe as installed in the dgx01 evals tree at
recovery time (2026-12-30), kept as a historical snapshot of the installed
state. It is not an active launcher in this repo.

## File and source hash (sha256, verified after copy)

| File | Source on dgx01 | sha256 |
| --- | --- | --- |
| `installed-C.yml` | `~/evals/recipes/qwen4-tuning/ce/installed-C.yml` | `f74a48d40f21a29b062b2d935cebd4419c3796e7eb1e52fde35cf019e4627052` |

## Relationship to the tracked recipe

- Closest tracked match: `recipes/RadixArk_Qwen4-35B-A3B-NVFP4/tuning/C-dflash2-chunk16k.yml`
  (sha256 `4767b9cf18988a71d0542accf6198b43057cc43f99318bccf46660e1a9262cdb`).
- The only difference is one line: `served_model_name` is `qwen4-35b-a3b`
  here vs `qwen4-35b-a3b-tuneC` in the tracked tuning C. No other content
  differs.
- No exact tracked match exists for `f74a48d4` (verified by hashing every
  tracked file under `recipes/`), so recovery under the task condition
  "only if no exact existing tracked match" applies. The verify task
  (recover-unique-recipe-inputs) had recommended exclusion as redundant;
  this archive keeps the installed-state record with the one-line delta
  documented. The catalog task may drop it if the owner prefers.

## Provenance notes

- SGLang recipe, `lmsysorg/sglang` container pinned by digest
  (`ee7b5f2e97a6...`, qwen4-arm64, 2026-12-04); model
  `RadixArk/Qwen4-35B-A3B-NVFP4` rev `7d83fac3` per the tracked tuning C.
- No `mods:` references; self-contained.

## Public-safety check

Grep for host paths (`/home/`, `/Users/`), passwords, API keys, secrets and
private keys: no matches.
