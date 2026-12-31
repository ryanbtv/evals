"""Offline layout regression: relocated benchmark artifacts and quality paths.

Pins the old->new map with hashes, checks that no committed benchmark outputs
remain under recipes/, that the quality consumer paths are intact, that ignore
rules scope generated working output and libs (not committed inputs), and that
compare.py reads the published aggregates offline without writing over them.

Generated working directories (quality/out/, quality/ifeval_lib/) are allowed
to exist on disk after legitimate local runs; the contract against committing
them is the .gitignore rule check, not filesystem absence.
"""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
QUALITY = REPO / "recipes" / "unsloth_Qwen4-35B-A3B-GGUF" / "quality"
GGUF_QUALITY = REPO / "case-studies" / "gguf-quality"

# Working directories .gitignore must keep untracked. They may exist on disk;
# they must never be committed.
GENERATED_DIRS = (
    "recipes/unsloth_Qwen4-35B-A3B-GGUF/quality/out",
    "recipes/unsloth_Qwen4-35B-A3B-GGUF/quality/ifeval_lib",
)

# Relocated 2026-12-30: new path -> sha256 (old recipes/ paths must be gone).
RELOCATED = {
    "case-studies/radixark-27b-default-tp1/benchmark_RadixArk_Qwen3.8-27B-NVFP4_default_tp1.csv":
        "cb1292038ac8f63aa3f95c0251f6e276bebab7bd438558a0d2240d2904f01afe",
    "case-studies/radixark-27b-default-tp1/benchmark_RadixArk_Qwen3.8-27B-NVFP4_default_tp1.json":
        "e0961b669a86268b798c52fa40ac598b525816fcfc0bcb0df197e55fd170390b",
    "case-studies/radixark-27b-default-tp1/benchmark_RadixArk_Qwen3.8-27B-NVFP4_default_tp1.yaml":
        "3d8f4627519d8f5530a1d1c08da3d1eff8d983717c19382e05695d8574557084",
    "case-studies/forum-fast-vllm/llama-benchy1.png":
        "a042e8eb0b90015ef19a236d0447de8f849b06cf243256a9eeea621a1ffecbf4",
    "case-studies/forum-fast-vllm/temperature1.png":
        "612f39e5249417381206eab7d565e81cd940ee83beaa9dd23c9b4f61ea789a56",
    "case-studies/forum-fast-vllm/tool-eval-bench.png":
        "794a8ffa8d7988636b0153e7a8fa24101695083fad23a0ac07f7439846c01aec",
    "case-studies/forum-fast-vllm/benchmark_qwen4-35b-a3b-nvfp4-forum-fast_spark-arena-v2_tp1.csv":
        "790a6dc02c6c37168f4ca9facc9ebdce44f640e7632789abe21cb3c3bdfa3de6",
    "case-studies/radixark-qwen4-c-vs-e/C-run1.json":
        "d2f8268fa7ec96920c45ac870c2aa85c7edf25b99e21fca4f02654d9a81d2ee0",
    "case-studies/radixark-qwen4-c-vs-e/E-run1.json":
        "65c81fd7b736b236449c9315d36234b7bfafaaf95109e619e96211a3790915d1",
    "case-studies/radixark-qwen4-c-vs-e/decode_test.py":
        "b5c731dad7b8058fe8cb576fed7b8d5e1aa5d5a459ffbf704e57980bc945f811",
    "case-studies/gguf-quality/compare.txt":
        "8acba83c5b982aeb4f690f198397d76c2fcb54c6d35750da935d257be8f5cc87",
    "case-studies/gguf-quality/nvfp4/scores.json":
        "b8eb8eccb3408cacdfb1900ed42bad98208211f650eca7e2ca61d2cdb8dbaaea",
    "case-studies/gguf-quality/nvfp4/ifeval_scores.json":
        "6c0080a771cb780f188d473b54ab0487883a731a86873f44de891064569aa1ab",
    "case-studies/gguf-quality/nvfp4/meta.json":
        "4f7f555225ac3a059ee3ee79054da08e5656aa5102dc3c1a6f739a12079fb7e5",
    "case-studies/gguf-quality/nvfp4/DONE":
        "e378a970754e0d21a6250ee8e8f0cd6e32a6a99f8e97f722fa3bf8b729d92607",
    "case-studies/gguf-quality/q4/scores.json":
        "9ffe3821b54fccee97896e705716ce1522c303047d800f82b34d2b275bddca5a",
    "case-studies/gguf-quality/q4/ifeval_scores.json":
        "75476c9ade4439ba2f0a81e2a959358ba9b3f45c329a7b2f671019efeb01f98a",
    "case-studies/gguf-quality/q4/meta.json":
        "52d1a4449baef4c7e3d0cba29a8a6515fee3780fa28a55107edf3ecbf043c3ed",
    "case-studies/gguf-quality/q4/DONE":
        "ddc7ebf18f9e75c221d4e6c89c10ce830164b72066246b3cb8795d4f164dcd35",
    "case-studies/gguf-quality/q6/scores.json":
        "97c6e506194ea1fe8bd0d18464d0bfdc4019503e8ffbf9059d5d2b8194f920ce",
    "case-studies/gguf-quality/q6/ifeval_scores.json":
        "43d1848bae4f442594c9b72f6cef2042c27c07ae97ca441f02f70fbd563aebd0",
    "case-studies/gguf-quality/q6/meta.json":
        "b9d2fb92b162997ffeaef8e59ae6a15a22d88296fe382eeb2b6df31feee6c250",
    "case-studies/gguf-quality/q6/DONE":
        "abd9459207cc3b0be51cd90d481c94496a418e0e5e5d8f7752e49718b4c71aa5",
}

# Old paths that must no longer exist after the relocation. Generated working
# directories (quality/out/, quality/ifeval_lib/) are intentionally absent from
# this list: they may exist on disk after local runs; test_ignore_rules_scope_
# generated_not_inputs is the contract that keeps them uncommitted.
OLD_PATHS = [
    "recipes/benchmark_RadixArk_Qwen3.8-27B-NVFP4_default_tp1.csv",
    "recipes/benchmark_RadixArk_Qwen3.8-27B-NVFP4_default_tp1.json",
    "recipes/benchmark_RadixArk_Qwen3.8-27B-NVFP4_default_tp1.yaml",
    "recipes/staged-forum-fast/llama-benchy1.png",
    "recipes/staged-forum-fast/temperature1.png",
    "recipes/staged-forum-fast/tool-eval-bench.png",
    "recipes/staged-forum-fast/benchmark_qwen4-35b-a3b-nvfp4-forum-fast_spark-arena-v2_tp1.csv",
    "recipes/RadixArk_Qwen4-35B-A3B-NVFP4/tuning/c-vs-e/C-run1.json",
    "recipes/RadixArk_Qwen4-35B-A3B-NVFP4/tuning/c-vs-e/E-run1.json",
    "recipes/RadixArk_Qwen4-35B-A3B-NVFP4/tuning/c-vs-e/decode_test.py",
    "recipes/unsloth_Qwen4-35B-A3B-GGUF/quality/compare.txt",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def is_under_generated_dir(rel_posix: str) -> bool:
    return any(rel_posix.startswith(g + "/") for g in GENERATED_DIRS)


def find_benchmark_leftovers(recipes_root: Path, repo_root: Path) -> list:
    """Relative paths under recipes_root that look like committed benchmark output.

    Generated working directories are skipped: they are allowed on disk and the
    .gitignore rule test is the contract that keeps them uncommitted. No Git is
    required, so the check also works on uncommitted moves.
    """
    leftovers = []
    for path in recipes_root.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(repo_root).as_posix()
        if is_under_generated_dir(rel):
            continue
        if path.suffix in (".png", ".csv") or path.name.startswith("benchmark_"):
            leftovers.append(rel)
        if "c-vs-e" in path.parts:
            leftovers.append(rel)
    return leftovers


class RelocatedArtifacts(unittest.TestCase):
    def test_new_paths_exist_with_pinned_hashes(self):
        for new, digest in RELOCATED.items():
            with self.subTest(new=new):
                self.assertTrue((REPO / new).is_file(), f"missing: {new}")
                self.assertEqual(sha256(REPO / new), digest, f"hash drift: {new}")

    def test_old_paths_gone(self):
        for old in OLD_PATHS:
            with self.subTest(old=old):
                self.assertFalse(is_under_generated_dir(old),
                                 f"OLD_PATHS must not list generated working dirs: {old}")
                self.assertFalse((REPO / old).exists(), f"old path still present: {old}")

    def test_no_benchmark_outputs_left_in_recipes(self):
        leftovers = find_benchmark_leftovers(REPO / "recipes", REPO)
        self.assertEqual(leftovers, [], f"benchmark outputs under recipes/: {leftovers}")

    def test_generated_dirs_allowed_on_disk_in_isolated_fixture(self):
        # Isolated temp fixture: a recipes/ tree with legitimate generated
        # working output (quality/out/, quality/ifeval_lib/) plus a committed
        # benchmark leftover. The scan must ignore the generated dirs and flag
        # only the leftover. No Git involved.
        tmp = Path(tempfile.mkdtemp(prefix="evals-layout-fixture-"))
        try:
            recipes = tmp / "recipes"
            qdir = recipes / "unsloth_Qwen4-35B-A3B-GGUF" / "quality"
            (qdir / "out" / "run1").mkdir(parents=True)
            (qdir / "out" / "run1" / "scores.json").write_text("{}")
            (qdir / "ifeval_lib").mkdir()
            (qdir / "ifeval_lib" / "downloaded.py").write_text("")
            (recipes / "benchmark_leftover.csv").write_text("a,b")
            found = find_benchmark_leftovers(recipes, tmp)
            self.assertEqual(found, ["recipes/benchmark_leftover.csv"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_quality_consumer_paths_intact(self):
        for name in ("qeval.py", "compare.py", "status.sh", "wait.sh", "ifeval_score.sh"):
            self.assertTrue((QUALITY / name).is_file(), f"missing consumer script: {name}")
        for name in ("gpqa", "mmlupro", "gsm8k", "ifeval", "simpleqa"):
            self.assertTrue((QUALITY / "data" / f"{name}.jsonl").is_file(), f"missing dataset: {name}")
        # out/ may exist on disk from local runs; the ignore-rule test below is
        # the contract that keeps generated output uncommitted.

    def test_ignore_rules_scope_generated_not_inputs(self):
        active = [line for line in (REPO / ".gitignore").read_text().splitlines()
                  if line.strip() and not line.lstrip().startswith("#")]
        self.assertIn("recipes/unsloth_Qwen4-35B-A3B-GGUF/quality/out/", active)
        self.assertIn("recipes/unsloth_Qwen4-35B-A3B-GGUF/quality/ifeval_lib/", active)
        self.assertFalse([line for line in active if "quality/data" in line],
                         "committed datasets must stay tracked")

    def test_compare_reads_published_offline_without_writing(self):
        before = {p: sha256(p) for p in sorted(GGUF_QUALITY.rglob("*")) if p.is_file()}
        proc = subprocess.run(
            [sys.executable, str(QUALITY / "compare.py"),
             str(GGUF_QUALITY / "nvfp4"), str(GGUF_QUALITY / "q4")],
            capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("| gpqa |", proc.stdout)
        after = {p: sha256(p) for p in sorted(GGUF_QUALITY.rglob("*")) if p.is_file()}
        self.assertEqual(before, after, "compare.py wrote over published data")

    def test_published_aggregates_parse(self):
        for name in ("nvfp4", "q4", "q6"):
            scores = json.loads((GGUF_QUALITY / name / "scores.json").read_text())
            self.assertEqual(set(scores), {"gpqa", "mmlupro", "gsm8k", "simpleqa"})
            ifeval = json.loads((GGUF_QUALITY / name / "ifeval_scores.json").read_text())
            self.assertIn("prompt_strict", ifeval)


if __name__ == "__main__":
    unittest.main()
