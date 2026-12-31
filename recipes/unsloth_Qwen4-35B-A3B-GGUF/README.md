# Qwen4-35B-A3B: Unsloth UD GGUF vs RadixArk NVFP4 on DGX Spark (2026-12-05/06)

**Verdict: keep `RadixArk/Qwen4-35B-A3B-NVFP4` on SGLang.** The GGUF quants give no
measurable quality gain, and they are much slower at long context.

## Question

Does NVFP4 lose enough quality to cancel its speed benefit on GB10? This quant is
experts-only W4A4, so activations are 4-bit as well as weights. NVIDIA reported that
W4A4 PTQ on Qwen3.6-35B-A3B lost about 2.6 pp on instruction following (IFBench) and
raised the hallucination rate (AA-Omniscience 41% → 49%). This test checks whether
that loss shows up for Qwen4-35B-A3B.

## Setup

| | NVFP4 (incumbent) | GGUF candidates |
|---|---|---|
| Weights | `RadixArk/Qwen4-35B-A3B-NVFP4` rev 7d83fac3 | `unsloth/Qwen4-35B-A3B-GGUF` rev 85a51187: UD-Q6_K_XL, UD-Q4_K_XL |
| Engine | SGLang `qwen4-arm64` + DFlash2 draft, fp8 KV ([recipe](../RadixArk_Qwen4-35B-A3B-NVFP4/)) | llama.cpp `server-cuda13` b13004 (a105b1924), MTP draft n=2, q8_0 KV, engram lazy from disk |

The GGUF recipes here are `unsloth_Qwen4-35B-A3B-UD-*.yml`.

- `model:` is a local directory on the Spark, `~/models/Qwen4-35B-A3B-GGUF`, made by
  `hf download` at the revision above.
- The `ghcr.io/ggml-org/llama.cpp` image sets an `ENTRYPOINT`. sparkrun refuses it unless
  the recipe has `executor_config.entrypoint: ""`.
- UD-Q8_K_XL has a recipe but was not tested.

## Quality: paired, same prompts, same sampling

Harness: [`quality/`](quality/). It is stdlib-only `qeval.py` against each server's
OpenAI endpoint.

- **Sampling:** thinking mode, temp 1.0, top_p 0.95, top_k 20, max_tokens 24,576, 8
  concurrent requests.
- **Datasets:** fixed seed 20261205.
- **Grading:** per-item paired differences vs NVFP4, with 5,000-sample bootstrap 95%
  confidence intervals.
- **IFEval:** scored with Google's reference `instruction_following_eval` code.

| Task (reasoning effort) | NVFP4 | UD-Q6_K_XL | UD-Q4_K_XL |
|---|---|---|---|
| GPQA-Diamond, 198 × 2 (high) | 0.821 | 0.838 (+0.018 [−0.010, +0.048]) | 0.838 (+0.018 [−0.005, +0.040]) |
| MMLU-Pro, 300 stratified (high) | 0.863 | 0.860 (−0.003 [−0.033, +0.027]) | 0.847 (−0.017 [−0.047, +0.010]) |
| GSM8K, 250 (low) | 0.976 | 0.976 (0.000 [−0.016, +0.016]) | 0.980 (+0.004 [−0.012, +0.020]) |
| IFEval prompt-strict, 541 (low) | 0.815 | 0.815 (0.000 [−0.033, +0.033]) | **0.784 (−0.031 [−0.065, 0.000])** |
| SimpleQA, 300, correct/wrong/abstain (off) | 2 / 24 / 274 | 4 / 21 / 275 | 7 / 33 / 260 |

IFEval instruction-strict scores: 0.873 NVFP4, 0.877 Q6, 0.854 Q4. Truncations at
24,576 tokens occurred on GPQA only: 35 NVFP4, 30 Q6, 34 Q4. No request errored.

- **NVFP4 and UD-Q6_K_XL are statistically tied on every task.** Every 95% CI includes 0.
- **The W4A4 risks did not appear.** IFEval is identical. On SimpleQA, the prompt told
  the model to say "I don't know" when unsure. NVFP4 guessed wrong 24 times and Q6 21
  times. Both abstained in about 91% of cases. This task measures calibration, not
  knowledge.
- **UD-Q4_K_XL is the weakest.** IFEval is −3.1 pp, with the upper CI bound at 0, and it
  guessed wrong most often on SimpleQA (33).

Full table: [`compare.txt`](../../case-studies/gguf-quality/compare.txt). Per-item scores are in
[`case-studies/gguf-quality/*/scores.json`](../../case-studies/gguf-quality/) and `ifeval_scores.json` there. Raw completions stay
on the Spark.

## Speed and tools (this repo's standard harness)

llama-benchy pp 2048 / tg 128, 3 runs; tool-eval-bench v2.8.0 hardmode, 3 trials.

| | NVFP4 ([run C](../../runs/20261204T164606Z--c-dflash2-chunk16k/summary.md)) | UD-Q6_K_XL ([run](../../runs/20261206T044003Z--unsloth_qwen4-35b-a3b-ud-q6_k_xl/summary.md)) | UD-Q4_K_XL ([run](../../runs/20261206T115553Z--unsloth_qwen4-35b-a3b-ud-q4_k_xl/summary.md)) |
|---|---:|---:|---:|
| Decode tok/s c1 @ 65,536 | **67.7** | 48.1 | 52.6 |
| Decode tok/s c1 @ 259,840 | **62.5** | 26.6 | 27.3 |
| Prefill tok/s c1 @ 65,536 | **3546** | 1476 | 1633 |
| Prefill tok/s c1 @ 259,840 | **1829** | 953 | 991 |
| Tool score (pass^k) | 88 (76.3%) | 84 (77.1%) | 88 (79.4%) |
| Model footprint GiB | 98.3* | 65.8 | 62.2 |

\*The SGLang footprint is set by `--mem-fraction-static 0.75`. It reserves KV cache up
front and does not show the real weight size, which is 45.75 GiB of weights.

Short-context spot check, temperature 0, thinking off, 800 tokens:

- Q4 decoded at 63–65 tok/s.
- Q6 decoded at 58–60 tok/s.
- Both GGUFs loaded in about 20 s, against about 5 min for SGLang.

## Why NVFP4 wins

1. **Quality is a wash.** NVFP4 matches UD-Q6_K_XL, the best GGUF tested, within noise
   on reasoning, knowledge, math and instruction following. The weaknesses reported for
   W4A4 PTQ do not reproduce here. A likely reason is that RadixArk quantizes only the
   routed experts. It keeps attention, shared experts, routers and MTP in BF16, and the
   PLE table in FP8.
2. **Speed is not a wash.**
   - **Decode:** NVFP4 is 1.4× faster at 64K. It is 2.3× faster at 260K, where
     llama.cpp decode halves and SGLang barely drops.
   - **Prefill:** 1.9–2.4× faster. The prefill gain comes from native FP4 tensor cores.
   - **Decode cause:** most of the decode gap likely comes from the engine and the
     DFlash2 draft, not from the number format, because batch-1 decode is limited by
     memory bandwidth.
3. **Agentic use favours NVFP4.** Tool-calling scores are equal within a few points, and
   long-context decode matters most for agents.
4. **The GGUF's real advantages are memory and startup.** It needs about 62–66 GiB and
   loads in about 20 s. Revisit the choice if the Spark must co-host another large
   model.

Rejected: **UD-Q4_K_XL.** It is slightly faster than Q6, but it loses on IFEval and
SimpleQA calibration.

## Reproducing the quality run

```sh
cd recipes/unsloth_Qwen4-35B-A3B-GGUF/quality
# data/ is committed (seed 20261205); `python3 qeval.py fetch data` regenerates it
mkdir -p out/<name>                              # the run.log redirection below needs the dir first
setsid nohup python3 qeval.py run data out/<name> http://localhost:8000/v1 <served-model> --conc 8 \
  </dev/null >out/<name>/run.log 2>&1 & echo $! > out/<name>/pid
bash wait.sh out/<name> 36000                     # blocks until DONE / FAILED / DEAD
python3 qeval.py score data out/<name>; bash ifeval_score.sh out/<name>
python3 compare.py ../../../case-studies/gguf-quality/nvfp4 out/<name>
```

**Completion detection.** Do not grep logs.

- `qeval.py run` writes `out/<name>/DONE` as its last action, or `FAILED` on a fatal
  error.
- `status.sh` and `wait.sh` check those files and the PID. A gone PID without a
  sentinel reports `DEAD`.
- For `bench/run`, a run is complete when the PID exits and `harness.log` ends with
  `[teardown] done`.

Each quality run took about 4.5–5.5 h at 8 concurrent requests. Each `bench/run` took
about 2.5 h.
