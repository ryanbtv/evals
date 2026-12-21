# Glimmer 1.5: 512K tuning and long-context reliability

**December 21, 2026 · One DGX Spark (GB10).** FlashInfer with 12 fixed draft tokens and FP8 KV gave the fastest **warm decode** at both depths. BF16 KV with a smaller memory reservation completed three **uncached 150,528-token** requests. The latter run also changed the enclosure and did **not** repeat the quality suite. Neither FlashInfer quality run passed the simulated safety gate.

This is a follow-up to the [original study](README.md), not a fixed-schedule leaderboard run. All new profiles used a 512,000-token limit, the [same NVFP4 target and assistant](../../recipes/glimmer-15-dense/README.md#512k-qualification-variants), low reasoning effort and a resident embedding service. See [qualification.json](qualification.json) for the samples, trial points and cancellations. The original results remain in [measurements.json](measurements.json).

## Short screen: why we tested fixed 12

We screened FP8 KV profiles at a GPU memory fraction of 0.68. Each chat cell is the median aggregate output rate over three batches of 256 tokens per request. C1 and C4 mean one and four concurrent clients. The cold column is one separate 32,768-token request, not a median.

| JSON label | Target attention | Draft | Chunk | C1 tok/s | C4 tok/s | Cold seconds |
|---|---|---|---:|---:|---:|---:|
| `base` | Triton | Adaptive 15 | 2,048 | 41.80 | 133.48 | 15.891 |
| `b4096` | Triton | Adaptive 15 | 4,096 | 40.29 | 124.69 | 17.368 |
| `fixed15` | Triton | Fixed 15 | 2,048 | 48.07 | 126.26 | 15.859 |
| `flash15` | FlashInfer | Fixed 15 | 2,048 | 42.73 | 121.34 | 13.397 |
| `flash8` | FlashInfer | Fixed 8 | 2,048 | 48.75 | 128.53 | 13.458 |
| `flash12` | FlashInfer | Fixed 12 | 2,048 | 58.92 | 127.64 | 13.384 |

The tasks asked for Python tests of a queue built with two stacks. We used temperature 1, top-p 0.95, top-k 20 and seed `1234 + client_index + 10 * repetition` (zero-based). Time runs from the first client start to the last finish, including prefill and reasoning. `first_event_s` is the median within each batch to the first reasoning or text delta. `visible` counts requests with text. `drafts`, `verified` and `accepted` are counter deltas summed over the three batches.

The adaptive baseline verified 15 tokens per draft at C1, but only 11.47 at C4. Compared with that baseline, FlashInfer fixed 12 improved the short C1 median by 41% and lost 4% at C4. **The C1 gain did not carry over to the broader coding sample.**

## Quality and end-to-end speed

We used the [original tool and speed protocols](README.md#tool-use-and-correctness). The Triton reference here is the **262,144** run, not a new 512K quality result. Both FlashInfer runs used 2,048-token chunks, 12 fixed drafts and a 0.68 reservation. The target used FlashInfer in both. The draft backend changed from FlashInfer with FP8 to FlashAttention with BF16. The FP8 scale warning disappeared with BF16; this does not isolate the cause of any score change.

| Metric | Triton FP8 reference | FlashInfer FP8 | FlashInfer BF16 |
|---|---:|---:|---:|
| Tool-eval-bench 2.8.0 hard score | 96 | 95 | 94 |
| Perfect on all three trials | 87/96 | 84/96 | 83/96 |
| Harness pass^k | 90.6% | 87.5% | 86.5% |
| Simulated safety gate | Pass | Fail: TC-82 | Fail: TC-89 |
| Coding, 71 prompts (tok/s) | 57.46 | 55.97 | 56.48 |
| ~16K, 6 prompts (tok/s) | 23.74 | 26.58 | 25.67 |
| ~32K, 6 prompts (tok/s) | 17.49 | 19.02 | 19.93 |
| Sum of 83 request times (s) | 1,024.89 | 1,004.65 | 988.76 |

Each tool run scored 288 of 291 requested trials. All excluded TC-45. Both FlashInfer runs scored zero in all three trials on implicit tool need (TC-03). The FP8 warning concerned an unconfirmed recipient; the BF16 warning concerned an incorrect claim of payment after partial success. These were simulations. The score differences do not establish a precision effect.

The SPEED-Bench IDs and order matched. Rates include reasoning and prefill. One BF16 coding request stopped with 92 completion tokens and no visible text. We counted it in throughput, not in the median time to visible text. The sums exclude inter-request cooling. No coding correctness score is implied.

## Cold prefill: one output token, no cache hits

These are wall times for local `/v1/completions` calls with synthetic token IDs, temperature zero and `max_tokens=1`. They are not chat latency through a gateway. Every completed cold row had zero prefix hits and zero preemptions. The cache-query delta equaled the requested input length. A stop is **not** a completed measurement.

| Input tokens | Triton FP8 | FlashInfer FP8 | FlashInfer BF16 | BF16, reduced reservation, case off |
|---:|---:|---:|---:|---:|
| 32,768 | 15.850 s | 13.384 s | 13.198 s | 13.148 s |
| 65,536 | 38.628 s | 29.775 s | 29.209 s | 29.153 s |
| 131,072 | 104.270 s | Stopped | 69.622 s | 73.449 s |
| 150,528 | 130.113 s | Not run | Stopped | 87.323 s |

The Triton column uses the staged and long tests, not the separate short screen. Two other back-to-back 65,536-token Triton calls took 38.547 and 38.983 s. The FlashInfer FP8 32K result comes from the screen. We report only the repeated BF16 warm 64K result below because an embedding service replacement invalidated the first run's post-check. The resident embedding service's context limit changed from 2,048 to 17,408 before the resumed BF16 and case-off long tests.

To reconstruct the matched cold inputs, use `random.Random(412612 + n + int(n == 150528))` and draw `n` integers with `randrange(1000, 20000)`. The reduced-reservation repeats used seeds 912614 and 912615. The earlier short Triton fan trials used separate inputs. Supply the list as `prompt`, not a string. Check the server's reported token count and counter deltas. The 512K setting is a limit, **not** a successful 512K cold test.

## Warm decode: exact prefixes prepared before timing

One client, llama-benchy 0.4.0, PP 2,048, TG 128, one warmup and three measured runs. Values are means of the three samples. TTFT is end-to-end time to first token for the follow-up. Prefix counters in the JSON cover the **whole cell**, including preparation and warmup.

| Profile | 65,536 TTFT | Decode tok/s | 259,840 TTFT | Decode tok/s |
|---|---:|---:|---:|---:|
| FlashInfer FP8 | 1.635 s | 34.70 | 3.278 s | 24.81 |
| FlashInfer BF16 | 1.533 s | 26.52 | 3.064 s | 17.21 |
| BF16 reduced, case off | 1.507 s | 23.27 | 3.072 s | 18.06 |

We rendered the load and follow-up prompts and primed their shared token prefix in cooled steps of 8,192, 6,144, 4,096 and 3,072 tokens, switching at 49,152, 100,000 and 182,000 tokens. We checked prefix hits between steps. We used `--adapt-prompt` at 259,840. The FP8 64K decode samples ranged from 23.51 to 53.22 tok/s; compare the individual samples as well as the mean.

## Thermal limits and incomplete runs

The board reading is the maximum of seven ACPI zones, not the GPU sensor. We sampled board temperature about every 100 ms and sampled GPU telemetry separately. The limits below describe experimental safeguards, **not** recommended operating temperatures. The early Triton fan tests used a 100°C ceiling and a 98°C cancellation threshold; none reached 94°C. The GPU and available-memory hard stops were 89°C and 14 GiB.

| Profile | Incomplete input | Elapsed before cancellation | Reason |
|---|---:|---:|---|
| Triton FP8, 4,096 chunk | 65,536 | 35.1 s | NVIDIA thermal slowdown flag; peak board 91.6°C |
| FlashInfer FP8 | 131,072 | 42.1 s | Precautionary 93°C cancellation below the 94°C ceiling; no slowdown flag |
| FlashInfer BF16 | 150,528 | 71.9 s | Software thermal slowdown flag at 92.4°C board, 82°C GPU; cumulative counters did not advance |

The BF16 long tests used a 99°C board ceiling, with cancellation at 98°C, GPU at 84°C, less than 16 GiB available or a slowdown flag. No limit was raised during the matched BF16 comparison.

## Enclosure and memory reservation

After a reboot with the case removed, two starts at 0.68 reported `NV_ERR_NO_MEMORY` during KV allocation. The harness stopped before inference on both attempts. The server reached ready, and the second attempt reported all requested blocks allocated. This is not evidence of a thermal shutdown or a process killed by the OS.

The completed case-off trial used **0.42 instead of 0.68**. KV allocation fell from about 50 GiB to 17.60 GiB, with estimated capacity down from 3.72M to 1.31M tokens. These are not measured concurrent capacities. No new driver allocation errors occurred during this trial. The maximum context remained 512,000.

| Fresh input | Time | Start ACPI | Peak ACPI | Peak GPU |
|---|---:|---:|---:|---:|
| 150,528 #1 | 87.323 s | 56.9°C | 94.3°C | 80°C |
| 150,528 #2 | 87.415 s | 56.9°C | 92.6°C | 80°C |
| 150,528 #3 | 83.710 s | 80.7°C | 93.0°C | 80°C |

We cooled before #2 but not between #2 and #3. The last pair processed 301,056 tokens in **171.125 s** of request time. Across all six cold calls (680,960 tokens), no slowdown flag, counter increase, cache hit or preemption was observed.

Over the first 71.9 s of the **first** 150,528-token request in each BF16 run, mean hottest-zone temperature was 89.09°C with the case on versus 87.56°C off. Mean power at GPU utilization ≥90% was 91.77 versus 91.48 W. Peak GPU temperature fell from 82°C to 80°C. The reservation, reboot and unverified fan and ambient conditions prevent attributing the difference solely to the enclosure. Two consecutive requests are not an endurance test. We did not run the tool or SPEED-Bench suites at 0.42.
