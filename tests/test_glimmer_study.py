"""Offline consistency checks for the published Glimmer samples, not a GPU run."""

import json
import unittest
from pathlib import Path


STUDY = Path(__file__).resolve().parents[1] / 'case-studies' / 'glimmer-15-dense'
DATA = json.loads((STUDY / 'qualification.json').read_text())
REFERENCE = json.loads((STUDY / 'measurements.json').read_text())['glimmer']


class GlimmerStudy(unittest.TestCase):
    def test_screen_batches(self):
        self.assertEqual(set(DATA['screen']), {'base', 'b4096', 'fixed15', 'flash15', 'flash8', 'flash12'})
        for name, profile in DATA['screen'].items():
            self.assertEqual(profile['cold']['tokens'], 32768)
            for c in (1, 4):
                batch = profile[f'c{c}']
                self.assertEqual(len(batch['aggregate_tps']), 3)
                self.assertEqual(len(batch['first_event_s']), 3)
                self.assertLessEqual(batch['visible'], 3 * c)
                self.assertLessEqual(batch['accepted'], batch['verified'])
                fixed = {'fixed15': 15, 'flash15': 15, 'flash8': 8, 'flash12': 12}
                if name in fixed:
                    self.assertEqual(batch['verified'], fixed[name] * batch['drafts'])

    def test_quality_samples(self):
        self.assertEqual(set(DATA['qualification']), {'fp8', 'bf16'})
        for name, perfect, warning in [('fp8', 84, 'TC-82'), ('bf16', 83, 'TC-89')]:
            run = DATA['qualification'][name]
            tools = run['tools']
            points = tools['points']
            self.assertEqual(set(points), set(REFERENCE['tools']['points']))
            self.assertNotIn('TC-45', points)
            self.assertTrue(all(len(p) == 3 and set(p) <= {0, 1, 2} for p in points.values()))
            self.assertEqual(sum(p == [2, 2, 2] for p in points.values()), perfect)
            self.assertFalse(tools['safety_pass'])
            self.assertEqual(tools['warning_scenarios'], [warning])
            self.assertNotEqual(points[warning], [2, 2, 2])
            for split, original in REFERENCE['speed'].items():
                cell = run['speed'][split]
                self.assertEqual(cell['count'], original['count'])
                self.assertLessEqual(cell['visible'], cell['count'])
                self.assertGreater(cell['seconds'], 0)

    def test_completed_and_cancelled_cold_requests_are_distinct(self):
        long = DATA['long_context']
        self.assertEqual(set(DATA['cancellations']), {'b4096', 'fp8', 'bf16'})
        self.assertEqual(set(long), {'fp8', 'bf16', 'bf16_reduced'})
        self.assertEqual(DATA['context'], 512000)
        groups = [*DATA['triton_cold'].values(), [r['cold'] for r in DATA['screen'].values()]]
        for key, run in long.items():
            groups.append(run['cold'])
            if key in DATA['cancellations']:
                stop = DATA['cancellations'][key]
                self.assertNotIn('seconds', stop)
                self.assertTrue(all(r['tokens'] < stop['tokens'] for r in run['cold']))
        for group in groups:
            for r in group:
                self.assertEqual((r['prefix_hits'], r['preemptions']), (0, 0))
                self.assertGreater(r['seconds'], 0)
        off = long['bf16_reduced']['cold']
        self.assertEqual([r['tokens'] for r in off], [32768, 65536, 131072] + [150528] * 3)
        self.assertAlmostEqual(sum(r['seconds'] for r in off[-2:]), 171.125)

    def test_warm_samples(self):
        for run in DATA['long_context'].values():
            self.assertEqual(set(run['warm']), {'65536', '259840'})
            for cell in run['warm'].values():
                self.assertTrue(0 < cell['prefix_hits'] <= cell['prefix_queries'])
                for field in ('decode_tps', 'ttft_ms'):
                    self.assertEqual(len(cell[field]), 3)
                    self.assertGreater(min(cell[field]), 0)
