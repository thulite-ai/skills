---
name: toolmark
description: >-
  Use this skill when verifying constant-time cryptography functions in
  compiler-emitted assembly or final linked binaries (x86-64, AArch64, RV64)
  for divisions, branches, secret-indexed loads, hardware timing profiles, or
  byte-level buffer wipes using toolmark.
---

# toolmark — Static & Post-LTO Constant-Time Binary Verifier

`toolmark` (`v0.3.1`) is a zero-dependency, `#![forbid(unsafe_code)]` Rust CLI and `cargo-toolmark` subcommand that checks named cryptographic functions in **both** compiler assembly (`asm`) and final linked artifacts (`linked`) from one `toolmark.toml` policy, plus artifact-wide binary symbol closure (`--forbid-symbol` / `--require-symbol`) across ELF, Mach-O, PE, archives, and WASM.

## Install & Zero-LLVM Demo

```sh
cargo binstall toolmark   # or download a verified SHA256SUMS tarball from Releases
cargo install toolmark
toolmark demo --explain-wipe --html demo.html --evidence demo.evidence.json
```

## Policy Example (`toolmark.toml`)

```toml
version = 1

[[symbol]]
name = "poly1305_finish"
forbid_division = true
forbid_branches = true
forbid_vt_compare = true
fixed_addresses = true
require_wipe = true
min_wipe_bytes = 32
required_zero_ranges = ["0..32"]
timing_profile = "arm-dit"    # or "intel-doit" or "riscv-zkt"
follow_calls = true           # transitively audit direct callees
```

Use `[artifact]` (`forbid_symbols = ["memcmp", "*aes*"]`, `require_symbols = [...]`) or CLI flags `--forbid-symbol` / `--require-symbol` to assert compiled binary symbol closure without needing a `[[symbol]]` table.

## Core Workflows

### 1. Pre-LTO Compiler Assembly Inspection (`asm` / `check`)
```sh
cargo rustc --release -- --emit=asm -C codegen-units=1
toolmark asm --policy toolmark.toml --target x86_64-unknown-linux-gnu \
  --explain-wipe --html cfg.html --evidence asm.evidence.json \
  target/release/deps/*.s
```

### 2. Post-LTO Linked Artifact Inspection (`linked`)
```sh
toolmark linked --policy toolmark.toml --source-lines \
  --explain-wipe --sarif toolmark.sarif --html cfg.html \
  --evidence linked.evidence.json target/release/my-crypto-bin
```

### 3. Diff Compiler or LLVM Upgrades (`compare`)
```sh
toolmark compare old-report.json new-report.json --evidence compare.evidence.json
```
Detects newly failing symbols, instruction deltas, wipe-byte regressions, and newly inlined/omitted symbols across compiler upgrades.

## Exit Codes & Non-Claims

| Exit | Meaning |
|---|---|
| `0` | All configured rules passed on every inspected symbol |
| `1` | Rule failure (division, branch, non-fixed memory access, timing opcode, missing/clobbered wipe bytes) |
| `2` | Inspection error (missing/stripped symbol, unrecognized prefix/opcode, bad policy, missing `llvm-objdump`) |

- `asm` mode is a **pre-LTO** claim only; always run `linked` mode on the final executable or shared library to catch LTO inlining and dead-store elimination.
- Hardware timing profiles (`arm-dit-v1`, `intel-doit-v1`, `riscv-zkt-v2`) check static instruction allowlist membership only; they do not prove CPU mode bits (`PSTATE.DIT`, `IA32_UARCH_MISC_CTL.DOITM`) are active at runtime or prove absence of microarchitectural side channels.
- Under `riscv-zkt-v2`, loads, stores, and control flow fall outside the normative RISC-V Zkt DIEL table; pair with `fixed_addresses` and `forbid_branches`.
