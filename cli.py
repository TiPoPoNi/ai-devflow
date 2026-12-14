"""Unified CLI entrypoint for AI DevFlow 2.0."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent


def _ensure_repo_cwd() -> None:
    os.chdir(PROJECT_ROOT)


def _cmd_demo(_args: argparse.Namespace) -> int:
    _ensure_repo_cwd()
    import demo_mode

    demo_mode.main()
    return 0


def _cmd_run(args: argparse.Namespace) -> int:
    _ensure_repo_cwd()
    import run as run_module

    if args.platform and args.requirement:
        requirement = args.requirement.strip()
        if not requirement:
            print("Requirement cannot be empty.", file=sys.stderr)
            return 2
        project_dir = run_module._project_directory(args.platform, requirement)
        if args.demo:
            print(f"Demo output directory: {project_dir}")
            return run_module._run_demo(args.platform, requirement)
        return run_module._run_real(args.platform, requirement, project_dir)

    argv = ["--demo"] if args.demo else []
    return run_module.main(argv)


def _cmd_dashboard(args: argparse.Namespace) -> int:
    _ensure_repo_cwd()
    import app as flask_app

    print(f"Starting AI DevFlow 2.0 Flask dashboard at http://{args.host}:{args.port}/")
    flask_app.app.run(host=args.host, port=args.port, debug=False)
    return 0


def _cmd_api(args: argparse.Namespace) -> int:
    node_exe = shutil.which("node")
    if not node_exe:
        print("Node.js is not installed or not on PATH.", file=sys.stderr)
        return 1
    backend_dir = PROJECT_ROOT / "node-backend"
    if not (backend_dir / "node_modules").is_dir():
        print("node-backend/node_modules is missing. Run 'npm install' inside node-backend/.", file=sys.stderr)
        return 1
    env = os.environ.copy()
    env["PORT"] = str(args.port)
    proc = subprocess.run([node_exe, "server.js"], cwd=str(backend_dir), env=env, check=False)
    return proc.returncode


def _cmd_test(args: argparse.Namespace) -> int:
    _ensure_repo_cwd()
    test_files = [
        "tests/test_agent_api_runner.py",
        "tests/test_autonomous_supervisor.py",
        "tests/test_web_developer_paths.py",
        "tests/test_v2_platform.py",
    ]
    if Path("tests/test_cli.py").is_file():
        test_files.append("tests/test_cli.py")
    py_proc = subprocess.run(
        [sys.executable, "-m", "pytest", *test_files, "-v"],
        cwd=str(PROJECT_ROOT),
        check=False,
    )
    if py_proc.returncode != 0 or args.python_only:
        return py_proc.returncode

    node_exe = shutil.which("node")
    if not node_exe:
        print("Node.js not found; skipping node-backend tests.", file=sys.stderr)
        return py_proc.returncode
    node_proc = subprocess.run(
        [node_exe, "--test"],
        cwd=str(PROJECT_ROOT / "node-backend"),
        check=False,
    )
    return node_proc.returncode


def _cmd_status(_args: argparse.Namespace) -> int:
    print(f"AI DevFlow root : {PROJECT_ROOT}")
    print(f"Python runtime  : {sys.executable}")
    node_exe = shutil.which("node")
    print(f"Node.js runtime : {node_exe or 'not found'}")
    gh_exe = shutil.which("gh")
    print(f"GitHub CLI (gh) : {gh_exe or 'not found'}")
    if gh_exe:
        gh_proc = subprocess.run([gh_exe, "auth", "status"], capture_output=True, text=True, check=False)
        gh_summary = (gh_proc.stdout or gh_proc.stderr or "").strip().splitlines()
        if gh_summary:
            print(f"GitHub auth     : {gh_summary[0]}")
    git_exe = shutil.which("git")
    if git_exe:
        git_proc = subprocess.run(
            [git_exe, "status", "-sb"],
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        branch_line = (git_proc.stdout or "").strip().splitlines()
        if branch_line:
            print(f"Git branch      : {branch_line[0]}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ai-devflow",
        description="AI DevFlow 2.0 command-line interface.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    demo_p = subparsers.add_parser("demo", help="Run deterministic Web and Mobile demos.")
    demo_p.set_defaults(handler=_cmd_demo)

    run_p = subparsers.add_parser("run", help="Run interactive or scripted Web/Mobile workflow.")
    run_p.add_argument("--demo", action="store_true", help="Run deterministic local stages without LLM calls.")
    run_p.add_argument("--platform", choices=["web", "mobile"], help="Target platform for non-interactive runs.")
    run_p.add_argument("--requirement", help="Project requirement text (used with --platform).")
    run_p.set_defaults(handler=_cmd_run)

    dash_p = subparsers.add_parser("dashboard", help="Start the local Flask 2.0 dashboard.")
    dash_p.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1).")
    dash_p.add_argument("--port", type=int, default=5000, help="Port number (default: 5000).")
    dash_p.set_defaults(handler=_cmd_dashboard)

    api_p = subparsers.add_parser("api", help="Start the Node.js Express API server.")
    api_p.add_argument("--port", type=int, default=3000, help="Port number (default: 3000).")
    api_p.set_defaults(handler=_cmd_api)

    test_p = subparsers.add_parser("test", help="Run the offline Python and Node.js test suites.")
    test_p.add_argument("--python-only", action="store_true", help="Skip Node.js tests.")
    test_p.set_defaults(handler=_cmd_test)

    status_p = subparsers.add_parser("status", help="Show workspace, runtime, and GitHub CLI status.")
    status_p.set_defaults(handler=_cmd_status)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.handler(args))


if __name__ == "__main__":
    raise SystemExit(main())
