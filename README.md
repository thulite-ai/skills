# Thulite OSS Agent Skills (`thulite-skills`)

Portable Agent Skills and multi-harness plugin manifests for [Thulite Technologies](https://thulite.ca) zero-dependency Rust security, verification, deterministic CI, and local AI tools.

## Install in One Command

### Antigravity
```sh
agy plugin install https://github.com/thulite-ai/skills
```

### Claude Code
```sh
/plugin marketplace add thulite-ai/skills
/plugin install thulite-skills@thulite-skills
```

### OpenAI Codex
```sh
codex plugin marketplace add https://github.com/thulite-ai/skills
codex plugin add thulite-skills@thulite-skills
```

### Cursor
```sh
/add-plugin thulite-ai/skills
```

### Portable Skills CLI (`npx skills`)
```sh
npx skills add thulite-ai/skills
```

## Included Skills (14)

| Skill | Tool / Scope | What It Teaches Your Agent |
|---|---|---|
| [`redeye`](skills/redeye/SKILL.md) | `redeye` `v0.2.1` | Local MCP proxy, Claude Code/Codex/Cursor hooks, `xray --causal`, kit verification, BLAKE3 audit verification |
| [`slipstone`](skills/slipstone/SKILL.md) | `slipstone` `v0.5.0` | Zero-dep Rust CUDA & Metal 4 inference (`doctor`, `repack`, `serve`, `run`, `bench`, `check`) |
| [`scopedrift`](skills/scopedrift/SKILL.md) | `scopedrift` `v0.1.0` | MCP 2026-07-28 schema diff, allow-list widening witnesses, stdio/HTTP `probe`, `audit-fleet`, SSH lockfiles |
| [`toolmark`](skills/toolmark/SKILL.md) | `toolmark` `v0.2.0` | Pre-LTO `asm` & post-LTO `linked` constant-time crypto audits (x86-64/AArch64/RV64), `fixed_addresses`, wipe maps |
| [`subreap`](skills/subreap/SKILL.md) | `subreap` `v0.1.0` | Linux `PR_SET_CHILD_SUBREAPER` + delegated cgroup v2 orphan catching, resource forensics, deadlock autopsy |
| [`skiptrace`](skills/skiptrace/SKILL.md) | `skiptrace` `v0.1.0` | Strace-backed GitHub Actions & `dorny/paths-filter` auditing, `ENOENT` ghosts, blind-spot matrices |
| [`voicelathe`](skills/voicelathe/SKILL.md) | `voicelathe` `v0.1.0` | Deterministic `no_std` offline TTS, `--strict` zero-silent-drop mode, cross-target PCM16 SHA-256 & WASM demo |
| [`proofanvil`](skills/proofanvil/SKILL.md) | `proofanvil` `v0.1.0` | Verus trust-anchor auditing (`--cross-check-verus`), transitive `trust-report --for`, solver-aware mutation testing |
| [`stillgreen`](skills/stillgreen/SKILL.md) | `stillgreen` `v0.1.0` | CI truth reconciler, hardened `git-verify`, `[[evidence_claim]]` bus composition, C2SP SSH-signed notes |
| [`rederive`](skills/rederive/SKILL.md) | `rederive` `v0.1.0` | Offline `REDR1` capsule verification, static `rvm-v1` taint analysis, strict Ed25519 witnesses, HTML steppers |
| [`bitlatch`](skills/bitlatch/SKILL.md) | `bitlatch` `v0.1.0` | Bounded `no_std` DEFLATE/zlib/gzip decoding, validated cross-process checkpoints, seekable `.gz` sidecar indexes |
| [`inkbound`](skills/inkbound/SKILL.md) | `inkbound` `v0.1.0` | Bounded `no_std` PDF extraction, RC4/AES-CBC/AES-256-GCM (`/AESV4`, R7), tagged reading order, hidden-text X-ray |
| [`faultwire`](skills/faultwire/SKILL.md) | `faultwire` `v0.1.0` | Deterministic raw IPv4/IPv6 fault simulation, packet-aligned shrinking, RFC 1624 ECN CE, HTML timelines, `pcapng` |
| [`thulite-evidence`](skills/thulite-evidence/SKILL.md) | `thulite-evidence-v1` | Validating and composing canonical 11-key receipts across all tools into one C2SP SSH-signed `stillgreen` verdict |

## Repository Layout

```text
.
├── plugin.json                        # Antigravity / portable root manifest
├── .agents/plugins/marketplace.json   # Agent Plugins marketplace catalog (Codex)
├── .claude-plugin/
│   ├── marketplace.json               # Claude Code marketplace catalog
│   └── plugin.json                    # Claude Code plugin manifest
├── .codex-plugin/plugin.json          # Codex plugin manifest
├── .cursor-plugin/plugin.json         # Cursor plugin manifest
├── skills/<name>/SKILL.md             # Progressive-disclosure Agent Skills
└── scripts/
    ├── validate.py                    # Strict JSON, frontmatter, link & parity validator
    └── leak-scan.sh                   # Offline secret & path hygiene scan
```

## Validate Locally

```sh
python3 scripts/validate.py
sh scripts/leak-scan.sh
```

## License

Dual-licensed under [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE), at your option.
