# Engineering Work Handoff

This file is a provider-neutral checkpoint for coding assistants continuing work across repositories. Re-check each repository's branch, working tree, remote, and CI before acting; this note can become stale.

## Repositories

- `/root/projects/dev-workbench`: Python control-plane project. The README directory-tree change was merged to `main` through PR #3. At last check, `main` and `dev` both pointed to `32e1d22` and the tree was clean. PR #3's `unit-tests` checks passed.
- `/root/projects/hft-cpp`: native C++ experiments. PR #6 is open from `dev` to `main`, carrying commits through `6ed8a04`. The local `dev` tree was clean immediately after push; re-check current status and CI before acting.

## Active HFT C++ work

Files in HFT PR #6:

- `.github/workflows/native-cxx.yml`: adds a Linux DPDK compile job.
- `CMakeLists.txt`: includes project 8 and its optional DPDK target.
- `README.md`: documents the project tree and feed-handler experiment.
- `scripts/benchmark_suite.py`: adds the UDP feed-handler benchmark and reports unavailable kernel-bypass mode explicitly.
- `projects/8-feed-handler/`: custom fixed-width feed protocol, sequence tracker, Ethernet/IPv4/UDP frame parser, RAII UDP receiver, CLI handler, tests, benchmark, and optional DPDK poll-mode receiver.

The protocol parser is allocation-free and validates its fixed 36-byte MDP1 message. The UDP frame parser supports Ethernet II, up to two VLAN tags, IPv4/UDP, and rejects fragmented IPv4. It does not validate IP/UDP checksums or support IPv6. The DPDK path has not been run against a NIC; do not bind or reconfigure a host NIC without explicit provisioning.

## Validation evidence and limits

Last recorded local build: GCC 14.2.0 and Clang 21, AArch64 Android/Termux PRoot, Linux 6.17.0-PRoot-Distro, Release, DPDK disabled. Both full builds succeeded and both CTest suites reported 6/6 passing. The feed-handler test passed under GCC UBSan. ASan could not initialize its allocator in this PRoot environment. Re-run because the working tree may have changed since that validation.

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
5. Check PR #6 CI, including the DPDK compile job. Treat compile validation separately from runtime validation, which requires suitable NIC, hugepages, permissions, and controlled CPU/NUMA placement.
6. Merge PR #6 only after the required checks pass and no repository policy blocks it; then synchronize local `main` and `dev` and update this handoff with the resulting state.

## Secondary Java work

Java repository work has only been assessed; no Java changes have been made. Existing candidates include `java-collections`, but inspect its current source, Maven configuration, and branch policy before choosing an experiment. Keep the work small and directly relevant to allocation, concurrency, or measured messaging trade-offs. C++ remains the primary systems implementation.

## Resume checklist

- Read this file, then inspect `git status`, branch divergence, remotes, open PRs, and CI in both repositories.
- Read the affected source and existing project documentation before editing.
- Preserve unrelated or uncommitted changes.
- Report measured facts separately from hypotheses and record test/build failures or unavailable environments.
