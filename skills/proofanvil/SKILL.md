---
name: proofanvil
description: >-
  Use this skill when auditing Verus formal proofs in Rust for trust anchors
  (admit, assume, external_body, axiom fn), cross-checking against Verus
  --no-cheating, tracing transitive theorem assumptions, or running solver-aware
  mutation testing with proofanvil.
---

# proofanvil — Verus Trust-Anchor Auditor & Proof-Adequacy Engine

`proofanvil` is a zero-dependency, `#![forbid(unsafe_code)]` Rust CLI that audits Verus proof codebases for sound proof adequacy: catching lexical/macro/alias/cfg trust-anchor bypasses, binding approved exemptions to complete item fingerprints, computing transitive theorem-to-assumption slices, and running solver-aware mutation testing with HTML coverage heatmaps.

## Install

```sh
cargo install proofanvil
```

## Core Workflows

### 1. Audit Verus Sources & Cross-Check with `--no-cheating`
```sh
proofanvil audit src/lib.rs --require-clean \
  --cross-check-verus --verus /path/to/verus \
  --features "prod" \
  --evidence proofanvil-audit.evidence.json
```
- Catches `admit()`, `assume()`, `assume_specification`, `axiom fn`, `external_body`, `#[verus_verify(...)]`, turbofish/raw-ident/NFC aliases, `\u{...}` escapes, unresolved `mod`/`include!`, and macro-expanded holes (never claiming `complete: true` when unexpanded macros are present).
- Approved baselines hash the **full balanced item** (attributes, signature, `requires`/`ensures`, `where` bounds, and body) so moving an exemption from `read_clock` to `check_signature` invalidates the approval.
- Always pass `--cfg` / `--features` matching your build so `#[cfg(...)]`-gated code is covered by both static audit and `--cross-check-verus`.

### 2. Transitive "What You Must Believe" Theorem Slices
```sh
proofanvil trust-report src/lib.rs --for verify_signature \
  --evidence trust-slice.evidence.json
```
Traces imports, contracts, and cycles to list every trust anchor a named theorem transitively depends on.

### 3. Solver-Aware Mutation Testing & HTML Adequacy Heatmap
```sh
proofanvil mutate --manifest proofanvil.toml \
  --auto-spec-mutants \
  --verus /path/to/verus \
  --html mutate-heatmap.html \
  --evidence mutate.evidence.json
```
- Strictly distinguishes `KILLED_REFUTED` from `SOLVER_GAVE_UP` (rlimit/timeout), `KILLED_COMPILE` (positive compile diagnostics required), and `INFRA_ERROR` (`SIGKILL`/crash never counts as a kill!).
- Reports skipped specification clauses explicitly and binds fleet caches to exact Git state, toolchain version, and external artifacts (`--extern`/`--import`).

## Exit Codes & Non-Claims

| Exit | Meaning |
|---|---|
| `0` | Clean audit / all approved baseline items matched / all mutants killed as expected |
| `1` | Policy or adequacy failure (undeclared trust anchor, stale baseline, surviving mutant, vacuous proof) |
| `2` | Inspection error (empty scope, missing Verus binary, infra crash, malformed manifest, unresolved `mod`) |

- Static scanning cannot expand arbitrary Rust macros; pair `audit` with `--cross-check-verus` and pass exact build `--cfg`/`--features`.
