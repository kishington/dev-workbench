"""Tests for JSON-backed task management."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from workbench.task_manager import TaskManager, TaskNotFoundError, TaskStorageError


class TaskManagerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.storage_path = Path(self.temp_dir.name) / "tasks.json"
        self.manager = TaskManager(self.storage_path)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_create_task(self) -> None:
        task = self.manager.create_task("Implement feature")
        self.assertTrue(task.id)
        self.assertEqual(task.description, "Implement feature")
        self.assertEqual(task.status, "pending")
        self.assertIsNone(task.result_summary)
        self.assertTrue(task.created_at)

    def test_task_persistence(self) -> None:
        created = self.manager.create_task("Persist this")
        loaded = TaskManager(self.storage_path).get_task(created.id)
        self.assertEqual(loaded, created)

    def test_task_retrieval(self) -> None:
        first = self.manager.create_task("First")
        second = self.manager.create_task("Second")
        self.assertEqual(self.manager.get_task(second.id), second)
        self.assertEqual(self.manager.list_tasks(), [first, second])

    def test_invalid_task_id(self) -> None:
        with self.assertRaises(TaskNotFoundError):
            self.manager.get_task("missing")

    def test_empty_description_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.manager.create_task("  ")

    def test_failed_replace_preserves_existing_tasks_and_cleans_temporary_file(self) -> None:
        original = self.manager.create_task("Keep this task")

        with patch("workbench.task_manager.os.replace", side_effect=OSError("disk error")):
            with self.assertRaises(TaskStorageError):
                self.manager.create_task("This write must fail")

        self.assertEqual(self.manager.list_tasks(), [original])
        self.assertEqual(list(self.storage_path.parent.glob(".tasks.json.*.tmp")), [])


if __name__ == "__main__":
    unittest.main()
