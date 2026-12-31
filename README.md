# evals

A reproducible, engine-agnostic evals harness. `./bench/run` uses the
[OpenCode](https://opencode.ai/) CLI for latency, tools and quality. It can also
run [llama-benchy](https://github.com/eugr/llama-benchy) directly or import its
JSON offline. None of these paths require Sparkrun.

## Case studies

- [Infernix on DGX Spark](case-studies/infernix-dgx-spark/README.md) — Qwen4 and NemoChonk across 17 workloads, with separate rankings for decode, first-token latency and cold prefill.
- [Four models on DGX Spark with llama-benchy](case-studies/dgx-four-models/README.md) — first-token latency and decode throughput at 65,536 and 259,840 tokens with one, two and four concurrent requests.
- [SciFact: local Qwen vs. Azure and Copilot embeddings](case-studies/scifact/README.md) — retrieval quality across 300 claims, single-query latency and bulk indexing time.
- [DecisionBench pilot](case-studies/decisionbench/README.md) — accuracy, probability quality, latency and reported cost across six completed OpenRouter routes.
- [Muse Glimmer 1.5 Dense with DFlash2 on DGX Spark](case-studies/glimmer-15-dense/README.md) — Qwen4 comparison, incremental retrieval and [512K tuning, tool reliability and thermal trials](case-studies/glimmer-15-dense/qualification.md). See the [pinned vLLM recipe](recipes/glimmer-15-dense/README.md). These are not leaderboard runs.
- [Four models build the same iPad wall dashboard](case-studies/dash-ipad.md) — a review of the apps, simulator results and signed releases. This is separate from the fixed-schedule inference leaderboard.

## Tried, not adopted

- [NVIDIA SoloSpec: Qwen3.8-27B NVFP4 on DGX Spark](failed/2026-12-19-solospec-qwen38-27b-nvfp4.md) — two-pass SoloSpec improved coding throughput 4.59× over the same 27B target, but Qwen4 with DFlash2 remained faster and supported concurrent requests, prefix reuse and constrained output.
- [Ferrite: Qwen4-35B-A3B NVFP4 on DGX Spark](failed/2026-12-17-ferrite-qwen4-nvfp4.md) — faster single-stream decode, but repeated tool calls and long waits after small prompt edits. Includes a reproducer and retest criteria.

## Layout

```
bench/run           entry point: ./bench/run [flags]
bench/opencode_runner.py  phase selection, OpenCode client, summaries and publishing
bench/benchy.py     optional live throughput grid and offline JSON import
bench/run-sparkrun  legacy Sparkrun launcher (not used by ./bench/run)
bench/driver.py     legacy Sparkrun driver (not used by ./bench/run)
bench/lib.py        pure logic: parsing, summaries, leaderboard, sanitization
bench/config.yaml   legacy Sparkrun benchmark parameters
recipes/<slug>/     historical recipes and the committed qeval quality datasets;
                    catalog by engine: recipes/README.md
tests/              offline unit tests (stdlib unittest)
scripts/sync.sh     deploy the harness to the Spark / pull sanitized results back
failed/             experiments not adopted, separate from the leaderboard
runs/<UTC>--<slug>/ sanitized published results, one directory per run
leaderboard.md      index regenerated from runs/*/summary.json after each real run
raw-runs/           unsanitized local results (gitignored, stays on the Spark)
smoke-runs/         sanitized smoke results (gitignored)
```

## Running

The OpenCode phases need Python 3 and an `opencode` executable on `PATH` (or pass
`--opencode /path/to/opencode`). It does not need Sparkrun, PyYAML, or a particular
inference server. Select a provider/model with OpenCode's `provider/model#variant`
syntax. If `--model` is omitted, OpenCode uses its default model.

```sh
# One local performance probe; nothing is published.
./bench/run --short --perf --model acme/model

# Explicit category selection; categories can be combined.
./bench/run --perf --tools --quality --model acme/model

# A full run may publish sanitized output; short mode never does.
./bench/run --perf --quality --publish --model acme/model

# Detached execution; the PID is printed and output stays in raw-runs/.
./bench/run --short --perf --detach --model acme/model
```

`--perf` runs local wall-clock latency probes. OpenCode's one-shot response does not
provide Sparkrun-compatible token-throughput metrics, so no tok/s claim is made.
`--quality` reuses the committed qeval prompts, datasets, and grading. `--tools` uses
OpenCode sessions and records tool-call evidence; it does not fabricate a
tool-eval-bench score. Tool sessions deny unexpected shell commands and allow only
the exact read-only command in each case; this is command allowlisting, not a sandbox.
The generation and session APIs are experimental OpenCode V2 APIs.
Results default to `raw-runs/`; `--publish` is required for a full run to be copied to
`runs/` and is ignored in short mode.

### llama-benchy throughput

Select `--llama-benchy` or `--import-benchy FILE` alone for a throughput-only
run. Add any combination of `--perf`, `--tools`, and `--quality` for one combined
report. The default suite does not start an HTTP benchmark. `--conc` controls
OpenCode workers; `--concurrency` controls only the benchmark grid.

**Import a saved report.** Add `--format json --save-result report.json` to the
upstream command. Keep that file outside the new output directory. Do not redirect
stdout: it can include status messages. Import needs only Python 3.

```sh
# Standalone: use the model in the file. Publish to runs/ and rebuild leaderboard.md.
./bench/run --import-benchy report.json --publish

# Same measurements plus fresh OpenCode evals. Keep the result local.
./bench/run --import-benchy report.json --model provider/team/chat \
  --perf --tools --quality
```

**Run it directly.** Use a Python environment that already has llama-benchy
0.4.0. Pass `--benchy-python /path/to/venv/bin/python` if it differs from the
runner's Python. For authenticated endpoints, supply `LLAMA_BENCHY_API_KEY` in
the environment. The runner gives the key to the benchmark parser inside the
child process, not in the OS command line. Do not put credentials in the URL.

```sh
# Smoke: depth 0, one client, one repetition, local only.
./bench/run --llama-benchy --base-url "$BASE_URL" --model team/chat \
  --tokenizer "$TOKENIZER" --short

# Throughput followed by OpenCode cases. Omit --tools and --quality and use
# --model team/chat instead to run just the throughput grid.
./bench/run --llama-benchy --base-url "$BASE_URL" --model provider/team/chat \
  --tokenizer "$TOKENIZER" --depth 0 16384 65536 131072 259840 \
  --concurrency 1 2 4 --pp 2048 --tg 128 --runs 3 --latency-mode generation \
  --timeout 14400 --tools --quality --publish
```

- Standalone `--model` is the literal HTTP model ID. Combined runs require an
  OpenCode `provider/model#variant`. The benchmark uses only the model part
  (`team/chat` above), not the provider or variant settings. For imports the ID
  must match the report. A shared alias does not prove the same weights ran.
- Live defaults: depth 0, one client, pp 2048, tg 128, three repetitions and
  generation latency mode. `--timeout` bounds the **whole grid** (default 3600 s).
  Split large sweeps into separate reports if you need independent retries.
- Depth excludes the measured prompt, response and chat template. Leave room
  for all three. Use the model's actual tokenizer ID or a local directory with
  `tokenizer.json`. Check it before a long run, especially with Tekken models.
- The importer infers the grid and repetitions from the report. Supply `--depth`,
  `--concurrency`, `--runs`, `--pp` or `--tg` to check the intended schedule.
  Without these checks a completely absent depth or repetition can be invisible.
  Use one pp/tg pair per rectangular grid. Each cell needs positive aggregate
  and per-request decode samples for every repetition and client. Context-load
  rows cannot substitute for measurements. Invalid or failed runs do not publish.
- Use a fresh `--output` directory. `perf.json` contains measurement fields and
  samples, not arbitrary input metadata. `summary.json` and `summary.md` show
  the grid separately from OpenCode's `performance.jsonl` probes. The leaderboard
  shows the smallest and largest depths at c1/c4. Compare runs with matching
  schedules, latency modes, cache settings and network paths.

The legacy commands remain available as `./bench/run-sparkrun` for historical
reproduction, but they are not part of the active OpenCode path.

Run the offline tests with:

```sh
python3 -m unittest discover -s tests
```

## Legacy Sparkrun reference

The sections below document the old Sparkrun workflow. They are retained for historical
reproduction only; use `./bench/run-sparkrun`, not the active OpenCode `./bench/run`.

### Recipes

`recipes/` is the canonical location for the sparkrun recipes this harness runs: one
directory per model, holding the recipe `<slug>.yml`, the `mods/` it references (paths
resolve relative to the recipe), and any per-model benchmark spec files. The full
catalog — by engine, with provenance, archived vs runnable status, and run-only
versions — is [recipes/README.md](recipes/README.md). Run a published
recipe with `./bench/run-sparkrun recipes/<slug>/<slug>.yml`; flat names like
`RadixArk_Qwen3.8-27B-NVFP4.yml` also sit directly in `recipes/`. Everyone sharing the
harness should take recipes from here; keep edits in this repo so runs stay reproducible.

## Repair: re-running one performance depth

This is a maintenance tool, not normal use. It exists to replace invalid cells in an
existing run, for example the 2026-10-25 run whose 259968 depth exceeded the context
window:

```sh
./bench/run-sparkrun --rerun-perf-depth 259840 --merge-into raw-runs/<run-id> /path/to/recipe.yml
```

It runs only the performance phase at that one depth, with every other parameter from
`bench/config.yaml`, and writes its own logs, diagnostics, progress and platform info to
`raw-runs/<run-id>/rerun-<ts>/`. It then:

1. moves the run's `perf.{json,yaml,csv}` to `superseded/perf-before-rerun-<ts>.*`,
2. moves the replaced depths' task files to `superseded/perf-tasks/`
   (by default every original depth ≥ the re-run depth; override with `--replaces-depth`),
3. writes a merged `perf.json`, adds a note to the summary and `superseded/README.md`,
   and republishes the sanitized run and `leaderboard.md`.

If the re-run produces no measured rows, the parent run is left unchanged.
`bench/resummarize.py <raw-run-dir>` rebuilds any run's summary from its raw files.
From a workstation: `DGX_HOST=user@host scripts/sync.sh deploy`, then
`scripts/sync.sh pull` to fetch `runs/` and `leaderboard.md` for committing. The Spark's
`~/evals` is a git clone, so `deploy` fast-forwards it to `origin/main` over ssh; push to
`main` first.

## Phases

Each phase runs inside its own `sparkrun.api.capture_diagnostics` bundle
(`diagnostics/<phase>.ndjson`). A failing phase is recorded with its error and the
next phase still runs.

1. **performance** — llama-benchy 0.4.0 (pinned by sparkrun): pp 2048, tg 128,
   two depths — **short** 65536 and **long** 259840 — at concurrency 1 / 2 / 4, 3 runs per
   cell, prefix caching on. 259840 + 2048 (pp) + 128 (tg) = 262016, which leaves 128
   tokens of the model's 262144 window for chat-template and BOS tokens. The first run used
   259968 (zero slack). The server counted 1–2 extra tokens and rejected every measured
   request with HTTP 400.
   One sparkrun task per (depth, concurrency), each with a 14,400 s timeout;
   `exit_on_first_fail=False`, so a cell that times out or exhausts the KV cache is
   reported as `FAIL` and the sweep continues.
2. **tools** — tool-eval-bench v2.8.0, 3 trials, hard mode, temperature 0.

If a phase is interrupted (timeout, SIGTERM, crash) before sparkrun exports its results,
the driver rebuilds `perf.json` / `tools.json` from sparkrun's per-task cache
(`~/.cache/sparkrun/benchmarks/<benchmark_id>/runs/`), copies the raw task files to
`perf-tasks/` / `tools-tasks/`, and marks the JSON `recovered_from_task_cache: true`.

The inference server launches once (`no_stop=True`) and later calls reuse it with
`skip_run=True`. Before each call the driver checks `GET /v1/models`; if the server
died (for example after an out-of-memory cell) the next call relaunches it.
`summary.json → server_reuse` records launches and reused calls. The server is
stopped through `sparkrun.api.stop` in a `finally` block, with a
`sparkrun stop <recipe>` fallback, also on error or SIGTERM.

## Metrics

- **pp tok/s** — prompt-processing throughput, aggregate across concurrent requests.
- **tg tok/s (aggregate)** — llama-benchy `tg_throughput`. At concurrency > 1 this is
  all decoded tokens divided by (latest last token − earliest first token) of the batch.
  That window includes time later requests spend queued or prefilling, so when requests
  serialize (for example the KV pool cannot hold all contexts) it falls far below the
  per-request speed. At concurrency 1 it equals the per-request value.
- **tg tok/s per request** — llama-benchy `tg_req_throughput`: mean decode speed one
  request observes. This is the user-experienced speed.
  (Verified in llama-benchy 0.4.0 `results.py`: `tg_throughput` is documented
  "Generation tokens per second (total)" and computed from batch throughputs when
  concurrency > 1; `tg_req_throughput` is "per request".)
- **TTFT** — llama-benchy `ttfr` (time to first response token, ms), mean over runs.
  At depth > 0 the context is pre-filled with prefix caching on, so TTFT reflects the
  2048-token prompt on top of a cached context.
- Values are means of the configured runs. `FAIL` means the cell produced no measurement
  (timeout, request error, KV exhaustion or server crash).
  `†` means every measured request in the cell failed and the value comes from
  llama-benchy's context-load row instead (prefill of the full depth, then decode on it).
  `*` means some requests failed and the value averages only the successful ones.
  Failed requests are counted from each task's llama-benchy log (`HTTP <status>:` lines)
  and listed with their first error message in `summary.md`.
- **Tool score** — tool-eval-bench `final_score` (0–100) plus its rating, deployability,
  responsiveness and points.
- **Resources** — a background thread samples every 10 s (`resources:` in
  `bench/config.yaml`) into `resources.jsonl`: `/proc/meminfo` MemTotal/MemAvailable,
  `nvidia-smi` GPU util/power/temp, the model container's cgroup `memory.current` /
  `memory.peak`, and whether the server answers. GB10 memory is unified and nvidia-smi
  reports no per-process memory, so host MemAvailable is the real headroom (the container
  cgroup misses CUDA allocations). Baseline = samples after preflight, before the model
  loads; model footprint = used memory at the first healthy sample minus baseline; peak
  used / min available are over the whole run and per phase. Static sizing (runtime,
  image, mem-fraction / gpu-memory-utilization / kv_cache_bytes, chunked prefill) comes
  from the recipe. Before teardown the container's `docker logs` and
  `/tmp/sparkrun_serve.log` are saved to `diagnostics/server-<container>.*.log` and parsed
  for KV token capacity, weights / KV GiB, peak KV usage, max waiting requests,
  preemptions (vLLM) and retractions (SGLang).

## Outputs per run

`recipe.yml` (verbatim), `config.yaml` (effective config), `platform.json` (hardware,
OS, kernel, driver, CUDA, sparkrun / llama-benchy / tool-eval-bench versions, container
image and digest, harness commit, config), `perf.{yaml,json,csv}`,
`tools.{yaml,json,csv}`, `perf-tasks/` and `tools-tasks/` (only after a recovery),
`diagnostics/*.ndjson`, `harness.log` (full stdout/stderr), `progress.ndjson`
(every sparkrun progress event), `summary.md`, `summary.json`.

## Platform notes

Reference host: NVIDIA DGX Spark (GB10, aarch64, 128 GB unified memory), Ubuntu 26.04,
NVIDIA driver 580, CUDA 13.0, sparkrun 0.4.1, solo mode. Unified memory means the
recipe's memory fraction bounds the KV cache, so deep-context cells at high
concurrency are expected to fail on large models.

## Sanitization

Published copies under `runs/` pass through `lib.sanitize_text`: the home directory
becomes `~`, private IPv4 addresses and private LAN hostnames are replaced, and API
keys, bearer tokens, credential-like `key=value` pairs and SSH key paths are redacted.
Hardware, software versions, recipes and logs are otherwise kept verbatim. The raw
copy stays on the benchmark host under `raw-runs/`.

## Smoke mode

`BENCH_SMOKE=1` overlays `smoke:` from the config (depth 0, concurrency 1, 1 run;
1 tool trial without hard mode). It exists only
to validate the harness; its results go to `smoke-runs/` and never to the leaderboard.
