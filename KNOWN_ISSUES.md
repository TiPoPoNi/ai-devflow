# Known Issues — AI DevFlow 2.0

## Resolved in This Cycle
- **[RESOLVED] Incomplete `AutonomousSupervisor.run()` lifecycle (`supervisor.py`)**: Completed Execute → Test → Bounded Fix Loop → Code Review → Deploy stages; `test_8`, `test_9`, `test_10`, `test_12` now pass.
- **[RESOLVED] `agent_api_runner._run_web` failure on `state=None` (`agent_api_runner.py`)**: Fixed `state_passed` and `_required_output_paths` handling when `state` is `None`.
- **[RESOLVED] Greeting-only assertion in `validate_web_application` (`tools/browser_test_tools.py`)**: Scoped greeting checks to greeting prompts and expanded Node DOM VM helpers (`DOMContentLoaded`, `appendChild`, `getAttribute`, `querySelector`).
- **[RESOLVED] Stale `serve_dir` / hardcoded backend port (`tools/server_tools.py`, `deployers/deployer.py`)**: Added dynamic `serve_dir` updates, free port selection, and `stop_all()` cleanup.
- **[RESOLVED] Hardcoded author path in `README.md`**: Replaced with portable local workspace instructions.

## Remaining / External Environment Items
1. **[EXTERNAL / AUTH] GitHub Pages Activation (`https://tipoponi.github.io/ai-devflow/`)**:
   - Static site files (`docs/`) and deployment workflow (`.github/workflows/pages.yml`) are ready and validated locally.
   - `gh auth status` reports no authenticated GitHub session on this machine; pushing to `origin/main` and enabling **Settings → Pages → Source: GitHub Actions** must be performed by an authenticated repository owner/fork owner.
2. **[LOW] Benign Pytest Collection Warnings (`schemas/project_results.py`)**:
   - `TestCaseResult` and `TestResult` emit `PytestCollectionWarning` when imported into `tests/test_autonomous_supervisor.py` because their names begin with `Test`. Preserved untouched to maintain Pydantic model compatibility.
3. **[INFO] Opt-In Live LLM Diagnostics Not Exercised Offline**:
   - Live runs require network access to `TARGET_URL` (`ethos-6` or configured compatible endpoint).
