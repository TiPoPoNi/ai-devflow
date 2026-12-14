# Task Registry — AI DevFlow 2.0

| Task ID | Phase | Description | Dependencies | Status | Verification Criteria |
|---|---|---|---|---|---|
| T0.1 | Phase 0 | Existing 1.0 codebase (`agents/`, `workflows/`, `orchestrator.py`, `schemas/`, `tools/`, `node-backend/`, `app.py`) | — | DONE | Present at `efa4597` |
| T1.1 | Phase 1 | Create `.venv` and install `requirements.txt` + `pytest` | T0.1 | DONE | `.venv\Scripts\python.exe -m pytest` collects and runs tests |
| T1.2 | Phase 1 | Install `node-backend` npm dependencies (`npm ci`) | T0.1 | DONE | `node --test` executes cleanly |
| T1.3 | Phase 1 | Run baseline offline Python, Node, demo, and Flask checks | T1.1, T1.2 | DONE | Baseline results recorded in `TEST_REPORT.md` |
| T2.1 | Phase 2 | Complete `AutonomousSupervisor.run()` through Execute → Validate → Bounded Fix Loop → Code Review → Deploy | T1.3 | DONE | `test_autonomous_supervisor.py` 15/15 passing + review failure test passing |
| T2.2 | Phase 2 | Fix `agent_api_runner._run_web` when `result.state` is `None` while enforcing `overall_status == "pass"` when present | T1.3 | DONE | `test_agent_api_runner.py` 7/7 passing + inconsistent state rejection verified |
| T2.3 | Phase 2 | Generalize `validate_web_application()` and DOM VM mock in `tools/browser_test_tools.py` | T2.1 | DONE | Greeting tests (`test_7`, `test_15`), counter, and `docs/` site pass |
| T2.4 | Phase 2 | Add dynamic `serve_dir`, backend port selection, and `stop_all()` cleanup in `tools/server_tools.py` & `deployers/deployer.py` | T2.1 | DONE | Verified across temp-dir supervisor tests and `test_executor_stop_all_clears_processes` |
| T3.1 | Phase 3 | Upgrade `app.py` with `/api/projects`, `/api/demo`, and safe `/preview/<project_id>/<path>` routes | T2.1, T2.4 | DONE | Verified by `test_flask_v2_routes_and_safe_preview` |
| T3.2 | Phase 3 | Add `GET /api/jobs` and deterministic `mode: "demo"` support in `node-backend/` + `agent_api_runner.py` | T2.2 | DONE | Verified by 10/10 Node tests + Python CLI/in-process demo bridge tests |
| T3.3 | Phase 3 | Update `README.md` to fix hardcoded author path and document 2.0 capabilities | T3.1, T3.2 | DONE | Updated [README.md](README.md) |
| T4.1 | Phase 4 | Build static GitHub Pages showcase & deterministic 2.0 simulator in `docs/` with embedded static demos | T3.1 | DONE | `docs/index.html`, `docs/styles.css`, `docs/app.js`, `docs/demos/*` validated |
| T4.2 | Phase 4 | Add `.github/workflows/pages.yml` GitHub Pages deployment workflow | T4.1 | DONE | `.github/workflows/pages.yml` created and verified |
| T5.1 | Phase 5 | Run full verification suite after final edits and update all status/log/test docs | T2.1–T4.2 | DONE | 45/45 Python tests, 10/10 Node tests, `demo_mode.py` pass |
| T5.2 | Phase 5 | Add unified `ai-devflow` CLI (`cli.py`, `pyproject.toml`, `tests/test_cli.py`) and global Windows PATH shim | T5.1 | DONE | `ai-devflow status` and `ai-devflow demo` succeed outside repo root; `ai-devflow test` passes |
| T5.3 | Phase 5 | Authenticate `gh` CLI, push to GitHub, and enable GitHub Pages on `TiPoPoNi/ai-devflow` | T5.2 | BLOCKED (AUTH) | Requires user `gh auth login` browser/device authorization |
