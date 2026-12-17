---
name: subreap
description: >-
  Use this skill on Linux when supervising tests, builds, or sandboxes to catch
  leaked orphan/zombie descendants (even after stdio closes), inspect held
  sockets/locks, diagnose pipe/wait4 deadlocks, or collect cgroup v2 telemetry
  using subreap.
---

# subreap — Linux Subreaper Orphan Catcher & Deadlock Autopsy

`subreap` is a zero-dependency Linux CLI in Rust (all `unsafe` confined to `src/sys.rs`, with verified async-signal-safe `pre_exec`) that enables `PR_SET_CHILD_SUBREAPER` so double-forked or `setsid()` descendants that close stdin/stdout/stderr cannot escape detection.

## Install

```sh
cargo binstall subreap   # or download a verified SHA256SUMS tarball from Releases
cargo install subreap
subreap demo             # self-contained orphan + port + flock demo -> leak.html
```

## Core Workflows

### 1. Wrap a Test Suite with Cleanup, Timeline & Evidence
```sh
subreap --kill-orphans --timeline \
  --report subreap.json \
  --html subreap.html \
  --evidence subreap.evidence.json \
  -- cargo nextest run
```
- Captures safe resource summaries by default (RSS, open FDs with inherited supervisor FDs subtracted unless `--include-inherited-fds` is set, listening TCP/UDP endpoints, file locks); pass `--show-resources` to include raw file/lock paths or `--no-resources` to disable resource inspection. Pass `--exit-mode thulite` for uniform `0`/`1`/`2` exit codes.
- Surfaces advisory `[advisory test ...]` attribution from allowlisted test-runner environment keys (`NEXTEST_TEST_NAME`, `PYTEST_CURRENT_TEST`, `GO_TEST_NAME`, `CARGO_TEST_NAME`, `JEST_CURRENT_TEST`) without exposing unrelated environment variables.

### 2. Diagnose Pipe & `wait4` Deadlocks on Timeout
```sh
subreap --pipe-delay-ms 200 --timeout-ms 5000 --kill-wait-ms 500 \
  --html deadlock.html --evidence timeout.evidence.json \
  -- ./integration-test
```
- Before bounded cleanup, snapshots `/proc/<pid>/syscall`, `/proc/<pid>/wchan`, `/proc/<pid>/stat`, `/proc/locks`, and pipe/FIFO fds to classify `pipe_wait_cycle`, `pipe_mutual_deadlock`, `pipe_stall` (listing active leaf holders ahead of waiting shells), `lock_contention`, `fifo_open_stall`, and `wait_stall`.

### 3. Enforce Delegated cgroup v2 Containment
```sh
subreap --cgroup require --cgroup-root /sys/fs/cgroup/my-delegated-leaf \
  --kill-orphans --evidence cgroup.evidence.json -- ./workload
```
- Never writes into systemd-managed `*.slice` directories; requires a writable delegated leaf (e.g., via `systemd-run --user --scope -p Delegate=yes`) and reports `leftover_cgroup_path` if survivors remain without `--kill-orphans`.

## Exit Codes & Non-Claims

| Exit | Meaning |
|---|---|
| `0` | Wrapped command exited 0 with zero leaked descendants |
| `64` | Descendant leak detected (even if wrapped command exited 0) |
| `65` | `--timeout-ms` exceeded (with deadlock autopsy + bounded cleanup) |
| `2` | Usage, configuration, or required-cgroup error |
| other | Wrapped command's own non-zero exit code (or `128 + signal`) |

- Linux only; does not trace syscalls or replace kernel sandboxes (Landlock/seccomp).
- `attributed_test` is read from the surviving process's own `/proc/<pid>/environ` and is advisory only.
