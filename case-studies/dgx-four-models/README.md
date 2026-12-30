# Four models on DGX Spark with llama-benchy

**December 30, 2026.** Qwen4 returned the first follow-up token fastest on average in all six tests. With four concurrent requests at a depth of 259,840 tokens, it averaged **2.12 seconds to first token**, **58.30 tokens/s per request** and **199.47 tokens/s across the batch**. NemoChonk led aggregate decode at 65,536 tokens with one or two requests. Qwen4 led the other four tests.

## Follow-up after loading the context

Read each triple from left to right: **1 / 2 / 4 concurrent requests**. Depth counts the context before the 2,048-token follow-up. Glimmer used primed prefixes throughout and shared one document for the two deepest concurrent tests.

| Depth | Profile | Decode per request (tokens/s) | Aggregate decode (tokens/s) | E2E TTFT (s) |
|---:|---|---:|---:|---:|
| 65,536 | Qwen4 | 81.30 / 71.61 / 55.26 | 81.30 / 134.62 / 204.89 | 0.58 / 1.07 / 2.11 |
| 65,536 | Nemo | 92.20 / 69.94 / 50.49 | 92.20 / 137.32 / 192.84 | 0.84 / 1.67 / 2.79 |
| 65,536 | Flash | 24.23 / 20.69 / 17.75 | 24.23 / 37.57 / 12.19 | 2.28 / 3.91 / 14.09 |
| 65,536 | Glimmer | 23.64 / 22.62 / 17.85 | 23.64 / 40.31 / 51.09 | 1.47 / 2.71 / 4.47 |
| 259,840 | Qwen4 | 96.39 / 68.13 / 58.30 | 96.39 / 132.01 / 199.47 | 0.59 / 1.10 / 2.12 |
| 259,840 | Nemo | 86.54 / 36.94 / 18.44 | 86.54 / 3.01 / 1.97 | 82.08 / 126.63 / 212.44 |
| 259,840 | Flash | 24.42 / 24.88 / 23.70 | 24.42 / 1.92 / 1.31 | 3.17 / 145.99 / 312.86 |
| 259,840 | Glimmer | 16.73 / 13.89 / 10.65 | 16.73 / 25.53 / 29.97 | 3.03 / 5.40 / 8.81 |

**Per-request decode** measures each stream once generation starts. **Aggregate decode** spans the first token in the batch to the last, including gaps between streams. At the larger depth, Flash still streamed at 23.70 tokens/s per request with four clients, but the batch delivered only 1.31 tokens/s. Multiplying the stream rate by four would miss that gap.

**End-to-end time to first token (E2E TTFT)** runs from the request to the first content token, without subtracting API latency. Reasoning can arrive before the visible answer.

## Context load

These times cover the separate request that loads the document. They are excluded from follow-up timing. At 259,840 tokens with one client, Nemo took 80.96 seconds to first token on load and 82.08 seconds on the follow-up. Qwen4 took 43.02 and 0.59 seconds respectively.

| Depth | Profile | Load E2E TTFT (s), 1 / 2 / 4 requests |
|---:|---|---:|
| 65,536 | Qwen4 | 9.98 / 20.00 / 32.79 |
| 65,536 | Nemo | 14.86 / 24.35 / 40.79 |
| 65,536 | Flash | 27.97 / 44.79 / 76.50 |
| 65,536 | Glimmer | 0.41 / 0.58 / 0.89 |
| 259,840 | Qwen4 | 43.02 / 70.62 / 118.93 |
| 259,840 | Nemo | 80.96 / 124.68 / 209.74 |
| 259,840 | Flash | 121.03 / 184.49 / 309.42 |
| 259,840 | Glimmer | 1.48 / 1.17 / 1.43 |

**Glimmer's load times exclude preparation.** We primed prefixes incrementally with cooling pauses outside the timer. At 259,840 tokens with two or four clients, requests shared a warm document and used distinct follow-ups. Other Glimmer tests used independent primed prefixes. These measurements do not show cold prefill speed or capacity for multiple independent documents at the larger depth.

## Test setup and limits

We ran llama-benchy 0.4.0 directly on one DGX Spark over loopback with API latency mode and prefix caching enabled. Each test used three batches per phase, `--pp 2048` and `--tg 128`. Generation could stop before the 128-token cap.

| Profile | Model and serving settings |
|---|---|
| Qwen4 | Qwen4-35B-A3B, forum-fast NVFP4 with DFlash2 |
| Nemo | NemoChonk Nano 95B, multi-token prediction (MTP) depth 1 |
| Flash | Qwen3.8-Flash-Next-125B-A5B INT4, fast-upstream, MTP depth 5. Reduced-memory eager execution with a 10 GB KV cache, four sequences, 3,264 batched tokens and a 262,144-token context limit. |
| Glimmer | Muse Glimmer 1.5 30B, BF16 KV cache, fixed draft depth 12, GPU memory utilization setting 0.42 and a 512,000-token context limit |

[Measurements](measurements.json) gives arithmetic means and sample counts for both phases. Each profile contributed 42 requests and 18 batches per phase. Each request mean uses 3, 6 or 12 samples. Each aggregate mean uses only three batches, so small differences warrant caution.

These timings compare serving configurations. They do not measure answer quality, cache-hit rates or the cause of delays. The differing preparation and memory settings make this a case study outside the fixed-schedule leaderboard.
