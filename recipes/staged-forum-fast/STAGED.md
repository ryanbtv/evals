# Staged on dgx01 2026-12-09 — NOT RUN (current SGLang qwen4 is in use)
Source: https://github.com/jtoberling/qwen4recipes/tree/main/2026-12-09_Qwen4_RadixArk_fast (fetched 2026-12-09)
Recipe: qwen4-35b-a3b-nvfp4-forum-fast.yaml (dgx01 edits are noted at the top). Mod: mods/qwen4-thinking-budget (needs `sparkrun run --trust`).
Same weights + drafter already cached: RadixArk NVFP4 @7d83fac3, Dflash2 @cb9d9b21. New: image myllmbox/qwen4-35b-a3b-vllm:v1.1 (arm64, ~11 GB, digest 1165ebc9).
Upstream numbers (llama-benchy 0.4.0, pp2048/tg128): tg c1 91.8-93.6, c10 294-309, c16 420; pp ~6.2-6.6K. Ours (SGLang DFlash2): ~68 tg c1 @64K.
Steps:
 1. (safe while live) docker pull myllmbox/qwen4-35b-a3b-vllm:v1.1@sha256:1165ebc9...
 2. sparkrun stop <qwen4 workload>; sparkrun run --trust ~/recipes/staged-forum-fast/qwen4-35b-a3b-nvfp4-forum-fast.yaml
 3. bench c1@64K + tools eval; A/B num_speculative_tokens 5 vs 7 (upstream: positions 6-7 accept ~0%).
 4. Rollback: sparkrun stop; sparkrun run ~/recipes/RadixArk_Qwen4-35B-A3B-NVFP4.yml --ensure --no-ready-wait --no-auto-detect
Watch: sampling override (presence_penalty 1.5, min_p 0.05, reasoning_effort xhigh default, 64K thinking budget) changes behavior vs current; 512K context; image is third-party (myllmbox).

## 2026-12-10 deployed for testing
- 06:02Z SGLang qwen4 stopped (sparkrun stop). forum-fast running as qwen4-35b-a3b on :8000.
- Full ~/evals suite (perf + tools) running via bench-then-serve.sh, log bench.log, raw-runs/20261210T060333Z--qwen4-35b-a3b-nvfp4-forum-fast.
  After it ends, the script relaunches forum-fast and restarts sparkrun-proxy (the harness also restarts the proxy).
- sparkrun-workloads.service still points to the SGLang recipe; a reboot restores SGLang.
- Rollback: sparkrun stop qwen4-35b-a3b-nvfp4-forum-fast.yaml; sudo systemctl stop sparkrun-proxy; sparkrun run ~/recipes/RadixArk_Qwen4-35B-A3B-NVFP4.yml --ensure; sudo systemctl start sparkrun-proxy

## 2026-12-14 status
- Production since 2026-12-11: sparkrun-workloads.service boots this recipe (MemAvailable gate 88 GiB). SGLang is the fallback, not the boot model. The note above about a reboot restoring SGLang is superseded.
- Results: runs/20261210T060333Z--qwen4-35b-a3b-nvfp4-forum-fast (tg/req c1 80.8 @ 65536, 89.7 @ 259840; tools 88).
- The directory keeps its staging name because the boot unit and rollback steps use this path.
- The SGLang fallback recipe is recipes/RadixArk_Qwen4-35B-A3B-NVFP4/RadixArk_Qwen4-35B-A3B-NVFP4.yml. On dgx01 the flat copy ~/recipes/RadixArk_Qwen4-35B-A3B-NVFP4.yml is identical.

## 2026-12-30 observation — boot unit repointed to NemoChonk
- Read-only observation: sparkrun-workloads.service ExecStart now targets ~/nemochonk-20261227/bench-recipe/nemochonk-nano-nvfp4-vllm.yaml, not this recipe. ExecStartPre checks: nemochonk-guard.service active + MemAvailable >= 102 GiB. The 88 GiB gate above is historical (as of 2026-12-14).
- Public-safe snapshots of the boot and rollback yamls: recipes/archive/nemochonk-boot/ (sanitized, not deployable; host paths replaced).
- The rollback paths above (lines 10 and 18) remain valid. The unit has no Ansible role; unit changes are out of scope for this repo.
