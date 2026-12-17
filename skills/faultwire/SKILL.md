---
name: faultwire
description: >-
  Use this skill when running deterministic raw IPv4/IPv6 network fault
  simulations on a virtual nanosecond clock, shrinking protocol counterexamples,
  comparing congestion-control behavior, exporting pcapng traces, or verifying
  reduction certificates with faultwire.
---

# faultwire — Deterministic Raw-IP Fault Simulator & Counterexample Shrinker

`faultwire` is a zero-dependency, `#![forbid(unsafe_code)]` Rust library for deterministic raw IPv4/IPv6 protocol testing on a virtual nanosecond clock. It models timed byte schedules, bounded FIFO queues, RFC 1624 incremental-checksum ECN CE marking, token-bucket policing, and reproducible byte corruption; automatically shrinks failing traces with packet-aligned ablation; renders interactive offline HTML sequence diagrams; exports Wireshark `pcapng`; and emits canonical `thulite-evidence-v1` reduction certificates.

## Add as a Rust Dependency

```sh
cargo add faultwire
```

## Core Example Workflows

### 1. Reproduce, Shrink & Replay a Protocol Counterexample (`missed_wakeup`)
```sh
# Record a failing run (exits 1 when assertion fails):
cargo run --example missed_wakeup -- run --record failure.fwr

# Shrink to minimal faults with interactive HTML diagram + canonical evidence receipt (exits 1 on reproduced failure):
cargo run --example missed_wakeup -- shrink failure.fwr minimal.fwr \
  --html failure.html \
  --certificate faultwire.evidence.json

# Strict trace-digest replay + Wireshark pcapng export:
cargo run --example missed_wakeup -- replay minimal.fwr --pcap data.pcapng

# Verify the fix passes:
cargo run --example missed_wakeup -- run --fixed --html recovered.html
```

### 2. Run the AIMD vs. ECN-CUBIC Congestion Showdown
```sh
cargo run --example congestion_showdown
# Generates byte-identical recordings + standalone script-free HTML report at target/congestion-showdown/index.html
```

## Key Guarantees & Non-Claims

- **Packet-aligned shrinking:** zeroing a `Loss` draw never shifts downstream packet draws; inconclusive trials or misaligned checks explicitly prevent `locally_minimal: true` claims.
- **RFC 1624 CE marking:** ECN Congestion Experienced marking updates IPv4 header checksums incrementally so intentionally invalid IPv4 checksums are never accidentally repaired.
- **Strict replay:** trace replay verifies configuration version, draw-site class, bounds, values, cursor alignment, and SHA-256 digests; truncated inputs never yield `complete: true`.
- Simulates virtual links and packet schedules only; does not test real kernel NIC drivers or physical radio hardware.
