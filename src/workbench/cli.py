"""Argument parsing and command dispatch for DevWorkbench."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .orchestrator import DEFAULT_CONFIG_PATH, environment_diagnostics, load_settings, workspace_status
from .reporting import format_task, format_task_list, format_workspace_status
from .task_manager import TaskError, TaskManager


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line parser."""
    parser = argparse.ArgumentParser(prog="workbench", description="Local development utilities")
    parser.add_argument("--version", action="version", version=f"workbench {__version__}")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH, help="settings TOML path")
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("doctor", help="inspect development tools")
    status_parser = commands.add_parser("status", help="inspect workspace repositories and tools")
    status_parser.add_argument(
        "--repo",
        action="append",
        type=Path,
        dest="repos",
        help="repository path to inspect (repeatable; defaults to configured workspace)",
    )
    task_parser = commands.add_parser("task", help="manage local tasks")
    task_commands = task_parser.add_subparsers(dest="task_command", required=True)
    create_parser = task_commands.add_parser("create", help="create a task")
    create_parser.add_argument("description", help="task description")
    task_commands.add_parser("list", help="list tasks")
    show_parser = task_commands.add_parser("show", help="show a task")
    show_parser.add_argument("task_id", help="task ID")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the CLI and return a process exit status."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "doctor":
        for label, result in environment_diagnostics():
            print(f"{label}: {result}")
        return 0
    try:
        settings = load_settings(args.config)
        if args.command == "status":
            print(format_workspace_status(workspace_status(settings, args.repos)))
            return 0
        manager = TaskManager(settings.task_storage_path)
        if args.task_command == "create":
            task = manager.create_task(args.description)
            print(f"Created task {task.id}")
        elif args.task_command == "list":
            print(format_task_list(manager.list_tasks()))
        else:
            print(format_task(manager.get_task(args.task_id)))
        return 0
    except (TaskError, OSError, ValueError) as exc:
        print(f"workbench: error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
