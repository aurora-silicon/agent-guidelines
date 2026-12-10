# Tracing Guidelines

> **Status: IN FORCE** (since 2026-11-24). Change it by PR here.

Kind: **hard rules**. This page covers two things only: what a trace may contain, and the safety rules for hardware. *(Open question: should hardware safety move to its own page?)*

## What a trace may contain

- **Public: our own captures.** dtrace, log streams, ioreg, timings, our own macOS and Linux measurements, our own compiled outputs. They may be published and cited in public PRs.
- **Tainted and private: Apple's own material.** Raw RE byproducts from Apple binaries (listings, addresses, symbol tables), firmware blobs, Apple tuning files. They stay in private, tainted storage; public work may refer to them and never quotes them. The understanding you gained (interface layouts, register meanings) is not tainted: write it up as our own code.

The full public/tainted line is in [`ip-and-tainted-data.md`](ip-and-tainted-data.md).

## Not covered yet

Procedures for running macOS under the aura hypervisor and for self-tracing are still being worked out. They will be added once proven. Until then, such work follows the rules on this page.

## Safety on hardware

- **Dead-man on every test boot.** Before you start, arm an automatic reboot or recovery (for example `shutdown -r +N`) so the machine returns to a known-good system by itself. Assume you will lose the session. On macOS also keep the machine awake (`caffeinate`, `pmset sleep 0`) and mute it. *(Open question: the required dead-man for a Linux or bare aura test boot.)*
- **Tether where the board has one.** A tether is a debug console over USB-C (VDM). If a tethered board does not come back and the tether also fails, escalate to the machine's owner at once. Before any USB-C VDM or HPM reset, confirm which Mac is on the far end of the cable.
- **Read before write.** Probe registers (MMIO) read-only first. No writes to registers you do not understand.
- **Safety limits come from the machine.** Limits that protect hardware are read from the ADT/DT, the machine's own firmware or tuning bundle, or driver-reported ranges, never from per-model tables or constants in code. No value, no feature: it stays off or muted.
- **Get the machine owner's approval** before changing Stage 1, the boot object, LocalPolicy or 1TR.
- **Internal speaker playback requires the machine owner's approval and speakerguardd v2 actively gating.** Start quiet and stop at the first protection event. Never weaken or bypass protection.
- **Tracing machinery ships disabled.** It is a lab development path, not a product feature.
- **Use shared hardware with the owner's agreement or the machine's lock.** Restore and verify the saved default kernel, boot entry, ESP and policy, clear one-shot state, and verify SELinux enforcing and zero failed units. Return lab builds to the current edge build.
