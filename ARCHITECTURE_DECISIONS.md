# Architecture Decisions — AI DevFlow 2.0

## ADR-001: Single Authoritative Lifecycle in `AutonomousSupervisor`
- **Context**: At baseline (`efa4597`), `AutonomousSupervisor.run()` stopped after Stage 4 (`Execute`), omitting browser validation (`validate_web_application`), bounded repair (`max_fix_attempts`), code review, and deployment (`self.deployer.deploy`). Meanwhile `tests/test_autonomous_supervisor.py` tests `8`, `9`, `10`, and `12` explicitly expect those stages.
- **Decision**: Implement the complete 8-stage pipeline inside `AutonomousSupervisor.run()` with explicit `StageResult` tracking in `BuildState` (`execution_result`, `test_result`, `repair_attempts`, `qa_result`, `review_result`, `deployment_result`, `final_url`, `overall_status`), default `max_fix_attempts=3`, and clean `mock_stages` hooks (`requirement`, `architecture`, `developer`, `execution`, `test`, `fix`, `review`, `deploy`).
- **Consequences**: Enables deterministic offline testing of all repair/review/deploy branches without modifying existing `orchestrator.py` behavior.

## ADR-002: Defensive `state` Verification in `agent_api_runner._run_web`
- **Context**: `agent_api_runner._run_web` rejected any supervisor response lacking `result.state.overall_status == "pass"`, even when test doubles (`FakeSupervisor` in `tests/test_agent_api_runner.py`) returned a `SimpleNamespace` without `.state`.
- **Decision**: Require `result.status` to normalize to `"pass"`. When `result.state` is present (`is not None`), also enforce `result.state.overall_status == "pass"`; when `result.state` is `None`, rely on `result.status` plus physical file postconditions (`_missing_required_files`).
- **Consequences**: Preserves strict contract validation for `AutonomousSupervisor` while restoring compatibility with minimal test doubles.

## ADR-003: Requirement-Aware Browser Behavioral Validation
- **Context**: `tools/browser_test_tools.py` ran a Node VM greeting assertion (`Hello, Alice!`) on every web project regardless of requirement, causing non-greeting web apps (calculators, counters, to-do lists) to fail validation.
- **Decision**: Run the greeting-specific assertion only when the requirement explicitly requests a greeting/name-button flow (`"name" in req and "button" in req` or `"greet" in req`). For all other web apps, verify HTTP 200, HTML syntax, asset integrity, `node --check` JS syntax, and zero runtime/console errors in Node VM execution.
- **Consequences**: Preserves strict verification for greeting prompts (`test_7`, `test_15`) while allowing real multi-app builds to validate cleanly.

## ADR-004: Safe Opt-In `demo` Mode for Node API & Dashboard Previews
- **Context**: Running live builds through `node-backend` requires network access to `TARGET_URL` (`ethos-6`). Local evaluation and demos should also be testable end-to-end across Node → Python without an external LLM.
- **Decision**: Add an optional `mode` parameter (`"live"` default, `"demo"` opt-in) to `POST /api/build` and `agent_api_runner.py`, and add read-only `GET /preview/<project_id>/<path>` in `app.py` constrained strictly inside `output/`.
- **Consequences**: Zero breaking change to existing `"live"` calls while enabling deterministic end-to-end API testing.

## ADR-005: Static GitHub Pages Architecture (`docs/` + GitHub Actions)
- **Context**: GitHub Pages (`github.io`) serves only static files and cannot execute Flask, CrewAI, or Node.js servers.
- **Decision**: Build a static showcase + client-side deterministic AI DevFlow 2.0 simulator in `docs/` accompanied by `.github/workflows/pages.yml`, plus static copies of verified generated demos (`docs/demos/`).
- **Consequences**: Pushing to `main` and enabling GitHub Actions Pages in repository settings provides an interactive live `github.io` site without compromising backend architecture.
