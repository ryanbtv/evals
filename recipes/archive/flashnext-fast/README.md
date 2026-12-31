# Archived Flash-Next b12x recipes (historical snapshots)

Recovered 2026-12-30 from dgx01 `~/src/flashnext-fast/` (read-only). These are
historical recipe snapshots, not active launchers. The two-node b12x recipe was
the live serving recipe before the single-node fast-upstream conversion
(`recipes/qwen38-flash-next-int4-fast-upstream/`) superseded it.

## Files and source hashes (sha256, verified after copy)

| File | Source on dgx01 | sha256 |
| --- | --- | --- |
| `qwen3.8-flash-next-int4-b12x.yaml` | `~/src/flashnext-fast/qwen3.8-flash-next-int4-b12x.yaml` | `808c86332b3f65574b58303e1c6af64738ba56425fca22ac3303712359aa8901` |
| `qwen3.8-flash-next-int4-b12x-solo.yaml` | `~/src/flashnext-fast/qwen3.8-flash-next-int4-b12x-solo.yaml` | `42eafe8437441f8efd6057c7a51585a04aa98ecacabb48ce3f22dace6839014c` |
| `mods/fst-ep-local/patch_fst.py` | `~/src/flashnext-fast/fst-ep-local/patch_fst.py` | `8a348021044b8d7b92c405b6caf9af398321f2f75f9e6a1f2eaa1307402fd285` |
| `mods/fst-ep-local/run.sh` | `~/src/flashnext-fast/fst-ep-local/run.sh` | `e19bc0e851267a8618d16dbc45abc6ddb5bcf2c0aacf2a78e5845258225165c0` |
| `mods/flashnext-int4-b12x/build_views.py` | `~/src/flashnext-fast/flashnext-int4-b12x/build_views.py` | `a32396752f4ad7378ea69b5dcdfb4c650365cb74d50938db347cc640c7b7133b` |
| `mods/flashnext-int4-b12x/patch_b12x.py` | `~/src/flashnext-fast/flashnext-int4-b12x/patch_b12x.py` | `551867b14e97c25aabfebcfe074da4d6c2c16826464ca1637070a99d2691c3f7` |
| `mods/flashnext-int4-b12x/run.sh` | `~/src/flashnext-fast/flashnext-int4-b12x/run.sh` | `3c3488737ba44c6a9ac418b4b5633b9785b5e7e9f0f6702710114b1fffa180bd` |
| `mods/flashnext-int4-b12x/vllm_fp8_hybrid.py` | `~/src/flashnext-fast/flashnext-int4-b12x/vllm_fp8_hybrid.py` | `2e166a8e1565ef6a74c94458fdb859de546bb0c277fb49e62dfcebd6a63430aa` |

## Dependency verdicts

- `mods/fst-ep-local` was absent from the repo; recovered here (two-node recipe
  loads expert-filtered weights through it).
- `mods/flashnext-int4-b12x`: the repo carries two divergent in-repo copies
  (`recipes/Qwen3.8-Flash-Next-125B-A5B-INT4/mods/` and
  `recipes/qwen38-flash-next-int4-fast-upstream/mods/`). The archived dgx01 set
  is the exact historical set: `patch_b12x.py` (551867b1), `build_views.py`
  (a3239675) and `vllm_fp8_hybrid.py` (2e166a8e) match the INT4-directory
  copy; the archived `run.sh` (3c348873) matches neither in-repo copy
  (98cabe6e / 7797a563). The archived copy preserves the historical variant.
- Missing harness: the b12x header references `./run-recipe.py`, which exists
  neither in this repo nor in dgx01 `~/src/flashnext-fast` (that directory has
  `bench.sh`/`serve.sh` instead). The recipe text is preserved; full run
  reproducibility of the historical launch is not.
- No `model_revision` pin in either recipe (the mod resolves the HF-cache
  snapshot). The tracked fast-upstream recipe pins
  `model_revision: 8b145d7f6505f71521a73646c268e51f6af532e4`.
- Container `vllm-node-b12x` is a locally built image (not a pinned public
  digest); the recipes assume the model is present in the Hugging Face cache
  via the single-node `setup.sh` referenced in the recipe comments.

## Public-safety check

Grep for host paths (`/home/`, `/Users/`), passwords, API keys, secrets and
private keys: no matches in any file above. Comments reference `~`-relative
paths and public Hugging Face ids only.
