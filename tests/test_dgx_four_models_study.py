import itertools
import json
import math
from pathlib import Path
import unittest


STUDY = Path(__file__).resolve().parents[1] / "case-studies" / "dgx-four-models"
MODELS = ("qwen4", "nemo", "flash", "glimmer")
DEPTHS = (65536, 259840)
CONCURRENCY = (1, 2, 4)


class FourModelStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = json.loads((STUDY / "measurements.json").read_text(encoding="utf-8"))
        cls.rows = {}
        cls.data = data
        for phase in ("inference", "context_load"):
            cls.rows[phase] = {
                tuple(row[:3]): dict(zip(data["columns"], row, strict=True))
                for row in data[phase]
            }

    def test_complete_grid_and_sample_counts(self):
        expected = set(itertools.product(MODELS, DEPTHS, CONCURRENCY))
        self.assertEqual(self.data["runs"], 3)
        for phase, rows in self.rows.items():
            self.assertEqual(len(self.data[phase]), len(expected))
            self.assertEqual(set(rows), expected)
            for key, row in rows.items():
                with self.subTest(phase=phase, cell=key):
                    self.assertEqual(row["aggregate_n"], 3)
                    self.assertEqual(row["request_n"], 3 * row["concurrency"])
                    for metric in ("decode_req_tps", "decode_total_tps", "e2e_ttft_ms"):
                        self.assertTrue(math.isfinite(row[metric]) and row[metric] > 0)
                    if row["concurrency"] == 1:
                        self.assertEqual(row["decode_req_tps"], row["decode_total_tps"])

    def test_tables_match_phase_and_units(self):
        text = (STUDY / "README.md").read_text(encoding="utf-8")
        follow_up, load = text.split("## Context load")
        for phase, section in (("inference", follow_up), ("context_load", load)):
            expected = []
            for depth, model in itertools.product(DEPTHS, MODELS):
                group = [self.rows[phase][model, depth, c] for c in CONCURRENCY]
                cells = [f"{depth:,}", model.capitalize()]
                if phase == "inference":
                    for metric in ("decode_req_tps", "decode_total_tps"):
                        cells.append(" / ".join(f"{r[metric]:.2f}" for r in group))
                cells.append(" / ".join(f"{r['e2e_ttft_ms'] / 1000:.2f}" for r in group))
                expected.append("| " + " | ".join(cells) + " |")
            actual = [line for line in section.splitlines() if line.startswith(("| 65,", "| 259,"))]
            self.assertCountEqual(actual, expected)

    def test_follow_up_leaders(self):
        for depth, c in itertools.product(DEPTHS, CONCURRENCY):
            group = [self.rows["inference"][m, depth, c] for m in MODELS]
            self.assertEqual(min(group, key=lambda r: r["e2e_ttft_ms"])["model"], "qwen4")
            leader = max(group, key=lambda r: r["decode_total_tps"])["model"]
            self.assertEqual(leader, "nemo" if depth == 65536 and c < 4 else "qwen4")
