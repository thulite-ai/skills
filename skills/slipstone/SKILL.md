---
name: slipstone
description: >-
  Use this skill when building, repacking checkpoints, serving OpenAI-style
  local GPU endpoints, or benchmarking Slipstone (v0.11.0), Thulite's
  zero-dependency Rust inference engine for NVIDIA CUDA and Apple Metal 4.
---

# Slipstone — Zero-Dependency Rust GPU Inference Engine

Slipstone runs open local models on NVIDIA CUDA (compute capability >= 8.0) and Apple Silicon Metal 4 with zero `crates.io` dependencies, zero C/C++/CUDA-C build scripts, and hand-written PTX / Metal Shading Language kernels compiled by the GPU driver at load time.

## Supported Models

- **Ternary-Bonsai-2.5-27B** (Prism ML) — NVIDIA CUDA and Apple Metal 4 (GGUF)
- **Loyal 6GB** and **Nanbeige4.3-3B** — CUDA and Metal 4 (GGUF)
- **EmbeddingGemma-2** — CUDA, Metal or CPU for embeddings
- **Inkling 2 Mini** (Thinking Machines) — Apple Metal 4 and NVIDIA CUDA (repacked checkpoint directory)

## Build & Check Hardware

Install the Hugging Face CLI for the optional `hf download` commands. Check [model sizes and hardware requirements](https://github.com/thulite-ai/slipstone/blob/v0.11.0/docs/hardware.md) before downloading.

```sh
git clone --branch v0.11.0 https://github.com/thulite-ai/slipstone && cd slipstone
cargo build --release --locked --offline

# Verify GPU driver, VRAM, and live kernel compilation:
./target/release/slipstone doctor
```

## Core Workflows

### 1. Serve Bonsai on NVIDIA CUDA
```sh
hf download prism-ml/Ternary-Bonsai-2.5-27B-GGUF \
  Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf --local-dir models
./target/release/slipstone serve --model models/Ternary-Bonsai-2.5-27B-PTQ1_0-mtp.gguf
```

### 2. Repack & Serve Inkling 2 Mini (CUDA or Metal 4)
```sh
hf download thinkingmachines/Inkling-2-Mini --local-dir models/inkling-hf
./target/release/slipstone repack --hf models/inkling-hf --out models/inkling
# Measured on a 16 GB CUDA GPU. Reduce context for less free memory.
./target/release/slipstone serve --model models/inkling --ctx-size 196608

# Optional lossless speculative drafting (identical greedy tokens):
# CUDA:  --draft-gguf <dspark.gguf>
# Metal: --dflash2-dir <dir>
```

### 3. Single Prompt, Benchmarks & End-to-End Verification
```sh
./target/release/slipstone run --model <path> --prompt "Write a bounded Rust parser."
./target/release/slipstone bench --model <path> --out bench.json
./target/release/slipstone check --model models/inkling
```

## API & Security Behavior

- Endpoints: `GET /health`, `GET /v1/models`, `POST /v1/chat/completions` (`tools`, `response_format` with `json_schema` grammar decoding, `reasoning_effort`, streaming), and `POST /v1/responses` (requires `stream: true` and `store: false`).
- Listens on `127.0.0.1` by default. Off-loopback `--allow-remote` refuses to start unless `--api-key` or non-empty `SLIPSTONE_API_KEY` is provided; always place TLS in front of remote bindings.
- Unsupported or overridden sampling parameters (`temperature`, `top_p`, `seed`, `stop`) are transparently surfaced in the `X-Slipstone-Ignored` response header.
- One generation runs at a time. The FIFO queue defaults to eight waiting requests and a 60-second timeout. Use `--max-queue 0` to disable waiting.
