"""Reconstruct SciFact retrieval metrics from public rank histograms."""

import itertools
import json
import math
import unittest
from pathlib import Path


STUDY = Path(__file__).resolve().parents[1] / 'case-studies' / 'scifact'
DATA = json.loads((STUDY / 'measurements.json').read_text())
ROUTES = DATA['routes']
N = DATA['queries']


class SciFactStudy(unittest.TestCase):
    def test_reconstruct_retrieval_scores(self):
        groups = DATA['queriesByRelevantCount']
        self.assertEqual(sum(groups.values()), N)
        self.assertEqual(sum(int(k) * n for k, n in groups.items()), DATA['judgments'])
        weights = [1 / math.log2(r + 1) for r in range(1, 11)]
        for name, run in ROUTES.items():
            with self.subTest(route=name):
                first = run['firstHitByRank']
                self.assertEqual(len(first), 10)
                self.assertEqual(sum(first) + run['missesAt10'], N)
                self.assertEqual(run['hitsByRankByRelevantCount'].keys(), groups.keys())
                ndcg = recall = hits = 0
                for key, ranks in run['hitsByRankByRelevantCount'].items():
                    relevant = int(key)
                    self.assertEqual(len(ranks), 10)
                    self.assertTrue(all(0 <= x <= groups[key] for x in ranks))
                    self.assertLessEqual(sum(ranks), groups[key] * relevant)
                    dcg = sum(x * w for x, w in zip(ranks, weights))
                    ndcg += dcg / sum(weights[:relevant])
                    recall += sum(ranks[:5]) / relevant
                    hits += sum(ranks[:5])
                self.assertAlmostEqual(ndcg / N, run['ndcg10'])
                self.assertAlmostEqual(recall / N, run['recall5'])
                self.assertAlmostEqual(hits / (5 * N), run['precision5'])
                self.assertAlmostEqual(sum(x / r for r, x in enumerate(first, 1)) / N, run['mrr10'])

    def test_paired_counts_and_differences(self):
        hits = DATA['qwenAzureHitsAt5']
        self.assertEqual(sum(hits.values()), N)
        for name in ('qwen', 'azure'):
            self.assertEqual(hits['both'] + hits[name + 'Only'], sum(ROUTES[name]['firstHitByRank'][:5]))
        pairs = DATA['pairedNdcg10']
        self.assertCountEqual([frozenset((p['a'], p['b'])) for p in pairs],
                              [frozenset(c) for c in itertools.combinations(ROUTES, 2)])
        for p in pairs:
            self.assertEqual(p['wins'] + p['ties'] + p['losses'], N)
            self.assertAlmostEqual(ROUTES[p['a']]['ndcg10'] - ROUTES[p['b']]['ndcg10'], p['delta'])
            self.assertTrue(p['low'] <= p['delta'] <= p['high'])

    def test_workload_and_cost(self):
        self.assertEqual((DATA['documents'], N, DATA['judgments']), (5183, 300, 339))
        singles = DATA['singleQueries']
        for run in ROUTES.values():
            batches = sum(math.ceil(n / run['batchLimit']) for n in (N - singles, DATA['documents']))
            self.assertEqual(singles + batches, run['requests'])
            self.assertTrue(0 < run['p50ms'] <= run['p95ms'])
            self.assertLessEqual(DATA['documents'] / run['docsPerSecond'], run['elapsedSeconds'])
        self.assertIsNone(ROUTES['qwen']['inputTokens'])
        azure = ROUTES['azure']
        self.assertEqual(azure['inputTokens'], ROUTES['copilot']['inputTokens'])
        cost = azure['inputTokens'] * azure['retailUSDPerMillion'] / 1_000_000
        self.assertEqual(round(cost, 6), azure['estimatedRetailUSD'])
