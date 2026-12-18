"""Git availability diagnostics."""

from __future__ import annotations

import shutil

from .process_manager import run_command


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
