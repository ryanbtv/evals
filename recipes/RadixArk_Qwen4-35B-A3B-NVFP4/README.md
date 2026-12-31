# RadixArk/Qwen4-35B-A3B-NVFP4 on DGX Spark (SGLang)

Current best recipe as of 2026-12-04: `RadixArk_Qwen4-35B-A3B-NVFP4.yml` —
tuning variant C plus `--enable-metrics` (C serves `qwen4-35b-a3b-tuneC`, the
main recipe serves `qwen4-35b-a3b`); the 2026-12-04 run used
`tuning/C-dflash2-chunk16k.yml` and has no dedicated run of the main YAML.

- Speculative decoding: DFlash2 draft `RadixArk/Qwen4-35B-A3B-Dflash2` (block 8, block verification, bf16 draft KV), per the draft model card.
- `--kv-cache-dtype fp8_e4m3` (SGLang otherwise picks fp4), `--max-running-requests 8`, `--chunked-prefill-size 16384`.
- Container: `lmsysorg/sglang:qwen4-arm64` pinned by digest.

Results (single request, ~57K / ~190K context, decode-only check): 61-66 / 61-65 tok/s decode, ~4.1K / ~3.9K tok/s prefill; tool-eval-bench 87 (mean 88.0).
Baseline (native MTP NEXTN 3/1/4, auto fp4 KV): 43.8 / 44.7 tok/s decode at 64K / 254K (llama-benchy c1).

`tuning/` holds every variant recipe (baseline, A-E) and `TUNING.md` with per-run results and decisions. The C vs E decode-only comparison script and raw rows live in [`case-studies/radixark-qwen4-c-vs-e/`](../../case-studies/radixark-qwen4-c-vs-e/README.md).
Runs: `runs/20261204T*`. Variant D (`--enable-mixed-chunk`) crashes with DFLASH in this SGLang build.

Open: concurrent long-context requests (c4 at ~254K) still collapse to 11-19 tok/s/request with 60-120 s TTFT; revisit when SGLang or community recipes update.
