# `thulite-evidence-v1` Field Reference

Every conforming `thulite-evidence-v1` receipt is a single JSON object with **11 exact top-level keys** (no duplicate keys, deterministic serialization, RFC 8259 + bidi/control escaping, tool-specific fields strictly inside `details`):

| Key | Type | Contract |
|---|---|---|
| `schema` | `string` | Exact literal `"thulite-evidence-v1"`. |
| `tool` | `string` | Exact lowercase crate name (`"scopedrift"`, `"toolmark"`, `"subreap"`, `"skiptrace"`, `"voicelathe"`, `"proofanvil"`, `"stillgreen"`, `"rederive"`, `"bitlatch"`, `"inkbound"`, `"faultwire"`). |
| `tool_version` | `string` | Exact crate semver (`CARGO_PKG_VERSION`). |
| `command` | `string` | Short operation name (`"diff"`, `"check"`, `"run"`, `"speak"`, `"audit"`, `"verify"`, `"index"`, `"extract"`, `"shrink"`, etc.). |
| `outcome` | `string` | Closed 4-value enum: `"pass"`, `"fail"`, `"unknown"`, or `"info"`. |
| `complete` | `boolean` | `true` only when every requested check/input/page/trial completed without truncation, timeout, budget exhaustion, unmodeled refusal, or error. Always `false` when `outcome == "unknown"`. |
| `exit_code` | `integer` | CLI exit status produced by the run. |
| `subjects` | `array<object>` | Deterministic sorted list of `{ "role", "name", "sha256" }` binding every relevant input, policy, or output artifact (64 lowercase hex SHA-256). |
| `claims` | `array<string>` | Concise factual statements strictly established by this run. |
| `non_claims` | `array<string>` | Mandatory non-empty list of machine-readable limits stating what the receipt does **not** prove. |
| `details` | `object` | Structured tool-specific evidence (witnesses, wipe maps, deadlock edges, trust slices, hidden-text counts, reduction certificates, etc.). |
