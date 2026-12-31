# Recipe catalog

`recipes/` holds the SparkRun recipe inputs this repo runs. One directory per
model: the recipe `<slug>.yml` (or `.yaml`), the `mods/` it references (paths
resolve relative to the recipe), and any per-model docs. A flat name like
`RadixArk_Qwen3.8-27B-NVFP4.yml` also sits directly in `recipes/`.

Launcher: `./bench/run-sparkrun <recipe-path>` (legacy Sparkrun driver). The
active evals harness is `./bench/run` (OpenCode runner); it does not need a
recipe. Run `sparkrun run <recipe>` directly on the Spark for serving.

Counts below are real input files, not benchmark exports. Benchmark artifacts
live under [`case-studies/`](../case-studies/) and published runs under
[`runs/`](../runs/); they are not recipes. Current recipe YAMLs: 16 — 13
measured with published runs; the main RadixArk Qwen4 YAML has no dedicated
run (it is tuning C plus `--enable-metrics`), `D-mixed-chunk` failed (server
crash), and `UD-Q8_K_XL` is untested. Archived historical YAMLs: 8. One
run-only recipe exists outside the repo (MTP, below).

## SGLang (8 files)

| Recipe | Model / status |
|---|---|
| [`RadixArk_Qwen3.8-27B-NVFP4.yml`](RadixArk_Qwen3.8-27B-NVFP4.yml) | Qwen3.8-27B NVFP4, DSpark speculative decoding, tp1. Flat file in `recipes/`. Benchmark export: [case-studies/radixark-27b-default-tp1/](../case-studies/radixark-27b-default-tp1/). Runs: `runs/20261025T*--radixark_qwen3.8-27b-nvfp4/`. |
| [`RadixArk_Qwen4-35B-A3B-NVFP4/RadixArk_Qwen4-35B-A3B-NVFP4.yml`](RadixArk_Qwen4-35B-A3B-NVFP4/RadixArk_Qwen4-35B-A3B-NVFP4.yml) | Qwen4-35B-A3B NVFP4 main recipe: tuning variant C plus `--enable-metrics`, `served_model_name: qwen4-35b-a3b` (C serves `qwen4-35b-a3b-tuneC`). No dedicated run; the 2026-12-04 C run used `tuning/C-dflash2-chunk16k.yml`. Current best as of 2026-12-04; SGLang fallback for forum-fast. See [README](RadixArk_Qwen4-35B-A3B-NVFP4/README.md). |
| [`tuning/baseline.yml`](RadixArk_Qwen4-35B-A3B-NVFP4/tuning/baseline.yml) | MTP 3/1/4, auto fp4 KV. Measured 2026-12-04. |
| [`tuning/A-fp8kv-spec2.yml`](RadixArk_Qwen4-35B-A3B-NVFP4/tuning/A-fp8kv-spec2.yml) | fp8 KV, MTP 2/1/3. Measured. |
| [`tuning/B-dflash2.yml`](RadixArk_Qwen4-35B-A3B-NVFP4/tuning/B-dflash2.yml) | A + DFlash2 draft (block 8). Measured. |
| [`tuning/C-dflash2-chunk16k.yml`](RadixArk_Qwen4-35B-A3B-NVFP4/tuning/C-dflash2-chunk16k.yml) | B + chunked-prefill 16384. Measured; the main recipe adds `--enable-metrics` to this. |
| [`tuning/D-mixed-chunk.yml`](RadixArk_Qwen4-35B-A3B-NVFP4/tuning/D-mixed-chunk.yml) | C + `--enable-mixed-chunk`. **Failed**: server crash (CUDA device-side assert); not usable with DFLASH in this SGLang build. Kept for the record. |
| [`tuning/E-dflash-block6.yml`](RadixArk_Qwen4-35B-A3B-NVFP4/tuning/E-dflash-block6.yml) | C with DFlash block 6. Measured. |

Tuning results and decisions: [`tuning/TUNING.md`](RadixArk_Qwen4-35B-A3B-NVFP4/tuning/TUNING.md).
C vs E decode-only rows: [case-studies/radixark-qwen4-c-vs-e/](../case-studies/radixark-qwen4-c-vs-e/).
Runs: `runs/20261204T*`.

## vLLM (5 files)

| Recipe | Model / status |
|---|---|
| [`Qwen3.8-Flash-Next-125B-A5B-INT4/Qwen3.8-Flash-Next-125B-A5B-INT4.yml`](Qwen3.8-Flash-Next-125B-A5B-INT4/Qwen3.8-Flash-Next-125B-A5B-INT4.yml) | Flash-Next 125B-A5B INT4, `eugr/spark-vllm-b12x` pinned digest, `mods/flashnext-int4-b12x`. Run: `runs/20261026T052146Z--*`. |
| [`Qwen3.8-Flash-Next-FP4-Local/Qwen3.8-Flash-Next-FP4-Local.yml`](Qwen3.8-Flash-Next-FP4-Local/Qwen3.8-Flash-Next-FP4-Local.yml) | Flash-Next FP4 local, `eugr/spark-vllm-b12x` pinned digest. Run: `runs/20261029T232042Z--*`. |
| [`qwen38-flash-next-int4-fast-upstream/qwen38-flash-next-int4-fast-upstream.yml`](qwen38-flash-next-int4-fast-upstream/qwen38-flash-next-int4-fast-upstream.yml) | Single-node fast-upstream conversion of the b12x recipe; `model_revision` pinned `8b145d7f`. `mods/flashnext-int4-b12x`. Run: `runs/20261031T100855Z--*`. Attempt variants: [archive/bench-four/](archive/bench-four/). |
| [`qwen38-flash-next-tensorfold-flash3/qwen38-flash-next-tensorfold-flash3.yml`](qwen38-flash-next-tensorfold-flash3/qwen38-flash-next-tensorfold-flash3.yml) | TensorFold 0.6.6 flash-3. **Not self-contained**: needs host tool files and a locally built image (see its [README](qwen38-flash-next-tensorfold-flash3/README.md)). Run: `runs/20261031T023355Z--*`. |
| [`staged-forum-fast/qwen4-35b-a3b-nvfp4-forum-fast.yaml`](staged-forum-fast/qwen4-35b-a3b-nvfp4-forum-fast.yaml) | Qwen4-35B-A3B NVFP4 forum-fast, third-party `myllmbox` image pinned by digest. Staged 2026-12-09, deployed 2026-12-10, production boot recipe 2026-12-11 until the 2026-12-30 observation repointed the boot unit to NemoChonk; full history in [STAGED.md](staged-forum-fast/STAGED.md). Measurement images/CSV: [case-studies/forum-fast-vllm/](../case-studies/forum-fast-vllm/). Run: `runs/20261210T060333Z--*`. |

## llama.cpp (3 files)

| Recipe | Model / status |
|---|---|
| [`unsloth_Qwen4-35B-A3B-GGUF/unsloth_Qwen4-35B-A3B-UD-Q4_K_XL.yml`](unsloth_Qwen4-35B-A3B-GGUF/unsloth_Qwen4-35B-A3B-UD-Q4_K_XL.yml) | UD-Q4_K_XL GGUF, mainline llama.cpp b13004 pinned digest. Measured; weakest quant. |
| [`unsloth_Qwen4-35B-A3B-GGUF/unsloth_Qwen4-35B-A3B-UD-Q6_K_XL.yml`](unsloth_Qwen4-35B-A3B-GGUF/unsloth_Qwen4-35B-A3B-UD-Q6_K_XL.yml) | UD-Q6_K_XL GGUF. Measured. |
| [`unsloth_Qwen4-35B-A3B-GGUF/unsloth_Qwen4-35B-A3B-UD-Q8_K_XL.yml`](unsloth_Qwen4-35B-A3B-GGUF/unsloth_Qwen4-35B-A3B-UD-Q8_K_XL.yml) | UD-Q8_K_XL. **Recipe only, not tested.** |

Quality harness (`qeval.py`, `compare.py`, datasets) stays at
[`unsloth_Qwen4-35B-A3B-GGUF/quality/`](unsloth_Qwen4-35B-A3B-GGUF/quality/) —
`bench/opencode_runner.py` hardcodes that path as `QUALITY_DIR`. Published
aggregates: [case-studies/gguf-quality/](../case-studies/gguf-quality/).
Verdict and study: [README](unsloth_Qwen4-35B-A3B-GGUF/README.md).

## Not a YAML recipe (2 directories)

- [`glimmer-15-dense/`](glimmer-15-dense/) — Muse Glimmer 1.5 Dense: a direct
  vLLM container recipe documented in its [README](glimmer-15-dense/README.md)
  with [overlay.sha256](glimmer-15-dense/overlay.sha256). No recipe YAML.
  Case study: [glimmer-15-dense](../case-studies/glimmer-15-dense/README.md)
  and [qualification](../case-studies/glimmer-15-dense/qualification.md).
- [`infernix/`](infernix/) — Infernix serving profiles: sanitized launch
  records (9 profile JSONs, pin manifests, resident build patch), **not
  runnable recipes**; binaries and weights live outside this repo. Provenance
  and upstream pins: [infernix/README.md](infernix/README.md). Case study:
  [infernix-dgx-spark](../case-studies/infernix-dgx-spark/README.md).

## Archived (historical snapshots, not active launchers)

[`archive/`](archive/) — recovered 2026-12-30 from dgx01, read-only, each with
a provenance README and sha256 pins. Sanitized files are records, not
deployable launchers.

| Dir | Contents | Status |
|---|---|---|
| [archive/bench-four/](archive/bench-four/) | 2 attempt yamls of the fast-upstream recipe (reduced memory, eager mode). | Historical; mods identical to the tracked fast-upstream copy (linked, not copied). |
| [archive/flashnext-fast/](archive/flashnext-fast/) | 2 two-node b12x yamls + recovered `mods/fst-ep-local` and the historical `mods/flashnext-int4-b12x` set. | Historical. Gaps: `./run-recipe.py` harness missing everywhere; no `model_revision` pin; archived `run.sh` (`3c348873`) matches neither in-repo copy. |
| [archive/installed-c/](archive/installed-c/) | 1 yaml, the dgx01 installed state of tuning C. | Historical; one-line `served_model_name` delta vs tracked C. |
| [archive/nemochonk-boot/](archive/nemochonk-boot/) | 2 sanitized boot-chain yamls observed 2026-12-30. | **Not deployable** (host paths replaced); records the observed boot config; the running service is managed outside this repo. See [STAGED.md](staged-forum-fast/STAGED.md) 2026-12-30 observation. |
| [archive/qat-recheck/](archive/qat-recheck/) | 1 yaml, QAT re-check config. | Historical; **blocked** — weights gated (HTTP 401); byte-identical to the GameAsset-Infer fork copy; container image local-only. |

## Run-only and retired versions

- **MTP (Qwen3.8-Flash-Next UD-Q4_K_XL with shared MTP head)**: run-only. The
  source of truth is the external hq Ansible inventory on dgx01
  (`~/sparkrun-recipes/hq/qwen38-flash-next-ud-q4kxl-mtp.yml`); no copy of it
  is kept in this repo. What this repo holds is the published run snapshot
  [`runs/20261105T040939Z--qwen38-flash-next-ud-q4kxl-mtp/recipe.yml`](../runs/20261105T040939Z--qwen38-flash-next-ud-q4kxl-mtp/recipe.yml),
  which is **not verbatim**: its line-38 `benchmark.tokenizer` value is
  `<redacted>` by the harness sanitizer, where the hq source carries the real
  model id (summary:
  [runs/20261105T040939Z--qwen38-flash-next-ud-q4kxl-mtp/](../runs/20261105T040939Z--qwen38-flash-next-ud-q4kxl-mtp/)).
- **Known drift, runs vs Git history** (datestamped; run snapshots keep the
  values measured, tracked recipes keep later edits):
  - forum-fast: run snapshot
    [`runs/20261210T060333Z--qwen4-35b-a3b-nvfp4-forum-fast/recipe.yml`](../runs/20261210T060333Z--qwen4-35b-a3b-nvfp4-forum-fast/recipe.yml)
    has `MBX_DEPTH_START "7"` and `MBX_DEPTH_CEIL "[4 -> 6, 8 -> 5]"`; the
    tracked recipe carries the 2026-12-12 dgx01 edits (`"4"`,
    `"[2 -> 5, 3 -> 4, 5 -> 3]"`), synced in commit `e9347a3`.
  - fast-upstream: the run snapshot
    [`runs/20261031T100855Z--qwen38-flash-next-int4-fast-upstream/recipe.yml`](../runs/20261031T100855Z--qwen38-flash-next-int4-fast-upstream/recipe.yml)
    pins `model_revision b880593b`; the tracked recipe pins `8b145d7f` (commit
    `e9347a3`).
  - b12x `run.sh`: the archived historical variant `3c348873`
    ([archive/flashnext-fast/](archive/flashnext-fast/)) matches neither the
    `Qwen3.8-Flash-Next-125B-A5B-INT4` copy (`98cabe6e`) nor the
    fast-upstream copy (`7797a563`); the other three mod files match the
    INT4-directory copy.

## Conventions

- Keep edits in this repo so runs stay reproducible; everyone sharing the
  harness takes recipes from here.
- Recipe YAMLs and mods are historical inputs: do not rewrite them. Record
  later changes as new dated files or in run summaries.
- Published benchmark output goes under `runs/` or `case-studies/`, never into
  `recipes/`. Generated working output (`quality/out/`, `quality/ifeval_lib/`)
  is gitignored; committed datasets under `quality/data/` stay tracked.
