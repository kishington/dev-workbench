# DevWorkbench

DevWorkbench is a small command-line utility for local development tasks.

## Requirements

- Python 3.13 or newer
- Linux
- Standard library only

## Repository structure

- `src/workbench/` contains the CLI and focused modules for tasks, processes,
  orchestration, Git operations, and reporting.
- `config/settings.toml` holds local application settings.
- `tests/` contains the unit tests for the CLI and task management.
- `.github/workflows/` runs the Python unit-test suite on pushes to `dev` and
  pull requests targeting `main`.
- `pyproject.toml` defines package metadata and the `workbench` command.

## Usage

Run commands from the repository with:

```sh
python -m workbench --help
python -m workbench doctor
python -m workbench task create "Review the build configuration"
python -m workbench task list
python -m workbench task show TASK_ID
```

Set `PYTHONPATH=src` when running from a source checkout, or install the project
with `pip install .` to make the package available in the active environment.
Tasks are stored at the path configured in `config/settings.toml`.

The process manager provides a safe subprocess interface for explicit argument
lists. Task descriptions are stored as data and are never executed as commands.
