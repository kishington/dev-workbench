"""Formatting for user-facing command output."""

from __future__ import annotations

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
