"""Unit tests for the unified ai-devflow CLI entrypoint."""

from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import cli
import run as run_module


class CliTests(unittest.TestCase):
    def test_demo_subcommand_runs_deterministically(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli.main(["demo"])
        self.assertEqual(code, 0)
        self.assertIn("Web demo passed: True", buf.getvalue())
        self.assertIn("Mobile demo passed: True", buf.getvalue())

    def test_status_subcommand_prints_environment_summary(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli.main(["status"])
        self.assertEqual(code, 0)
        output = buf.getvalue()
        self.assertIn("AI DevFlow root", output)
        self.assertIn("Python runtime", output)

    def test_run_subcommand_non_interactive_demo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            temp_out = Path(tmp) / "output"
            with patch.object(run_module, "OUTPUT_ROOT", temp_out):
                buf = io.StringIO()
                with redirect_stdout(buf):
                    code = cli.main([
                        "run",
                        "--demo",
                        "--platform",
                        "web",
                        "--requirement",
                        "Build a counter widget",
                    ])
                self.assertEqual(code, 0)
                self.assertIn("Demo status: PASS", buf.getvalue())
                self.assertTrue((temp_out / "web-build-a-counter-widget").is_dir())


if __name__ == "__main__":
    unittest.main()
