# Engineering Work Handoff

This file is a provider-neutral checkpoint for coding assistants continuing work across repositories. Re-check each repository's branch, working tree, remote, and CI before acting; this note can become stale.

## Repositories

- `/root/projects/dev-workbench`: Python control-plane project. README tree PR #3 and handoff PR #4 are merged. Local `main` and `dev` were synchronized at `37ee30d` before this status refresh; PR #4's `unit-tests` checks passed.
- `/root/projects/hft-cpp`: native C++ experiments. PR #6 has merged; local and remote `main`/`dev` were synchronized at `e9e9309`. The working tree was clean immediately after sync. Re-check status before acting.

## Active HFT C++ work

Files merged through HFT PR #6:

- `.github/workflows/native-cxx.yml`: adds a Linux DPDK compile job.
- `CMakeLists.txt`: includes project 8 and its optional DPDK target.
- `README.md`: documents the project tree and feed-handler experiment.
- `scripts/benchmark_suite.py`: adds the UDP feed-handler benchmark and reports unavailable kernel-bypass mode explicitly.
- `projects/8-feed-handler/`: custom fixed-width feed protocol, sequence tracker, Ethernet/IPv4/UDP frame parser, RAII UDP receiver, CLI handler, tests, benchmark, and optional DPDK poll-mode receiver.
- `docs/engineering-lessons.md` and `docs/benchmark-environments.md`: fixes, benchmark interpretation, and hosted x86 DPDK compile environment evidence.

The protocol parser is allocation-free and validates its fixed 36-byte MDP1 message. The UDP frame parser supports Ethernet II, up to two VLAN tags, IPv4/UDP, and rejects fragmented IPv4. It does not validate IP/UDP checksums or support IPv6. The DPDK path has not been run against a NIC; do not bind or reconfigure a host NIC without explicit provisioning.

## Validation evidence and limits

Last recorded local build: GCC 14.2.0 and Clang 21, AArch64 Android/Termux PRoot, Linux 6.17.0-PRoot-Distro, Release, DPDK disabled. Both full builds succeeded and both CTest suites reported 6/6 passing. The feed-handler test passed under GCC UBSan. ASan could not initialize its allocator in this PRoot environment.

The optional DPDK target compiled in GitHub Actions run `50318767243` using Ubuntu 24.04.5, kernel `7.0.0-1020-azure`, GCC 13.3.0, CMake 3.31.6, and DPDK 23.11.7. The hosted VM reported x86-64, AMD EPYC 9V45, 4 logical CPUs, 2 cores/socket, 2 threads/core, and one NUMA node. CI ran the compile job successfully on the final PR revision. This was compile-only; no NIC runtime, DPDK performance, NUMA placement, or isolation was tested. Full details and commands are in `hft-cpp/docs/benchmark-environments.md`.

The receive loop was changed from polling before every receive to trying `recvmsg(MSG_DONTWAIT)` first and polling only when empty. A later code review found that the receive deadline was recreated after a readiness race or interrupted receive; the deadline is now calculated once per call and reused across retries. GCC and Clang builds and tests pass with this correction.

Three sequential, unpinned 10,000-message trials on the current mobile environment measured 23.6k, 26.6k, and 27.6k decoded messages/s. Median p50 was 66.8 us, median p99 was 598.7 us, and median p99.9 was 1.11 ms; each trial delivered all messages without sequence gaps. The earlier pre-change baseline is only one sample (23.4k/s, p50 86.0 us, p99 607.7 us, p99.9 926.6 us) and was collected at a different time. The samples are not controlled enough to establish a performance improvement. Do not claim the receive change is faster without repeated matched trials and profiling.

Clang 21 first exposed an existing C++20 portability failure in project 6: `std::random_shuffle` has been removed. It was replaced with `std::shuffle` and a local seeded `std::mt19937`, making the permutation reproducible. Full GCC 14.2 and Clang 21 Release builds then succeeded, and both full CTest suites passed 6/6. Clang still reports pre-existing unused-variable warnings in the assert-based project 7 tests under Release.

The feed-handler test also passed with GCC UndefinedBehaviorSanitizer. AddressSanitizer could be configured and built, but its runtime failed before the test with an allocator address-space CHECK in this Android PRoot environment; treat ASan as unavailable here, not as a code failure.

The benchmark measures same-process loopback UDP send-to-post-decode latency and includes timestamping, scheduling, socket, parsing, and sequence tracking costs. It is not comparable directly to exchange-feed or kernel-bypass industry figures. At the last tool check, `taskset` was available but `strace`, `perf`, and `numactl` were not found. Recheck before profiling. No kernel isolation, NUMA, or DPDK runtime result is available from this phone/PRoot run.

## Next steps

1. Review the current feed-handler implementation and diff, especially socket ownership, DPDK cleanup, and benchmark accounting.
2. Run the full suite after any further edits. GCC 14.2 and Clang 21 builds and 6/6 CTest runs have passed for the current state; UBSan feed-handler test passed. AddressSanitizer is unavailable in this Android PRoot runtime.
3. Repeat the same workload for the poll-first and direct-first receive paths under comparable conditions. Current direct-first runs vary substantially, and the poll-first baseline is only one old sample. Capture distributions and environment details. Use syscall tracing or profiling if available; keep explanations labeled as hypotheses until measured.
4. Retain or revert the receive-loop complexity based on reproducible evidence and document the decision in the feed-handler technical notes.
5. Continue with matched poll-first/direct-first benchmark trials and profiling before claiming a receive-path performance improvement. Current mobile samples do not isolate causality.
6. Test DPDK runtime only on a deliberately provisioned host with a supported NIC, hugepages, permissions, and controlled CPU/NUMA placement.

## Secondary Java work

Java HFT implementation is explicitly deferred; no Java changes have been made in this phase. Existing Java projects may be improved to feel complete while preserving their current purpose. Do not turn them into Java HFT projects. If Java HFT work is requested later, develop it in a separate repository with a clearly scoped systems purpose. C++ remains the primary systems implementation.

## Resume checklist

- Read this file, then inspect `git status`, branch divergence, remotes, open PRs, and CI in both repositories.
- Read the affected source and existing project documentation before editing.
- Preserve unrelated or uncommitted changes.
- Report measured facts separately from hypotheses and record test/build failures or unavailable environments.

## Current upstream state

- HFT PR #6 merged to `main`; GCC, Clang, and DPDK compile CI checks passed. `dev` was fast-forwarded to the merge commit.
- DevWorkbench PR #4 merged the handoff document; its Python test checks passed. Local `main` and `dev` were synchronized at `37ee30d` before this status refresh.
- Java HFT implementation is deferred; existing Java repositories were not modified in this phase. They may be completed within their current scope. Future Java HFT work belongs in a separate repository.
