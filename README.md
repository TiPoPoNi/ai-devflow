# AI DevFlow 2.0

Autonomous staged Web and Mobile software engineering platform powered by **CrewAI**, **LiteLLM**, **Pydantic**, **Flask**, and an **Express 5** job API—paired with a zero-API deterministic pipeline mode and an interactive static showcase.

---

## About the Project

**AI DevFlow 2.0** transforms a natural-language software requirement into structured planning, generated source artifacts, automated browser/runtime verification, bounded self-healing repairs, code review, and local deployment under a single unified lifecycle.

### Why AI DevFlow 2.0?
LLM-driven code generators frequently fail silently—returning conversational prose instead of files, crashing on startup, or reporting success without testing the rendered application. AI DevFlow 2.0 enforces strict engineering postconditions at every stage:

- **Dual Execution Modes**:
  - **Autonomous Live Mode** (`AutonomousSupervisor` / `MobileWorkflow` + CrewAI + LiteLLM): Orchestrates specialized Web and Mobile agents against any configured OpenAI-compatible LLM endpoint.
  - **Deterministic Local Mode** (`orchestrator.py`, `demo_mode.py`, Flask `/demo`, Node `mode: "demo"`): Exercises stage orchestration, artifacts, and validation offline with zero external LLM calls.
- **Physical Filesystem & Runtime Verification**: Developer completion requires non-empty physical files inside `output/<project_id>/`, followed by HTTP server startup (`ApplicationExecutor`) and Node.js VM DOM execution (`validate_web_application`).
- **Bounded Self-Healing Loop**: Failed automated checks trigger up to `max_fix_attempts` (default `3`) targeted repair and retest cycles (`RepairAttempt`), halting cleanly without fabricating success or URLs if defects persist.
- **Unified Developer Experience**: Accessible through a single global CLI (`ai-devflow` / `devflow`), a Flask 2.0 local dashboard (`app.py`), an Express 5 REST API (`node-backend/`), and a static GitHub Pages showcase (`docs/`).

---

## Screenshots

### 1. Local Flask 2.0 Dashboard & Workspace Browser (`app.py`)
Interactive deterministic runner showing completed agent stages, QA/Review verdicts, execution logs, and safe preview links for generated projects in `output/`.

![AI DevFlow Flask 2.0 Dashboard](assets/screenshots/flask-dashboard.png)

### 2. AI DevFlow 2.0 Static Showcase & Lifecycle Simulator (`docs/`)
Client-side 7-stage Web & 4-stage Mobile simulator tracing automated QA failure detection, bounded bug-fix recovery, code review, and deployment readiness.

![AI DevFlow 2.0 Pipeline Simulator](assets/screenshots/showcase-simulator.png)

### 3. Playable Generated Static Applications (`docs/demos/`)
Embedded browser previews of real generated applications (Counter, Alternate Counter, Calculator, To-Do List) served directly from static assets.

![AI DevFlow Live Generated Apps](assets/screenshots/live-demos-preview.png)

---

## System Architecture

```mermaid
flowchart TB
    subgraph Entry["Entry Points & Interfaces"]
        CLI["Unified CLI (cli.py / run.py)"]
        FLASK["Flask 2.0 Dashboard (app.py)"]
        NODE["Express 5 API (node-backend/)"]
        PAGES["Static Showcase (docs/)"]
    end

    subgraph Bridge["Bridge & Orchestration"]
        RUNNER["JSON Bridge (agent_api_runner.py)"]
        SUP["AutonomousSupervisor (supervisor.py)"]
        ORCH["Deterministic Orchestrator (orchestrator.py)"]
        MOB["MobileWorkflow (workflows/mobile_workflow.py)"]
    end

    subgraph Agents["CrewAI Role Factories (agents/)"]
        WEB_A["Web Agents: Requirement, Architecture, Developer, QA, Review, Bug Fix, Deployment"]
        MOB_A["Mobile Agents: Requirement, Architecture, Developer, QA/Build"]
    end

    subgraph Tools["Verification, Tools & Deployment"]
        FT["Scoped File Tools (tools/file_tools.py)"]
        SRV["LocalServerManager & ApplicationExecutor (tools/server_tools.py)"]
        BROW["Node DOM VM Validator (tools/browser_test_tools.py)"]
        DEP["Cloud / LocalStatic Deployer (deployers/deployer.py)"]
    end

    OUT[("output/<project_id>/")]

    CLI --> SUP
    CLI --> ORCH
    CLI --> FLASK
    CLI --> NODE
    FLASK --> ORCH
    FLASK --> OUT
    NODE -->|"stdin/stdout JSON"| RUNNER
    RUNNER -->|"web"| SUP
    RUNNER -->|"mobile"| MOB
    RUNNER -->|"mode=demo"| ORCH
    SUP --> WEB_A
    MOB --> MOB_A
    WEB_A --> FT
    MOB_A --> FT
    FT --> OUT
    SUP --> SRV
    SRV --> OUT
    SUP --> BROW
    BROW --> OUT
    SUP --> DEP
    DEP --> OUT
```

### Web 7-Stage Autonomous Pipeline (`supervisor.py`)
1. **Requirement (`_run_requirement_stage`)**: Structures features, scope, acceptance criteria, and required deliverable paths.
2. **Architecture (`_run_architecture_stage`)**: Defines component layout and validates architecture output (falling back safely to requirement deliverables if malformed or identity-text output occurs).
3. **Developer (`_run_developer_stage`)**: Writes project files via path-contained `WriteFileTool` and verifies non-empty physical files on disk.
4. **Execute (`_run_execution_stage`)**: Detects static HTML vs. Python/Node backend apps via `ApplicationExecutor`, allocates a free port, and starts local serving.
5. **Automated Validation & Bounded Fix Loop (`_run_test_stage` / `_run_fix_stage`)**: Runs `validate_web_application()` (HTTP 200, HTML syntax, asset integrity, `node --check`, and sandboxed Node VM DOM checks). On failure, runs up to `max_fix_attempts` repair cycles before retesting.
6. **Code Review (`_run_review_stage`)**: Validates security, structure, and passing QA checks, enforcing `CodeReviewVerdict.PASS`.
7. **Deployment (`_run_deployment_stage`)**: Invokes `CloudDeployer` (with automatic `LocalStaticDeployer` fallback) and returns `BuildRunResult` with a verified `final_url` only when every gate passes.

### Mobile 4-Stage Workflow (`workflows/mobile_workflow.py`)
`Mobile Requirement` → `Mobile Architecture` → `Mobile Developer` → `Mobile QA/Build` targeting Expo / React Native (`App.js`, `app.json`, `package.json`, `AsyncStorage`). App store publishing is intentionally out of scope.

### Security & Reliability Controls
- **Path Containment**: `resolve_output_path()` in `tools/file_tools.py`, `agent_api_runner.py`, and Flask `/preview/<project_id>/` reject absolute paths, drive letters, `..` traversal, symlinks outside root, and unsafe preview file extensions (`.py`, `.sqlite`, `.env`).
- **Secret Redaction**: `sanitize_secrets()` (`deployers/deployer.py`), `_sanitize()` (`agent_api_runner.py`), and `sanitizeLog()` (`node-backend/python-runner.js`) redact API keys and bearer tokens from logs and errors.
- **No Fabricated Results**: Failed builds always return `status="FAIL"` / `"failed"` and `final_url=None`.

---

## Repository Structure

| Path | Purpose |
|---|---|
| `cli.py`, `pyproject.toml` | Unified `ai-devflow` / `devflow` CLI entrypoint and package metadata |
| `supervisor.py` | 7-stage autonomous Web supervisor (`BuildState`, repair loop, review, deploy) |
| `orchestrator.py` | Deterministic Web and Mobile state-machine orchestrator |
| `agents/` | CrewAI Web and Mobile agent role factories |
| `workflows/` | CrewAI task builders and output validators (`web_workflow.py`, `mobile_workflow.py`) |
| `schemas/` | Pydantic models (`RequirementResult`, `QAResult`, `TestResult`, `ReviewResult`, `BuildRunResult`) |
| `state/` | Serializable `ProjectState` dataclass |
| `tools/` | Scoped file writer, command runner, HTTP/backend executor, and Node VM web validator |
| `deployers/` | `CloudDeployer` and `LocalStaticDeployer` adapters |
| `providers/` | OpenAI-compatible LLM configuration (`TARGET_URL`, `TARGET_MODEL`) |
| `app.py` | Flask 2.0 local dashboard (`/`, `/demo`, `/api/status`, `/api/projects`, `/api/demo`, `/preview/...`) |
| `node-backend/` | Express 5 REST API (`GET /api/health`, `POST /api/build`, `GET /api/jobs`, `GET /api/jobs/:jobId`) |
| `agent_api_runner.py` | Non-interactive stdin/stdout JSON bridge between Express and Python workflows |
| `docs/` | Static GitHub Pages showcase, interactive 2.0 simulator, and playable static demos |
| `tests/` | Offline unit/integration suites and opt-in live endpoint diagnostics |
| `output/` & `examples/` | Retained generated static, Flask, and Expo/React Native sample apps |

---

## Quick Start

### 1. Prerequisites
- **Python 3.11+** (verified on Python 3.12.10)
- **Node.js 18+** (verified on Node.js v26.14.0)

### 2. Install Dependencies
```powershell
git clone https://github.com/TiPoPoNi/ai-devflow.git
cd ai-devflow

python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt pytest

cd node-backend
npm install
cd ..
```

### 3. Unified CLI (`ai-devflow` / `devflow`)
```powershell
ai-devflow status
ai-devflow demo
ai-devflow run --demo --platform web --requirement "Build a counter"
ai-devflow dashboard --port 5000
ai-devflow api --port 3000
ai-devflow test
```

### 4. Flask Dashboard (`app.py`)
```powershell
.\.venv\Scripts\python.exe app.py
```
Open `http://127.0.0.1:5000/`. Supports deterministic Web/Mobile demo runs (`POST /demo`, `POST /api/demo`), artifact discovery (`GET /api/projects`), and safe static previews (`/preview/<project_id>/`).

### 5. Node.js REST API (`node-backend/`)
```powershell
cd node-backend
npm start
```
Endpoints:
- `GET /api/health` — runtime diagnostics and queue stats
- `POST /api/build` — accepts `{"platform": "web"|"mobile", "requirement": "...", "mode": "live"|"demo"}`
- `GET /api/jobs` — lists recent jobs
- `GET /api/jobs/:jobId` — inspects progress, sanitized logs, and generated files

### 6. Configure Live LLM Provider (Optional)
Copy `.env.example` to `.env` and set `TARGET_URL` and `TARGET_MODEL` (defaults to `ethos-6` OpenAI-compatible endpoint). Never commit `.env` or local credentials.

---

## Running Tests

### Offline Verification Suites (Zero LLM Calls)
```powershell
# Python offline suite (45 tests)
.\.venv\Scripts\python.exe -m pytest tests/test_agent_api_runner.py tests/test_autonomous_supervisor.py tests/test_web_developer_paths.py tests/test_v2_platform.py tests/test_cli.py -v

# Node.js backend suite (10 tests)
cd node-backend
node --test
```

Opt-in live LLM connectivity and pipeline scripts (`tests/test_target_connectivity.py`, `tests/test_target_crewai.py`, `tests/test_real_code_review_task.py`, `tests/run_live_*.py`) are only run manually when targeting a live endpoint.

---

## GitHub Pages (`github.io`) Deployment

Static assets live in `docs/` and deploy via `.github/workflows/pages.yml`:
1. Push changes to `main`.
2. In your GitHub repository go to **Settings → Pages** and set **Source** to **GitHub Actions**.
3. Wait for the **Deploy AI DevFlow Pages** workflow to succeed, then visit `https://tipoponi.github.io/ai-devflow/` (or `https://<your-username>.github.io/<repo>/`).

---

## Project Tracking & Engineering Docs

Detailed execution ledgers and architectural records are maintained at the repository root:
- [MASTER_SPECIFICATION.md](MASTER_SPECIFICATION.md)
- [PROJECT_STATUS.md](PROJECT_STATUS.md)
- [TASK_REGISTRY.md](TASK_REGISTRY.md)
- [ARCHITECTURE_DECISIONS.md](ARCHITECTURE_DECISIONS.md)
- [IMPLEMENTATION_LOG.md](IMPLEMENTATION_LOG.md)
- [TEST_REPORT.md](TEST_REPORT.md)
- [KNOWN_ISSUES.md](KNOWN_ISSUES.md)
- [NEXT_ACTION.md](NEXT_ACTION.md)
