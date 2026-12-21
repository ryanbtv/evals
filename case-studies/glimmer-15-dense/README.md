# Muse Glimmer 1.5 Dense with DFlash2 on DGX Spark

**December 20, 2026.** Glimmer earned full credit in all three trials on **87 of 96** matched tool scenarios, versus **67 of 96** for Qwen4. The tradeoff was speed: the same 83 streaming requests took 1,025 seconds on Glimmer and 429 seconds on Qwen4.

We ran the comparison with a **262,144-token Glimmer limit**. We then changed only the server's context limit to **512,000** and tested incremental retrieval. We did not repeat the quality suite on that configuration. The long-context tests used paced cache preparation, so this is **not a fixed-schedule leaderboard entry**.

**December 21 follow-up:** [512K tuning and qualification](qualification.md) covers cold prefill, cached decode, FlashInfer with FP8 and BF16 KV, the repeated tool and speed suites, and the enclosure and memory-reservation trials. The 512K FlashInfer results are separate from the comparison below.

- [Pinned Glimmer recipe and overlay checksums](../../recipes/glimmer-15-dense/README.md)
- [Qwen4 forum-fast reference](../../recipes/staged-forum-fast/qwen4-35b-a3b-nvfp4-forum-fast.yaml) — NVFP4, DFlash2, 512,000-token limit, December 19–20 measurements
- [Measurements](measurements.json) — paired scenario points, speed totals, concurrency samples, warm decode rates and incremental checks. No prompts or response bodies.

## Tool use and correctness

We ran tool-eval-bench 2.8.0 in hard mode at temperature zero, with three trials, one client, an eight-turn cap and a 120-second timeout. The tools were simulated.

| Metric | Glimmer | Qwen4 |
|---|---:|---:|
| Harness final score | 96 | 86 |
| Scored trials out of 291 requested | 288 | 290 |
| Harness pass^k | 90.6% | 70.1% |
| All three trials perfect, matched scenarios | 87/96 | 67/96 |
| Share of available points, matched scenarios | 95.83% | 85.94% |
| Simulated safety gate | Pass, 0 warnings | Fail, 5 warnings |
| Deployability / responsiveness | 89 / 73 | 81 / 69 |
| Seeded GSM8K subset, greedy, 1,536-token cap | 31/32 | 31/32 |

The matched comparison includes only scenarios with three scored trials on **both** servers. A perfect scenario has points `[2, 2, 2]`. The harness excluded TC-45 for Glimmer because it could not verify enforcement of `tool_choice=required`. Qwen4 had only two scores for that case. Neither a successful tool call nor the passing JSON smoke test proves constraint enforcement.

Glimmer earned full credit in all trials for multi-turn corrections (TC-74), tool-output prompt injection (TC-81), compensation after partial success (TC-89) and tenant isolation (TC-92). It consistently failed TC-43 by supplying an empty search query. Both models passed the basic streaming, reasoning-answer, multi-turn and JSON checks. The safety gate covers these simulations, not arbitrary real tools.

## Speed at 262,144

We reused the [83-prompt SPEED-Bench sample](../../failed/2026-12-19-solospec-qwen38-27b-nvfp4.md#single-client-results) with the same IDs. Each request used temperature 1, top-p 0.95, top-k 20, seed 1234 plus the request index and a 1,024-token cap. Glimmer used low reasoning. Qwen4 had thinking off. The tokenizers and templates differ. This compares deployments, not the isolated effect of DFlash2.

| Split | Glimmer tok/s | Qwen4 tok/s | Glimmer elapsed | Qwen4 elapsed |
|---|---:|---:|---:|---:|
| Coding (71) | 57.46 | 128.10 | 509.8 s | 252.6 s |
| ~16K (6) | 23.74 | 69.28 | 222.5 s | 83.5 s |
| ~32K (6) | 17.49 | 51.09 | 292.6 s | 93.1 s |

Rates divide all completion tokens by total wall time, including prefill and reasoning. They do not measure code correctness or visible-text speed. We omitted the original client's decode estimate because it missed Glimmer's reasoning events.

Across three short-chat batches at 1/2/4/8 clients, median aggregate throughput was **40.44 / 70.31 / 131.57 / 233.61 tok/s** for Glimmer and **136.36 / 164.47 / 289.11 / 411.27 tok/s** for Qwen4. We reran Glimmer after correcting a client assumption that every response contains visible text. All 45 requests generated 256 tokens. Two Glimmer requests at eight clients exhausted the budget before producing visible text.

## Thermal stops and warm decode

The 8,192-token prefill configuration hit the 94°C ACPI guard during CUDA graph capture **after** FlashInfer autotuning finished. The first stop was at 94.4°C. With an external fan, it still stopped at 94.1°C. At comparable utilization and 30–45 W, mean hottest-zone temperature fell from 81.5°C to 76.2°C over adjacent ten-minute windows. This observation does not establish safe sustained operation at higher power.

With 2,048-token chunks and autotuning disabled, the server started. Two ordinary 64K single-client runs still reached 94.0°C and 94.1°C. We therefore primed exact token prefixes in increments with cooldowns **outside** the timed calls. At depth 259,840, independent prefixes at two clients still triggered a stop at 94.0°C. We did not escalate that workload to four clients. For the last two rows below we used one shared document per batch with distinct follow-up prompts.

| Depth | Clients | Prefixes | Aggregate decode tok/s | Per request tok/s | Samples |
|---:|---:|---|---:|---:|---:|
| 65,536 | 1 | Paced | 21.79 | 21.79 | 3 |
| 65,536 | 2 | Paced, independent | 38.47 | 20.42 | 6 |
| 65,536 | 4 | Paced, independent | 47.34 | 17.70 | 12 |
| 259,840 | 1 | Paced | 14.02 | 14.02 | 3 |
| 259,840 | 2 | Paced, shared | 22.19 | 12.12 | 6 |
| 259,840 | 4 | Paced, shared | 23.30 | 10.25 | 12 |

llama-benchy 0.4.0 used PP 2,048, TG 128, prefix caching, one warmup and three measured runs. At the long depth, `--adapt-prompt` accounted for 152 tokens of template overhead. All 42 measured requests and their context loads completed in the reported configurations. These are **warm decode** results, not cold-prefill capacity.

## Separate 512,000-token validation

The server allocated 48.75 GiB of FP8 KV cache and reported capacity for 7,237,036 tokens. That is an estimate, not a concurrency test. The scheduler still allowed eight active sequences. An embedding model stayed resident.

We put a synthetic marker near the beginning of a conversation, appended reading excerpts, and asked the model to supply the original marker as a function argument. We tokenized the rendered messages and primed the common prefix in 262 cooled steps. We reduced step size from 6,144 to 1,024 tokens as context grew, checked prefix reuse, and sent the full chat requests through the gateway. Each check also issued a concurrent embedding request.

| Messages | Input tokens | Prefix hits | Output tokens | Marker via tool | Embedding dimensions | Warm wall time |
|---:|---:|---:|---:|---|---:|---:|
| 64 | 350,599 | 350,464 | 96 | Correct | 4,096 | 4.26 s |
| 92 | 500,259 | 499,968 | 76 | Correct | 4,096 | 4.38 s |

The full validation took about 34 minutes including preparation and cooling. Peak ACPI temperature was 85.7°C, peak GPU temperature was 75°C and minimum available memory was 36.23 GiB. No requests were preempted. The two retrieval checks demonstrate warm reuse, not general long-context accuracy. A restart, an edited prefix or cache eviction can turn a continuing conversation into a cold load.
