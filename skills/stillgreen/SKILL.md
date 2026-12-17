---
name: stillgreen
description: >-
  Use this skill when verifying CI check snapshots (GitHub Actions / Forgejo)
  against stale SHAs, skipped required checks, shrunken matrices, masked
  regressions, or dirty git worktrees, or when composing thulite-evidence-v1
  receipts into C2SP SSH-signed release notes with stillgreen.
---

# stillgreen — CI Truth Reconciler & Evidence Bus Sealer

`stillgreen` is a zero-dependency, `#![forbid(unsafe_code)]` Rust CLI that reconciles CI check snapshots against an explicit `stillgreen.toml` policy, refuses stale SHAs, truncated pages, skipped required checks, identity conflicts, and dirty Git worktrees, natively ingests `thulite-evidence-v1` receipts from any tool, renders standalone HTML decision timelines, and seals release verdicts as C2SP SSH-signed notes.

## Install

```sh
cargo install stillgreen
```

## Core Workflows

### 1. Verify CI Check Snapshots & Seal a C2SP Signed Note
```sh
# Fetch complete paginated checks (never omit --paginate --slurp):
gh api --paginate --slurp "repos/ORG/REPO/commits/$HEAD_SHA/check-runs" > checks.json

stillgreen verify \
  --policy stillgreen.toml \
  --checks checks.json \
  --head "$HEAD_SHA" \
  --root . \
  --html timeline.html \
  --evidence release.evidence.json \
  --sign-note release.note \
  --ssh-key ~/.ssh/release_ed25519 \
  --key-name "release.example.com/ci"
```

### 2. Hardened Local Git + CI Verification (`git-verify`)
```sh
stillgreen git-verify --policy stillgreen.toml --checks checks.json \
  --evidence git-verify.evidence.json
```
Disables repo-controlled `core.fsmonitor`, hooks, content filters, external diff/textconv, and submodule config on every `git` call; flags dirty files even under `assume-unchanged` or `skip-worktree`; refuses detached/unchecked-out `--ref` unless `--historical` is passed.

### 3. Compose Cross-Tool `thulite-evidence-v1` Claims (`[[evidence_claim]]`)
```toml
[[evidence_claim]]
name = "constant-time"
path = "dist/toolmark.evidence.json"
tool = "toolmark"
require_outcome = "pass"
require_complete = true
```
`--checks` may be omitted when a policy gates solely on `[[evidence_claim]]` entries.

### 4. Verify a C2SP SSH-Signed Note Offline (`verify-note`)
```sh
stillgreen verify-note \
  --note release.note \
  --allowed-signers allowed_signers \
  --key-name "release.example.com/ci" \
  --head "$HEAD_SHA" \
  --evidence release.evidence.json
```

## Exit Codes & Non-Claims

| Exit | Meaning |
|---|---|
| `0` | `GREEN` — all required checks and evidence claims satisfied (or `verify-note` verified) |
| `1` | `NOT_GREEN` — stale SHA, skipped check, identity conflict, incomplete snapshot, claim drift, or signature refusal |
| `2` | Configuration, parse, or I/O error |

- Verifies only the snapshots and local receipt files supplied; it never calls forge APIs over the network itself.
- A fresh workflow run on the same commit does not clear an earlier failed run of a different workflow/run identity (`IDENTITY_CONFLICT`).
