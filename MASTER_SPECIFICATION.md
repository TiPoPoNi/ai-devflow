# AI DevFlow 2.0 — Master Development & Execution Specification

## 1. Purpose & Scope
AI DevFlow 2.0 evolves the baseline `TiPoPoNi/ai-devflow` repository from a partially wired 4-stage prototype into a verified, end-to-end autonomous web & mobile development platform with:
1. Complete Build → Execute → Test → Bounded Fix → Code Review → Deploy lifecycle orchestration in `AutonomousSupervisor`.
2. Hardened Python ↔ Node.js bridge contracts (`agent_api_runner.py`, `node-backend/`) including optional deterministic `demo` execution mode and job listing.
3. Generalized automated web validation (`tools/browser_test_tools.py`) supporting both greeting prompts and general interactive web apps without false negatives.
4. Enhanced local Flask dashboard (`app.py`) with safe `output/` artifact browsing/preview and full 2.0 stage telemetry.
5. Static GitHub Pages showcase & interactive deterministic simulator (`docs/` + `.github/workflows/pages.yml`) ready for `github.io` hosting.

## 2. Non-Negotiable Constraints (Security, Approval, Verification)
- **Path Containment**: All generated file writes and preview serving must remain strictly inside `output/<project_id>/` using `resolve_output_path()` or equivalent canonical containment checks. Reject absolute paths, drive letters, `..` traversal, and symlinks outside the root.
- **Secret Hygiene**: Never log, print, or serialize API keys/tokens (`TARGET_API_KEY`, `OPENAI_API_KEY`, `DEPLOY_TOKEN`, etc.). Always pass diagnostics through `sanitize_secrets()` / `sanitizeLog()`.
- **No Fabricated Success or URLs**: Never report `PASS`/`succeeded` or return a `final_url` if required files are missing/empty, startup fails, validation fails, code review fails, or deployment fails.
- **No Unsolicited Live LLM Calls**: Automated CI/local verification must pass offline without calling external LLM endpoints (`ethos-6` or provider APIs). Live LLM diagnostics remain opt-in.
- **Backwards Compatibility**: Preserve existing CLI (`run.py`, `demo_mode.py`, `crew.py`), deterministic orchestrator (`orchestrator.py`), and existing Express API endpoints (`GET /api/health`, `POST /api/build`, `GET /api/jobs/:jobId`).

## 3. Dependency-Ordered Execution Phases
- **Phase 1 — Environment & Baseline Verification**: Create `.venv`, install `requirements.txt` + `pytest`, install `node-backend` dependencies (`npm ci`), and record real baseline test results before code edits.
- **Phase 2 — Core 2.0 Supervisor, Bridge & Validator Fixes**:
  - **T2.1**: Complete `AutonomousSupervisor.run()` through Test, Bounded Fix loop (`max_fix_attempts`), Code Review, and Deploy stages.
  - **T2.2**: Fix `agent_api_runner._run_web` state check when `result.state` is `None`.
  - **T2.3**: Generalize `validate_web_application()` in `tools/browser_test_tools.py` for non-greeting apps while preserving strict greeting tests.
  - **T2.4**: Add backend process tracking/cleanup (`stop_all`) and non-hardcoded port handling in `tools/server_tools.py`.
- **Phase 3 — Dashboard, Node API & Documentation Upgrades**:
  - **T3.1**: Enhance `app.py` with `/api/projects`, `/api/demo`, and safe `/preview/<project_id>/<path>` serving.
  - **T3.2**: Enhance `node-backend/` + `agent_api_runner.py` with `GET /api/jobs`, optional `mode: "demo" | "live"`, and updated tests.
  - **T3.3**: Update `README.md` to remove machine-specific paths and document 2.0 workflows.
- **Phase 4 — GitHub Pages Static Showcase (`github.io`)**:
  - **T4.1**: Build static showcase + client-side deterministic AI DevFlow 2.0 simulator in `docs/` with embedded demos copied from `output/` and `examples/`.
  - **T4.2**: Add `.github/workflows/pages.yml` for GitHub Actions Pages deployment.
- **Phase 5 — Final Verification & Ledger Closure**:
  - Execute full Python & Node test suites, CLI smoke tests, and HTTP/static checks after final edits; record exact observed metrics in `TEST_REPORT.md`, `IMPLEMENTATION_LOG.md`, `PROJECT_STATUS.md`, `TASK_REGISTRY.md`, `KNOWN_ISSUES.md`, and `NEXT_ACTION.md`.
