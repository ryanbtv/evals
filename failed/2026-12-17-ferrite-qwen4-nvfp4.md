# Ferrite on DGX Spark: Qwen4-35B-A3B NVFP4 with DFlash2

**2026-12-17 · Tried, not adopted.** We kept vLLM for concurrent, long-context agent sessions on a single DGX Spark (GB10). Ferrite served Qwen4 end to end and decoded faster on a single stream in these runs. Two things ruled it out for this workload: it requested an already-completed tool call again, and a small edit near the end of a long prompt could force another full prefill.

This is a record of one pinned experiment, not a leaderboard entry or a claim about later releases. See [the original trial report (#12)](https://github.com/ryanbtv/evals/issues/12).

## What we ran

- Engine: [deathbyorderfill/Qwen4_SD_RUST_Engine at `efccc1d3`](https://github.com/deathbyorderfill/Qwen4_SD_RUST_Engine/tree/efccc1d3c33eaae4f70f3ce957af284f06ee5be3), native ARM64, CUDA 13.4, `sm_121a`, `base` preset.
- Weights: [RadixArk NVFP4 target](https://huggingface.co/RadixArk/Qwen4-35B-A3B-NVFP4/tree/7d83fac3c8f038eebf69d6373e332853fb5001a7) and [DFlash2 draft](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2/tree/cb9d9b21871526620506c9a6fb4d3f5ffff1bdc7). We did **not** test SF4D.
- Serving: draft block 8, adaptive drafting, prompt lookup, `FERRITE_MMAX=4096`. Standard: 8 slots × 264,192 positions. Long: 4 × 512,000. Prefix caching on unless noted.
- [Historical vLLM baseline, December 10](https://github.com/ryanbtv/evals/blob/1ce206d293851b5ff512571f91a0b39ca65b3dee/runs/20261210T060333Z--qwen4-35b-a3b-nvfp4-forum-fast/summary.md). Same target and draft family, not a paired rerun. The baseline predates draft-depth tuning. Ferrite used the checkpoint's compatibility tokenizer. Treat the numbers as a screen, not an engine-only speed ratio.

## Tool-call regression and reproducer

With the long profile, all ten initial calls were correct. On **10/10 follow-ups** the response contained the right code **and another request to run the same lookup**. Counting only answer text would have missed it. These were non-streaming responses; no real tool ran.

1. Use `/v1/chat/completions` with `chat_template_kwargs.enable_thinking=false`, `temperature=1`, `top_p=0.95`, `top_k=20`, `max_tokens=256`. Use odd seeds 3 through 21, keeping the same seed for both turns of each pair.
2. Supply `lookup(city: string)` with `city` required. Send: `Call lookup with city Oslo exactly once. Do not answer in prose.`
3. Append the returned assistant message, a tool result `OSL-73` with the matching call ID, then a user message: `Return the exact code only. Do not call tools.` Keep the tool available.
4. Check for `OSL-73` **and** an empty or absent `tool_calls` array. The failing response finished with `tool_calls` and requested `lookup` for Oslo again.

| One change from the long profile | Clean follow-ups |
|---|---:|
| None | 0/10 |
| Prompt lookup off (`FERRITE_PLD=0`) | 0/10 |
| Speculation off (`FERRITE_SPEC=off`) | 8/10 |
| Prefix reuse off (`FERRITE_PREFIX=0`) | 10/10 |

Disabling prefix reuse prevented the duplicate requests in this test. It did not establish the root cause, and it requires reprocessing the conversation on every turn.

`tool-eval-bench` 2.8.0 hard mode, temperature 0, three trials: **82** standard cached, **84** long uncached, **86.3 ± 2.1** historical vLLM. The two Ferrite suites differed in slot configuration as well as caching. TC-45 was excluded because the endpoint did not enforce `tool_choice=required`.

## Why the long-context benchmark slowed down

Ferrite [saves the previous prompt minus one token](https://github.com/deathbyorderfill/Qwen4_SD_RUST_Engine/blob/efccc1d3c33eaae4f70f3ce957af284f06ee5be3/src/engine.rs#L1423-L1431). Reuse requires [an idle slot, matching salt and a match for the entire saved prefix](https://github.com/deathbyorderfill/Qwen4_SD_RUST_Engine/blob/efccc1d3c33eaae4f70f3ce957af284f06ee5be3/src/engine.rs#L809-L827). In a synthetic sequence, we first appended 128 tokens, then branched from the original prompt by replacing its last 32 tokens with 200 others. Times include 32 generated tokens.

| Original prompt | Cold | Append | Edited suffix |
|---:|---:|---:|---:|
| 259,840 | 43.14 s | 0.35 s | 43.16 s |
| 511,744 | 94.59 s | 0.31 s | 94.77 s |

Both edits reused **zero** tokens. Even a hit could wait behind another request's prefill: at four concurrent streams, a 337,028-token append reused 336,899 tokens but took 173.82 s.

`llama-benchy` 0.4.0, PP 2,048, TG 128, three runs, prefix caching enabled, standard profile. The context-load and measured phases changed the final user message. Ferrite logged zero prefix hits during the performance phase. **Aggregate throughput includes prefill and scheduling stalls**; it is not raw decode speed. TTFT is mean end-to-end time to first token.

| Depth | Streams | Ferrite aggregate tok/s | vLLM aggregate tok/s | Ferrite per-request decode tok/s | Ferrite TTFT |
|---:|---:|---:|---:|---:|---:|
| 65,536 | 1 | 114.2 | 80.8 | 114.2 | 10.53 s |
| 65,536 | 2 | 16.4 | 132.0 | 64.9 | 18.07 s |
| 65,536 | 4 | 11.6 | 189.6 | 45.4 | 32.41 s |
| 259,840 | 1 | 98.6 | 89.7 | 98.6 | 44.76 s |
| 259,840 | 2 | 5.1 | 118.6 | 64.7 | 69.57 s |
| 259,840 | 4 | 3.4 | 181.3 | 43.0 | 118.59 s |

The last row was repeatable: 3.48, 3.42 and 3.43 aggregate tok/s. We did not rerun the full performance grid with caching disabled.

## What worked and when to revisit

Ferrite booted in about 9 s. With caching disabled, streamed tool round trips passed before and after a 511,912-token input plus 32 output tokens and four simultaneous 336,900-token inputs. This verifies capacity, not long-range recall. Row-sequence checks and six prefill repetitions passed. The bundled oracle gave 634/708 teacher-forced top-1 matches against SGLang responses, not a task accuracy score.

Revisit when a newer revision can pass the two-turn test **with caching enabled**, reuse a shared prefix after a suffix edit, and serve a warm turn promptly during another stream's cold prefill. Then rerun both engines with matched tokenization and sampling, including required tool selection. Test SF4D separately so a weight change does not obscure the engine comparison.
