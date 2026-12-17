---
name: thulite-evidence
description: >-
  Use this skill when generating, validating, or composing canonical 11-key
  thulite-evidence-v1 JSON receipts across Thulite OSS tools and sealing a
  combined release verdict into a C2SP SSH-signed note via stillgreen.
---

# thulite-evidence — Cross-Tool `thulite-evidence-v1` Receipt Composition

All 11 standalone Thulite OSS crates emit the **exact same 11-key JSON receipt envelope** (`"schema": "thulite-evidence-v1"`) with **zero shared crate dependency**. Any receipt from any Thulite tool can be checked with one `jq` query and composed offline inside `stillgreen` into a single cryptographically signed release note.

See [references/schema-v1.md](./references/schema-v1.md) for the complete 11-key field contract.

## Quick Validation with `jq`

```sh
jq -e '
  (keys_unsorted | sort) == [
    "claims","command","complete","details","exit_code",
    "non_claims","outcome","schema","subjects","tool","tool_version"
  ]
  and .schema == "thulite-evidence-v1"
  and (.tool | type == "string" and length > 0)
  and (.outcome | IN("pass","fail","unknown","info"))
  and (.complete | type == "boolean")
  and (.non_claims | type == "array" and length > 0)
' dist/*.evidence.json
```

## End-to-End Composition Workflow (`producers -> stillgreen -> C2SP note`)

1. **Emit canonical receipts** from each tool into `dist/` (e.g., `scopedrift diff ... --evidence`, `toolmark linked ... --evidence`, `subreap --evidence ... -- cargo test`, `skiptrace run ... --evidence`, `proofanvil audit ... --evidence`, `rederive verify ... --evidence`, `inkbound extract --strict --evidence ... > ...`).
2. **Declare required claims in `stillgreen.toml`:**
   ```toml
   [[evidence_claim]]
   name = "mcp-schema-gate"
   path = "dist/scopedrift.evidence.json"
   tool = "scopedrift"
   require_outcome = "pass"
   require_complete = true

   [[evidence_claim]]
   name = "crypto-constant-time"
   path = "dist/toolmark.evidence.json"
   tool = "toolmark"
   require_outcome = "pass"
   require_complete = true
   ```
3. **Verify & seal into a C2SP SSH-signed note:**
   ```sh
   stillgreen verify --policy stillgreen.toml --root . --head "$HEAD_SHA" \
     --evidence dist/release.evidence.json \
     --html dist/timeline.html \
     --sign-note dist/release.note \
     --ssh-key ~/.ssh/release_ed25519 \
     --key-name "release.example.com/ci"
   ```
4. **Verify downstream offline:**
   ```sh
   stillgreen verify-note --note dist/release.note \
     --allowed-signers allowed_signers \
     --key-name "release.example.com/ci" \
     --head "$HEAD_SHA" \
     --evidence dist/release.evidence.json
   ```

## Security Invariants

- Plain `thulite-evidence-v1` JSON files establish **structure and reproducibility only**, never signer authenticity — always wrap release verdicts with `stillgreen --sign-note` (C2SP SSH-signed note) or detached SSH signatures (`scopedrift --sig`).
- `stillgreen` rejects duplicate JSON keys (even nested), symlinks escaping `--root`, wrong `tool`, `complete != true` (unless `require_complete = false`), and mismatched `outcome` or subject digests.
