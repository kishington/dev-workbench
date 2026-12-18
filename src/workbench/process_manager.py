"""Safe subprocess execution helpers."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence


@dataclass(frozen=True)
class ProcessResult:
    """Captured outcome of a command invocation."""

    command: tuple[str, ...]
    returncode: int
    stdout: str
    stderr: str


class ProcessTimeoutError(TimeoutError):
    """Raised when a command exceeds its allowed runtime."""

    def __init__(self, command: Sequence[str], timeout: float) -> None:
        self.command = tuple(command)
        self.timeout = timeout
        super().__init__(f"Command timed out after {timeout:g} seconds")


def run_command(
    command: Sequence[str],
    *,
    cwd: str | Path | None = None,
    timeout: float = 60,
) -> ProcessResult:
    """Run an explicit argument vector without invoking a shell."""
    if not command or any(not isinstance(part, str) or not part for part in command):
        raise ValueError("command must contain non-empty strings")
    try:
        completed = subprocess.run(
            list(command),
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as exc:
        raise ProcessTimeoutError(command, timeout) from exc
    except OSError as exc:
        raise OSError(f"Could not start {command[0]!r}: {exc}") from exc
    return ProcessResult(
        command=tuple(command),
        returncode=completed.returncode,
        stdout=completed.stdout,
        stderr=completed.stderr,
    )
