"""Tests for AI DevFlow 2.0 supervisor review/cleanup, general browser checks, demo bridge, and dashboard routes."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
import uuid
from pathlib import Path
from types import SimpleNamespace

import app as flask_app
from agent_api_runner import run_build
from schemas.project_results import CodeReviewVerdict, ReviewResult, StageStatus
from supervisor import AutonomousSupervisor
from tools.browser_test_tools import validate_web_application
from tools.server_tools import ApplicationExecutor


class V2PlatformTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        (self.root / "output").mkdir(parents=True)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_non_greeting_web_app_passes_browser_validation(self) -> None:
        project_dir = self.root / "output" / "counter-demo"
        project_dir.mkdir(parents=True)
        (project_dir / "index.html").write_text(
            "<!doctype html><html><head><link rel='stylesheet' href='style.css'></head>"
            "<body><span id='counter-value'>0</span><button id='increment-btn'>+</button>"
            "<script src='script.js'></script></body></html>",
            encoding="utf-8",
        )
        (project_dir / "style.css").write_text("body { margin: 0; }", encoding="utf-8")
        (project_dir / "script.js").write_text(
            "let count = 0; document.getElementById('increment-btn').addEventListener('click', () => {"
            " count += 1; document.getElementById('counter-value').textContent = String(count); });",
            encoding="utf-8",
        )
        executor = ApplicationExecutor()
        exec_res = executor.execute(project_dir, "counter-demo")
        self.assertEqual(exec_res.status, StageStatus.PASS)

        test_res = validate_web_application(
            exec_res.running_url or "",
            project_dir,
            "Build a simple counter website with increment and decrement buttons",
        )
        self.assertEqual(test_res.status, StageStatus.PASS)
        self.assertEqual(test_res.failed, 0)

    def test_supervisor_rejects_failed_code_review_and_omits_url(self) -> None:
        project_dir = self.root / "output" / "review-fail-demo"
        project_dir.mkdir(parents=True)
        (project_dir / "index.html").write_text(
            "<!doctype html><html><body><input id='nameInput'><button id='greetBtn'>Go</button>"
            "<div id='greetingOutput'></div><script src='script.js'></script></body></html>",
            encoding="utf-8",
        )
        (project_dir / "styles.css").write_text("body { margin: 0; }", encoding="utf-8")
        (project_dir / "script.js").write_text(
            "document.getElementById('greetBtn').addEventListener('click', () => {"
            " const v = document.getElementById('nameInput').value || 'World';"
            " document.getElementById('greetingOutput').textContent = 'Hello, ' + v + '!'; });",
            encoding="utf-8",
        )

        failed_review = ReviewResult(
            status=StageStatus.FAIL,
            verdict=CodeReviewVerdict.FAIL,
            findings=["Hardcoded placeholder found"],
            reviewed_files=["script.js"],
            summary="Review rejected implementation.",
        )
        res = AutonomousSupervisor(verbose=False).run(
            requirement="Build a greeting website with name input and button.",
            platform="web",
            project_dir=project_dir,
            mock_stages={"review": failed_review},
        )
        self.assertEqual(res.status, StageStatus.FAIL)
        self.assertEqual(res.review_status, StageStatus.FAIL)
        self.assertIsNone(res.final_url)

    def test_agent_api_runner_rejects_inconsistent_state_failure(self) -> None:
        class InconsistentSupervisor:
            def __init__(self, llm, verbose, project_dir):
                self.project_dir = project_dir

            def run(self, requirement, platform, project_dir):
                (project_dir / "index.html").write_text("<h1>Hi</h1>", encoding="utf-8")
                (project_dir / "styles.css").write_text("body{}", encoding="utf-8")
                (project_dir / "script.js").write_text("console.log(1);", encoding="utf-8")
                return SimpleNamespace(
                    status="PASS",
                    state=SimpleNamespace(overall_status="FAIL", required_files=["index.html"]),
                    message="Inconsistent state",
                )

        result = run_build(
            {"jobId": str(uuid.uuid4()), "platform": "web", "requirement": "Build app"},
            repository_root=self.root,
            llm_factory=lambda: object(),
            supervisor_factory=InconsistentSupervisor,
        )
        self.assertEqual(result["status"], "failed")
        self.assertIsNone(result["finalUrl"])

    def test_agent_api_runner_demo_mode_web_and_mobile(self) -> None:
        web_res = run_build(
            {"jobId": str(uuid.uuid4()), "platform": "web", "requirement": "Build a greeting card", "mode": "demo"},
            repository_root=self.root,
        )
        self.assertEqual(web_res["status"], "succeeded")
        self.assertIn("index.html", web_res["generatedFiles"])
        self.assertIn("styles.css", web_res["generatedFiles"])
        self.assertIn("script.js", web_res["generatedFiles"])

        mobile_res = run_build(
            {"jobId": str(uuid.uuid4()), "platform": "mobile", "requirement": "Build a mobile notes app", "mode": "demo"},
            repository_root=self.root,
        )
        self.assertEqual(mobile_res["status"], "succeeded")
        self.assertIn("App.js", mobile_res["generatedFiles"])
        self.assertIn("mobile_qa_result.json", mobile_res["generatedFiles"])

        with self.assertRaises(ValueError):
            run_build(
                {"jobId": str(uuid.uuid4()), "platform": "web", "requirement": "Build app", "mode": "invalid"},
                repository_root=self.root,
            )

    def test_executor_stop_all_clears_processes(self) -> None:
        executor = ApplicationExecutor()
        executor.stop_all()
        self.assertEqual(executor.backend_processes, [])

    def test_flask_v2_routes_and_safe_preview(self) -> None:
        client = flask_app.app.test_client()
        status_resp = client.get("/api/status")
        self.assertEqual(status_resp.status_code, 200)
        self.assertEqual(status_resp.get_json()["version"], "2.0")

        projects_resp = client.get("/api/projects")
        self.assertEqual(projects_resp.status_code, 200)
        project_ids = [p["id"] for p in projects_resp.get_json()["projects"]]
        self.assertIn("web-build-a-simple-counter-website", project_ids)

        demo_resp = client.post("/api/demo", json={"platform": "web", "requirement": "Build a timer"})
        self.assertEqual(demo_resp.status_code, 200)
        self.assertTrue(demo_resp.get_json()["passed"])

        bad_demo = client.post("/api/demo", json={"platform": "web", "requirement": ""})
        self.assertEqual(bad_demo.status_code, 400)

        preview_ok = client.get("/preview/web-build-a-simple-counter-website/index.html")
        self.assertEqual(preview_ok.status_code, 200)
        self.assertIn(b"Counter", preview_ok.data)

        preview_blocked_ext = client.get("/preview/live-demo/app.py")
        self.assertEqual(preview_blocked_ext.status_code, 403)

        preview_traversal = client.get("/preview/web-build-a-simple-counter-website/../../README.md")
        self.assertEqual(preview_traversal.status_code, 404)

    def test_docs_github_pages_site_and_workflow_are_valid(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        docs_dir = repo_root / "docs"
        workflow_file = repo_root / ".github" / "workflows" / "pages.yml"
        self.assertTrue((docs_dir / "index.html").is_file())
        self.assertTrue((docs_dir / "styles.css").is_file())
        self.assertTrue((docs_dir / "app.js").is_file())
        self.assertTrue(workflow_file.is_file())

        executor = ApplicationExecutor()
        exec_res = executor.execute(docs_dir, "docs")
        self.assertEqual(exec_res.status, StageStatus.PASS)
        test_res = validate_web_application(
            exec_res.running_url or "",
            docs_dir,
            "Static AI DevFlow 2.0 interactive showcase site",
        )
        self.assertEqual(test_res.status, StageStatus.PASS)

    def test_agent_api_runner_cli_subprocess_demo_mode(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        job_id = str(uuid.uuid4())
        output_project_dir = repo_root / "output" / f"web-{job_id}"
        payload = json.dumps({
            "jobId": job_id,
            "platform": "web",
            "requirement": "Build a static dashboard demo",
            "mode": "demo",
        })
        try:
            proc = subprocess.run(
                [sys.executable, "-u", str(repo_root / "agent_api_runner.py")],
                input=payload,
                cwd=str(repo_root),
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            parsed = json.loads(proc.stdout.strip())
            self.assertEqual(parsed["status"], "succeeded")
            self.assertEqual(parsed["jobId"], job_id)
            self.assertIn("index.html", parsed["generatedFiles"])
        finally:
            if output_project_dir.exists():
                import shutil
                shutil.rmtree(output_project_dir, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
