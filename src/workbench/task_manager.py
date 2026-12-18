"""JSON-backed local task storage."""

from __future__ import annotations

import json
import os
import tempfile
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

TaskStatus = Literal["pending", "running", "completed", "failed"]


class TaskError(Exception):
    """Base exception for task storage errors."""


class TaskNotFoundError(TaskError):
    """Raised when a task ID does not exist."""


class TaskStorageError(TaskError):
    """Raised when task data cannot be read or written."""


@dataclass(frozen=True)
class Task:
    id: str
    description: str
    created_at: str
    status: TaskStatus = "pending"
    result_summary: str | None = None


class TaskManager:
    """Create and retrieve tasks persisted in a JSON file."""

    def __init__(self, storage_path: str | Path) -> None:
        self.storage_path = Path(storage_path).expanduser()

    def create_task(self, description: str) -> Task:
        """Create and persist a task with a unique identifier."""
        description = description.strip()
        if not description:
            raise ValueError("task description must not be empty")
        tasks = self._read_tasks()
        task = Task(
            id=uuid.uuid4().hex,
            description=description,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        tasks.append(task)
        self._write_tasks(tasks)
        return task

    def list_tasks(self) -> list[Task]:
        """Return all tasks in creation order."""
        return self._read_tasks()

    def get_task(self, task_id: str) -> Task:
        """Return a task by ID or raise ``TaskNotFoundError``."""
        if not task_id or not task_id.strip():
            raise TaskNotFoundError("Task ID must not be empty")
        for task in self._read_tasks():
            if task.id == task_id:
                return task
        raise TaskNotFoundError(f"Task not found: {task_id}")

    def _read_tasks(self) -> list[Task]:
        if not self.storage_path.exists():
            return []
        try:
            with self.storage_path.open("r", encoding="utf-8") as task_file:
                raw_tasks = json.load(task_file)
            if not isinstance(raw_tasks, list):
                raise ValueError("task file must contain a JSON list")
            tasks = []
            for item in raw_tasks:
                task = Task(**item)
                if task.status not in ("pending", "running", "completed", "failed"):
                    raise ValueError("invalid task status")
                tasks.append(task)
            return tasks
        except (OSError, json.JSONDecodeError, TypeError, ValueError) as exc:
            raise TaskStorageError(f"Could not read task data: {exc}") from exc

    def _write_tasks(self, tasks: list[Task]) -> None:
        temporary_path: str | None = None
        try:
            self.storage_path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.storage_path.parent,
                prefix=f".{self.storage_path.name}.",
                suffix=".tmp",
                delete=False,
            ) as task_file:
                temporary_path = task_file.name
                task_file.write(json.dumps([asdict(task) for task in tasks], indent=2) + "\n")
                task_file.flush()
                os.fsync(task_file.fileno())
            os.replace(temporary_path, self.storage_path)
            temporary_path = None
        except OSError as exc:
            raise TaskStorageError(f"Could not write task data: {exc}") from exc
        finally:
            if temporary_path is not None:
                try:
                    os.unlink(temporary_path)
                except FileNotFoundError:
                    pass
                except OSError:
                    pass
