"""Optional llama-benchy phase. Native JSON is also the offline input format."""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

import lib


def add_arguments(parser):
    group = parser.add_argument_group("llama-benchy (independent of OpenCode --perf and --conc)")
    mode = group.add_mutually_exclusive_group()
    mode.add_argument("--llama-benchy", action="store_true", help="run a direct HTTP throughput grid")
    mode.add_argument("--import-benchy", type=Path, metavar="FILE", help="use a saved JSON report instead")
    group.add_argument("--base-url", help="OpenAI-compatible API root; key from LLAMA_BENCHY_API_KEY")
    group.add_argument("--benchy-python", help="Python with llama_benchy installed (default: current Python)")
    group.add_argument("--tokenizer", help="tokenizer ID or directory with tokenizer.json")
    group.add_argument("--latency-mode", choices=("api", "generation"))
    group.add_argument("--depth", nargs="+", type=int, help="context depths (default: 0)")
    group.add_argument("--concurrency", nargs="+", type=int, help="clients per cell (default: 1)")
    group.add_argument("--pp", type=int, help="prompt tokens (default: 2048)")
    group.add_argument("--tg", type=int, help="decode tokens (default: 128)")
    group.add_argument("--runs", type=int, help="repetitions per cell (default: 3; inferred on import)")


def configure(args, parser, combined):
    live_options = (args.base_url, args.tokenizer, args.benchy_python, args.latency_mode)
    schedule = (args.depth, args.concurrency, args.pp, args.tg, args.runs)
    if not args.llama_benchy and any(x is not None for x in live_options):
        parser.error("live benchmark options require --llama-benchy")
    if not args.llama_benchy and not args.import_benchy:
        if any(x is not None for x in schedule):
            parser.error("benchmark schedule requires --llama-benchy or --import-benchy")
        return
    if combined and not args.model:
        parser.error("specify --model PROVIDER/MODEL for combined runs")
    for values, minimum in ((args.depth or [], 0), (args.concurrency or [], 1)):
        if len(values) != len(set(values)) or any(v < minimum for v in values):
            parser.error("use unique nonnegative depths and unique positive client counts")
    if any(n is not None and n < 1 for n in (args.pp, args.tg, args.runs, args.timeout)):
        parser.error("--pp, --tg, --runs and --timeout must be positive")
    if args.import_benchy:
        args.import_benchy = args.import_benchy.resolve()
        return
    if not args.model or not args.base_url:
        parser.error("--llama-benchy requires --model and --base-url")
    url = urlsplit(args.base_url)
    if url.scheme not in ('http', 'https') or not url.hostname or url.username is not None or url.query or url.fragment:
        parser.error("use an HTTP(S) API root without credentials, query or fragment")
    if args.short and (args.depth not in (None, [0]) or args.concurrency not in (None, [1]) or args.runs not in (None, 1)):
        parser.error("short mode runs one repetition at depth 0, concurrency 1")
    args.depth = args.depth or [0]
    args.concurrency = args.concurrency or [1]
    args.pp = args.pp or 2048
    args.tg = args.tg or 128
    args.runs = args.runs or (1 if args.short else 3)
    args.latency_mode = args.latency_mode or "generation"
    if args.tokenizer and (args.tokenizer.startswith(('/', '.', '~')) or Path(args.tokenizer).is_dir()):
        directory = Path(args.tokenizer).expanduser().resolve()
        if not (directory / 'tokenizer.json').is_file():
            parser.error("local tokenizer directory needs tokenizer.json")
        args.tokenizer = str(directory)
    if args.benchy_python and os.sep in args.benchy_python:
        # Do not resolve the venv's Python symlink to the system interpreter.
        args.benchy_python = str(Path(args.benchy_python).expanduser().absolute())


# Upstream 0.4.0 accepts the key only via argparse. Set it inside the child,
# never in the OS command line, a saved command, or an exception message.
_LAUNCH = """import os, runpy, sys
key = os.environ.pop('LLAMA_BENCHY_API_KEY', '')
if key:
    sys.argv.append('--api-key=' + key)
runpy.run_module('llama_benchy', run_name='__main__')
"""


def run(args, model: str | None, output: Path) -> tuple[dict, list[dict]]:
    if args.import_benchy:
        report = json.loads(args.import_benchy.read_text())
    else:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'report.json'
            cmd = [args.benchy_python or sys.executable, '-c', _LAUNCH,
                   '--base-url', args.base_url, '--model', model,
                   '--depth', *map(str, args.depth), '--concurrency', *map(str, args.concurrency),
                   '--pp', str(args.pp), '--tg', str(args.tg), '--runs', str(args.runs),
                   '--latency-mode', args.latency_mode, '--format', 'json', '--save-result', str(path)]
            if args.tokenizer:
                cmd.extend(['--tokenizer', args.tokenizer])
            print(f'llama-benchy: {len(args.depth) * len(args.concurrency)} cells, '
                  f'{args.runs} run(s) per cell, grid timeout {args.timeout}s', flush=True)
            try:
                result = subprocess.run(cmd, stdin=subprocess.DEVNULL, timeout=args.timeout,
                                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except subprocess.TimeoutExpired:
                raise RuntimeError(f'llama-benchy exceeded {args.timeout}s for the grid') from None
            if result.returncode or not path.is_file():
                raise RuntimeError(f'llama-benchy failed (exit {result.returncode}); check --benchy-python, endpoint and credentials')
            report = json.loads(path.read_text())
    phase, grid, evidence = validate(report, model, args)
    (output / 'perf.json').write_text(json.dumps(evidence, indent=2, allow_nan=False) + '\n')
    return phase, grid


def _number(value):
    return type(value) in (int, float) and math.isfinite(value)


def _metric(value, name):
    if value is None or _number(value):
        return value
    if isinstance(value, dict) and _number(value.get('mean')):
        samples = value.get('values')
        if isinstance(samples, list) and all(_number(v) for v in samples):
            metric = {'mean': value['mean'], 'values': samples}
            if _number(value.get('std')):
                metric['std'] = value['std']
            return metric
    raise ValueError(f'invalid llama-benchy metric: {name}')


def validate(report, model, args):
    """Accept one rectangular schedule. Never count a context load as decode."""
    if not isinstance(report, dict) or not isinstance(report.get('benchmarks'), list) or not report['benchmarks']:
        raise ValueError('expected llama-benchy JSON with a nonempty benchmarks array')
    identity = report.get('model')
    if (not isinstance(identity, str) or not identity.strip() or (model and identity != model)
            or any(ch in identity for ch in '\r\n|')):
        raise ValueError('missing or mismatched llama-benchy model')
    # Copy measurement fields only. Extra metadata can contain endpoints, prompts or headers.
    evidence = {'model': identity, 'benchmarks': []}
    for key in ('version', 'timestamp', 'latency_mode', 'prefix_caching_enabled', 'latency_ms', 'max_concurrency'):
        if key in report and isinstance(report[key], (str, bool, int, float)):
            evidence[key] = report[key]
    measured = set()
    depths, concs = set(), set()
    pp, tg, runs = args.pp, args.tg, args.runs
    for raw in report['benchmarks']:
        if not isinstance(raw, dict):
            raise ValueError('invalid llama-benchy row')
        row = {k: raw.get(k) for k in ('context_size', 'concurrency', 'prompt_size', 'response_size')}
        if any(type(v) is not int or v < (0 if k == 'context_size' else 1) for k, v in row.items()):
            raise ValueError('invalid depth, concurrency, pp or tg in llama-benchy report')
        d, c = row['context_size'], row['concurrency']
        depths.add(d)
        concs.add(c)
        row['is_context_prefill_phase'] = raw.get('is_context_prefill_phase')
        if type(row['is_context_prefill_phase']) is not bool:
            raise ValueError('missing or invalid llama-benchy phase flag')
        for key in ('pp_throughput', 'pp_req_throughput', 'tg_throughput', 'tg_req_throughput',
                    'ttfr', 'est_ppt', 'e2e_ttft', 'peak_throughput', 'peak_req_throughput'):
            row[key] = _metric(raw.get(key), key)
        evidence['benchmarks'].append(row)
        if row['is_context_prefill_phase']:
            continue
        if (d, c) in measured:
            raise ValueError(f'duplicate measured cell at depth {d}, c{c}')
        measured.add((d, c))
        pp, tg = pp or row['prompt_size'], tg or row['response_size']
        if (pp, tg) != (row['prompt_size'], row['response_size']):
            raise ValueError('expected a single matching pp/tg pair per report')
        for field, clients in (('tg_throughput', 1), ('tg_req_throughput', c)):
            metric = row[field]
            if not isinstance(metric, dict) or metric['mean'] <= 0 or not metric['values'] or min(metric['values']) <= 0:
                raise ValueError(f'missing or invalid {field} at depth {d}, c{c}')
            runs = runs or len(metric['values'])
            if len(metric['values']) != runs * clients:
                raise ValueError(f'incomplete {field} at depth {d}, c{c}: expected {runs * clients} samples')
    if (len(measured) != len(depths) * len(concs) or (args.depth and set(args.depth) != depths)
            or (args.concurrency and set(args.concurrency) != concs)
            or report.get('max_concurrency', max(concs)) != max(concs)):
        raise ValueError('incomplete or unexpected llama-benchy grid; check measured depths and concurrency')
    if args.latency_mode and evidence.get('latency_mode') != args.latency_mode:
        raise ValueError('unexpected llama-benchy latency mode')
    grid = lib.perf_grid(evidence, sorted(depths), sorted(concs))
    phase = {k: v for k, v in evidence.items() if k != 'benchmarks'}
    phase.update(source='import' if args.import_benchy else 'live', cases=len(grid), pp=pp, tg=tg, runs=runs)
    return phase, grid, evidence
