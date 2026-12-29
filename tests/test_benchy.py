import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'bench'))
import opencode_runner as runner  # noqa: E402


def fixture():
    def row(depth, clients, context=False):
        return dict(context_size=depth, concurrency=clients, prompt_size=2048, response_size=128,
                    is_context_prefill_phase=context, pp_throughput=1000, e2e_ttft=320,
                    tg_throughput=dict(mean=40, values=[40] * 3),
                    tg_req_throughput=dict(mean=20, values=[20] * (3 * clients)))
    return dict(model='example/chat', version='0.4.0', latency_mode='generation', max_concurrency=2,
                benchmarks=[row(0, 1), row(0, 2), row(1024, 1, True), row(1024, 1),
                            row(1024, 2, True), row(1024, 2)])


class TestBenchy(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root / 'out'
        self.source = self.root / 'report.json'
        self.source.write_text(json.dumps(fixture()))
        repo = mock.patch.object(runner, 'REPO', self.root)
        repo.start()
        self.addCleanup(repo.stop)

    def invoke(self, *args):
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            return runner.main(['--output', str(self.out), *args])

    def summary(self):
        return json.loads((self.out / 'summary.json').read_text())

    def test_offline_publish_with_no_executables(self):
        report = fixture()
        report.update(headers={'X-Example': 'omit-me'})
        report['benchmarks'][1]['prompt'] = 'omit-me'
        self.source.write_text(json.dumps(report))
        with mock.patch('subprocess.run', side_effect=AssertionError):
            self.assertEqual(self.invoke('--import-benchy', str(self.source), '--publish'), 0)
        summary = self.summary()
        self.assertEqual(summary['runner'], 'llama-benchy')
        self.assertEqual(summary['model'], 'example/chat')
        self.assertEqual(list(summary['phases']), ['llama-benchy'])
        self.assertEqual(len(summary['perf_grid']), 4)
        self.assertEqual(summary['perf_grid'][1]['tg_req_tok_s'], 20)
        self.assertEqual(summary['perf_grid'][1]['tg_tok_s'], 40)
        self.assertEqual(summary['perf_grid'][1]['e2e_ttft_ms'], 320)
        published = self.root / 'runs' / 'out'
        self.assertIn('Per-request decode tok/s, 1024', (published / 'summary.md').read_text())
        self.assertIn('End-to-end TTFT (ms), 1024 | 320 | 320', (published / 'summary.md').read_text())
        self.assertIn('example/chat | 0 | 20.0', (self.root / 'leaderboard.md').read_text())
        self.assertNotIn('omit-me', (published / 'perf.json').read_text())
        self.assertEqual(json.loads((published / 'summary.json').read_text()), summary)

    def test_matches_real_published_grid(self):
        original = next((ROOT / 'runs').glob('20261210T060333Z--*/perf.json'))
        self.assertEqual(self.invoke('--import-benchy', str(original)), 0)
        expected = json.loads(original.with_name('summary.json').read_text())
        self.assertEqual(self.summary()['perf_grid'], expected['perf_grid'])

    def test_combined_and_short_publish_guard(self):
        with mock.patch.object(runner.OpenCodeClient, 'generate', return_value={'content': 'ok'}) as generate:
            self.assertEqual(self.invoke('--model', 'provider/example/chat#test', '--import-benchy',
                                         str(self.source), '--perf', '--short', '--publish'), 0)
        self.assertEqual(generate.call_args.args[1]['id'], 'example/chat')
        self.assertEqual(set(self.summary()['phases']), {'llama-benchy', 'perf'})
        self.assertEqual(self.summary()['model'], 'provider/example/chat#test')
        self.assertTrue((self.out / 'performance.jsonl').exists())
        self.assertFalse((self.root / 'runs').exists())

    def test_later_failure_preserves_benchmark_without_publishing(self):
        with mock.patch.object(runner, 'run_tools', side_effect=RuntimeError('tool failure')):
            self.assertEqual(self.invoke('--model', 'provider/example/chat', '--import-benchy',
                                         str(self.source), '--tools', '--publish'), 1)
        self.assertEqual(len(self.summary()['perf_grid']), 4)
        self.assertFalse((self.root / 'runs').exists())

    def test_bad_evidence_never_publishes(self):
        for problem in ('null', 'missing clients', 'nan', 'context only', 'gap', 'duplicate', 'wrong model',
                        'mixed tg', 'empty', 'malformed', 'lost run'):
            with self.subTest(problem=problem):
                self.out = self.root / problem
                report = fixture()
                rows = report['benchmarks']
                if problem == 'null':
                    rows[-1]['tg_req_throughput'] = None
                elif problem == 'missing clients':
                    rows[-1]['tg_req_throughput']['values'].pop()
                elif problem == 'nan':
                    rows[0]['tg_throughput']['mean'] = float('nan')
                elif problem == 'context only':
                    rows[:] = [rows[-2]]
                elif problem == 'gap':
                    rows.pop()
                elif problem == 'duplicate':
                    rows.append(rows[-1])
                elif problem == 'wrong model':
                    report['model'] = 'other'
                elif problem == 'mixed tg':
                    rows[-1]['response_size'] = 32
                elif problem == 'empty':
                    rows.clear()
                elif problem == 'lost run':
                    rows[0]['tg_throughput']['values'].pop()
                self.source.write_text('{' if problem == 'malformed' else json.dumps(report))
                self.assertEqual(self.invoke('--import-benchy', str(self.source), '--model', 'example/chat',
                                             '--runs', '3', '--publish'), 1)
                self.assertIn('error', self.summary()['phases'])
                self.assertFalse((self.root / 'runs').exists())

    def test_live_launch_with_fake_python_module(self):
        module = self.root / 'llama_benchy.py'
        module.write_text('''import os, sys, pathlib
args = sys.argv[1:]
assert '--api-key=fixture-marker' in args
assert 'LLAMA_BENCHY_API_KEY' not in os.environ
assert args[args.index('--depth')+1:args.index('--concurrency')] == ['0', '1024']
assert args[args.index('--concurrency')+1:args.index('--pp')] == ['1', '2']
assert args[args.index('--model')+1] == 'example/chat'
assert args[args.index('--tokenizer')+1] == 'example/tokenizer'
assert args[args.index('--format')+1] == 'json'
print('fixture-marker', file=sys.stderr)
pathlib.Path(args[args.index('--save-result')+1]).write_bytes(pathlib.Path(__file__).with_name('report.json').read_bytes())
''')
        with mock.patch.dict(os.environ, PYTHONPATH=str(self.root), LLAMA_BENCHY_API_KEY='fixture-marker'), \
                mock.patch('subprocess.run', wraps=subprocess.run) as launch:
            self.assertEqual(self.invoke('--llama-benchy', '--base-url', 'https://example.invalid/v1',
                                         '--model', 'example/chat', '--tokenizer', 'example/tokenizer',
                                         '--depth', '0', '1024', '--concurrency', '1', '2', '--timeout', '10'), 0)
        self.assertNotIn('fixture-marker', str(launch.call_args))
        self.assertEqual(launch.call_args.kwargs['timeout'], 10)
        self.assertEqual(self.summary()['phases']['llama-benchy']['source'], 'live')
        for p in self.out.iterdir():
            self.assertNotIn('fixture-marker', p.read_text())

    def test_live_failure_or_timeout_never_publishes(self):
        for case in ('timeout', 'failed', 'no file'):
            self.out = self.root / case
            with self.subTest(case=case), mock.patch('subprocess.run') as launch:
                if case == 'timeout':
                    launch.side_effect = subprocess.TimeoutExpired(['private-marker'], 1)
                launch.return_value.returncode = int(case == 'failed')
                self.assertEqual(self.invoke('--llama-benchy', '--base-url', 'http://localhost/v1',
                                             '--model', 'bare-id', '--publish'), 1)
                self.assertNotIn('private-marker', self.summary()['phases']['error'])
                self.assertFalse((self.root / 'runs').exists())

    def test_live_schedule_must_match(self):
        with mock.patch('subprocess.run') as launch:
            def partial(cmd, **kwargs):
                Path(cmd[cmd.index('--save-result') + 1]).write_text(self.source.read_text())
                return subprocess.CompletedProcess(cmd, 0)
            launch.side_effect = partial
            self.assertEqual(self.invoke('--llama-benchy', '--base-url', 'http://localhost/v1',
                                         '--model', 'example/chat', '--depth', '0', '1024', '4096',
                                         '--concurrency', '1', '2', '--publish'), 1)
            self.assertIn('grid', self.summary()['phases']['error'])

    def test_detach_resolves_input_path(self):
        with mock.patch.object(runner, 'detach', return_value=0) as detach:
            self.assertEqual(self.invoke('--import-benchy=report.json', '--detach'), 0)
        self.assertIn(str(Path('report.json').resolve()), detach.call_args.args[1])

    def test_cli_guardrails(self):
        for args in (['--llama-benchy'], ['--concurrency', '2'], ['--depth', '0'],
                     ['--llama-benchy', '--import-benchy', 'a'], ['--import-benchy', 'a', '--quality'],
                     ['--llama-benchy', '--base-url', 'https://example.invalid/v1', '--model', 'm', '--runs', '0']):
            with self.subTest(args=args), self.assertRaises(SystemExit):
                self.invoke(*args)
