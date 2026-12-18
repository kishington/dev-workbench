# DevWorkbench Context and Evolution Plan

## Role in the workspace

DevWorkbench is the Python 3.13 standard-library-only control plane for local development workflows, environment diagnostics, task state, and cross-repository handoff.

The workspace maintains a clear separation of responsibilities:

- **`dev-workbench` (Python):** Orchestration, environment diagnostics, build/test command execution, task tracking, benchmark coordination, and structured reporting.
- **`hft-cpp` (C++20):** Performance-critical systems components, lock-free queues, order-book data structures, market-data parsing, networking, and native microbenchmarks.

Performance-sensitive systems code belongs in native C++, not duplicated in Python.

## Logic behind recent commits

- **Foundation (`a20711c`):** Established a zero-dependency package (`src/workbench/`) separating CLI parsing (`cli.py`), safe argument-list process execution (`process_manager.py`), Git probes (`git_manager.py`), task persistence (`task_manager.py`), diagnostics (`orchestrator.py`), and text formatting (`reporting.py`).
- **PR #1 (`9868f67` — atomic task state + CI):** Hardened task persistence to write to a same-directory temporary file, flush, and atomically replace the JSON store (cleaning up on failure), and added GitHub Actions Python 3.13 unit-test CI.
- **PRs #2–#3 (`7275036`, `469901d` — layout documentation):** Added clear repository layout documentation and directory tree in `README.md`.
- **PRs #4–#8 (`4206e76` through `1952dfa` — handoff and boundaries):** Added `docs/WORK_HANDOFF.md` and `CONTINUE_HERE.md` to preserve verified repository state, validation evidence, and mobile PRoot environment limits across sessions, while keeping Java work scoped outside this repository.

## Current gaps

- **Minimal command surface:** `cli.py` currently exposes only `doctor` and `task create/list/show` (`git_manager.py` and `process_manager.py` are lightly used).
- **No native build/benchmark orchestration yet:** `dev-workbench` does not yet invoke `hft-cpp` CMake/CTest/benchmark runs or persist structured benchmark snapshots with host metadata (`lscpu`, compiler, kernel, affinity).
- **PR CI coverage on `dev`:** `.github/workflows/python-tests.yml` currently triggers on `push` to `dev` and `pull_request` to `main`, so pull requests targeting `dev` do not automatically trigger `unit-tests` in GitHub Actions.

## Phased evolution plan

### Phase 1: Workflow and CI alignment
- Expand `.github/workflows/python-tests.yml` to run `unit-tests` on `pull_request` targeting both `dev` and `main` so topic-branch PRs into `dev` get automated check results before merge.
- Keep `CONTINUE_HERE.md` and `docs/WORK_HANDOFF.md` concise by moving detailed multi-step plans here rather than accumulating historical notes in the handoff checkpoint.

### Phase 2: Workspace status and verification commands
- Add read-only workspace inspection commands (using existing `git_manager.py` and `process_manager.py`) to summarize branch status, dirty trees, and tool readiness across configured repositories.
- Add explicit task lifecycle updates (`task update` / status transitions such as `open`, `in_progress`, `done`) with unit test coverage.

### Phase 3: Reproducible experiment runner for `hft-cpp`
- Add a structured runner command that builds and tests a target checkout (e.g., GCC/Clang CMake + CTest), captures hardware/OS/compiler metadata, executes `hft-cpp` benchmarks, and stores JSON result records under a configurable output directory.
- Add a comparison report command to diff two recorded benchmark JSON runs (throughput and p50/p99/p99.9 latency deltas) while highlighting environment or mode mismatches.
