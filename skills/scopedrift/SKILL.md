---
name: scopedrift
description: >-
  Use this skill when auditing MCP tools/list schemas, OpenAI/Anthropic tool
  catalogs, or capability manifests for rug pulls, schema widenings, homoglyph
  prompt injections, or client equivocation using scopedrift.
---

# scopedrift — MCP Schema Diff, Widening Witnesses & Rug-Pull Verifier

`scopedrift` is a zero-dependency, `#![forbid(unsafe_code)]` Rust CLI that diffs AI-agent tool catalogs (MCP 2026-07-28, OpenAI, Anthropic, TOML manifests), synthesizes self-verified JSON Schema widening witnesses (including acyclic local `#/$defs/...`), probes live stdio and Streamable HTTP MCP servers for client equivocation, verifies OpenSSH-signed lockfiles, and emits canonical 11-key `thulite-evidence-v1` receipts.

## Install

```sh
cargo install scopedrift
```

## Core Workflows

### 1. Diff Two Tool Catalogs with Verified Widening Witnesses
```sh
scopedrift diff before.json after.json --explain \
  --fail-on widening \
  --sarif scopedrift.sarif \
  --evidence scopedrift.evidence.json
```
- `witness (verified)` means the concrete JSON object was independently validated as rejected by `before` and accepted by `after` using an explicit keyword allow-list. Any unmodeled JSON Schema keyword (`dependencies`, `prefixItems`, etc.) yields `witness (undecided)`.
- Detects invisible Unicode TAG-block payloads (`U+E0001..U+E007F`), bidi controls, and Cyrillic/Greek/fullwidth/combining confusables across `description`, `default`, `enum`, `examples`, `const`, and property names.

### 2. Pin & Verify Lockfiles (with Optional OpenSSH Signatures)
```sh
scopedrift lock tools.json --out tools.lock.toml \
  --sign-key ~/.ssh/id_ed25519 --sig tools.lock.toml.sig

scopedrift verify tools.json --lock tools.lock.toml \
  --sig tools.lock.toml.sig --allowed-signers allowed_signers \
  --evidence verify.evidence.json
```

### 3. Diff Across Git Revisions (Reading Waivers from Base Only)
```sh
scopedrift git --base origin/main --head HEAD --path mcp/tools.json \
  --waivers-from-base waivers.toml --explain --evidence git.evidence.json
```

### 4. Probe Live Stdio or Streamable HTTP MCP Servers
```sh
# Live stdio server with timeout & multi-client equivocation check:
scopedrift probe --timeout-ms 5000 --as claude-code --as codex \
  --evidence probe.evidence.json -- my-mcp-server

# Live plaintext Streamable HTTP MCP server (JSON + SSE):
scopedrift probe --url http://127.0.0.1:8930/mcp --timeout-ms 5000 \
  --evidence probe-http.evidence.json

# Cross-server fleet shadowing, confusable-name, and read+egress analysis:
scopedrift audit-fleet server-a.json server-b.json --evidence fleet.evidence.json
```

## Exit Codes & Non-Claims

| Exit | Meaning |
|---|---|
| `0` | Pass — no unwaived findings at or above `--fail-on` |
| `1` | Policy failure — unwaived widening, injection cue, or lockfile drift |
| `2` | Inspection error — malformed JSON, duplicate keys, unpaginated `nextCursor`, timeout, or invalid config |

- `scopedrift` inspects declared tool schemas and metadata, never server runtime source code.
- Live probing can be fingerprinted by a hostile server via timing, environment, `initialize` capabilities/key order, or unanswered server callbacks (`roots/list`).
- `--url` supports plaintext `http://` only (no bundled TLS client).
