import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bench"))
import opencode_runner as runner  # noqa: E402


class TestOpenCodeRunner(unittest.TestCase):
    def test_model_ref(self):
        self.assertEqual(runner.model_ref("acme/large-model#fast"), {
            "providerID": "acme", "id": "large-model", "variant": "fast",
        })
        self.assertIsNone(runner.model_ref(None))
        with self.assertRaises(ValueError):
            runner.model_ref("not-a-model-ref")

    def test_tool_call_discovery(self):
        calls = runner.find_tool_calls({"data": [{"type": "tool", "name": "shell", "state": {"input": {"command": "pwd"}}}]})
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0]["name"], "shell")

    def test_tool_session_allows_only_exact_command(self):
        client = runner.OpenCodeClient("fake")
        with mock.patch.object(client, "api", return_value={"data": {"id": "session-1"}}) as api:
            self.assertEqual(client.session(None, "test", "printf hello"), "session-1")
        body = api.call_args.args[2]
        self.assertEqual(body["permissions"], [
            {"action": "shell", "resource": "*", "effect": "deny"},
            {"action": "shell", "resource": "printf hello", "effect": "allow"},
        ])

    def test_quality_writes_qeval_layout_and_success_rows_have_no_error_key(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fake = root / "fake-opencode"
            fake.write_text(
                "#!/usr/bin/env python3\n"
                "import json\n"
                "print(json.dumps({'data': {'text': 'OK'}}))\n"
            )
            fake.chmod(0o755)
            output = root / "out"
            args = ["--short", "--quality", "--opencode", str(fake), "--output", str(output)]
            self.assertEqual(runner.main(args), 0)
            # A reused output directory must not append a second run's rows.
            self.assertEqual(runner.main(args), 0)
            rows = [json.loads(line) for line in (output / "quality.jsonl").read_text().splitlines()]
            self.assertEqual(len(rows), 5)
            self.assertTrue(all("error" not in row for row in rows))
            for task in ("gpqa", "mmlupro", "gsm8k", "ifeval", "simpleqa"):
                self.assertTrue((output / f"{task}.jsonl").exists())
            scores = json.loads((output / "scores.json").read_text())
            self.assertIn("gpqa", scores)
            self.assertIn("simpleqa", scores)

    def test_failed_phase_returns_nonzero_and_does_not_publish(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fake = root / "fake-opencode"
            fake.write_text("#!/usr/bin/env python3\nraise SystemExit(1)\n")
            fake.chmod(0o755)
            output = root / "out"
            fake_repo = root / "repo"
            fake_repo.mkdir()
            with mock.patch.object(runner, "REPO", fake_repo):
                result = runner.main(["--perf", "--publish", "--opencode", str(fake), "--output", str(output)])
            self.assertEqual(result, 1)
            self.assertFalse((fake_repo / "runs").exists())

    def test_detach_resolves_relative_executable(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "out"
            with mock.patch.object(runner, "detach", return_value=0) as detach:
                result = runner.main(["--short", "--perf", "--detach", "--opencode", "./fake-opencode", "--output", str(output)])
            self.assertEqual(result, 0)
            child_argv = detach.call_args.args[1]
            self.assertIn(str(Path("./fake-opencode").resolve()), child_argv)
            self.assertNotIn("./fake-opencode", child_argv)

    def test_default_output_ids_are_unique(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fake = root / "fake-opencode"
            fake.write_text("#!/usr/bin/env python3\nimport json\nprint(json.dumps({'data': {'text': 'OK'}}))\n")
            fake.chmod(0o755)
            fake_repo = root / "repo"
            fake_repo.mkdir()
            with mock.patch.object(runner, "REPO", fake_repo):
                args = ["--short", "--perf", "--opencode", str(fake)]
                self.assertEqual(runner.main(args), 0)
                self.assertEqual(runner.main(args), 0)
            self.assertEqual(len(list((fake_repo / "raw-runs").iterdir())), 2)

    def test_short_perf_uses_fake_cli_and_stays_local(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fake = root / "fake-opencode"
            fake.write_text(
                "#!/usr/bin/env python3\n"
                "import json, sys\n"
                "print(json.dumps({'data': {'text': 'OK'}}))\n"
            )
            fake.chmod(0o755)
            output = root / "out"
            fake_repo = root / "repo"
            fake_repo.mkdir()
            with mock.patch.object(runner, "REPO", fake_repo):
                result = runner.main([
                    "--short", "--perf", "--publish", "--opencode", str(fake), "--output", str(output),
                ])
            self.assertEqual(result, 0)
            rows = (output / "performance.jsonl").read_text().splitlines()
            self.assertEqual(len(rows), 1)
            self.assertEqual(json.loads(rows[0])["response_chars"], 2)
            self.assertFalse((fake_repo / "runs").exists())


if __name__ == "__main__":
    unittest.main()
