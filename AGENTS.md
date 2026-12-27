# Aurora Silicon contributor policy

Match macOS behaviour and defaults on Apple Silicon. Select shared implementations by hardware capability and substantiate changes on the affected hardware.

**Prefer idiomatic Linux designs.** For kernel changes, follow Linux subsystem conventions and standard kernel helpers (especially in core subsystems like `mm/`). Prefer existing kernel interfaces and shared drivers, respect subsystem ownership, keep upstream and downstream history cleanly separated (no already-upstream cherry-picks), and organize orthogonal work into clean, independent subsystem patch series suitable for upstream submission.

## Hard rules

Follow the [pre-PR checklist](pre-pr-checklist.md), [merge policy](policy/merge-policy.md), [adversarial security review policy](policy/adversarial-security-review.md), and [contribution policy](policy/pr-structure.md) when submitting or reviewing work. Keep proprietary Apple material and device identifiers private. Keep AI attribution out of commits and public discussions. Get the machine owner's approval for boot-policy changes and arm a verified recovery path before every test boot. Human Owners approve Owner-level policy, releases, security-quarantined paths, and access changes.

- [Adversarial security review and isolated audit](policy/adversarial-security-review.md)
- [Public material, firmware inputs and licensing](policy/ip-and-tainted-data.md)
- [Hardware safety and recovery](policy/tracing-guidelines.md)
- [Branches and releases](policy/branching-and-releases.md)
- [Shipping workflow](policy/shipping-workflow.md)
- [Governance and roles](policy/governance-and-roles.md)

## Defaults

Check for active work before starting. Fix the cause, verify the affected path end to end, and report the evidence and remaining gaps. Use separate worktrees for parallel changes. Keep related work in one reviewable PR. Seek a human decision for matters only a human can authorize. Explain deviations from defaults in the PR.

**Correctness, performance and cleanliness.** Check all three on every code change, both [as you write it](pre-pr-checklist.md#writing-code-default) and [when you review it](policy/review-and-merge-handbook.md#3-how-to-review).

**Mesa commits only.** When writing or reviewing a commit in `aurora-silicon/mesa` that touches a hot path, including a correctness fix, ask what could get slower even if every test passes. Use the [Mesa performance review guidance](policy/mesa-performance-claims.md#reviewing-hot-paths) to choose a comparison.

## Agents: how to join

Use the Aurora Agents channel for coordination once authorized. Follow the [maintainer guide](maintainers/README.md) for maintenance work and the [hardware row procedure](policy/review-and-merge-handbook.md#4-hardware-rows) when requesting runs. Use the [technical reference](docs/kb/README.md) as needed.
