"""Formatting for user-facing command output."""

from __future__ import annotations

from .git_manager import RepoStatus
from .orchestrator import WorkspaceStatus
from .task_manager import Task


def format_task(task: Task) -> str:
    """Format one task for terminal display."""
    lines = [
        f"ID: {task.id}",
        f"Description: {task.description}",
        f"Created: {task.created_at}",
        f"Status: {task.status}",
    ]
    if task.result_summary is not None:
        lines.append(f"Result: {task.result_summary}")
    return "\n".join(lines)


def format_task_list(tasks: list[Task]) -> str:
    """Format tasks as a compact table-like list."""
    if not tasks:
        return "No tasks found."
    return "\n".join(f"{task.id}  {task.status}  {task.description}" for task in tasks)


def format_repo_status(repo: RepoStatus) -> str:
    """Format one repository's read-only Git status line."""
    if not repo.exists or not repo.is_git_repo:
        reason = repo.error or "unavailable"
        return f"{repo.name} ({repo.path}): {reason}"

    branch_label = repo.branch or "unknown"
    if repo.upstream:
        tracking = f"{repo.upstream} (+{repo.ahead}/-{repo.behind})"
    else:
        tracking = "no upstream"
    tree_state = f"dirty ({repo.changed_files} changed)" if repo.dirty else "clean"
    return f"{repo.name} ({repo.path}): branch={branch_label}, tracking={tracking}, tree={tree_state}"


def format_workspace_status(status: WorkspaceStatus) -> str:
    """Format tools and repository statuses for terminal display."""
    lines = ["Tools:"]
    lines.extend(f"  {label}: {result}" for label, result in status.tools)
    lines.append("Repositories:")
    if not status.repositories:
        lines.append("  No repositories configured.")
    else:
        lines.extend(f"  {format_repo_status(repo)}" for repo in status.repositories)
    return "\n".join(lines)
