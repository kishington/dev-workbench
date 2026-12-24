"""Tests for read-only workspace status inspection."""

import contextlib
import io
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from workbench.cli import main
from workbench.git_manager import RepoStatus, inspect_repository, parse_porcelain_v2_status
from workbench.orchestrator import WorkspaceStatus, load_settings, workspace_status
from workbench.reporting import format_repo_status, format_workspace_status


class PorcelainStatusParsingTests(unittest.TestCase):
    def test_clean_tracked_branch(self) -> None:
        output = (
            "# branch.oid 9ad43b8\n"
            "# branch.head dev\n"
            "# branch.upstream origin/dev\n"
            "# branch.ab +2 -1\n"
        )
        status = parse_porcelain_v2_status("dev-workbench", Path("/tmp/dev-workbench"), output)
        self.assertTrue(status.exists)
        self.assertTrue(status.is_git_repo)
        self.assertEqual(status.branch, "dev")
        self.assertEqual(status.upstream, "origin/dev")
        self.assertEqual(status.ahead, 2)
        self.assertEqual(status.behind, 1)
        self.assertFalse(status.dirty)
        self.assertEqual(status.changed_files, 0)

    def test_dirty_detached_without_upstream(self) -> None:
        output = (
            "# branch.oid deadbeef\n"
            "# branch.head (detached)\n"
            "1 .M N... 100644 100644 100644 aaa bbb src/file.py\n"
            "? untracked.txt\n"
        )
        status = parse_porcelain_v2_status("repo", Path("/tmp/repo"), output)
        self.assertEqual(status.branch, "(detached)")
        self.assertIsNone(status.upstream)
        self.assertTrue(status.dirty)
        self.assertEqual(status.changed_files, 2)


class WorkspaceStatusTests(unittest.TestCase):
    def test_missing_directory_is_reported_without_error(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            missing = Path(temp_dir) / "does-not-exist"
            status = inspect_repository(missing)
            self.assertFalse(status.exists)
            self.assertFalse(status.is_git_repo)
            self.assertEqual(status.error, "directory not found")

    def test_non_git_directory_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            status = inspect_repository(temp_dir)
            self.assertTrue(status.exists)
            self.assertFalse(status.is_git_repo)
            self.assertIsNotNone(status.error)

    def test_real_git_repository_inspection(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo = Path(temp_dir) / "sample"
            repo.mkdir()
            subprocess.run(["git", "init", "-b", "main"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo, check=True)
            (repo / "README.md").write_text("hello\n", encoding="utf-8")
            subprocess.run(["git", "add", "README.md"], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=repo, check=True, capture_output=True)

            clean_status = inspect_repository(repo)
            self.assertTrue(clean_status.is_git_repo)
            self.assertEqual(clean_status.branch, "main")
            self.assertFalse(clean_status.dirty)

            (repo / "extra.txt").write_text("dirty\n", encoding="utf-8")
            dirty_status = inspect_repository(repo)
            self.assertTrue(dirty_status.dirty)
            self.assertEqual(dirty_status.changed_files, 1)

    def test_load_settings_without_workspace_section_keeps_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            cfg = Path(temp_dir) / "settings.toml"
            cfg.write_text(
                '[tasks]\nstorage_path = "tasks.json"\n\n[process]\ndefault_timeout_seconds = 30\n',
                encoding="utf-8",
            )
            settings = load_settings(cfg)
            self.assertEqual(settings.repositories, ())
            self.assertEqual(settings.task_storage_path, (Path(temp_dir) / "tasks.json").resolve())

    def test_load_settings_resolves_workspace_repositories(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            cfg = Path(temp_dir) / "settings.toml"
            cfg.write_text(
                '[tasks]\nstorage_path = "tasks.json"\n\n'
                '[process]\ndefault_timeout_seconds = 30\n\n'
                '[workspace]\nrepositories = ["repo-a", "repo-b"]\n',
                encoding="utf-8",
            )
            settings = load_settings(cfg)
            self.assertEqual(
                settings.repositories,
                ((Path(temp_dir) / "repo-a").resolve(), (Path(temp_dir) / "repo-b").resolve()),
            )

    def test_format_and_cli_status(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            repo = Path(temp_dir) / "demo"
            repo.mkdir()
            subprocess.run(["git", "init", "-b", "dev"], cwd=repo, check=True, capture_output=True)
            cfg = Path(temp_dir) / "settings.toml"
            cfg.write_text(
                '[tasks]\nstorage_path = "tasks.json"\n\n'
                '[process]\ndefault_timeout_seconds = 10\n\n'
                f'[workspace]\nrepositories = ["{repo.as_posix()}", "{(Path(temp_dir) / "missing").as_posix()}"]\n',
                encoding="utf-8",
            )
            stdout = io.StringIO()
            with patch("workbench.orchestrator.environment_diagnostics", return_value=[("Python", "3.13.0")]):
                with contextlib.redirect_stdout(stdout):
                    exit_code = main(["--config", str(cfg), "status"])
            self.assertEqual(exit_code, 0)
            output = stdout.getvalue()
            self.assertIn("Tools:\n  Python: 3.13.0", output)
            self.assertIn("branch=dev, tracking=no upstream, tree=clean", output)
            self.assertIn("directory not found", output)

    def test_format_workspace_status_with_tracking(self) -> None:
        repo = RepoStatus(
            name="hft-cpp",
            path=Path("/root/projects/hft-cpp"),
            exists=True,
            is_git_repo=True,
            branch="dev",
            upstream="origin/dev",
            ahead=1,
            behind=0,
            dirty=True,
            changed_files=3,
        )
        formatted = format_repo_status(repo)
        self.assertEqual(
            formatted,
            "hft-cpp (/root/projects/hft-cpp): branch=dev, tracking=origin/dev (+1/-0), tree=dirty (3 changed)",
        )
        full = format_workspace_status(WorkspaceStatus(tools=(("Git", "git 2.47"),), repositories=(repo,)))
        self.assertIn("Tools:\n  Git: git 2.47", full)
        self.assertIn("Repositories:\n  hft-cpp", full)

    def test_workspace_status_cli_override_repos(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            cfg = Path(temp_dir) / "settings.toml"
            cfg.write_text(
                '[tasks]\nstorage_path = "tasks.json"\n\n[process]\ndefault_timeout_seconds = 10\n',
                encoding="utf-8",
            )
            settings = load_settings(cfg)
            missing = Path(temp_dir) / "custom"
            with patch("workbench.orchestrator.environment_diagnostics", return_value=[]):
                status = workspace_status(settings, repositories=[missing])
            self.assertEqual(len(status.repositories), 1)
            self.assertEqual(status.repositories[0].path, missing)


if __name__ == "__main__":
    unittest.main()
