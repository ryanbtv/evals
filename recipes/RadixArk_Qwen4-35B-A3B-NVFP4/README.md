# RadixArk/Qwen4-35B-A3B-NVFP4 on DGX Spark (SGLang)

Current best recipe as of 2026-12-04: `RadixArk_Qwen4-35B-A3B-NVFP4.yml` (tuning variant C).

- Speculative decoding: DFlash2 draft `RadixArk/Qwen4-35B-A3B-Dflash2` (block 8, block verification, bf16 draft KV), per the draft model card.
- `--kv-cache-dtype fp8_e4m3` (SGLang otherwise picks fp4), `--max-running-requests 8`, `--chunked-prefill-size 16384`.
- Container: `lmsysorg/sglang:qwen4-arm64` pinned by digest.

Results (single request, ~57K / ~190K context, decode-only check): 61-66 / 61-65 tok/s decode, ~4.1K / ~3.9K tok/s prefill; tool-eval-bench 87 (mean 88.0).
Baseline (native MTP NEXTN 3/1/4, auto fp4 KV): 43.8 / 44.7 tok/s decode at 64K / 254K (llama-benchy c1).

`tuning/` holds every variant recipe (baseline, A-E), `TUNING.md` with per-run results and decisions, and `c-vs-e/` with the decode-only comparison script and raw rows.
Runs: `runs/20261204T*`. Variant D (`--enable-mixed-chunk`) crashes with DFLASH in this SGLang build.

Open: concurrent long-context requests (c4 at ~254K) still collapse to 11-19 tok/s/request with 60-120 s TTFT; revisit when SGLang or community recipes update.
