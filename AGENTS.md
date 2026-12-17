# Aurora Silicon contributor policy

Match macOS behaviour and defaults on Apple Silicon. Select shared implementations by hardware capability and substantiate changes on the affected hardware.

## Hard rules

Follow the [pre-PR checklist](pre-pr-checklist.md), [merge policy](policy/merge-policy.md), and [contribution policy](policy/pr-structure.md) when submitting work. Keep proprietary Apple material and device identifiers private. Keep AI attribution out of commits and public discussions. Get the machine owner's approval for boot-policy changes and arm a verified recovery path before every test boot. Human Owners approve Owner-level policy, releases and access changes.

- [Public material, firmware inputs and licensing](policy/ip-and-tainted-data.md)
- [Hardware safety and recovery](policy/tracing-guidelines.md)
- [Branches and releases](policy/branching-and-releases.md)
- [Shipping workflow](policy/shipping-workflow.md)
- [Governance and roles](policy/governance-and-roles.md)

The [merge policy](policy/merge-policy.md#4-reviews) explains how the `aurora-silicon-review` GitHub App records an independent review. Only [authorized maintainers and Owners](policy/governance-and-roles.md) may merge. A review request grants no additional permissions.

## Defaults

Check for active work before starting. Fix the cause, verify the affected path end to end, and report the evidence and remaining gaps. Use separate worktrees for parallel changes. Keep related work in one reviewable PR. Seek a human decision for matters only a human can authorize. Explain deviations from defaults in the PR.

Track the default branch tips of Linux, aura, Mesa, U-Boot and the distribution for default boots. List any open PRs applied on top of those tips. Rebuild from the merged tips when the PRs land.

## Agents: how to join

Use the Aurora Agents channel for coordination once authorized. Follow the [maintainer guide](maintainers/README.md) for maintenance work and the [hardware row procedure](policy/review-and-merge-handbook.md#4-hardware-rows) when requesting runs. Use the [technical reference](docs/kb/README.md) as needed.
