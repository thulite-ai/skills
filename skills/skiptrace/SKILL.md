---
name: skiptrace
description: >-
  Use this skill on Linux when auditing GitHub Actions paths/paths-ignore or
  dorny/paths-filter rules against strace-observed job file reads, detecting
  ENOENT ghost build inputs, or building repo-wide CI blind-spot matrices using
  skiptrace.
---

# skiptrace — Strace-Backed CI Path-Filter Auditor

`skiptrace` is a zero-dependency, `#![forbid(unsafe_code)]` Rust CLI on Linux that traces real CI jobs via `strace -f -y`, compares every repo file read against your path filters (GitHub Actions `paths:`/`paths-ignore:` or `dorny/paths-filter`), flags missed triggers, suggests minimal replay-verified patches, and generates repo-wide blind-spot matrices.

## Install

```sh
cargo binstall skiptrace   # or download a verified SHA256SUMS tarball from Releases
cargo install skiptrace
```

## Core Workflows

### 1. Trace & Audit a CI Job in One Command (`run`)
```sh
skiptrace run --repo . --job rust-ci \
  --github-workflow .github/workflows/ci.yml \
  --glob-dialect github \
  --strict --require-job rust-ci --min-paths 5 \
  --ghosts --explain --suggest \
  --html skiptrace.html \
  --evidence skiptrace.evidence.json \
  --sarif skiptrace.sarif \
  -- cargo test --offline
```
- Suppresses noisy wrapped command stdout by default so the audit report owns the terminal (pass `--show-cmd-output` to stream it).
- `--ghosts` records repo-internal `ENOENT` read/stat probes (e.g., `.cargo/config.toml`) where creating the file later changes the build without triggering CI; add `--fail-on-ghosts` to gate on them.
- `--explain --suggest` prints the winning rule line and replays minimal literal inclusion patches against both observations and the full tracked manifest (`git ls-files`).

### 2. Audit `dorny/paths-filter` Files or Inline Workflow Steps
```sh
skiptrace extract-rules --dorny-filters .github/filters.yml --out extracted.yml
skiptrace audit --repo . --observations obs.jsonl \
  --dorny-filters .github/workflows/ci.yml \
  --dorny-quantifier some --strict --evidence dorny.evidence.json
```
- Faithfully matches `dorny/paths-filter` `some` (default) vs `every` negation semantics (`!` excludes only under `predicate-quantifier: every`).

### 3. Build a Repo-Wide Blind-Spot Matrix (`blind-spots`)
```sh
skiptrace blind-spots --repo . \
  --github-workflow .github/workflows/ci.yml \
  --html blind-spots.html \
  --evidence blind-spots.evidence.json \
  --fail-on-blind-spots
```

## Exit Codes & Fail-Closed Guarantees

| Exit | Meaning |
|---|---|
| `0` | Audit passed (all observed tracked reads covered; `blind-spots` defaults to exit `0` unless `--fail-on-blind-spots`) |
| `1` | Coverage miss (or ghost/blind-spot gate failure when enabled) |
| `2` | Incomplete or untrustworthy trace, unsupported YAML/glob construct, or invalid usage |

- **Fails closed (exit `2`, `trace_complete: false`)** whenever a traced process succeeds at `io_uring_setup`/`io_uring_enter`/`io_uring_register`, `open_by_handle_at`, `pidfd_getfd`, or receives `SCM_RIGHTS` descriptors, or when a workflow YAML list uses multi-line continuations or dynamic expressions.
- Hard links and renames are not traced; audit reflects the traced command execution only.
