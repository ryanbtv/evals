# Archived bench-four attempt recipes (historical snapshots)

Recovered 2026-12-30 from dgx01 `~/bench-four-20261229/` (read-only). These
are attempt-level parameter variants of the already-tracked recipe
`recipes/qwen38-flash-next-int4-fast-upstream/qwen38-flash-next-int4-fast-upstream.yml`
(sha256 `05fb7e5720d3968e3a13fd17990b9f63be7c476eaf4fc651f453201b6c62f38a`).
They record reduced-memory and eager-mode launch configurations tried during
the bench-four campaign; they are not active launchers.

## Files and source hashes (sha256, verified after copy)

| File | Source on dgx01 | sha256 |
| --- | --- | --- |
| `qwen38-flash-next-int4-fast-upstream-attempt3-4.yml` | `~/bench-four-20261229/attempt3/flash-recipe/qwen38-flash-next-int4-fast-upstream.yml` (attempt4 byte-identical) | `ae5e7bc6ea1b9252b4e2d83377b62f6754af911aa896b6a7f237b8ccbfd6f761` |
| `qwen38-flash-next-int4-fast-upstream-attempt5.yml` | `~/bench-four-20261229/attempt5/flash-recipe/qwen38-flash-next-int4-fast-upstream.yml` | `3b62cea432f9c9d9475fc920da5c10dfa01fd677f7864680a46c0c41d38dbb49` |

## Diffs vs the tracked recipe

- attempt3/4 vs tracked: `max_num_seqs` 4 (tracked 8), `kv_cache_bytes` 10g
  (tracked 20g). No other changes.
- attempt5 vs tracked: additionally `max_num_batched_tokens` 3264 (tracked
  8192) and `--enforce-eager` added to the serve command.

## Dependency verdicts

- The bench-four `flash-recipe/mods/flashnext-int4-b12x/` copies on dgx01
  (attempts 3 and 5) are byte-identical to the in-repo copy under
  `recipes/qwen38-flash-next-int4-fast-upstream/mods/flashnext-int4-b12x/`
  (patch_b12x.py `6be3b47c`, run.sh `7797a563`, build_views.py `a3239675`,
  vllm_fp8_hybrid.py `2e166a8e`). No mod recovery needed; link to the
  existing tracked copy.
- `model_revision` is not pinned in these attempt yamls (the tracked recipe
  pins `8b145d7f6505f71521a73646c268e51f6af532e4`); the attempt runs used the
  same engine and revision per the attempt PROFILE notes.
- Container image digest matches the tracked recipe
  (`eugr/spark-vllm-b12x@sha256:03a95654...`).

## Public-safety check

Grep for host paths (`/home/`, `/Users/`), passwords, API keys, secrets and
private keys: no matches. The attempt PROFILE.md on dgx01 (not archived)
describes the capacity rationale; only the recipe yamls are archived here.
