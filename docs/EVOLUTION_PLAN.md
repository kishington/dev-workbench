# DevWorkbench Context and Evolution Plan

## Role in the workspace

DevWorkbench is a Python 3.13 standard-library-only utility for local development workflows, environment diagnostics, task tracking, and cross-repository orchestration alongside the native C++ workspace (`hft-cpp`).

The boundary between the two repositories is deliberate:

- **`dev-workbench` (Python):** Tool diagnostics, build/test orchestration, repository status checks, task tracking, benchmark coordination, and reporting.
- **`hft-cpp` (C++20):** Performance-critical systems code, lock-free queues, order-book structures, market-data parsing, networking, and microbenchmarks.

Native performance code belongs in `hft-cpp` rather than being reimplemented in Python.

## Context behind recent commits

- **Foundation (`a20711c`):** Set up a zero-dependency package (`src/workbench/`) separating CLI parsing (`cli.py`), argument-list subprocess execution (`process_manager.py`), Git probes (`git_manager.py`), JSON task persistence (`task_manager.py`), diagnostics (`orchestrator.py`), and text output (`reporting.py`).
- **PR #1 (`9868f67` — atomic task state + CI):** Updated `task_manager.py` to write to a same-directory temp file, flush, and atomically replace the state file (cleaning up on failure), and added GitHub Actions Python 3.13 unit-test CI.
- **PRs #2–#3 (`7275036`, `469901d` — layout docs):** Documented the repository layout and tree in `README.md`.
- **PRs #4–#8 (`4206e76` through `1952dfa` — handoff & scope boundaries):** Added `docs/WORK_HANDOFF.md` and `CONTINUE_HERE.md` to record verified repository state, validation evidence, and mobile PRoot limits, while keeping Java HFT work out of this repo.

## Current gaps

- **Small CLI surface:** `cli.py` currently exposes only `doctor` and `task create/list/show`. `git_manager.py` (`git_version()`) and `process_manager.py` (`run_command()`) are used by `doctor`, but lightly exercised outside environment diagnostics.
- **No native build/benchmark runner yet:** `dev-workbench` does not yet invoke `hft-cpp` builds/tests or save structured benchmark records with host metadata (`lscpu`, compiler, kernel, thread placement).
- **PR CI gap on `dev`:** `.github/workflows/python-tests.yml` triggers on `push` to `dev` and `pull_request` to `main`, so PRs targeting `dev` do not run `unit-tests` in GitHub Actions yet.

## Phased plan

### Phase 1: CI alignment
- Trigger `.github/workflows/python-tests.yml` on `pull_request` targeting both `dev` and `main` so topic-branch PRs into `dev` run unit tests automatically before merge.
- Keep `CONTINUE_HERE.md` and `docs/WORK_HANDOFF.md` focused on current state while keeping longer-term roadmap notes here.

### Phase 2: Read-only workspace status
- Add a read-only workspace inspection command (using `git_manager.py` and `process_manager.py`) that reports branch alignment, working-tree dirtiness, and tool availability across configured repositories.
- Keep any task-lifecycle additions (`task update` / status transitions) separate and add them only when an actual workflow requires them.

### Phase 3: Reproducible `hft-cpp` benchmark runner
- Define a minimal JSON result schema capturing commit SHA, compiler/build flags, host/OS/CPU metadata, placement mode, workload parameters, and measured percentiles/throughput.
- Build one repeatable end-to-end command that configures/builds/tests `hft-cpp`, runs a benchmark, and saves a JSON snapshot.
- Add run-to-run diff reporting afterwards, explicitly flagging differences in workload, thread placement, environment, or build mode alongside throughput and latency deltas.
