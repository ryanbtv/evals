# Muse Glimmer 1.5 30B Dense: NVFP4 + DFlash2 on one DGX Spark

This is a **direct vLLM container recipe**, not a YAML input to `bench/run`.
See the [case study](../../case-studies/glimmer-15-dense/README.md) for measured results and thermal stops.
The 512,000-token profile changes only `--max-model-len` from the 262,144-token benchmark profile.

## Artifacts

Use the ARM64 image and matching files from the [pinned upstream recipe](https://github.com/tonyd2wild/Muse-Glimmer-1.5-30B-NVFP4-DGX-Spark/tree/8716dadcf5fdba35ac9b812168a957b29f14e734).
The tested host used one GB10, 128 GB of unified memory and NVIDIA driver 580.178.04.
The image contained vLLM `0.36.0rc1.dev355+gbbeefbde4`.

Stage these model snapshots and the four Python files **outside the repository**. Use the paths below relative to a dedicated working directory.
Review the overlays before use. They replace code inside this specific nightly image.

| Path | Source |
|---|---|
| `target/` | [Meta NVFP4 target at 10be8b0a](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-NVFP4/tree/10be8b0abc62ea899ac715f7d9ad29517b203604) |
| `draft/` | [Meta NVFP4 assistant at 29586efd](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-NVFP4-assistant/tree/29586efd3008f8df8f0c6fd573ec283e3cd85e43) |
| `overlay/` | [Pinned Python files](https://github.com/tonyd2wild/Muse-Glimmer-1.5-30B-NVFP4-DGX-Spark/tree/8716dadcf5fdba35ac9b812168a957b29f14e734/overlay/vllm), verified against [overlay.sha256](overlay.sha256) |
| `cache/` | Writable compile cache for this recipe. Use a separate cache if you change the kernels, overlays or draft length. |

## Launch settings

**Use an independent thermal and memory guard.** The example does not install one.
Our guard stopped the model at a hottest ACPI zone of 94°C, GPU temperature of 89°C or less than 14 GiB of available memory.
These are test limits, not manufacturer specifications. Even a single cold 64K prefill triggered the guard.
The upstream 8,192-token setting also hit the limit during graph capture, after autotuning finished.

The following Bash example assumes the image is already present. Set `RECIPE` to the absolute path of this recipe directory.
Run from the staging directory with no competing inference workload except the embedding service.
Keep `CTX=512000` for incremental use. Set `CTX=262144` to reproduce the comparison profile.

```bash
set -euo pipefail
: "${RECIPE:?Set RECIPE to the absolute path of recipes/glimmer-15-dense}"
CTX=${CTX:-512000}
case "$CTX" in 262144|512000) ;; *) exit 64 ;; esac
sha256sum -c "$RECIPE/overlay.sha256"
test -s target/config.json && test -s draft/config.json || exit 1
test -d cache && test -w cache || exit 1
awk '/^MemTotal:/{t=$2} /^MemAvailable:/{a=$2} END{exit !(t>0 && a>t*0.68+16*1048576)}' /proc/meminfo
v=/usr/local/lib/python3.14/dist-packages/vllm
image=vllm/vllm-openai@sha256:2abda28d50bf84be954eb207cbe0f0bae70579b7c457761cdf0b4131b86e0c1e
docker run --pull never --restart no --gpus all --shm-size 8g \
  --user "$(id -u):$(id -g)" --security-opt no-new-privileges --cap-drop ALL \
  --ulimit memlock=-1 --ulimit stack=67108864 -p 127.0.0.1:30000:8000 \
  -e HOME=/tmp -e XDG_CACHE_HOME=/tmp/glimmer/.cache \
  -e HF_HUB_OFFLINE=1 -e TRANSFORMERS_OFFLINE=1 -e VLLM_NO_USAGE_STATS=1 -e DO_NOT_TRACK=1 \
  -e VLLM_CACHE_ROOT=/tmp/glimmer/.cache/vllm-glimmer-k15-b2048 \
  -v "$PWD/cache:/tmp/glimmer/.cache" -v "$PWD/target:/models/NVFP4:ro" \
  -v "$PWD/draft:/models/NVFP4-assistant:ro" \
  -v "$PWD/overlay/muse_glimmer.py:$v/model_executor/models/muse_glimmer.py:ro" \
  -v "$PWD/overlay/prompt_logprob.py:$v/v1/worker/gpu/sample/prompt_logprob.py:ro" \
  -v "$PWD/overlay/kv_cache_planning.py:$v/v1/core/kv_cache_planning.py:ro" \
  -v "$PWD/overlay/adaptive_verification.py:$v/v1/worker/gpu/spec_decode/adaptive_verification.py:ro" \
  --entrypoint vllm "$image" serve /models/NVFP4 \
  --served-model-name muse-glimmer-1.5-30b --host 0.0.0.0 --port 8000 \
  --kv-cache-dtype fp8 --gpu-memory-utilization 0.68 --max-model-len "$CTX" \
  --max-num-seqs 8 --max-num-batched-tokens 2048 --disable-flashinfer-autotune \
  --enable-auto-tool-choice --tool-call-parser muse_glimmer --reasoning-parser muse_glimmer \
  --generation-config auto --default-chat-template-kwargs '{"reasoning_effort":"low"}' \
  --speculative-config '{"method":"dflash","model":"/models/NVFP4-assistant","num_speculative_tokens":15,"enable_adaptive_verification":true}' \
  --kernel-config '{"linear_backend_per_quant":{"nvfp4_w4a16":"humming","nvfp4_w4a4":"humming"}}' \
  --compilation-config '{"cudagraph_capture_sizes":[1,2,4,8,16,32,48,64,96,128],"pass_config":{"fuse_norm_quant":true}}'
```

Check `GET http://127.0.0.1:30000/v1/models` for `max_model_len`.
After generation, check `/metrics` for nonzero `vllm:spec_decode_num_accepted_tokens_total`.
The runtime calls the method `dflash`; the assistant architecture is `DFlash2DraftModel`.
The template accepts `low`, `medium`, `high` and `xhigh`, not `none`. Allow output space for reasoning.
