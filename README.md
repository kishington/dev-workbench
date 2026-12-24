# DevWorkbench

DevWorkbench is the Python control-plane utility for local development tasks,
environment diagnostics, and cross-repository workflow orchestration alongside
the native C++ systems workspace (`hft-cpp`).

See [`docs/EVOLUTION_PLAN.md`](docs/EVOLUTION_PLAN.md) for the architectural
boundary, the rationale behind recent commits, and the phased roadmap, and
[`CONTINUE_HERE.md`](CONTINUE_HERE.md) / [`docs/WORK_HANDOFF.md`](docs/WORK_HANDOFF.md)
for the current workspace checkpoint.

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
├── docs/              # handoff checkpoint and evolution plan
├── .github/workflows/ # Python test CI
├── pyproject.toml     # package metadata and CLI entry point
└── README.md
```

## Usage

Run commands from the repository with:

```sh
python -m workbench --help
python -m workbench doctor
python -m workbench status
python -m workbench task create "Review the build configuration"
python -m workbench task list
python -m workbench task show TASK_ID
```

Set `PYTHONPATH=src` when running from a source checkout, or install the project
with `pip install .` to make the package available in the active environment.
Tasks are stored at the path configured in `config/settings.toml`.

The process manager provides a safe subprocess interface for explicit argument
lists. Task descriptions are stored as data and are never executed as commands.
