---
name: redeye
description: >-
  Use this skill when setting up, operating, or auditing Redeye (v0.3.0),
  Thulite's local zero-dependency Rust firewall for MCP servers, coding-agent
  hooks (Claude Code, Codex CLI, Grok Build), and CLI pipes.
---

# Redeye — Local Zero-Trust MCP & Agent Firewall

Redeye screens untrusted content and outgoing tool calls locally before an AI coding agent acts on them, combining `DecodeV5`/`DecodeV6` de-obfuscation, OpenAPPA v2 information-flow policy, `OutboundDlpV1` egress secret blocking, a persistent agent memory-poisoning shield, Apache-2.0 Q8 prompt-injection encoders (`redeye-e-150m-0.3` and `redeye-e-25m-0.3`), and BLAKE3 hash-chained `redeye-audit-v3` logs.

## Install & Verify a Model Kit

```sh
# From source (zero external crates, offline):
git clone --branch v0.3.0 https://github.com/thulite-ai/redeye && cd redeye
cargo install --path crates/cli --locked --offline

# Print explicit hf/curl download commands (Redeye never downloads silently):
redeye kit fetch 150m    # deep tier (~229 MiB)
redeye kit fetch 25m     # fast cascade tier (~63 MiB)

# Verify kit SHA256SUMS offline before use:
redeye kit verify ~/.local/share/redeye/kits/redeye-e-150m-0.3
```

## Core Workflows

### 1. Scan & X-Ray Untrusted Inputs
```sh
# Deterministic pre-pass without weights (reports PRE-PASS ONLY, never CLEAN):
redeye scan --no-model examples/invoice.eml

# Full classifier scan with verifiable zero-text receipt:
redeye scan examples/invoice.eml --task "Summarize this invoice" \
  --fail-on-flag --receipt scan.receipt.json
redeye receipt verify scan.receipt.json \
  --kit ~/.local/share/redeye/kits/redeye-e-150m-0.3 \
  --input examples/invoice.eml --task "Summarize this invoice" --json

# Highlight exact raw and decoded spans (with optional counterfactual check):
redeye xray examples/invoice.eml --task "Summarize this invoice" --causal
```

### 2. Wrap Any Stdio or Streamable HTTP MCP Server
```sh
# Stdio MCP proxy (start in watch mode, move to enforce after reviewing policy):
redeye mcp-proxy --name github --mode watch \
  --audit /tmp/redeye-github.jsonl -- github-mcp-server stdio

# Enforce mode with surgical redaction and active intent checking:
redeye mcp-proxy --name github --mode enforce --redact-spans \
  --verify-intent --task "Triage open bug issues" \
  --audit /tmp/redeye-github.jsonl -- github-mcp-server stdio

# Loopback Streamable HTTP MCP proxy:
redeye mcp-proxy --transport http --listen 127.0.0.1:8931 \
  --upstream http://127.0.0.1:8930/mcp --name github \
  --mode enforce --audit /tmp/redeye-http.jsonl
```

### 3. Install Coding-Agent Hooks & Inspect Flow / Audits
```sh
redeye hook claude-code install --mode watch                          # prints snippet only
redeye hook codex install --mode enforce --write ~/.codex/hooks.json
redeye hook cursor install --mode enforce --write ~/.cursor/hooks.json

# Explain why a session blocked or held a call:
redeye explain-flow --audit "$REDEYE_HOME/audit/claude-code.jsonl"

# Verify tamper-evident BLAKE3 audit chain against an out-of-band tip:
redeye audit verify --expected-tip-file /path/to/expected.tip /tmp/redeye-github.jsonl
```

## Guardrails & Limits

- `--no-model` runs `DecodeV5` + policy only and never claims `CLEAN`.
- `--mode enforce` is fail-closed and denies tools without a contract in your policy; inspect contracts with `redeye policy explain`.
- Claude Code and Grok Build post-tool hooks cannot replace tool output in place; wrap untrusted MCP servers with `redeye mcp-proxy --mode enforce` for pre-model withholding.
- Audit logs require `--audit PATH` (created/tightened to `0600`) and store zero raw tool text by default (`redeye-audit-v2` / `--audit-schema v3`).
