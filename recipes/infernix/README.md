# Infernix serving profiles (dgx01, December 2026)

Portable launch records for [case-studies/infernix-dgx-spark](../../case-studies/infernix-dgx-spark/README.md)
(columns U, V, M, D) and the other Infernix variants found on dgx01. These are
**launch records, not runnable recipes**: the serve binaries and model weights live on
dgx01 or in public model repos pinned below. Upstream engine config lives in the pinned
public repo and is linked, not vendored.

Collected 2026-12-30, read-only, from the DGX Spark host. No live changes.

## Archived files and provenance

Originals hash-verified on dgx01. Sanitized copies replace host paths per the table at
the bottom; every changed line was diff-verified to be a substitution only.

| Local file | Case-study column | dgx01 source | Original sha256 | Sanitized sha256 |
|---|---|---|---|---|
| `profiles/qwen4-upstream.json` | U, smaller pool (524,288) | `~/qwen4-matrix-H83iJiuM/profiles/upstream.json` | `c91a37cf7a120cd981afe1f8ea63f593aa992fa68dd9550072aa1d06985d8787` | `ef683054cc061efdf1460992718035a37e2df92b3286b317fb0d664d42c98f7f` |
| `profiles/qwen4-upstream-expanded.json` | U, larger pool (1,572,864) | `~/qwen4-matrix-H83iJiuM/profiles/upstream-expanded.json` | `2b11cfb37e9ec1c3d5bf349315659b4499929b313b1d6711d4b1999e926e4d7a` | `14edbdcf278d0d1ca024ba8563f40cdc2fa304cdc363246fe993fca325213dff` |
| `profiles/qwen4-v7.json` | V (GameAsset-Infer V7-style) | `~/qwen4-matrix-H83iJiuM/profiles/v7.json` | `d2cc95c6ffa5cd255ca28ff2a620b270ccc690e5b1176ccf8f670e428bfab605` | `1ec43e5af0751df511cec1d28de712370ca276020a25a5a08c4fd3b624da8168` |
| `profiles/qat-blocked.json` | QAT variant, `blocked: true` | `~/qwen4-matrix-H83iJiuM/profiles/qat.json` | `c397ba5a3f147aa5f055072e47974d5d0d0245a386aedb9becc03dfb85930780` | `bb77c4d55eae76ebdf4ea11b8d13c39fdef490fe451517af82dba0f8d798e295` |
| `profiles/qwen4-original-single-lane.json` | Earlier single-lane trial (unranked) | `~/qwen4-matrix-H83iJiuM/profiles/original.json` | `a74af4d51504c3f0074066e8c3bb6dc78b9898d7d8b1a04be08f6cf766bd0fb6` | `5120700b38cd0bf8a00b13ff0e2fa3c85d870ea4adee1cea6ec3fdb70b6a71ff` |
| `profiles/nemochonk-mtp-resident.json` | M (measured) | `~/nemochonk-matrix-lvJ8SC35/resident-profiles/mtp.json` | `c9c29e109cd7e56d1790c6f2aa861773fcc0ce4193dc2b0e9bad1513a2db347b` | `c9133710c60e130613ef75e00442dc23f354ee11fc3527af89aa81bd239f6ab0` |
| `profiles/nemochonk-dflash-resident.json` | D (measured) | `~/nemochonk-matrix-lvJ8SC35/resident-profiles/dflash.json` | `bfbbf635ec5bb5659351b1ab2be177586ff8547bb57956cc440b3dbb821bdba4` | `ddab75cd1ff23913f842f0e55f56a13fd85cdf59152cd3ed9510a8c15dda2caf` |
| `profiles/nemochonk-mtp-stock.json` | M stock attempt (not measured) | `~/nemochonk-matrix-lvJ8SC35/profiles/mtp.json` | `a631f3813e1776a35eb4f9da19d1b62c6a26cf72d68f0baf905c0300a59d458a` | `7581df11f435806b66efd9a31100a31daa73bb09535e42d557fb7b4783c92d52` |
| `profiles/nemochonk-dflash-stock.json` | D stock attempt (not measured) | `~/nemochonk-matrix-lvJ8SC35/profiles/dflash.json` | `82b92f42c37127a908f9c7074a5d8044140d256acd9e307a5e39dec2bde7503d` | `8f90897c227b0dcf6b2c5dd37844662a15c3d1069e6f56effda86e3ca9a7fd3e` |
| `pins/baseline.sha256` | — | `~/qwen4-matrix-H83iJiuM/baseline.sha256` | `db77f21907fff5b39e11be16239f65d0e2b969790f6908a3ab58982ad24bc640` | verbatim |
| `pins/draft.sha256` | — | `~/qwen4-matrix-H83iJiuM/draft.sha256` | `fe6bc65a2b3a55d769a349d09ab3847b03bfa1ab7be87755af209642f9dd81b4` | verbatim |
| `pins/resident-identity.json` | — | `~/nemochonk-matrix-lvJ8SC35/resident-identity.json` | `823c7bc6f2a3d9eab7d80d744814702bdf940bf1e3909a952afecc0631418e82` | verbatim |
| `build/resident.patch` | M/D non-stock build | `~/nemochonk-matrix-lvJ8SC35/vbuild/resident.patch` | `4483138fa5d7b31c358cb55f674276469e1789a299e01ebd3faf4dadbda3e7e1` | verbatim |

Notes:

- The NemoChonk matrix `profiles/original.json` is byte-identical to the Qwen4 matrix
  `original.json` (same hash `a74af4d5...`); one trial record, archived once.
- Stock M/D attempts used the upstream-built binary
  (`<INFERIX>/build-native/apps/infernix-serve`); measured M/D used the patched
  resident binary (`<WORK-NEMOCHONK>/vbuild/native/apps/infernix-serve`). Per the case
  study, the two stock attempts stopped when telemetry timed out during the 53.5 GiB
  allocation; only the resident runs were measured.
- `pins/baseline.sha256` also pins the upstream-built serve binary (`ac4644a4...`),
  `source.tar.gz` (`719f32f2...`), and a bench-four telemetry shim (`268d3d57...`,
  out of Infernix scope).

## Upstream pins (linked, not vendored)

- Engine and config repo: `https://github.com/eugene-kamenev/Infernix-dgx-spark-gb10`
  at `ea9ad3e01c79bfb073565e9b7cc50bd9427d99f5` (dgx01 clone clean at this commit,
  `recipes/` fully tracked). The three config TOMLs referenced by the profiles:
  - `recipes/qwen4-35b-a3b-fastest.toml` — U —
    `f8a5fc03f0c6a25431099e77577ef2b60f597b5acec93cab293210da2765c37b`
  - `recipes/nemochonk-nano-mtp.toml` — M —
    `ad298d23e8075e48c9047ec12cda40df4d48ec78ae8f99baac09f71d50f7bc79`
  - `recipes/nemochonk-nano-fastest.toml` — D —
    `896573d843e4468d6cc2c0b137152853a59e9163aafb728cee9d47dad560d5ad`
- Other Infernix variants in the same repo at this commit, linked not copied: 24 more
  tracked `recipes/*.toml` (qwen3.8-fastq lane/pool variants, qwen4-35b-a3b 1m/262k/524k
  variants, inkling2-mini, nemochonk-nano-5090), 3 `recipes/experiments/*.toml`,
  `presets/*.sh` launchers, and 16 `model-cards/` entries.
- V binary source: `https://github.com/studie-tech/GameAsset-Infer` at
  `c4e6e56648142e397705c667493fe8f934f00e8e`. The dgx01 copy
  (`GameAsset-Infer-c4e6e566.../`) is a source tree without `.git`; built to
  `<WORK-QWEN4>/native`.
- Non-stock M/D build: `build/resident.patch` adds a `resident-vmm128` mapping of
  128 MiB device chunks into one contiguous weight region (no offload or kernel
  changes). 428 chunks x 128 MiB = 53.5 GiB, matching the case study. Patch sha256
  `4483138f...` equals `pins/resident-identity.json` `patch`; the measured binary
  sha256 `60469276d1b06a4371a60b4cde685058da48a6ad2cee8e7d3e0bf5d8998cfacd` equals
  its `binary`; its `commit` is `ea9ad3e0...`.
- Weights, pinned by public reference, not vendored:
  - Qwen4 main: HF `eugene-kamenev/Qwen4-35B-A3B-NVFP4-FastQ-RHT16-Infernix` at
    `a3907a25a16b38ba82c20ee1e9513c54e7789285`; `.infernix` LFS sha256
    `84d57a4b58d938610771278d68987ac37daeee3a35f9bedbb81a0a748cf660d5`
    (22,827,107,584 B); `.infernix.ngram` LFS sha256
    `ded0b4e794a18c9898ad0d84d99000a34668087658c66c6e7fef42ca856365e9`
    (20,480,462,848 B).
  - Draft: HF `agostino-code/Qwen4-35B-A3B-DFlash2-IncoAI-Infernix` at
    `e21b88a6b2e1c62f486e6f32cb0d8b26cb6e4508`; 549,501,440 B, sha256
    `6aa793c70de326259476c5ef0d12493015d0ad60254216f77301fb9214374d9c` — matches
    `pins/draft.sha256` and the local dgx01 file.
  - NemoChonk: local dgx01 weights only — Preview-NVFP4 32,000,000,000 B (plus
    `part-0001` 25,439,320,320 B), DFlash2 companion 752,301,056 B (717.4 MiB, the
    case study's five-layer companion). Public weight repo not verified in this pass.
  - QAT: `GameAsset-dev/Qwen4-35B-A3B-NVFP4-QAT` is gated — HTTP 401 from dgx01 on
    2026-12-30 (`qat-recheck` status files). See descriptive record below.

## QAT variant: descriptive record only

`profiles/qat-blocked.json` carries `blocked: true`; the weights are gated, so no
runnable recipe exists here. The only recoverable config is the published profile
`recipes/spark-arena/gameasset-qwen4-35b-a3b-nvfp4-qat-gb10.yaml` in the
GameAsset-Infer fork (Apache-2.0), byte-identical to the `qat-recheck/recipe.yaml`
copy already archived at `recipes/archive/qat-recheck/` (variants task) — cross-
reference, not duplicated here. Gaps: weights gated; container image
`gameasset-infer-gb10-v11:local` is local-only; performance figures in that yaml are
the fork's claims. The case study's 17 planned QAT workloads remain unscored.

## Harness scripts: recorded, not archived

The dgx01 Python harness (`settings.py`, `run.py`, `launch.py`, `exercise.py`,
`guard.py`, `check_assets.py`, `quality.py`, `lease*.py`, `physical*.py`) is host
glue: `sudo systemd-run` supervisors, `/proc/<pid>/cmdline` capture, session unit
names, pinned PIDs, Hugging Face cache paths. Not portable launch inputs. Hashes:

- `~/qwen4-matrix-H83iJiuM/`: settings.py `ec6428d3d428bc82ba7d3e6af6ba6c80899ded014839a67b1addae203a4c5302`,
  run.py `cc3cbf842eabfcb6387a8eecfc6efd699b440484c5ee984d4e180319f0c774f0`,
  launch.py `d61643f456079b63967a6ba520c5ef99916aefb02519ecc33434156864ec4600`,
  exercise.py `5737468e7a0f26bae622b265ad6f08341ce4f9b334b8769d920454d9fcbab7d3`,
  guard.py `de5f93c491b3db98d942547152763f329f26d8ed185cc6743a62073b21d656b5`,
  check_assets.py `708b24448b100fb1d7cd347af169f778461873c7a4cf686e2623acffcdfff226`,
  quality.py `0dd35c8732c93cf1cd4bed4b84688d836efb5e46ad17452669bce76b1590969d`
- `~/nemochonk-matrix-lvJ8SC35/`: settings.py `bbf1be81b8733d26aa47d9dfa7193e147ec0afd80753f1f9dc34f0d36b7e5220`,
  run.py `0bdce81ec33807f7fbcea28b966346e8c3efff853fba0f782cbb6bd0122d58a7`
  (both match the hashes recorded in that matrix's `stage.json`).

## Reproducibility notes

- CLI flags override the TOML configs: profiles pass `--pending-timeout-ms 600000`
  (TOMLs say 60000); U pool sizes come from `--kv-capacity`; V and QAT add explicit
  sampling, fast-path, and spec flags over the fork build.
- Benchmark corpus: llama-benchy corpus file `cc6a0b5782734ee3b9069aa3b64cc62c.txt`,
  sha256 `8a2f79a2f4601cfe6e25830c29c1a25c7a3d906285a989948117568f8077ab2c` (pinned
  in `settings.py` and `stage.json`).
- Qwen4 tokenizer: `RadixArk/Qwen4-35B-A3B-NVFP4` snapshot
  `7d83fac3c8f038eebf69d6373e332853fb5001a7`, `tokenizer-compat/tokenizer.json`,
  sha256 `acfb8b5f1aefe5b6705cb33f4bd82e0525efcd6c26658f26a15397696983262e`
  (pinned in `settings.py`).
- NemoChonk tokenizer: sha256
  `c6663b64469743192f708dfd2e20b3b352027a553043fb8735574b81fe8a36b0` (recorded in
  `stage.json`; path is host-local).

## Case-study cross-check

Verified from these files: U's two pools and the exact expanded cell set (65,536 c8/c10,
128,768 c8, 259,840 c4); V's 10 lanes, 16 GiB host cache, `fp16-gdn-state`; M's missing
companion and default DRY; D's 717.4 MiB companion, automatic trees, `dry-multiplier 0`;
20,480-token prefill and automatic n-grams for M/D; the 600 s pending timeout on all
four; the non-stock 428 x 128 MiB chunk build; and the earlier single-lane trial's
1 lane, INT8 KV, 131,072 context, and different request path.

Gaps: the "extra 64-token page per lane" physical-KV detail is engine-internal and not
visible in launch inputs; QAT weights are gated; NemoChonk weight availability is
unverified; the harness is not archived.

## Verified launcher files vs descriptive records

- Verified launcher files: the 9 profile JSONs (originals hash-pinned, sanitized copies
  diff-verified), the 3 upstream TOMLs (hash-verified at the pinned commit, linked),
  `build/resident.patch` + `pins/resident-identity.json` (non-stock build), and
  `pins/baseline.sha256` + `pins/draft.sha256`.
- Descriptive records: the QAT variant (gated; published fork yaml + case-study prose),
  upstream `model-cards/`, `presets/`, `recipes/experiments/` (linked at the pinned
  commit), and the case-study narrative. None of these are runnable from this repo.

## Sanitization substitutions

Applied to the 9 profile JSONs only; pins and patch are verbatim. Originals are
not re-published here; substitutions are described by category. Each sanitized
file was diff-verified to differ from its original only in these categories:

| Category (original values withheld) | Replacement placeholder |
|---|---|
| Qwen4 matrix working directory under the collector's home | `<WORK-QWEN4>` |
| NemoChonk matrix working directory under the collector's home | `<WORK-NEMOCHONK>` |
| Upstream Infernix config clone directory under the collector's home | `<INFERIX>` |
| Infernix model-store directory under the collector's home | `<MODELS>` |
| Private LAN address of the serving host | `<HOST>` |
| Collector home directory prefix | `<HOME>` |

Status: new untracked content on `refactor/recipe-archive`; no git mutations. Repository
rules require owner-arranged review before commit or PR.
