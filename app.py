"""Local Flask dashboard for the deterministic AI development platform demo."""

from __future__ import annotations

import logging
import os
import re
from pathlib import Path

from flask import Flask, abort, jsonify, render_template_string, request, send_from_directory

from orchestrator import WorkflowOutcome, run_demo_mobile, run_demo_web
from state.project_state import ProjectState

app = Flask(__name__)
LOGGER = logging.getLogger(__name__)
PROJECT_ROOT = Path(__file__).resolve().parent
OUTPUT_ROOT = (PROJECT_ROOT / "output").resolve()
SAFE_PREVIEW_EXTENSIONS = {
    ".html",
    ".htm",
    ".css",
    ".js",
    ".json",
    ".svg",
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".txt",
    ".md",
}

def _serialize_state(state: ProjectState) -> dict:
    qa = state.qa_result
    review = state.review_result
    return {
        "project_type": state.project_type,
        "requirement": state.user_requirement,
        "current_agent": state.current_agent,
        "completed_agents": state.completed_agents,
        "final_status": state.final_status,
        "iteration": state.iteration,
        "qa_result": qa.model_dump() if qa else None,
        "review_result": review.model_dump() if review else None,
        "logs": state.logs,
        "deployment_ready": state.deployment_ready,
        "artifacts": state.artifacts,
    }


def _run_demo(requirement: str, platform: str) -> WorkflowOutcome:
    if platform == "mobile":
        outcome = run_demo_mobile()
    else:
        outcome = run_demo_web()
    outcome.state.user_requirement = requirement
    return outcome


def _display_stages(result: dict | None, platform: str = "web") -> list[str]:
    if platform == "mobile":
        return [
            "Mobile Requirement Agent",
            "Mobile Architecture Agent",
            "Mobile Developer Agent",
            "Mobile QA/Build Agent",
        ]
    stages = [
        "Requirement Agent",
        "Architecture Agent",
        "Developer Agent",
        "QA/Test Agent",
        "Code Review Agent",
    ]
    if result and result["review_result"] and result["review_result"].get("verdict") == "FAIL":
        stages.extend(["Bug Fix Agent", "QA/Test Agent"])
    stages.append("Deployment/Documentation Agent")
    return stages


def _list_output_projects() -> list[dict]:
    """Enumerate generated projects beneath output/ without exposing unsafe paths."""
    if not OUTPUT_ROOT.is_dir():
        return []
    projects: list[dict] = []
    for entry in sorted(OUTPUT_ROOT.iterdir(), key=lambda p: p.name.lower()):
        if entry.is_symlink() or not entry.is_dir() or entry.name.startswith("."):
            continue
        resolved = entry.resolve()
        if not resolved.is_relative_to(OUTPUT_ROOT):
            continue
        files = sorted(
            p.relative_to(resolved).as_posix()
            for p in resolved.rglob("*")
            if p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(resolved) and "node_modules" not in p.parts
        )
        if (resolved / "App.js").is_file() or (resolved / "app.json").is_file():
            kind = "mobile"
        elif (resolved / "app.py").is_file() or (resolved / "server.js").is_file():
            kind = "backend"
        else:
            kind = "static"
        preview_url = (
            f"/preview/{entry.name}/index.html"
            if kind == "static" and (resolved / "index.html").is_file()
            else None
        )
        projects.append(
            {
                "id": entry.name,
                "kind": kind,
                "file_count": len(files),
                "files": files[:20],
                "preview_url": preview_url,
            }
        )
    return projects


@app.get("/")
def index():
    return render_template_string(
        TEMPLATE,
        platform="web",
        requirement="",
        result=None,
        stages=_display_stages(None),
        projects=_list_output_projects(),
        error=None,
    )


@app.post("/demo")
def demo():
    requirement = request.form.get("requirement", "").strip()
    platform = request.form.get("platform", "web").strip().lower()
    if platform not in {"web", "mobile"}:
        platform = "web"
    if not requirement:
        return render_template_string(
            TEMPLATE,
            platform=platform,
            requirement=requirement,
            result=None,
            stages=_display_stages(None, platform),
            projects=_list_output_projects(),
            error="Enter a project requirement before starting the demo.",
        ), 400

    try:
        outcome = _run_demo(requirement, platform)
        serialized = _serialize_state(outcome.state)
        return render_template_string(
            TEMPLATE,
            platform=platform,
            requirement=requirement,
            result=serialized,
            stages=_display_stages(serialized, platform),
            projects=_list_output_projects(),
            error=None,
        )
    except Exception:
        LOGGER.exception("Deterministic dashboard demo failed")
        return render_template_string(
            TEMPLATE,
            platform=platform,
            requirement=requirement,
            result=None,
            stages=_display_stages(None, platform),
            projects=_list_output_projects(),
            error="Demo execution failed. Check the local application log for details.",
        ), 500


@app.get("/api/status")
def api_status():
    return jsonify({"mode": "demo", "external_api": False, "version": "2.0"})


@app.get("/api/projects")
def api_projects():
    return jsonify({"projects": _list_output_projects()})


@app.post("/api/demo")
def api_demo():
    payload = request.get_json(silent=True) or {}
    requirement = str(payload.get("requirement", "")).strip()
    platform = str(payload.get("platform", "web")).strip().lower()
    if platform not in {"web", "mobile"}:
        return jsonify({"error": "platform must be 'web' or 'mobile'"}), 400
    if not requirement:
        return jsonify({"error": "requirement must be a non-empty string"}), 400
    outcome = _run_demo(requirement, platform)
    serialized = _serialize_state(outcome.state)
    return jsonify({"passed": outcome.passed, "stages": _display_stages(serialized, platform), "state": serialized})


@app.get("/preview/<project_id>/")
@app.get("/preview/<project_id>/<path:filename>")
def preview_project(project_id: str, filename: str = "index.html"):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", project_id) or project_id in {".", ".."}:
        abort(404)
    project_root = (OUTPUT_ROOT / project_id).resolve()
    if not project_root.is_relative_to(OUTPUT_ROOT) or not project_root.is_dir():
        abort(404)
    rel = filename.strip().lstrip("/") or "index.html"
    target = (project_root / rel).resolve()
    if not target.is_relative_to(project_root) or not target.is_file():
        abort(404)
    if target.suffix.lower() not in SAFE_PREVIEW_EXTENSIONS:
        abort(403)
    return send_from_directory(str(project_root), target.relative_to(project_root).as_posix())


TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>AI DevFlow — Local Agent Demo</title>
  <style>
    :root { color-scheme: light; --ink:#172033; --muted:#617087; --line:#dce3ee; --accent:#5b5fe9; --success:#16896a; --warn:#a96c00; }
    * { box-sizing:border-box; }
    body { margin:0; font-family:Inter,system-ui,sans-serif; color:var(--ink); background:#f5f7fb; }
    header { background:#172033; color:white; padding:28px 5vw; }
    header h1 { margin:0 0 8px; font-size:clamp(1.7rem,4vw,2.7rem); }
    header p { margin:0; color:#c7d0e0; }
    main { max-width:1150px; margin:0 auto; padding:32px 5vw 56px; }
    .grid { display:grid; grid-template-columns:1fr 1.1fr; gap:24px; }
    .card { background:white; border:1px solid var(--line); border-radius:16px; padding:22px; box-shadow:0 12px 32px rgba(24,36,64,.06); }
    h2 { margin:0 0 18px; font-size:1.15rem; }
    label { display:block; font-weight:700; margin-bottom:8px; }
    textarea, select { width:100%; border:1px solid #b9c4d5; border-radius:10px; padding:12px; font:inherit; background:white; }
    textarea { min-height:110px; resize:vertical; }
    .radio { display:flex; gap:12px; margin:14px 0 20px; }
    .radio label { margin:0; }
    .radio input { accent-color:var(--accent); }
    button { border:0; border-radius:10px; background:var(--accent); color:white; font-weight:700; padding:12px 18px; cursor:pointer; }
    button:hover { filter:brightness(1.08); }
    .status { display:inline-flex; align-items:center; gap:8px; padding:7px 11px; border-radius:999px; background:#eef1ff; color:#4b4fd1; font-weight:700; text-transform:capitalize; }
    .status.failed { background:#fff0ed; color:#b43b2d; }
    .stage-list { display:grid; grid-template-columns:repeat(2,1fr); gap:10px; margin:0; padding:0; list-style:none; }
    .stage { border:1px solid var(--line); border-radius:10px; padding:12px; background:#fafbfe; }
    .stage.done { border-color:#9fd8c7; background:#f0fbf7; }
    .stage.active { border-color:#8589ef; background:#f2f3ff; box-shadow:inset 4px 0 var(--accent); }
    .stage small { color:var(--muted); display:block; margin-top:4px; }
    .result-grid { display:grid; grid-template-columns:repeat(2,1fr); gap:12px; margin:16px 0; }
    .metric { border:1px solid var(--line); border-radius:10px; padding:13px; }
    .metric strong { display:block; margin-top:5px; }
    .log { margin:0; background:#11182a; color:#dce7fb; border-radius:10px; padding:14px; overflow:auto; max-height:300px; font:13px/1.5 ui-monospace,monospace; }
    .error { color:#b43b2d; font-weight:700; }
    .notice { color:var(--muted); font-size:.92rem; line-height:1.5; }
    @media (max-width:760px) { .grid { grid-template-columns:1fr; } .stage-list { grid-template-columns:1fr; } }
  </style>
</head>
<body>
  <header>
    <h1>AI DevFlow</h1>
    <p>Deterministic local platform for web and mobile development workflows.</p>
  </header>
  <main>
    <div class="grid">
      <section class="card">
        <h2>Start a Demo</h2>
        <form method="post" action="/demo">
          <label for="requirement">Project requirement</label>
          <textarea id="requirement" name="requirement" placeholder="For example: Build a task manager for a small team">{{ requirement }}</textarea>
          <label>Platform</label>
          <div class="radio">
            <label><input type="radio" name="platform" value="web" {% if platform == "web" %}checked{% endif %}> Web</label>
            <label><input type="radio" name="platform" value="mobile" {% if platform == "mobile" %}checked{% endif %}> Mobile</label>
          </div>
          <button type="submit">Run deterministic demo</button>
        </form>
        {% if error %}<p class="error">{{ error }}</p>{% endif %}
        <p class="notice">No LLM or external API calls. Web uses the existing workflow; Mobile uses React Native/Expo architecture and local validation only.</p>
      </section>

      <section class="card">
        <h2>Workflow status</h2>
        {% if result %}
          <span class="status {{ result.final_status }}">{{ result.final_status }}</span>
          <div class="result-grid">
            <div class="metric">Current agent<strong>{{ result.current_agent or "None" }}</strong></div>
            <div class="metric">Iteration<strong>{{ result.iteration }}</strong></div>
            <div class="metric">QA result<strong>{{ result.qa_result.status if result.qa_result else "Not run" }}</strong></div>
            <div class="metric">Review result<strong>{{ result.review_result.verdict if result.review_result else "Not run" }}</strong></div>
          </div>
          <ul class="stage-list">
            {% for stage in stages %}
              <li class="stage {{ 'done' if stage in result.completed_agents else '' }} {{ 'active' if stage == result.current_agent else '' }}">
                {{ stage }}{% if stage in result.completed_agents %}<small>Completed</small>{% elif stage == result.current_agent %}<small>Running</small>{% endif %}
              </li>
            {% endfor %}
          </ul>
        {% else %}
          <p class="notice">Submit a requirement to view the workflow state and structured results.</p>
        {% endif %}
      </section>
    </div>

    {% if result %}
      <section class="card" style="margin-top:24px">
        <h2>Agent execution log</h2>
        <pre class="log">{% for line in result.logs %}- {{ line }}
{% endfor %}</pre>
      </section>
    {% endif %}

    <section class="card" style="margin-top:24px">
      <h2>Generated workspace projects (output/)</h2>
      {% if projects %}
        <div class="result-grid">
          {% for proj in projects %}
            <div class="metric">
              <strong>{{ proj.id }}</strong>
              <span class="notice">Type: {{ proj.kind }} · Files: {{ proj.file_count }}</span>
              {% if proj.preview_url %}
                <div style="margin-top:8px"><a href="{{ proj.preview_url }}" target="_blank" rel="noopener">Open static preview</a></div>
              {% endif %}
            </div>
          {% endfor %}
        </div>
      {% else %}
        <p class="notice">No generated projects found in output/.</p>
      {% endif %}
    </section>
  </main>
</body>
</html>
"""


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=False)
