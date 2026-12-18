# DevWorkbench

DevWorkbench is a small command-line utility for local development tasks.

## Requirements

- Python 3.13 or newer
- Linux
- Standard library only

## Repository structure

```text
.
├── src/workbench/     # CLI, task/process control, Git, orchestration, reports
├── tests/             # unit tests
├── config/            # local application settings
├── .github/workflows/ # Python test CI
├── pyproject.toml     # package metadata and CLI entry point
└── README.md
```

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
