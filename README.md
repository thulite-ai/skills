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

### Grok Build
```sh
/add-plugin thulite-ai/skills
```

### Portable Skills CLI (`npx skills`)
```sh
npx skills add thulite-ai/skills
```

## Included Skills (6)

| Skill | Tool / Scope | What It Teaches Your Agent |
|---|---|---|
| [`redeye`](skills/redeye/SKILL.md) | `redeye` `v0.3.0` | Local MCP proxy, Claude Code/Codex/Grok Build hooks, `xray --causal`, kit verification, BLAKE3 audit verification |
| [`slipstone`](skills/slipstone/SKILL.md) | `slipstone` `v0.11.0` | Zero-dep Rust CUDA & Metal 4 inference (`doctor`, `repack`, `serve`, `run`, `bench`, `check`) |
| [`scopedrift`](skills/scopedrift/SKILL.md) | `scopedrift` `v0.2.0` | MCP 2026-07-28 & A2A Agent Card diff, isolated widening witnesses, stdio/HTTP `probe`, `check-attenuation`, `audit-fleet`, SSH lockfiles |
| [`toolmark`](skills/toolmark/SKILL.md) | `toolmark` `v0.3.1` | Pre-LTO `asm` & post-LTO `linked` constant-time audits (x86-64/AArch64/RV64), `fixed_addresses`, symbol & call closure, wipe maps |
| [`subreap`](skills/subreap/SKILL.md) | `subreap` `v0.2.0` | Linux `PR_SET_CHILD_SUBREAPER` + delegated cgroup v2 orphan catching, `demo`, resource forensics, pipe/`flock`/FIFO deadlock autopsy |
| [`skiptrace`](skills/skiptrace/SKILL.md) | `skiptrace` `v0.2.0` | Strace-backed GitHub Actions & `dorny/paths-filter` auditing, `ENOENT` ghosts, blind-spot matrices, offline HTML reports |

## Repository Layout

```text
.
├── plugin.json                        # Antigravity / portable root manifest
├── .agents/plugins/marketplace.json   # Agent Plugins marketplace catalog (Codex)
├── .claude-plugin/
│   ├── marketplace.json               # Claude Code marketplace catalog
│   └── plugin.json                    # Claude Code plugin manifest
├── .codex-plugin/plugin.json          # Codex plugin manifest
├── .cursor-plugin/plugin.json         # Grok Build plugin manifest
├── skills/<name>/SKILL.md             # Progressive-disclosure Agent Skills
└── scripts/
    ├── validate.py                    # Strict JSON, frontmatter, link & parity validator
    └── leak-scan.sh                   # Offline secret & path hygiene scan
```

## Validate Locally

```sh
python3 scripts/validate.py
python3 scripts/test_catalog.py
sh scripts/leak-scan.sh
```

## License

Dual-licensed under [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE), at your option.

Keep `releases.json` in sync with each public release. Kit and binary versions are independent. Run `python3 scripts/validate.py --live` to compare with GitHub, or add `--profile path/to/profile/README.md` to check the organization table. The default check remains offline.
