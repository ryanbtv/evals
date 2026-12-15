# Leaderboard

Generated from `runs/*/summary.json`. See each run's `summary.md` for full grids.

Decode tok/s per request (tg/req) and prefill tok/s (pp) at each run's short (smallest) and long (largest) depth.
† context-load row only (measured requests failed); \* some requests failed; n/a = not measured (cell or tool eval did not complete); ‡ run has documented limitations (see its summary.md).
Memory columns are unified-memory GiB: footprint = used after load minus baseline; min available = the run's tightest headroom; — = not recorded.

| Run | Model | Short depth | tg/req c1 | tg/req c4 | pp c1 | Long depth | tg/req c1 | tg/req c4 | pp c1 | Tools score | Model footprint GiB | Peak used GiB | Min available GiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [20261210T060333Z--qwen4-35b-a3b-nvfp4-forum-fast](runs/20261210T060333Z--qwen4-35b-a3b-nvfp4-forum-fast/summary.md) | RadixArk/Qwen4-35B-A3B-NVFP4 | 65536 | 80.8 | 53.3 | 4710 | 259840 | 89.7 | 51.2 | 4079 | 88 | 90.9 | 94.5 | 27.2 |
| [20261206T115553Z--unsloth_qwen4-35b-a3b-ud-q4_k_xl](runs/20261206T115553Z--unsloth_qwen4-35b-a3b-ud-q4_k_xl/summary.md) | qwen4-35b-a3b-gguf-q4_k_xl | 65536 | 52.6 | 17.1 | 1633 | 259840 | 27.3 | 5.3 | 991 | 88 | 62.2 | 75.0 | 46.6 |
| [20261206T044003Z--unsloth_qwen4-35b-a3b-ud-q6_k_xl](runs/20261206T044003Z--unsloth_qwen4-35b-a3b-ud-q6_k_xl/summary.md) | qwen4-35b-a3b-gguf-q6_k_xl | 65536 | 48.1 | 15.9 | 1476 | 259840 | 26.6 | 5.2 | 953 | 84 | 65.8 | 80.3 | 41.4 |
| [20261204T185438Z--e-dflash-block6](runs/20261204T185438Z--e-dflash-block6/summary.md) | RadixArk/Qwen4-35B-A3B-NVFP4 | 65536 | 67.3 | 35.7 | 1253 | 259840 | 65.5 | 11.6 | 957 | 89 | 98.6 | 105.5 | 16.2 |
| [20261204T184617Z--d-mixed-chunk](runs/20261204T184617Z--d-mixed-chunk/summary.md) | RadixArk/Qwen4-35B-A3B-NVFP4 | 65536 | 69.7 | FAIL | 3529 | 259840 | FAIL | FAIL | FAIL | n/a | 101.3 | 105.1 | 16.6 |
| [20261204T164606Z--c-dflash2-chunk16k](runs/20261204T164606Z--c-dflash2-chunk16k/summary.md) | RadixArk/Qwen4-35B-A3B-NVFP4 | 65536 | 67.7 | 20.2 | 3546 | 259840 | 62.5 | 18.6 | 1829 | 87 | 98.3 | 105.3 | 16.4 |
| [20261204T145159Z--b-dflash2](runs/20261204T145159Z--b-dflash2/summary.md) | RadixArk/Qwen4-35B-A3B-NVFP4 | 65536 | 67.2 | 19.5 | 1264 | 259840 | 58.0 | 15.1 | 933 | 89 | 96.1 | 101.4 | 20.3 |
| [20261204T131021Z--a-fp8kv-spec2](runs/20261204T131021Z--a-fp8kv-spec2/summary.md) | RadixArk/Qwen4-35B-A3B-NVFP4 | 65536 | 49.5 | 20.5 | 2327 | 259840 | 41.8 | 12.4 | 31 | 88 | 94.2 | 99.7 | 22.0 |
| [20261204T035609Z--radixark_qwen4-35b-a3b-nvfp4](runs/20261204T035609Z--radixark_qwen4-35b-a3b-nvfp4/summary.md) | RadixArk/Qwen4-35B-A3B-NVFP4 | 65536 | 43.8 | 23.3 | 3551 | 259840 | 44.7 | 18.2 | 1724 | 87 | 94.2 | 100.2 | 21.5 |
| [20261105T040939Z--qwen38-flash-next-ud-q4kxl-mtp](runs/20261105T040939Z--qwen38-flash-next-ud-q4kxl-mtp/summary.md) | unsloth/Qwen3.8-Flash-Next-GGUF:UD-Q4_K_XL | 65536 | 19.3 | 6.2 | 307 | 259840 | 9.0 | 2.5 | 200 | 87 | 88.8 | 104.7 | 17.0 |
| [20261031T100855Z--qwen38-flash-next-int4-fast-upstream](runs/20261031T100855Z--qwen38-flash-next-int4-fast-upstream/summary.md) | azampatti/Qwen3.8-Flash-Next-125B-A5B-INT4-AutoRound | 65536 | 53.4 | 31.5 | 915 | 259840 | 60.0 | 17.3 | 635 | 90 | 105.7 | 110.6 | 11.1 |
| [20261031T023355Z--qwen38-flash-next-tensorfold-flash3](runs/20261031T023355Z--qwen38-flash-next-tensorfold-flash3/summary.md) ‡ | turboderp/Qwen3.8-Flash-Next-exl3 | 65536 | 51.9 | 21.6 | 39925 | 259840 | 46.8 | n/a | 5861 | n/a | 72.9 | 115.6 | 6.1 |
| [20261029T232042Z--qwen3.8-flash-next-fp4-local](runs/20261029T232042Z--qwen3.8-flash-next-fp4-local/summary.md) | nvidia/Qwen3.8-Flash-Next-FP4-Local | 65536 | 31.7 | 16.7 | 1374 | 259840 | 37.8 | 15.5 | 864 | 90 | 99.7 | 104.3 | 17.4 |
| [20261026T052146Z--qwen3.8-flash-next-125b-a5b-int4](runs/20261026T052146Z--qwen3.8-flash-next-125b-a5b-int4/summary.md) | azampatti/Qwen3.8-Flash-Next-125B-A5B-INT4-AutoRound | 65536 | 69.4 | 17.6 | 685 | 259840 | 60.6 | 59.1 | 455 | 93 | 104.9 | 108.9 | 12.8 |
| [20261025T172000Z--radixark_qwen3.8-27b-nvfp4](runs/20261025T172000Z--radixark_qwen3.8-27b-nvfp4/summary.md) | RadixArk/Qwen3.8-27B-NVFP4 | 65536 | 24.1 | 5.8 | 208 | 259840 | 15.4 | 17.2 | 101 | 92 | — | — | — |
| [20261025T000300Z--radixark_qwen3.8-27b-nvfp4](runs/20261025T000300Z--radixark_qwen3.8-27b-nvfp4/summary.md) | RadixArk/Qwen3.8-27B-NVFP4 | 0 | 26.7 | 20.9 | 2291 | 258048 | 16.8 | FAIL | 130 | — | — | — | — |
