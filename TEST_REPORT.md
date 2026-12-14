# Test Report — AI DevFlow 2.0

## Run 1 — Baseline Verification (Pre-2.0 Edits, commit `efa4597`)
- **Python Offline Suite**: **29 passed, 5 failed** (8 subtests passed) in 5.77s (`test_web_dispatch_uses_supervisor_and_returns_real_result_fields`, `test_8`, `test_9`, `test_10`, `test_12` failed).
- **Node Backend Suite**: **9 passed, 0 failed**.
- **Deterministic Demo (`demo_mode.py`)**: **PASS**.

## Run 2 — Post-Implementation Verification (After All Phase 2–4 Edits)

### 1. Python Offline Unit & Integration Suite
Command: `.\.venv\Scripts\python.exe -m pytest tests/test_agent_api_runner.py tests/test_autonomous_supervisor.py tests/test_web_developer_paths.py tests/test_v2_platform.py tests/test_cli.py -v`
Result: **45 passed, 0 failed, 2 warnings, 8 subtests passed** (exit code 0)
- `tests/test_agent_api_runner.py`: **7 passed**
- `tests/test_autonomous_supervisor.py`: **15 passed**
- `tests/test_web_developer_paths.py`: **12 passed**
- `tests/test_v2_platform.py`: **8 passed** (non-greeting browser validation, supervisor code review failure rejection, inconsistent `BuildState` rejection, `mode="demo"` web & mobile via `run_build` and CLI subprocess, `stop_all()`, Flask `/api/projects`, `/api/demo`, `/preview/...`, and `docs/` GitHub Pages validation)
- `tests/test_cli.py`: **3 passed** (`demo`, `status`, and non-interactive `run --demo` subcommands)

### 2. Node.js Backend Unit Tests
Command: `node --test` (working directory: `node-backend/`)
Result: **10 passed, 0 failed** (exit code 0)

### 3. Deterministic CLI & Static Asset Syntax Checks
- `.\.venv\Scripts\python.exe demo_mode.py`: **PASS** (Web & Mobile demos passed).
- `node --check` on `docs/app.js` and all demo scripts under `docs/demos/`: **PASS** (exit code 0).

### 4. Opt-In Live Endpoint Tests (Not Run)
- `tests/test_target_connectivity.py`, `tests/test_target_crewai.py`, `tests/test_real_code_review_task.py`, `tests/run_live_gemini_quality_pipeline.py`, `tests/run_live_mobile_workflow.py` remain opt-in and were not executed offline.
