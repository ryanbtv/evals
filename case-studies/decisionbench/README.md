# DecisionBench pilot: what did six more correct answers cost?

**December 30, 2026 UTC.** Gemini Decision 2 got **329 of 430** decisions right, versus **323** for Microsoft Decision 1.1. Gemini had **$0.02531 more in reported charges** ($0.03852 vs. $0.01321). Two Microsoft rejections had unknown charges, so the invoice difference is unknown.

On the 428 rows both answered, Gemini's lead narrowed to four and was **not statistically significant**. Microsoft cost about a third as much per priced request. Their p95 latencies were similar, but Microsoft's p99 was twice Gemini's (863 vs. 426 ms).

Jev was fastest and cheapest, but missed 38 of 90 binary decisions. Clef had the lowest paired log loss in both scoring views, at the highest observed cost and p95. The best choice depends on whether the application uses the winning label or the full probability distribution.

This is a local comparison through Bifrost and OpenRouter, not an official leaderboard result. [Aggregate measurements](measurements.json) include the public model IDs, counts and reported charges.

## What arrived across all 430 rows?

Stage 1 ran Microsoft. Stage 2 reused that baseline and attempted six more routes. We ran one sequential pass, with no client retries. Six routes attempted all 430 rows. Perplexity `pplx-decider-v1.3:free` returned HTTP 429 on two different rows and remains unranked.

Each accuracy uses **430** as the denominator. Invalid answers and HTTP errors count as misses. Strict scoring was primary. After observing rounding errors in probability sums, we added a secondary rounding-aware analysis of the same responses.

| Model | Strict valid | Strict correct | Adjusted valid | Adjusted correct | p50 / p95 / p99 ms | Priced rows | USD / 1k |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gemini Decision 2 | 430 | 329 (76.51%) | 430 | 329 (76.51%) | 184 / 323 / 426 | 430 | 0.089578 |
| Microsoft Decision 1.1 | 428 | 323 (75.12%) | 428 | 323 (75.12%) | 206 / 328 / 863 | 428 | 0.030867 |
| Nemotron 3.5 Decision 8B | 430 | 322 (74.88%) | 430 | 322 (74.88%) | 172 / 349 / 457 | 430 | 0.048240 |
| Clef | 384 | 287 (66.74%) | 427 | 315 (73.26%) | 222 / 884 / 2505 | 430 | 0.247666 |
| Clef Flash | 403 | 290 (67.44%) | 429 | 307 (71.40%) | 239 / 511 / 780 | 429 | 0.038117 |
| Jev 1.16 | 430 | 297 (69.07%) | 430 | 297 (69.07%) | 138 / 232 / 316 | 430 | 0.026730 |

Latency uses nearest-rank request times across all attempts. USD / 1k is 1,000 times the reported subtotal divided by priced rows, including charged failures. Both stages together had **$0.20682 in reported charges** and **5 unknown charges**: Microsoft's two HTTP 413s, Flash's HTTP 422 and both Perplexity attempts.

Clef's receipts imply two input rates: 254 at $0.240 and 176 at $0.192 per million tokens. A single catalog price would misstate the observed cost.

## Where did the gap come from?

Correct counts include misses in each column's denominator. Arrows show changes after rounding adjustment.

| Model | Candidate selection / 300 | Ordinal scoring / 40 | Binary classification / 90 |
|---|---:|---:|---:|
| Gemini Decision 2 | 226 | 22 | 81 |
| Microsoft Decision 1.1 | 217 | 23 | 83 |
| Nemotron 3.5 Decision 8B | 217 | 23 | 82 |
| Clef | 183 → 211 | 23 | 81 |
| Clef Flash | 190 → 207 | 22 | 78 |
| Jev 1.16 | 222 | 23 | 52 |

Gemini gained nine selections over Microsoft and lost three decisions across the other types. Jev came second on selection. Ordinal exact matches differed by just one row across all six models.

**Gemini vs. Microsoft alone:** excluding the two Microsoft rejections leaves 428 common answers, including 327 correct for Gemini and 323 for Microsoft.

| | Microsoft right | Microsoft wrong |
|---|---:|---:|
| Gemini right | 310 | 17 |
| Gemini wrong | 13 | 88 |

The exact two-sided McNemar test uses only the 30 disagreements in correctness: `2 × P[Binomial(30, 0.5) ≤ 13] = 0.585`. This does not establish equivalence. Ten rows per task and one pass give limited evidence about other samples or repeatability.

## Quality on rows all six answered

Each cell shows **strict → adjusted**. The shared set grew from **367 to 425** valid rows, including **38 to 40** ordinal rows. Compare models within each view: the rows changed even for models that recovered no answers.

| Model | Accuracy | NLL ↓ | Brier ↓ | Rank MAE ↓ |
|---|---:|---:|---:|---:|
| Gemini Decision 2 | 77.66% → 76.24% | 0.931 → 1.037 | 0.357 → 0.379 | 0.735 → 0.800 |
| Microsoft Decision 1.1 | 76.84% → 75.29% | 1.150 → 1.301 | 0.383 → 0.408 | 0.718 → 0.766 |
| Nemotron 3.5 Decision 8B | 76.02% → 74.59% | 1.310 → 1.518 | 0.408 → 0.440 | 0.689 → 0.751 |
| Clef | 75.20% → 73.65% | 0.868 → 0.969 | 0.376 → 0.399 | 0.675 → 0.724 |
| Clef Flash | 72.48% → 71.29% | 0.869 → 0.973 | 0.404 → 0.424 | 0.712 → 0.749 |
| Jev 1.16 | 69.48% → 68.71% | 4.228 → 4.837 | 0.459 → 0.482 | 0.723 → 0.789 |

Strict scoring accepts probability mass within `0.0001` of one. The adjusted check requires complete, unique candidate IDs, finite probabilities in [0, 1] and mass error at most `min(0.002, N × 0.00005) + 1e-12` for N candidates. Beyond strict tolerance, each probability must be a multiple of 0.0001. We normalize by total mass after choosing the winner. This recovered 43 of Clef's 46 invalid answers and all 26 of Flash's. It cannot recover HTTP failures.

## Reproduce the sample and scores

1. Use the standard inputs from the [pinned DecisionBench eval split](https://huggingface.co/datasets/Hanno-Labs/decision-bench/tree/071b7b2d2e1504c89e1e5a811a3f82e1bfe3aedb). Sort ascending by SHA-256 of `decision-bench-v1:<row_id>`. Group by task in first-seen order and concatenate the first ten rows per task (**43 × 10**). Move the first row of each decision type to the front in encounter order. Check the SHA-256 of the compact JSON array of ordered IDs against the measurements. This weights tasks equally, regardless of their size in the full dataset.
2. Send one native decision question per row using the standard instruction, state and candidates. Map predicate true to the first candidate, choices to IDs and ordinal indexes to levels sorted by numeric value. Restore original candidate order before taking the first maximum. Accuracy is the fraction matching the gold ID.
3. Average scores over applicable rows. Every valid answer here had a distribution. For predicted probabilities `p` and target distribution `q`, NLL is `−Σ qᵢ ln(max(pᵢ, 1e−15))` and Brier is `Σ (pᵢ − qᵢ)²`. Rank MAE averages the absolute distance between predicted expected rank and gold rank on ordinal rows only.
