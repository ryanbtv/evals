# Archived NemoChonk boot recipes (public-safe snapshots)

Sanitized historical snapshots of the two sparkrun yamls referenced by the
DGX Spark boot chain, observed 2026-12-30 (read-only, no live changes).

**Not deployable.** These files are a record, not a launcher. Host-specific
paths are replaced with placeholders, so they do not run as-is. They record
the observed boot configuration; the running service is managed outside this
repo and its state is separate from these files.

| File | Role (as observed 2026-12-30) | Source sha256 (pre-sanitization) |
| --- | --- | --- |
| `nemochonk-nano-nvfp4-vllm.yaml` | ExecStart target of `sparkrun-workloads.service` | `554fe4699e0c3ec29f5112c93238e2f6e854b6df2dfd6f13f7876fae73cda2f8` |
| `nemochonk-seqs4-20261229T191533Z.yaml` | Rollback recipe kept in the NemoChonk work dir | `4ff0ac7307a9a9b45b736c1b86fd9bf33392ad272d510160f6d0cac0c4379d90` |

## Substitutions applied

All tuning and settings are preserved; only these host-specific values were
replaced, and a short header comment was added to each file:

- `<MODELS>` — local model store directory (host path).
- `<WORK>` — NemoChonk work directory (host path, date-stamped).

No secrets or private values were found in either source, so no snapshot was
omitted. Sanitized files are not hash-pinned to the originals by design.

## Context

- `recipes/staged-forum-fast/STAGED.md` — 2026-12-30 observation: the boot
  unit targets the NemoChonk recipe with a 102 GiB MemAvailable gate and a
  guard pre-check; the 88 GiB note there is historical.
- The unit itself has no Ansible role (hand-edited drift); unit changes are
  out of scope for this repo.
