---
name: rederive
description: >-
  Use this skill when sealing, inspecting, or offline-verifying portable REDR1
  execution capsules with gas-metered rvm-v1 re-derivation, strict RFC 8032
  Ed25519 witnesses, static taint noninterference proofs, or HTML autopsies
  using rederive.
---

# rederive — Offline REDR1 Capsule Verifier & Taint Analyzer

`rederive` is a pure-Rust, `#![no_std]` + `alloc`, `#![forbid(unsafe_code)]`, zero-dependency verifier for portable `REDR1` execution capsules. It keeps computation parity (`RE_DERIVED`) strictly separate from cryptographic witness provenance (`WITNESSED`), runs sound static taint/noninterference analysis over `rvm-v1` bytecode, supports salted private-input commitments with selective reveal, and generates standalone HTML divergence/taint steppers and canonical `thulite-evidence-v1` receipts.

## Install

```sh
cargo install rederive
```

## Core Workflows

### 1. Seal a Deterministic Capsule (`seal`)
```sh
rederive seal --out capsule.redr \
  --mode rederive \
  --program eval_gate.asm \
  --input public.bin \
  --private secret.bin \
  --commit-private \
  --max-fuel 100000
```
- `--commit-private` stores only a salted SHA-256 commitment instead of cleartext private bytes (avoiding accidental secret bundling; cleartext bundles always print an explicit warning).

### 2. Cold-Check Offline (`verify`) with HTML Stepper & Evidence Receipt
```sh
rederive verify capsule.redr \
  --require rederived \
  --expect-program "$PROGRAM_SHA256" \
  --autopsy \
  --html report.html \
  --evidence rederive.evidence.json
```
- Policy modes: `--require rederived` (default), `witnessed` (requires `--trust-key <hex>`), `both`, or `claimed`.
- Output claims (`private_byte_independent_output`) require **both** static noninterference proof **and** live `RE_DERIVED` execution parity — never claimed on `WITNESSED`-only or `DIVERGED` capsules.
- Strict RFC 8032 Ed25519 rejects `S >= L`, non-canonical encodings, and all small-order torsion points.

### 3. Inspect Without Executing (`inspect`)
```sh
rederive inspect capsule.redr --json
```
Reads manifest, digests, and commitment headers without executing any VM instructions.

## Exit Codes & Non-Claims

| Exit | Meaning |
|---|---|
| `0` | Capsule met the requested `--require` policy |
| `1` | Policy not met (`DIVERGED`, `REJECTED`, untrusted witness, or `UNKNOWN` under strict requirement) |
| `2` | Usage or I/O error |

- Verifier fuel exhaustion and unknown future capsule versions grade `UNKNOWN` (`complete: false`), never silently passing or misreporting as `REJECTED`.
- Signature-only `WITNESSED` passes emit `complete: false` because the program was not executed; `stillgreen` claims expecting signature-only passes should set `require_complete = false`.
- Interactive browser courtroom: `sh scripts/build-courtroom.sh` compiles the `192 KiB` `#![forbid(unsafe_code)]` WASM courtroom (`examples/wasm-courtroom/`).
