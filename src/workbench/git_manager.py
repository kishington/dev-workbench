"""Git availability and read-only repository status inspection."""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

from .process_manager import run_command


@dataclass(frozen=True)
class RepoStatus:
    """Read-only Git status summary for a single repository path."""

    name: str
    path: Path
    exists: bool
    is_git_repo: bool
    branch: str | None = None
    upstream: str | None = None
    ahead: int = 0
    behind: int = 0
    dirty: bool = False
    changed_files: int = 0
    error: str | None = None


def git_version() -> str | None:
    """Return the installed Git version, or ``None`` when unavailable."""
    executable = shutil.which("git")
    if executable is None:
        return None
    try:
        result = run_command([executable, "--version"], timeout=5)
    except (OSError, TimeoutError, ValueError):
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def parse_porcelain_v2_status(name: str, path: Path, output: str) -> RepoStatus:
    """Parse ``git status --porcelain=v2 --branch`` output."""
    branch: str | None = None
    upstream: str | None = None
    ahead = 0
    behind = 0
    changed_files = 0

    for line in output.splitlines():
        if not line:
            continue
        if line.startswith("# branch.head "):
            branch = line.removeprefix("# branch.head ").strip()
        elif line.startswith("# branch.upstream "):
            upstream = line.removeprefix("# branch.upstream ").strip()
        elif line.startswith("# branch.ab "):
            parts = line.removeprefix("# branch.ab ").strip().split()
            for part in parts:
                if part.startswith("+"):
                    ahead = int(part[1:])
                elif part.startswith("-"):
                    behind = int(part[1:])
        elif not line.startswith("# "):
            changed_files += 1

    return RepoStatus(
        name=name,
        path=path,
        exists=True,
        is_git_repo=True,
        branch=branch,
        upstream=upstream,
        ahead=ahead,
        behind=behind,
        dirty=changed_files > 0,
        changed_files=changed_files,
    )


def inspect_repository(path: str | Path, *, timeout: float = 5) -> RepoStatus:
    """Inspect a repository directory without mutating Git state."""
    repo_path = Path(path).expanduser()
    name = repo_path.name or str(repo_path)
    if not repo_path.exists() or not repo_path.is_dir():
        return RepoStatus(
            name=name,
            path=repo_path,
            exists=False,
            is_git_repo=False,
            error="directory not found",
        )

    executable = shutil.which("git")
    if executable is None:
        return RepoStatus(
            name=name,
            path=repo_path,
            exists=True,
            is_git_repo=False,
            error="git not found",
        )

    try:
        result = run_command(
            [executable, "-C", str(repo_path), "status", "--porcelain=v2", "--branch"],
            timeout=timeout,
        )
    except (OSError, TimeoutError, ValueError) as exc:
        return RepoStatus(
            name=name,
            path=repo_path,
            exists=True,
            is_git_repo=False,
            error=str(exc),
        )

    if result.returncode != 0:
        message = (result.stderr or result.stdout).strip() or f"git exited with {result.returncode}"
        return RepoStatus(
            name=name,
            path=repo_path,
            exists=True,
            is_git_repo=False,
            error=message,
        )

    return parse_porcelain_v2_status(name, repo_path, result.stdout)
