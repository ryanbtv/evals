# SciFact: can a quantized local embedding model match a hosted one?

**December 30, 2026 UTC.** Qwen3-Embedding-8B at 4-bit quantization and Azure OpenAI's `text-embedding-3-large` scored **77.98% and 77.72%** on nDCG@10. The difference was too small to distinguish from query sampling variation. Both outscored `text-embedding-3-small` via GitHub Copilot.

Where the first useful result appeared mattered more than the difference in average scores. Azure put a relevant paper **first on eight more claims** than Qwen. But Qwen put a relevant paper **in the first five on seven more claims** than Azure. A reader who sees one result and a retrieval system that passes five results to a model have different priorities.

This is a single [BEIR SciFact](https://huggingface.co/datasets/BeIR/scifact) test, not a full MTEB run or a leaderboard submission. The [aggregate measurements](measurements.json) include enough rank counts to reconstruct all four retrieval metrics offline.

## What did each route retrieve?

Each route embedded the same 5,183 documents and 300 test claims. The test split contains 339 relevant claim–document pairs. Higher scores are better.

| Route | nDCG@10 | Recall@5 | MRR@10 | Precision@5 | Hit at 1 | Hit by 5 |
|---|---:|---:|---:|---:|---:|---:|
| Qwen · LM Studio | 77.98% | 85.98% | 73.89% | 19.20% | 192 | 262 |
| Azure · 3-large | 77.72% | 83.31% | 74.50% | 18.47% | 200 | 255 |
| Copilot · 3-small | 72.96% | 79.33% | 69.71% | 17.80% | 186 | 243 |

Hit counts measure claims with at least one relevant result. Recall measures the fraction of each claim's relevant papers retrieved, averaged over claims. The distinction matters for the 23 claims with multiple relevant papers. For 277 claims there is only one, so even a perfect ranking scores just 20% precision at five on those claims.

Of the 300 claims, **249** had a hit in the top five on both Qwen and Azure. Qwen alone found a hit on 13, Azure alone on six, and neither on 32.

## How uncertain are the differences?

The primary comparison uses the per-claim difference in nDCG@10, first route minus second. Differences and intervals are in percentage points, computed before rounding. Wins, ties and losses refer to scores, not identical document lists.

| Comparison | Difference | 95% paired interval | Wins / ties / losses |
|---|---:|---:|---:|
| Qwen − Azure | +0.26 | −1.80 to +2.34 | 50 / 209 / 41 |
| Qwen − Copilot | +5.02 | +2.53 to +7.53 | 75 / 192 / 33 |
| Azure − Copilot | +4.75 | +2.44 to +7.13 | 73 / 198 / 29 |

For each pair, resample the 300 claim IDs with replacement 10,000 times, using the same IDs for both routes. Take the 2.5th and 97.5th percentiles of the mean differences. These are individual intervals, not adjusted for multiple comparisons. They describe query sampling, not repeated runs, changes in service performance or other domains. The Qwen–Azure interval includes zero; it does not prove equivalence.

## Interactive queries and bulk indexing

| Route | Dimensions | Batch limit | Successful calls | Query p50 / p95 | Docs/s | Elapsed |
|---|---:|---:|---:|---:|---:|---:|
| Qwen · LM Studio | 4,096 | 4 | 1,394 | 183 / 195 ms | 1.2 | 75m 45s |
| Azure · 3-large | 3,072 | 16 | 371 | 222 / 584 ms | 24.4 | 18m 44s |
| Copilot · 3-small | 1,536 | 16 | 371 | 222 / 502 ms | 32.3 | 6m 11s |

The local route had the lowest measured query latency. Copilot finished the full pass first. These are **client observations**, not a controlled comparison of model speed:

- Each route sent the first 30 queries individually. Latency uses nearest-rank percentiles of those 30 requests through response parsing, not vector search time. The p95 is the second slowest observation.
- The remaining queries and documents used separate batches, with one request in flight per route. Both hosted routes ran through Bifrost concurrently. The local run followed later.
- Docs/s divides 5,183 by the sum of document request durations. Elapsed time includes queries, documents and deliberate pacing from the first request start to the last response. Azure targeted 90,000 input tokens/minute; Copilot allowed one request start per second. Different batch sizes, hardware, networks and pacing limit direct comparisons.

Both hosted routes reported **1,663,782 input tokens** each. At the Azure regional Standard retail rate of $0.143 per million, the Azure pass cost an estimated **$0.238** before credits. This is not an invoice. LM Studio returned zero for nonempty requests, so local token usage is unknown. We did not estimate local electricity or Copilot charges.

## Reproduce the retrieval comparison

1. Download the [BEIR SciFact archive](https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/scifact.zip) and verify its SHA-256 against the measurements. Keep all of `corpus.jsonl`. Filter `queries.jsonl` to IDs in `qrels/test.tsv`, preserving file order. Do not use training judgments.
2. Join each title and abstract with one space, then trim the result. Use `Qwen/Qwen3-Embedding-8B-GGUF` (`Q4_K_M`, 8,192-token context), Azure `text-embedding-3-large` v1 and GitHub Copilot `text-embedding-3-small` at their full output dimensions. Only Qwen queries receive this prefix, with one newline and a space after `Query:`:

   ```text
   Instruct: Given a scientific claim, retrieve scientific abstracts that provide evidence for or against the claim
   Query: <claim>
   ```

3. L2-normalize each vector, store as float32 and rank all documents by descending dot product for each query. Break ties in corpus order. Use no reranking, chunking or approximate index.
4. Treat judgments as binary and unjudged documents as nonrelevant. At rank `r` starting from one, discount each hit by `1/log2(r+1)`. Divide the sum through rank ten by the ideal sum for that query. Average over queries for nDCG@10. MRR@10 uses the reciprocal of the first relevant rank, or zero for a miss. For recall and precision divide hits in the first five by the number of relevant documents and by five, respectively.

The [offline tests](../../tests/test_scifact_study.py) reconstruct the scores from counts grouped by the number of relevant documents per query. They check the paired summaries but cannot recreate the intervals without per-query results. No query text, embeddings or request logs are included. To decide on another workload, repeat the comparison with its own relevance labels.
