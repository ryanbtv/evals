"""Offline catalog and docs regression: recipes/README.md links, coverage,
documented command paths, and privacy of the new prose docs.

Checks that every relative link in the recipe catalog resolves to a real
file; that the catalog covers every recipe input discovered on disk (YAML
recipes and the Infernix profile JSONs) without hardcoding the inventory;
that the documented comparison command matches the block's working directory;
and that the new docs carry no private network identifiers or home paths.
Historical base files (recipe YAMLs, runs/ snapshots, test fixtures) are out
of scope by design and are not scanned.
"""

import re
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
RECIPES = REPO / "recipes"
CATALOG = RECIPES / "README.md"

LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")

# Generated working directories: allowed on disk, never committed inputs.
GENERATED_DIRS = (
    "recipes/unsloth_Qwen4-35B-A3B-GGUF/quality/out",
    "recipes/unsloth_Qwen4-35B-A3B-GGUF/quality/ifeval_lib",
)

# Curated support files the catalog must reference (relative to recipes/).
# Recipe YAMLs and Infernix profile JSONs are discovered dynamically below.
RECIPE_INPUTS = [
    "glimmer-15-dense/README.md",
    "glimmer-15-dense/overlay.sha256",
    "infernix/README.md",
    "infernix/pins/resident-identity.json",
    "staged-forum-fast/STAGED.md",
    "archive/bench-four/README.md",
    "archive/flashnext-fast/README.md",
    "archive/installed-c/README.md",
    "archive/nemochonk-boot/README.md",
    "archive/qat-recheck/README.md",
    "archive/flashnext-fast/mods/fst-ep-local/patch_fst.py",
    "archive/flashnext-fast/mods/flashnext-int4-b12x/run.sh",
]

# Generic private-identifier patterns. No real values: these must not appear
# in any scanned prose doc. Base historical files are excluded from the scan.
PRIVATE_PATTERNS = [
    ("private IPv4", re.compile(
        r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}"
        r"|192\.168\.\d{1,3}\.\d{1,3}"
        r"|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b")),
    ("LAN hostname", re.compile(r"\b[\w-]+\.lan\b", re.I)),
    # A real home path means /home/<name>; a bare literal `/home/` used to
    # describe the safety grep (e.g. in archive READMEs) is not a leak.
    ("home directory path", re.compile(r"/home/[\w.-]+")),
]


def link_targets(text: str):
    """Yield (target, line-no) for relative markdown links, skipping anchors."""
    for lineno, line in enumerate(text.splitlines(), 1):
        for match in LINK.finditer(line):
            target = match.group(1).split("#", 1)[0].strip()
            if not target or target.startswith(("http:", "https:", "mailto:")):
                continue
            yield target, lineno


def discover_recipe_inputs(recipes_root: Path) -> list:
    """All recipe input files on disk, named relative to recipes/ (the way
    the catalog links them): every YAML recipe/mod plus the Infernix profile
    JSONs. Generated working dirs are excluded."""
    found = []
    for path in sorted(recipes_root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(recipes_root).as_posix()
        if any(rel.startswith(g.removeprefix("recipes/") + "/") for g in GENERATED_DIRS):
            continue
        if path.suffix in (".yml", ".yaml"):
            found.append(rel)
        elif rel.startswith("infernix/profiles/") and path.suffix == ".json":
            found.append(rel)
    return found


def covered(name: str, primary_text: str, linked_texts: list) -> bool:
    """A file is covered if the catalog names it, links an ancestor directory,
    or a file the catalog links names it (one hop, e.g. per-dir READMEs)."""
    if name in primary_text:
        return True
    parts = Path(name).parts
    for i in range(1, len(parts)):
        ancestor = "/".join(parts[:i]) + "/"
        if f"({ancestor})" in primary_text:
            return True
    return any(name in text for text in linked_texts)


def prose_docs() -> list:
    """The new prose docs: root README, recipe catalog, every README under
    recipes/ (including archive/ and infernix/), every case-studies README."""
    docs = [REPO / "README.md", CATALOG]
    docs.extend(sorted(RECIPES.rglob("README.md")))
    docs.extend(sorted((REPO / "case-studies").rglob("README.md")))
    return [d for d in docs if d.is_file()]


class CatalogLinks(unittest.TestCase):
    def test_catalog_exists(self):
        self.assertTrue(CATALOG.is_file(), "recipes/README.md must exist")

    def test_all_relative_links_resolve(self):
        text = CATALOG.read_text()
        broken = []
        for target, lineno in link_targets(text):
            if not (RECIPES / target).exists():
                broken.append(f"line {lineno}: {target}")
        self.assertEqual(broken, [], f"broken catalog links: {broken}")

    def test_listed_inputs_exist(self):
        missing = [name for name in RECIPE_INPUTS if not (RECIPES / name).is_file()]
        self.assertEqual(missing, [], f"listed recipe inputs missing on disk: {missing}")

    def test_covers_every_recipe_input(self):
        text = CATALOG.read_text()
        # One-hop coverage: files named by catalog-linked READMEs count too.
        linked_texts = []
        for target, _ in link_targets(text):
            p = (RECIPES / target).resolve()
            if p.is_file():
                linked_texts.append(p.read_text())
        missing = [name for name in discover_recipe_inputs(RECIPES)
                   if not covered(name, text, linked_texts)]
        self.assertEqual(missing, [], f"recipe inputs not covered by catalog: {missing}")

    def test_discovery_finds_all_infernix_profiles(self):
        # Pin the dynamic discovery itself: all nine Infernix profile JSONs
        # must be found, not a hardcoded subset.
        found = {n for n in discover_recipe_inputs(RECIPES)
                 if n.startswith("infernix/profiles/")}
        on_disk = {p.relative_to(RECIPES / "infernix" / "profiles").as_posix()
                   for p in (RECIPES / "infernix" / "profiles").glob("*.json")}
        on_disk = {"infernix/profiles/" + n for n in on_disk}
        self.assertEqual(found, on_disk,
                         "dynamic discovery must match the profiles directory exactly")
        self.assertGreaterEqual(len(found), 9, "expected at least nine Infernix profiles")

    def test_no_links_point_at_benchmark_outputs(self):
        text = CATALOG.read_text()
        bad_patterns = ("benchmark_RadixArk", "C-run1", "E-run1", "decode_test.py",
                        "llama-benchy1.png", "temperature1.png", "tool-eval-bench.png",
                        "compare.txt", "scores.json")
        for target, lineno in link_targets(text):
            if target.startswith("../"):
                continue  # cross-references into case-studies/ and runs/ are intended
            for bad in bad_patterns:
                self.assertNotIn(bad, target,
                                 f"line {lineno}: catalog link points at benchmark output: {target}")

    def test_root_readme_links_catalog(self):
        text = (REPO / "README.md").read_text()
        self.assertIn("(recipes/README.md)", text)


class DocumentedCommands(unittest.TestCase):
    """The reproduce block in the unsloth README must be executable as written."""

    README = RECIPES / "unsloth_Qwen4-35B-A3B-GGUF" / "README.md"

    def test_compare_path_matches_block_cwd(self):
        text = self.README.read_text()
        cd_match = re.search(r"^cd (\S+)", text, re.M)
        cmp_match = re.search(r"compare\.py (\S+)", text)
        self.assertIsNotNone(cd_match, "reproduce block must cd to a directory")
        self.assertIsNotNone(cmp_match, "reproduce block must invoke compare.py")
        resolved = (REPO / cd_match.group(1) / cmp_match.group(1)).resolve()
        self.assertTrue((resolved / "scores.json").is_file(),
                        f"documented compare path does not resolve to published data: {resolved}")

    def test_output_dir_created_before_redirections(self):
        text = self.README.read_text()
        lines = text.splitlines()
        mkdir_idx = next((i for i, l in enumerate(lines)
                          if l.strip().startswith("mkdir -p out/")), None)
        redirect_idx = next((i for i, l in enumerate(lines)
                             if ">out/<name>/run.log" in l), None)
        self.assertIsNotNone(mkdir_idx, "reproduce block must mkdir the output dir")
        self.assertIsNotNone(redirect_idx, "reproduce block must redirect run.log")
        self.assertLess(mkdir_idx, redirect_idx,
                        "out/<name> must exist before the run.log redirection")


class DocPrivacy(unittest.TestCase):
    """New prose docs must carry no private network identifiers or home paths."""

    def test_no_private_identifiers_in_new_docs(self):
        hits = []
        for doc in prose_docs():
            text = doc.read_text()
            for label, pattern in PRIVATE_PATTERNS:
                for lineno, line in enumerate(text.splitlines(), 1):
                    if pattern.search(line):
                        hits.append(f"{doc.relative_to(REPO)}:{lineno}: {label}")
        self.assertEqual(hits, [], f"private identifiers in new docs: {hits}")


if __name__ == "__main__":
    unittest.main()