# Continue from this workspace

This file is the quick entry point for another coding assistant.

1. Read [`docs/WORK_HANDOFF.md`](docs/WORK_HANDOFF.md) for the technical state, validation, environment records, and next work.
2. Recheck repository state before editing:

   ```sh
   git status --short --branch
   git branch -vv
   gh pr list --state open
   ```

## Workspace locations

- This Termux Ubuntu/PRoot workspace: `/root/projects/dev-workbench`
- Native C++ repository: `/root/projects/hft-cpp`

The phone reports AArch64 and Linux `6.17.0-PRoot-Distro`. These paths are in
the current Ubuntu environment; they may differ if another tool opens a
different container or checkout.

## Last recorded upstream state

- HFT C++ PR #17 is merged into `dev` (`0cfa5e5`), adding the `tick-to-trade`
  scaffold and market-data simulator alongside projects 1–8. Local GCC 14.2.0
  and Clang 21.1.8 Release builds and 8/8 CTest targets passed.
- DevWorkbench PR #10 is merged into `dev` (`9ad43b8`), aligning Python unit-test
  CI to run on pull requests targeting both `dev` and `main`.
- Java implementation was skipped. Existing Java projects may be completed
  within their current purpose; any future Java low-latency/HFT work belongs in
  a separate repository.

Recheck all of this before continuing, since the file can become stale.
