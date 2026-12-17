---
name: voicelathe
description: >-
  Use this skill when synthesizing deterministic offline speech, verifying
  cross-target PCM16 SHA-256 parity across std/no_std/WASM, auditing unspoken
  tokens with --strict, or building the safe-Rust browser AudioWorklet demo
  using voicelathe.
---

# voicelathe — Deterministic `no_std` Offline TTS & Safe-Rust WASM Demo

`voicelathe` is a pure-Rust, `#![no_std]` + `alloc`, `#![forbid(unsafe_code)]`, zero-dependency deterministic offline text-to-speech engine wire-compatible with Darian v1 `.bin` voices and `.lex` lexicons. Identical inputs produce the **exact same 16-bit PCM SHA-256** across `std`, `no_std`, Node `wasm32-wasip1`, and browser WebAssembly.

## Install & Verify Determinism

```sh
cargo install voicelathe

# Verify built-in golden PCM16 SHA-256 (df7e9e24638fbfd530b1fcb34f35c62f08a77637b1a3244de11f67697c31eccd):
voicelathe golden
```

## Core Workflows

### 1. Speak Text with Zero Silent Drops & Canonical Receipt
```sh
# Developer mode reads SHAs, semver, paths, currencies ($1.7M, EUR, GBP), and code operators (!=, <=, -->):
voicelathe speak --mode dev --strict \
  --out release.wav \
  --receipt voicelathe.evidence.json \
  -- "Release v0.2.1 passed all 86 checks."
```
- `--strict` refuses any input containing characters or spans that cannot be spoken (writing a `fail` receipt and producing no audio).
- Plain synthesis without `--strict` or a golden match emits `outcome: "info"`; `--strict` or a verified golden match emits `outcome: "pass"`.

### 2. Inspect Normalization & Sample-Accurate Marks
```sh
# See exactly how every token is normalized and flag any unspoken ranges:
voicelathe explain --mode dev -- "if !(ready) return $1.7M"

# Emit sample-accurate word/token boundaries alongside WAV:
voicelathe speak --mode dev --marks marks.json --out out.wav -- "Hello world."
```

### 3. Build & Test the Safe-Rust Browser WASM Demo (`examples/wasm-demo/`)
```sh
sh scripts/build-demo.sh       # builds 425 KiB forbid(unsafe_code) wasm32-wasip1 module
sh scripts/check-determinism.sh # verifies identical golden SHA-256 across std, no_std, Node WASM
sh scripts/test-demo.sh        # runs 15 Node tests + headless Chromium online & Airplane Mode checks
```

## Honest Scope & Non-Claims

- Cross-target bit-identity holds across `voicelathe`'s own `std`, `no_std`, and `wasm32` builds on pre-playback PCM16 samples; browser resampling and audio hardware occur after hashing.
- Against upstream C++ Darian v1, 35 of 36 benchmark inputs match sample length at `61.7–79.1 dB` SNR (close, not bit-identical to upstream C++).
- Source recordings behind the bundled upstream Darian v1 voice were not disclosed by upstream; see `THIRD_PARTY_NOTICES.md`.
