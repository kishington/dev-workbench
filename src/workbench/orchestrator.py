"""Configuration loading, environment diagnostics, and workspace inspection."""

from __future__ import annotations

import shutil
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from .git_manager import RepoStatus, git_version, inspect_repository
from .process_manager import run_command

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "settings.toml"


@dataclass(frozen=True)
class Settings:
    task_storage_path: Path
    process_timeout_seconds: float
    repositories: tuple[Path, ...] = ()


@dataclass(frozen=True)
class WorkspaceStatus:
    """Combined tool diagnostics and read-only repository status."""

    tools: tuple[tuple[str, str], ...]
    repositories: tuple[RepoStatus, ...]


def load_settings(config_path: str | Path = DEFAULT_CONFIG_PATH) -> Settings:
    """Load settings from TOML and resolve relative paths beside the config."""
    path = Path(config_path).expanduser().resolve()
    try:
        with path.open("rb") as config_file:
            config = tomllib.load(config_file)
        task_path = Path(config["tasks"]["storage_path"]).expanduser()
        if not task_path.is_absolute():
            task_path = (path.parent / task_path).resolve()
        timeout = float(config["process"]["default_timeout_seconds"])
        if timeout <= 0:
            raise ValueError("process.default_timeout_seconds must be positive")
        workspace_section = config.get("workspace", {})
        raw_repos = workspace_section.get("repositories", [])
        if not isinstance(raw_repos, list) or not all(isinstance(item, str) and item for item in raw_repos):
            raise TypeError("workspace.repositories must be a list of non-empty path strings")
        repositories: list[Path] = []
        for entry in raw_repos:
            repo_path = Path(entry).expanduser()
            if not repo_path.is_absolute():
                repo_path = (path.parent / repo_path).resolve()
            repositories.append(repo_path)
    except (OSError, tomllib.TOMLDecodeError, KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"Could not load configuration from {path}: {exc}") from exc
    return Settings(
        task_storage_path=task_path,
        process_timeout_seconds=timeout,
        repositories=tuple(repositories),
    )


def environment_diagnostics() -> list[tuple[str, str]]:
    """Inspect required tools without starting interactive applications."""
    results = [("Python", f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")]
    git = git_version()
    results.append(("Git", git or "not found"))
    for label, executable in (
        ("GCC", "gcc"),
        ("CMake", "cmake"),
        ("Codex CLI", "codex"),
        ("GitHub Copilot CLI", "copilot"),
        ("Antigravity CLI", "agy"),
    ):
        location = shutil.which(executable)
        if location is None:
            results.append((label, "not found"))
            continue
        try:
            probe = run_command([location, "--version"], timeout=5)
            version = (probe.stdout or probe.stderr).strip().splitlines()
            results.append((label, version[0] if probe.returncode == 0 and version else location))
        except (OSError, TimeoutError, ValueError):
            results.append((label, location))
    return results


def workspace_status(
    settings: Settings,
    repositories: Sequence[str | Path] | None = None,
) -> WorkspaceStatus:
    """Collect tool availability and Git status across configured repositories."""
    targets = tuple(Path(repo).expanduser() for repo in repositories) if repositories else settings.repositories
    if not targets:
        targets = (DEFAULT_CONFIG_PATH.parents[1],)
    tools = tuple(environment_diagnostics())
    repo_statuses = tuple(
        inspect_repository(repo, timeout=min(settings.process_timeout_seconds, 10.0))
        for repo in targets
    )
    return WorkspaceStatus(tools=tools, repositories=repo_statuses)
