---
name: bitlatch
description: >-
  Use this skill when integrating or operating bitlatch, a pure-Rust no_std,
  forbid(unsafe_code), zero-dependency bounded DEFLATE/zlib/gzip decoder with
  cross-process resumable checkpoints and seekable .gz sidecar indexes.
---

# bitlatch — Bounded `no_std` Resumable DEFLATE / zlib / gzip Decoder

`bitlatch` is a pure-Rust, `#![no_std]` + `alloc`, `#![forbid(unsafe_code)]`, zero-dependency decoder for DEFLATE (RFC 1951), zlib (RFC 1950), and gzip (RFC 1952) streams. Every API call enforces caller-supplied memory, ratio, and output caps with no hidden defaults, supports validated cross-process versioned checkpoints (`RestorationPlan`), and builds seekable `.bidx` sidecar indexes for O(1) random-access range reads inside large `.gz` files.

## Add as a Rust Dependency

```sh
cargo add bitlatch
```

```rust
use bitlatch::{decode, Format, Limits};

let limits = Limits {
    max_output: 16 * 1024 * 1024,
    max_ratio: 1032,
    ..Limits::default()
};
let plain = decode(Format::Gzip, &compressed_bytes, limits)?;
```

## Core CLI Example Workflows (`examples/bitlatch_cli.rs`)

```sh
# 1. Build a seekable sidecar checkpoint index over a .gz archive:
cargo run --release --example bitlatch_cli -- \
  index archive.log.gz archive.bidx --interval 262144 \
  --evidence bitlatch-index.evidence.json

# 2. Random-access range read without decompressing from byte 0:
cargo run --release --example bitlatch_cli -- \
  cat archive.log.gz --index archive.bidx --range 16000000:4096 \
  --evidence bitlatch-cat.evidence.json

# 3. Inspect a 33,245-byte v1 checkpoint frame at bit granularity:
cargo run --release --example bitlatch_cli -- \
  inspect stage1.frame --evidence bitlatch-inspect.evidence.json

# 4. Resume a durable output file from a validated checkpoint:
cargo run --release --example bitlatch_cli -- \
  resume archive.log.gz --checkpoint stage1.frame --out restored.bin \
  --evidence bitlatch-resume.evidence.json
```

## Safety & Verification Invariants

- **Validate before touching output:** `RestorationPlan` verifies `SourceId` (FIPS-180-4 SHA-256 of source bytes), durable prefix length, prefix checksum, frame integrity, and bounds *before* truncating or appending to any output file.
- **No decompression bombs:** `build_gzip` enforces cumulative expansion ratios and `max_index_bytes`; `from_bytes` validates exact remaining lengths and uses `try_reserve_exact`; `read_range` requires an explicit `expected_source: SourceId` and cumulative `max_output` cap.
- **RFC 1951 strictness:** rejects reserved distance codes `30` and `31` cleanly; verify compatibility notes if ingesting non-compliant streams.
- **Browser WASM explorer:** `examples/wasm-explorer/` compiles to a `185 KiB` `#![forbid(unsafe_code)]` WASI module for interactive bit-level checkpoint inspection.
