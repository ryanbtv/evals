#!/usr/bin/env python3
"""Engine-agnostic evals with OpenCode and optional llama-benchy throughput.

OpenCode handles latency, tools and quality. Only live llama-benchy needs a
direct endpoint. Saved JSON imports need neither client. All output is local
unless --publish is explicitly used for a non-short run.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import threading
import time
import uuid
from typing import Any

import benchy
import lib

REPO = Path(__file__).resolve().parent.parent
QUALITY_DIR = REPO / "recipes" / "unsloth_Qwen4-35B-A3B-GGUF" / "quality"
DEFAULT_DATA = QUALITY_DIR / "data"


class OpenCodeError(RuntimeError):
    pass


def _json_object(text: str) -> dict:
    """Parse CLI JSON, tolerating non-JSON log lines around it."""
    text = text.strip()
    if not text:
        return {}
    try:
        value = json.loads(text)
        return value if isinstance(value, dict) else {"data": value}
    except ValueError:
        start, end = text.rfind("{"), text.rfind("}")
        if start >= 0 and end >= start:
            try:
                value = json.loads(text[start : end + 1])
                return value if isinstance(value, dict) else {"data": value}
            except ValueError:
                pass
        raise OpenCodeError(f"OpenCode returned non-JSON output: {text[:300]}")


def model_ref(value: str | None) -> dict[str, str] | None:
    """Convert provider/model#variant to OpenCode's model reference."""
    if not value:
        return None
    provider, separator, rest = value.partition("/")
    if not separator or not provider or not rest:
        raise ValueError("model must use PROVIDER/MODEL[#VARIANT]")
    model, marker, variant = rest.partition("#")
    if not model:
        raise ValueError("model must use PROVIDER/MODEL[#VARIANT]")
    ref = {"providerID": provider, "id": model}
    if marker:
        if not variant:
            raise ValueError("variant cannot be empty")
        ref["variant"] = variant
    return ref


class OpenCodeClient:
    def __init__(self, executable: str = "opencode", timeout: int = 3600):
        self.executable = executable
        self.timeout = timeout

    def api(self, method: str, path: str, body: dict | None = None) -> dict:
        command = [self.executable, "api", method, path]
        if body is not None:
            command += ["--data", json.dumps(body, separators=(",", ":"))]
        try:
            result = subprocess.run(
                command, capture_output=True, text=True, timeout=self.timeout,
                stdin=subprocess.DEVNULL,
                env={k: v for k, v in os.environ.items() if k != 'LLAMA_BENCHY_API_KEY'},
            )
        except subprocess.TimeoutExpired as exc:
            raise OpenCodeError(f"OpenCode API call timed out after {self.timeout}s") from exc
        except OSError as exc:
            raise OpenCodeError(f"OpenCode executable could not be run: {exc}") from exc
        if result.returncode:
            detail = (result.stderr or result.stdout).strip()[:500]
            raise OpenCodeError(f"OpenCode API {method} {path} failed: {detail}")
        return _json_object(result.stdout)

    def generate(self, prompt: str, model: dict | None) -> dict:
        body: dict[str, Any] = {"prompt": prompt}
        if model:
            body["model"] = model
        response = self.api("POST", "/api/experimental/generate/text", body)
        data = response.get("data") or {}
        if "text" not in data:
            raise OpenCodeError(f"generation response has no text: {response}")
        return {"content": data["text"], "usage": None}

    def session(self, model: dict | None, title: str, command: str | None = None) -> str:
        body: dict[str, Any] = {"title": title}
        if model:
            body["model"] = model
        if command:
            # Deny unexpected shell commands; the final exact allow is the only
            # command this eval is permitted to run. This is not a sandbox.
            body["permissions"] = [
                {"action": "shell", "resource": "*", "effect": "deny"},
                {"action": "shell", "resource": command, "effect": "allow"},
            ]
        response = self.api("POST", "/api/session", body)
        data = response.get("data") or {}
        session_id = data.get("id")
        if not session_id:
            raise OpenCodeError(f"session response has no id: {response}")
        return session_id

    def tool_case(self, case: dict, model: dict | None) -> dict:
        """Run one tool case and preserve the session evidence."""
        started = time.monotonic()
        session_id = self.session(model, f"evals-{case['id']}", case.get("command"))
        self.api("POST", f"/api/session/{session_id}/prompt", {"text": case["prompt"]})
        self.api("POST", f"/api/experimental/session/{session_id}/wait")
        messages = self.api("GET", f"/api/session/{session_id}/message?limit=100")
        calls = find_tool_calls(messages)
        return {
            "id": case["id"], "content": "", "secs": round(time.monotonic() - started, 3),
            "session_id": session_id, "tool_calls": calls, "messages": messages.get("data") or [],
        }


def find_tool_calls(value: Any) -> list[dict]:
    """Find assistant tool calls and shell messages in either API shape."""
    found: list[dict] = []
    if isinstance(value, dict):
        kind = str(value.get("type", "")).lower()
        if kind == "tool" and value.get("name"):
            found.append(value)
        elif kind == "shell" and "command" in value:
            found.append(value)
        elif any(key in value for key in ("toolID", "tool_call_id")) and "name" in value:
            found.append(value)
        for child in value.values():
            found.extend(find_tool_calls(child))
    elif isinstance(value, list):
        for child in value:
            found.extend(find_tool_calls(child))
    return found


def load_qeval():
    spec = importlib.util.spec_from_file_location("evals_qeval", QUALITY_DIR / "qeval.py")
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {QUALITY_DIR / 'qeval.py'}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def quality_jobs(data_dir: Path, short: bool) -> list[dict]:
    qeval = load_qeval()
    jobs: list[dict] = []
    for task, (_, _, _, _, repeats, _) in qeval.TASKS.items():
        path = data_dir / f"{task}.jsonl"
        if not path.exists():
            raise FileNotFoundError(f"missing quality dataset {path}; run qeval.py fetch first")
        rows = read_jsonl(path)
        if short:
            rows = rows[:1]
            repeats = 1
        for row in rows:
            for rep in range(repeats):
                jobs.append({"task": task, "row": row, "rep": rep})
    return jobs


def run_quality(client: OpenCodeClient, model: dict | None, output: Path, short: bool,
                concurrency: int) -> dict:
    qeval = load_qeval()
    jobs = quality_jobs(DEFAULT_DATA, short)
    output.mkdir(parents=True, exist_ok=True)
    lock = threading.Lock()
    counts = {task: 0 for task in qeval.TASKS}
    errors: list[str] = []
    # qeval.score reads one file per task, not the combined quality.jsonl file.
    streams = {task: (output / f"{task}.jsonl").open("w") for task in qeval.TASKS}
    combined = (output / "quality.jsonl").open("w")

    def one(job: dict) -> dict:
        started = time.monotonic()
        error = None
        try:
            result = client.generate(qeval.prompt_for(job["task"], job["row"]), model)
        except Exception as exc:  # keep the other cases running, then fail the phase
            result = {"content": "", "usage": None}
            error = str(exc)
            with lock:
                errors.append(f"{job['task']}:{job['row']['_id']}:{error}")
        record = dict(result)
        if error is not None:
            # qeval.score checks for the presence of this key, not its value.
            record["error"] = error
        record.update(id=job["row"]["_id"], rep=job["rep"], task=job["task"],
                      secs=round(time.monotonic() - started, 3))
        with lock:
            streams[job["task"]].write(json.dumps(record) + "\n")
            streams[job["task"]].flush()
            combined.write(json.dumps(record) + "\n")
            combined.flush()
            counts[job["task"]] += 1
        return record

    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
            list(pool.map(one, jobs))
    finally:
        for stream in streams.values():
            stream.close()
        combined.close()

    # Reuse the existing grader for tasks it supports. IFEval needs its separate
    # reference scorer and is deliberately left explicit rather than faked.
    score_error = None
    scores = {}
    try:
        qeval.score(str(DEFAULT_DATA), str(output))
        scores = json.loads((output / "scores.json").read_text())
        expected = [task for task in qeval.TASKS if task != "ifeval"]
        if not scores or any(task not in scores for task in expected):
            raise ValueError("qeval did not produce scores for every supported task")
    except Exception as exc:
        score_error = str(exc)
        (output / "score-error.txt").write_text(score_error)
    scored = bool(scores) and score_error is None
    (output / "quality-meta.json").write_text(json.dumps({
        "transport": "opencode-stateless-generate", "short": short,
        "counts": counts, "ifeval_scored": False, "other_scores": scored,
    }, indent=2))
    if errors or score_error:
        detail = "; ".join((errors + ([score_error] if score_error else []))[:3])
        raise OpenCodeError(f"quality phase failed: {detail}")
    return {"cases": len(jobs), "scores": scored}


def performance_cases(short: bool) -> list[dict]:
    if short:
        return [{"id": "short", "prompt": "Reply with exactly: OK"}]
    # Full mode is intentionally explicit: these are local latency probes, not
    # a claim to reproduce llama-benchy's token-throughput measurements.
    return [
        {"id": "short-context", "prompt": "Reply with a short greeting."},
        {"id": "long-context", "prompt": "Summarize the following text in one sentence.",
         "repeat": 2048},
    ]


def run_performance(client: OpenCodeClient, model: dict | None, output: Path,
                    short: bool, concurrency: int) -> dict:
    cases = performance_cases(short)
    expanded = []
    for case in cases:
        repeat = int(case.get("repeat", 1))
        expanded.append({**case, "prompt": (case["prompt"] + "\n\n") * repeat})
    output.mkdir(parents=True, exist_ok=True)
    lock = threading.Lock()
    errors: list[str] = []
    with (output / "performance.jsonl").open("w") as stream:
        def one(case: dict) -> None:
            started = time.monotonic()
            try:
                result = client.generate(case["prompt"], model)
                error = None
            except Exception as exc:
                result, error = {"content": "", "usage": None}, str(exc)
                with lock:
                    errors.append(f"{case['id']}:{error}")
            record = {**case, "prompt": "[prompt omitted]", "secs": round(time.monotonic() - started, 3),
                      "response_chars": len(result.get("content") or "")}
            if error is not None:
                record["error"] = error
            with lock:
                stream.write(json.dumps(record) + "\n")
                stream.flush()
        with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
            list(pool.map(one, expanded))
    if errors:
        raise OpenCodeError(f"performance phase failed: {'; '.join(errors[:3])}")
    return {"cases": len(expanded)}


def run_tools(client: OpenCodeClient, model: dict | None, output: Path,
              short: bool, concurrency: int) -> dict:
    # A harmless, read-only shell command is the default tool evidence case.
    cases = [{"id": "bash-printf", "command": "printf opencode-tool-ok", "prompt": (
        "Use the shell tool to run exactly `printf opencode-tool-ok` and no other command. "
        "Do not run any other command. Return the command output."
    )}]
    if not short:
        cases.append({"id": "bash-pwd", "command": "pwd", "prompt": (
            "Use the shell tool to run exactly `pwd` and no other command. "
            "Do not run any other command. Return the command output."
        )})
    output.mkdir(parents=True, exist_ok=True)
    results = []
    errors: list[str] = []
    # Sessions are intentionally sequential: tool permission state is per session.
    for case in cases:
        try:
            result = client.tool_case(case, model)
            if not result.get("tool_calls"):
                result["error"] = "no tool call was observed"
                errors.append(f"{case['id']}: no tool call was observed")
        except Exception as exc:
            result = {"id": case["id"], "error": str(exc), "tool_calls": []}
            errors.append(f"{case['id']}:{exc}")
        results.append(result)
    (output / "tools.json").write_text(json.dumps({"cases": results}, indent=2))
    if errors:
        raise OpenCodeError(f"tools phase failed: {'; '.join(errors[:3])}")
    return {"cases": len(results), "tool_calls": sum(len(x.get("tool_calls") or []) for x in results)}


def write_summary(output: Path, run_id: str, model: str | None, phases: dict,
                  grid: list[dict] | None = None, runner: str = 'opencode') -> dict:
    limitations = []
    if 'perf' in phases:
        limitations.append('OpenCode latency probes do not measure token throughput.')
    if 'tools' in phases:
        limitations.append('Tool cases record session evidence; no tool-eval-bench score is claimed.')
    summary = {
        "run_id": run_id, "model": model or "default", "runner": runner,
        "phases": phases, "perf_grid": grid or [], "tools": {"final_score": None},
        "resources": {}, "limitations": limitations,
    }
    (output / "summary.json").write_text(json.dumps(summary, indent=2))
    lines = [f"# Evals — {run_id}", "", f"- Runner: {runner}", f"- Model: {summary['model']}",
             f"- Phases: {', '.join(phases)}", *[f'- {text}' for text in limitations], '']
    if 'error' in phases:
        lines += [f"**Failed:** {phases['error']}", '']
    if grid:
        phase = phases['llama-benchy']
        metrics = lib.OVERVIEW_METRICS + (('End-to-end TTFT (ms)', 'e2e_ttft_ms', 0),)
        lines += [f"## llama-benchy ({phase['source']})", '',
                  f"[Measurements](perf.json) for `{phase['model']}`: pp {phase['pp']}, tg {phase['tg']}, "
                  f"{phase['runs']} run(s) per cell, latency mode: {phase.get('latency_mode', 'unknown')}.", '',
                  *lib.render_overview(lib.perf_overview(grid, metrics))]
    lines.append('Results are local unless --publish was requested for a full run.\n')
    (output / 'summary.md').write_text('\n'.join(lines))
    return summary


def publish(output: Path, run_id: str) -> None:
    # Reuse the existing sanitizer, but do not invoke any Sparkrun code.
    destination = REPO / "runs" / run_id
    if destination.exists():
        raise OpenCodeError(f"refusing to overwrite existing published run: {destination}")
    lib.sanitize_tree(output, destination)
    summaries = []
    for path in sorted((REPO / "runs").glob("*/summary.json")):
        try:
            summaries.append(json.loads(path.read_text()))
        except ValueError:
            pass
    (REPO / "leaderboard.md").write_text(lib.leaderboard(summaries))


def detach(output: Path, argv: list[str]) -> int:
    output.mkdir(parents=True, exist_ok=True)
    log = (output / "run.log").open("a")
    command = [sys.executable, str(Path(__file__).resolve()), *argv]
    try:
        process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=log,
                                   stderr=subprocess.STDOUT, start_new_session=True,
                                   cwd=str(REPO))
    finally:
        log.close()
    (output / "pid").write_text(str(process.pid))
    print(process.pid)
    return 0


def main(argv: list[str] | None = None) -> int:
    raw_argv = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--model", help="OpenCode provider/model#variant, or literal API model for standalone llama-benchy")
    parser.add_argument("--perf", action="store_true", help="run performance latency probes")
    parser.add_argument("--tools", action="store_true", help="run session-based tool cases")
    parser.add_argument("--quality", action="store_true", help="run the qeval quality suite")
    parser.add_argument("--short", action="store_true", help="one local case; never publish")
    parser.add_argument("--conc", type=int, default=1, help="concurrent generation requests")
    parser.add_argument("--output", type=Path, help="local output directory")
    parser.add_argument("--publish", action="store_true", help="publish a full run to runs/")
    parser.add_argument("--detach", action="store_true", help="run detached and print its PID")
    parser.add_argument("--opencode", default=os.environ.get("OPENCODE", "opencode"),
                        help="OpenCode executable (default: PATH or OPENCODE)")
    parser.add_argument("--timeout", type=int, default=3600, help="seconds per OpenCode call or whole llama-benchy grid")
    benchy.add_arguments(parser)
    args = parser.parse_args(raw_argv)
    if os.path.sep in args.opencode or (os.path.altsep and os.path.altsep in args.opencode):
        args.opencode = str(Path(args.opencode).expanduser().resolve())
    selected = [name for name, enabled in (("perf", args.perf), ("tools", args.tools), ("quality", args.quality)) if enabled]
    use_benchy = args.llama_benchy or args.import_benchy is not None
    if not selected and not use_benchy:
        selected = ["perf"] if args.short else ["perf", "tools", "quality"]
    benchy.configure(args, parser, bool(selected))
    try:
        model = model_ref(args.model) if selected else None
    except ValueError as exc:
        parser.error(str(exc))
    runner = 'opencode' if selected else 'llama-benchy'
    if selected and use_benchy:
        runner = 'opencode+llama-benchy'
    if args.conc < 1:
        parser.error("--conc must be at least 1")
    stamp = f"{dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S')}--{uuid.uuid4().hex}"
    output = args.output or REPO / "raw-runs" / f"{stamp}--{runner}"
    output = output.resolve()
    if use_benchy and output.exists() and any(p.name not in ('pid', 'run.log') for p in output.iterdir()):
        parser.error('use a fresh --output directory for llama-benchy')
    if args.detach:
        # Keep the child in the foreground runner, and make its output path
        # independent of the caller's working directory.
        child_argv = []
        skip = False
        paths = {'--output': output, '--opencode': args.opencode, '--import-benchy': args.import_benchy,
                 '--benchy-python': args.benchy_python, '--tokenizer': args.tokenizer}
        for value in raw_argv:
            if skip:
                skip = False
                continue
            if value == "--detach":
                continue
            if value.partition('=')[0] in paths:
                skip = '=' not in value
                continue
            child_argv.append(value)
        for option, path in paths.items():
            if path is not None:
                child_argv += [option, str(path)]
        return detach(output, child_argv)
    output.mkdir(parents=True, exist_ok=True)
    client = OpenCodeClient(args.opencode, args.timeout)
    run_id = output.name
    phases: dict[str, dict] = {}
    grid = []
    label = args.model
    try:
        if use_benchy:
            phase, grid = benchy.run(args, model['id'] if model else args.model, output)
            phases['llama-benchy'] = phase
            label = label or phase['model']
        if "perf" in selected:
            phases["perf"] = run_performance(client, model, output, args.short, args.conc)
        if "tools" in selected:
            phases["tools"] = run_tools(client, model, output, args.short, args.conc)
        if "quality" in selected:
            phases["quality"] = run_quality(client, model, output, args.short, args.conc)
    except Exception as exc:
        phases["error"] = str(exc)
        write_summary(output, run_id, label, phases, grid, runner)
        print(f"evals failed: {exc}", file=sys.stderr)
        return 1
    write_summary(output, run_id, label, phases, grid, runner)
    if args.publish and not args.short:
        publish(output, run_id)
        print(f"published {REPO / 'runs' / run_id}")
    else:
        print(f"local results: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
