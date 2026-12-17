---
name: inkbound
description: >-
  Use this skill when extracting text or metadata from untrusted or encrypted
  PDFs (RC4, AES-128, AES-256-CBC, PDF 2.0 AES-256-GCM /AESV4), selecting
  tagged reading order, or scanning PDFs for hidden prompt-injection text using
  inkbound.
---

# inkbound — Bounded `no_std` PDF Extractor, AES-256-GCM & Hidden-Text X-Ray

`inkbound` is a pure-Rust, `#![no_std]` + `alloc`, `#![forbid(unsafe_code)]` PDF text and metadata extractor whose sole dependency is `bitlatch` (zero third-party crates). It enforces hard resource caps (input/output bytes, pages, nesting depth, reference hops, objects, inflate ratio, heap), decrypts standard security handler revisions **R2–R7** (including PDF 2.0 ISO/TS 32003 **AES-256-GCM `/AESV4`**), supports `/StructTreeRoot` + `/ActualText` tagged reading order, and scans for hidden prompt-injection text (`xray`).

## Install

```sh
cargo install inkbound
```

## Core Workflows

### 1. Bounded Text Extraction (`extract`)
```sh
# Strict fail-closed extraction with canonical thulite-evidence-v1 receipt:
inkbound extract --strict --evidence document.pdf > inkbound.evidence.json

# Tagged reading order (uses /StructTreeRoot & /ActualText when complete, else falls back to geometric):
inkbound extract --reading-order tagged document.pdf

# Encrypted PDF (R2–R7, including AES-256-GCM /AESV4):
inkbound extract --password "secret" encrypted.pdf
```
- `--strict` refuses any document with refused pages, unreadable/unmapped glyphs, recovered Flate streams, or dropped duplicate operand keys.

### 2. Hidden-Text Prompt-Injection X-Ray (`xray`)
```sh
inkbound xray document.pdf --evidence > xray.evidence.json
```
Flags mode-3 invisible text, tiny/sub-1pt text, near-white text (evaluating both fill and stroke according to rendering mode), and off-page text. Withholds `no_hidden_text_signals` whenever any page was refused, text was lost, or mode-3 glyphs appeared.

### 3. Document Inspection (`inspect`)
```sh
inkbound inspect document.pdf --json
inkbound inspect document.pdf --evidence > inspect.evidence.json
```

## Exit Codes & Non-Claims

| Exit | Meaning |
|---|---|
| `0` | Success within all stated limits (and sound under `--strict`) |
| `1` | Document refused (`PasswordRequired`, `EncryptionIntegrity`, limit exceeded, or `--strict` health failure; no receipt written on refusal) |
| `2` | Usage or I/O error |

- Does not run OCR or render raster images; scans text operators and structure trees only.
- PDF 2.0 ISO/TS 32004 MAC extensions are documented as unsupported/future work; any 1-bit flip in an `/AESV4` GCM string or stream refuses the whole document with `EncryptionIntegrity`.
- Browser WASM X-Ray: `examples/wasm-xray/` compiles to a `664 KiB` `#![forbid(unsafe_code)]` WASI module for client-side PDF inspection with zero uploads.
