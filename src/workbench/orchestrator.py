"""Configuration loading and environment diagnostics."""

from __future__ import annotations

import shutil
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

from .git_manager import git_version
from .process_manager import run_command

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "settings.toml"


@dataclass(frozen=True)
class Settings:
    task_storage_path: Path
    process_timeout_seconds: float


def load_settings(config_path: str | Path = DEFAULT_CONFIG_PATH) -> Settings:
    """Load settings from TOML and resolve a relative store beside the config."""
    path = Path(config_path).expanduser()
    try:
        with path.open("rb") as config_file:
            config = tomllib.load(config_file)
        task_path = Path(config["tasks"]["storage_path"]).expanduser()
        if not task_path.is_absolute():
            task_path = path.parent / task_path
        timeout = float(config["process"]["default_timeout_seconds"])
        if timeout <= 0:
            raise ValueError("process.default_timeout_seconds must be positive")
    except (OSError, tomllib.TOMLDecodeError, KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"Could not load configuration from {path}: {exc}") from exc
    return Settings(task_storage_path=task_path, process_timeout_seconds=timeout)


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
