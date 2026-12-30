"""Offline consistency checks for the published DecisionBench aggregates."""

import json
import math
import unittest
from pathlib import Path


STUDY = Path(__file__).resolve().parents[1] / 'case-studies' / 'decisionbench'
DATA = json.loads((STUDY / 'measurements.json').read_text())
MODELS = DATA['completed']
ROWS = DATA['tasks'] * DATA['rowsPerTask']
GEMINI = MODELS['google/gemini-decision-2']
MICROSOFT = MODELS['microsoft/microsoft-decision-1.1']


class DecisionBenchStudy(unittest.TestCase):
    def test_coverage_and_correct_counts(self):
        self.assertEqual((len(MODELS), ROWS), (6, 430))
        attempts = DATA['attemptsByType']
        self.assertEqual(attempts, [300, 40, 90])
        self.assertEqual(sum(attempts), ROWS)
        self.assertEqual(DATA['pairedRows'], {'strict': 367, 'adjusted': 425})
        self.assertEqual(DATA['pairedOrdinalRows'], {'strict': 38, 'adjusted': 40})
        for model, run in MODELS.items():
            self.assertLessEqual(run['strict']['valid'], run['adjusted']['valid'])
            for view, shared in DATA['pairedRows'].items():
                with self.subTest(model=model, view=view):
                    valid = run[view]['valid']
                    self.assertTrue(shared <= valid <= ROWS)
                    counts = run[view]['correctByType']
                    self.assertEqual(len(counts), len(attempts))
                    for correct, total in zip(counts, attempts):
                        self.assertTrue(0 <= correct <= total)
                    paired = run[view]['paired']['correct']
                    self.assertTrue(0 <= paired <= shared)
                    self.assertTrue(0 <= sum(counts) - paired <= valid - shared)

    def test_latency_and_reported_charges(self):
        free = DATA['unranked']['perplexity/pplx-decider-v1.3:free']
        self.assertEqual((free['attempted'], free['http429'], free['valid']), (2, 2, 0))
        self.assertEqual(free['reportedCount'], 0)
        self.assertIsNone(free['reportedUSD'])
        unknown = free['attempted']
        for run in MODELS.values():
            self.assertTrue(0 < run['p50ms'] <= run['p95ms'] <= run['p99ms'])
            priced = run['reportedCount']
            self.assertTrue(0 < priced <= ROWS)
            unknown += ROWS - priced
            self.assertEqual(round(1000 * run['reportedUSD'] / priced, 6), run['reportedPer1kUSD'])
        self.assertEqual(unknown, 5)
        self.assertEqual(round(sum(r['reportedUSD'] for r in MODELS.values()), 5), 0.20682)
        self.assertEqual(round(GEMINI['reportedUSD'] - MICROSOFT['reportedUSD'], 5), 0.02531)

    def test_paired_margins_and_exact_mcnemar(self):
        pair = DATA['geminiVsMicrosoft']
        both = pair['bothCorrect']
        g, m = pair['geminiOnly'], pair['microsoftOnly']
        self.assertEqual(both + g + m + pair['bothWrong'], pair['shared'])
        self.assertEqual(pair['shared'], MICROSOFT['strict']['valid'])
        self.assertEqual(GEMINI['strict']['valid'], ROWS)
        self.assertEqual(both + m, sum(MICROSOFT['strict']['correctByType']))
        # Gemini answered both rows that Microsoft rejected correctly.
        self.assertEqual(both + g + ROWS - pair['shared'], sum(GEMINI['strict']['correctByType']))
        n = g + m
        p = 2 * sum(math.comb(n, k) for k in range(min(g, m) + 1)) / 2**n
        self.assertEqual(round(p, 3), pair['exactTwoSidedMcNemarP'])
