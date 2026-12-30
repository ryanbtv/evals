import json
import math
from pathlib import Path
from statistics import median
import unittest


STUDY = Path(__file__).resolve().parents[1] / 'case-studies' / 'infernix-dgx-spark'
REPORT = (STUDY / 'README.md').read_text(encoding='utf-8')
DATA = json.loads((STUDY / 'measurements.json').read_text(encoding='utf-8'))
PROFILES = ('upstream', 'v7', 'mtp', 'dflash')
GRID = {0: (1, 2, 4, 8, 10), 65536: (1, 2, 4, 8, 10),
        128768: (1, 2, 4, 8), 259840: (1, 2, 4)}


def rows(phase):
    return [dict(zip(DATA['columns'], row)) for row in DATA[phase]]


def table(heading):
    section = REPORT.split(heading, 1)[1].split('\n##', 1)[0]
    return [[cell.strip() for cell in line.strip('|').split('|')]
            for line in section.splitlines() if line.startswith('| ')][1:]


class InfernixStudy(unittest.TestCase):
    def test_grid_and_cache(self):
        expanded = {(65536, 8), (65536, 10), (128768, 8), (259840, 4)}
        shorts = {}
        total = 0
        for phase in ('inference', 'context_load'):
            cold = phase == 'context_load'
            expected = [(p, d, c) for p in PROFILES for d, clients in GRID.items()
                        if d or not cold for c in clients]
            actual = []
            for r in rows(phase):
                p, d, c = r['profile'], r['depth'], r['concurrency']
                actual.append((p, d, c))
                total += r['request_n']
                self.assertEqual((r['request_n'], r['aggregate_n'], r['errors']), (3*c, 3, 0))
                self.assertEqual(r['cache_zero'], 3*c if cold or not d else 0)
                if cold or not d:
                    self.assertEqual(r['cache_max'], 0)
                else:
                    self.assertGreater(r['cache_min'], 0)
                pool = 1572864 if (d, c) in expanded else 524288
                self.assertEqual(r['pool_requested'], {'upstream': pool, 'v7': 1572864,
                                                        'mtp': 2097152, 'dflash': 2097152}[p])
                self.assertEqual(r['lanes'], 10 if p == 'v7' else 8)
                self.assertEqual(r['output_max'], 128)
                if r['short']:
                    self.assertTrue(cold)
                    self.assertEqual(r['short'], 1)
                    shorts[p, d, c] = r['output_min']
                else:
                    self.assertEqual(r['output_min'], 128)
            self.assertCountEqual(actual, expected)
        self.assertEqual(total, 1428)
        self.assertEqual(shorts, {('v7', 65536, 2): 82, ('v7', 65536, 8): 83,
                                  ('v7', 65536, 10): 89, ('upstream', 259840, 4): 73})

    def test_table_values_and_winners(self):
        for phase, heading, metrics in (
            ('inference', '## Inference leaderboard', [('decode_total_tps', max), ('e2e_ttft_ms', min)]),
            ('context_load', '## Cold context load', [('prefill_total_tps', max)]),
        ):
            workloads = {}
            for r in rows(phase):
                workloads.setdefault((r['depth'], r['concurrency']), {})[r['profile']] = r
            lines = table(heading)
            self.assertEqual(len(lines), len(workloads))
            for line, (d, c) in zip(lines, sorted(workloads)):
                self.assertEqual(line[:2], [f'{d:,}', str(c)])
                group = workloads[d, c]
                self.assertEqual(len(line[2:]), 4)
                for p, cell in zip(PROFILES, line[2:]):
                    values = cell.split(' / ')
                    self.assertEqual(len(values), len(metrics))
                    for value, (key, best) in zip(values, metrics):
                        winner = best(group, key=lambda name: group[name][key])
                        number = f'{group[p][key]:,.2f}'
                        self.assertEqual(value, f'**{number}**' if p == winner else number)

    def test_paired_results_and_drafts(self):
        for phase, metric, pair, wins, change in (
            ('inference', 'decode_total_tps', ('v7', 'upstream'), 17, 22.2),
            ('inference', 'decode_total_tps', ('mtp', 'dflash'), 17, 28.7),
            ('context_load', 'prefill_total_tps', ('v7', 'upstream'), 0, -8.1),
            ('context_load', 'prefill_total_tps', ('mtp', 'dflash'), 12, 0.55),
        ):
            points = {(r['profile'], r['depth'], r['concurrency']): r[metric] for r in rows(phase)}
            a, b = pair
            deltas = [100 * (value / points[b, d, c] - 1)
                      for (p, d, c), value in points.items() if p == a]
            self.assertEqual(sum(x > 0 for x in deltas), wins)
            self.assertAlmostEqual(median(deltas), change, places=2 if change == 0.55 else 1)
        for p, counts in [('mtp', (17817, 32088)), ('dflash', (9607, 31101))]:
            measured = rows('inference') + rows('context_load')
            self.assertEqual(tuple(sum(r[k] for r in measured if r['profile'] == p)
                                   for k in ('non_ngram_accepted', 'non_ngram_drafted')), counts)

    def test_trial_separate_from_rankings(self):
        for phase in ('trial_inference', 'trial_context_load'):
            trial = rows(phase)
            self.assertCountEqual([(r['profile'], r['depth'], r['concurrency']) for r in trial],
                                  [('trial', d, c) for d in (65536, 128768) for c in (1, 2)])
            self.assertEqual(sum(r['request_n'] for r in trial), 18)
        self.assertCountEqual(DATA['trial_queue_timeouts'], [
            {'depth': d, 'concurrency': 4, 'http_status': 503} for d in (65536, 128768)])
        lines = []
        for r in rows('trial_inference'):
            d, c = r['depth'], r['concurrency']
            self.assertEqual(r['cache_zero'], 4 if (d, c) == (128768, 2) else 0)
            lines.append([f'{d:,}', str(c)] + [f'{r[k]:,.2f}' for k in
                                               ('decode_total_tps', 'decode_req_tps', 'e2e_ttft_ms')])
        self.assertCountEqual(table('## Earlier single-lane trial'), lines)

    def test_public_aggregate_schema(self):
        phases = {'inference', 'context_load', 'trial_inference', 'trial_context_load'}
        metadata = {'benchmark': 'llama-benchy 0.4.0', 'latency_mode': 'api',
                    'prefix_caching': True, 'pp': 2048, 'tg': 128, 'runs': 3}
        self.assertEqual(set(DATA), phases | set(metadata) | {'columns', 'trial_queue_timeouts'})
        self.assertEqual({k: DATA[k] for k in metadata}, metadata)
        self.assertEqual(DATA['columns'], (
            'profile depth concurrency request_n aggregate_n decode_req_tps decode_total_tps '
            'e2e_ttft_ms e2e_ttft_p95_ms prefill_total_tps cache_min cache_max cache_zero '
            'output_min output_max short errors lanes pool_requested non_ngram_accepted non_ngram_drafted'
        ).split())
        for phase in phases:
            for row in DATA[phase]:
                self.assertEqual(len(row), len(DATA['columns']))
                self.assertIn(row[0], PROFILES + ('trial',))
                for value in row[1:]:
                    if value is not None:
                        self.assertIn(type(value), (float, int))
                        self.assertTrue(math.isfinite(value) and value >= 0)
        self.assertNotRegex(REPORT, r'(?i)/users/|/home/|~/|file://|\.lan\b|\.local\b|\b(?:\d{1,3}\.){3}\d{1,3}\b|\.ndjson\b')
