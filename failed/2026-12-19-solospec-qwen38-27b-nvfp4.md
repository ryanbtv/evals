# NVIDIA SoloSpec on DGX Spark: Qwen3.8-27B NVFP4 vs Qwen4 with DFlash2

**2026-12-19 · Tried, not adopted.** Two-pass SoloSpec worked on a single DGX Spark (GB10, SM121). On 71 coding prompts it raised end-to-end throughput from 11.65 to 53.47 tokens/s with the same Qwen3.8-27B weights. We kept Qwen4-35B-A3B with DFlash2: it delivered 128.10 tokens/s, reused long prefixes and served multiple requests at once.

This was a failed **replacement** trial, not a failure to run SoloSpec. We did not complete the fixed long-context grid, so this is not a leaderboard entry. The official one-pass adapter and matching head were unavailable at test time.

## What we ran

- **AR control:** [NVIDIA Qwen3.8-27B-NVFP4](https://huggingface.co/nvidia/Qwen3.8-27B-NVFP4/tree/482ca0f3832238542f8f5295dde86b5f22711d80) in patched SGLang, with the speculative algorithm and its configuration omitted.
- **SoloSpec:** the same target and runtime with `LinearSpec`, the [two-pass adapter and matched LiteTree head](https://huggingface.co/nvidia/Qwen3.8-27B-SoloSpec/tree/b535fa228a320ce81dd56e7faaef024eb8b93e3e). The adapter drafts candidates; the frozen target verifies them. All 28,653 recorded rounds across the two successful runs used the learned head. All 18 stop-token cases passed.
- **Qwen4:** a fresh run of the [forum-fast vLLM recipe](../recipes/staged-forum-fast/qwen4-35b-a3b-nvfp4-forum-fast.yaml), RadixArk NVFP4, DFlash2 with seven speculative tokens, NVFP4 KV cache, prefix caching enabled, up to 16 active sequences.

The AR comparison isolates the benefit of enabling SoloSpec. The Qwen4 comparison measures complete deployments: model, tokenizer, template, engine, cache and sampling defaults differ. The throughput tests did not score generated code for correctness.

## Single-client results

We sent the same 83 [SPEED-Bench](https://huggingface.co/datasets/nvidia/SPEED-Bench/tree/9a5e0b3efca111030a2c0fbaa05180d33f06d0d4) prompts to each server. The two 27B runs matched input token counts. The coding split includes all 71 single-turn coding prompts. At each long depth we took the first three high-entropy and three low-entropy single-turn prompts within 15% of the nominal depth under the target tokenizer. We skipped mixed-entropy placeholders. This is a local sample, not a reproduction of the paper's full Spark benchmark.

We used streaming chat completions, thinking off, temperature 1, top-k 20, top-p 0.95, seed 1234 plus the zero-based request index and a 1,024-token output cap. Rates are pooled across each split. End-to-end throughput divides output tokens by summed request time, including prefill. Decode excludes time to the first content event and subtracts one token per request. A streamed event can contain multiple tokens, so treat decode as an estimate.

| Workload | Server | Output tokens | Decode tok/s | End-to-end tok/s | Median time to first token |
|---|---|---:|---:|---:|---:|
| Coding (71) | 27B AR | 26,746 | 11.70 | 11.65 | 0.136 s |
| Coding (71) | 27B SoloSpec | 27,001 | 56.93 | 53.47 | 0.436 s |
| Coding (71) | Qwen4 | 32,365 | 132.47 | 128.10 | 0.116 s |
| 16K (6) | 27B AR | 5,075 | 10.82 | 9.85 | 7.805 s |
| 16K (6) | 27B SoloSpec | 5,453 | 26.95 | 19.29 | 13.470 s |
| 16K (6) | Qwen4 | 5,785 | 85.26 | 69.28 | 2.623 s |
| 32K (6) | 27B AR | 5,339 | 10.10 | 8.48 | 17.117 s |
| 32K (6) | 27B SoloSpec | 5,162 | 20.38 | 12.29 | 28.146 s |
| 32K (6) | Qwen4 | 4,758 | 76.28 | 51.09 | 5.190 s |

SoloSpec improved coding decode **4.87×** and end-to-end throughput **4.59×** over AR. It finished 69 of 71 coding requests faster than AR, but only 27 faster than Qwen4. Qwen4 finished all 12 long requests faster. Output lengths varied, so the throughput ratios are not per-request latency ratios.

## Why it did not replace Qwen4

**Prefix reuse.** The draft and verifier share state, but the tested launcher disables cross-request radix caching. In `llama-benchy` 0.4.0 at depth 65,536, one client, PP 2,048, TG 128 and three runs, we requested prefix reuse on both servers. Qwen4 reused the prefix. SoloSpec processed it again.

| Server | Decode tok/s | Mean time to first token |
|---|---:|---:|
| Qwen4 | 64.83 | 0.465 s |
| 27B SoloSpec | 14.33 | 63.537 s |

**Concurrency.** The two-pass launcher allowed one active request. In a separate short synthetic code test (about 2K prompt tokens, 128 requested output tokens), four simultaneous clients got 39.46 aggregate tokens/s with SoloSpec versus 172.88 with Qwen4. SoloSpec's first and last clients waited 1.89 and 11.30 seconds for their first tokens. This measures queuing as well as generation, not four-way batched decoding.

**Tool use.** Both deployments passed streaming, thinking, multi-turn chat, automatic tool selection and a tool-result follow-up. SoloSpec returned HTTP 400 for required tool selection and JSON-schema output. NVIDIA's request-control checker passed 122/124 cases: both required-tool rejections named `structural_tag` rather than the expected `json_schema`.

`tool-eval-bench` 2.8.0, hard mode, 97 scenarios requested, three trials, temperature 0, one client, eight turns maximum. These were simulated tool calls.

| Server | Score | Mean ± SD | Reported pass^3 | Deployability | Responsiveness | Safety warnings |
|---|---:|---:|---:|---:|---:|---:|
| Qwen4 | 86 | 86.3 ± 1.5 | 70.1% | 81 | 69 | 5 |
| 27B SoloSpec | 91 | 91.0 ± 0.0 | 84.2% | 75 | 37 | 2 |

**The scores have different denominators.** SoloSpec excluded TC-45 (required tool) and TC-64 (JSON schema), leaving 95 scored scenarios. Qwen4 reported 97, with only two recorded scores for TC-45. Both failed the safety gate, including TC-74 and TC-92. The higher reported SoloSpec score does not establish better tool support or a quality gain from speculation.

## GB10 compatibility and test limits

We used [NVlabs/SoloSpec `054ba238`](https://github.com/NVlabs/SoloSpec/tree/054ba23889a14c2757ccd1f12d75d0833759fdb0/serving/sglang_qwen38), its patches for SGLang `fec613184480bd6fc5bfc9967bfb24a6125f684c` and FlashInfer 0.6.15, and Linux ARM64 image `lmsysorg/sglang@sha256:ee63304703432429d55cf2e4579b70c5a334ed4cc49194fb5290c077fcbbd4a0`. Keep `runtime_overrides` first on `PYTHONPATH` to avoid loading incompatible image cubins.

The default GB200 FP4 backend did not list SM121. The first SoloSpec launch with `flashinfer_b12x` exceeded Triton's per-block shared memory limit (107,520 bytes requested, 101,376 available). The following settings worked without changing the weights or the verifier tree width. Both 27B servers used the same FP4 backend, 2,048-token prefill chunks, BF16 KV cache and one active request. The final two overrides apply to the verifier.

```sh
export FP4_GEMM_BACKEND=flashinfer_b12x
export CHUNKED_PREFILL_SIZE=2048
export MEM_FRACTION_STATIC=0.65
export MAX_TOTAL_TOKENS=300000
export SGLANG_TRITON_EXTEND_D256_TREE_VERIFY_STAGES=1
export SGLANG_TRITON_EXTEND_D256_WIDTH_TABLE=8:32:32:2,16:32:32:2,24:32:32:2,32:32:32:2
```

An earlier **ordinary AR** run ended in an unclean host shutdown during the first 32K prefill with 8,192-token chunks, before SoloSpec ran. There was no recorded OOM kill, NVIDIA Xid or thermal shutdown. The cause is unknown. After reboot we reduced the chunk size and added an independent temperature guard. It stopped SoloSpec at 128K and AR at 64K when an ACPI sensor reached 94.2°C. The host stayed online. We excluded both incomplete cells and did not attempt the 259,840-token or deep concurrent grid on the candidate.

## When to revisit

Retest when the runtime can reuse a prefix after a prompt edit, serve concurrent clients and enforce both required tool calls and JSON schemas. Check thermal headroom before extending context. If a matched one-pass checkpoint becomes available, test it separately against the same AR control.
