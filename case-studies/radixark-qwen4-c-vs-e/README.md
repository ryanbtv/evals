# RadixArk Qwen4-35B-A3B NVFP4: C vs E decode-only check

Raw measurement rows and the decode-test script for the C vs E comparison
documented in `recipes/RadixArk_Qwen4-35B-A3B-NVFP4/tuning/TUNING.md`
(2026-12-04, live SGLang server, single request, temperature 0, thinking
off, 512 output tokens, 3 reps x 4 prompts).

## Files

| File | Content |
|---|---|
| `C-run1.json` | Variant C (DFlash2 block 8) raw decode rows. |
| `E-run1.json` | Variant E (DFlash2 block 6) raw decode rows. |
| `decode_test.py` | The script that produced the rows (stdlib only; takes model name and output path as arguments). |

## Provenance

Moved from `recipes/RadixArk_Qwen4-35B-A3B-NVFP4/tuning/c-vs-e/` to this
directory on 2026-12-30 to separate benchmark output from recipe inputs.
Contents are unchanged, byte for byte. The full harness runs are
`runs/20261204T164606Z--c-dflash2-chunk16k/` and
`runs/20261204T185438Z--e-dflash-block6/`.
