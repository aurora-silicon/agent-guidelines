# Mesa / GPU Performance Claims

> **Status: IN FORCE** (since 2026-11-24). Change it by PR here.

Forecasts and tradeoffs require maintainer judgment.

How to back a GPU or Mesa performance claim. Performance claims are easy to get wrong, and the `aurora-silicon/mesa` fork does not gate on GitHub CI. It merges on clean-room review plus hardware proof ([handbook](review-and-merge-handbook.md)). Green CI is not evidence of a win or of no regression.

## Before opening a Mesa PR

For agent-authored Mesa changes, obtain baseline and candidate results from
affected physical hardware before opening the PR. Run the same relevant
workload against the target-branch baseline and verify the workload exercises
the changed path. For feature enablement, use an application that uses the
feature. Preserve the exact commands, settings, software versions, run counts,
units, percentage changes and raw results.

## Reviewing hot paths

Use these defaults for Mesa commits that touch hot paths, even when the
commit makes no performance claim. Follow the changed decision through its
callers and the next stage. Identify the fast path at risk and an input that
pays the extra cost without getting the benefit. Compare it with the intended
win. When widening a heuristic, try a contrasting workload and both sides of
its cutoff.

- **Compiler.** Inspect the final selected code after register allocation.
  A shader can lose an occupancy tier without spilling. Compare register use,
  estimated occupancy, spills and fills, scratch, device loads, staging copies
  and loop work where relevant. Check individual hot shaders and affected
  stages for losses hidden by better totals. For cache keys and compiler
  retries, compare cold compilation counts and time separately from distinct
  outputs and warm execution.
- **Driver.** Count how often eligible operations take the fast path.
  Bindless and late-bound descriptors can be common in translated games.
  Compare known matches, disjoint resources and unknown bindings. Equal
  submission counts can hide extra waits, visibility flushes or lock
  contention. Preserve required ordering and safe handling of unknowns.
  Separate optional tuning from the correctness fix so its cost can be isolated.

Reviewers should independently identify a likely loss and check whether
the evidence could detect it. Zero hits leave the path untested. Offline
shader statistics and replay results can guide investigation but cannot
establish game frame time. On a revision,
recheck the original case and the intended win against the matching baseline.
In the existing evidence, identify the case, what changed and any coverage
gap. Use the [merge policy](merge-policy.md#2-blocking-findings) to distinguish
demonstrated regressions from questions and requests for measurements.

## Every claim is an on-hardware A/B

Same machine, same kernel, same builder and release options. Arm A is the baseline, arm B is the change. Record each arm's driver identity: git id plus `libvulkan_borealis.so` sha256, or the GL renderer/version string.

## What a claim includes

- **Benchmark and metric**, named: glmark2 fps, a deqp/CTS subset, a fixed render or compute loop, geomean cost B/A. State the run-to-run variance.
- **Conformance unchanged**: deqp-vk, dEQP-GLES or piglit at the stated version. 0 new Fail/Crash/Timeout/QualityWarning against the baseline. NotSupported sets identical except for the flips you document.
- **System health** over the run window: 0 GPU kernel error lines (faults, recoveries, timeouts, lost devices), 0 AVC (SELinux denials), 0 failed units.
- **Power, where relevant**: idle and load watts. A win that costs idle power is a trade-off. Call it out.

## Every generation it applies to

The hardware-selection default in [`commits-and-performance.md`](commits-and-performance.md) section 2 applies. For GPU work that means:

- Confirm the win on every GPU generation it applies to before you claim it. Do not claim a Neo/G17P win without checking G13 and G14. Remember shared silicon: G17P is both M4 Pro and A18 Pro.
- Select a path by a capability or feature check, not a chip list.
- Root-cause a regression on any generation. Do not ship it.

## Reporting

In the PR `## Testing` section give: machine, kernel (`uname -rv`), both arms' driver identities, per-group Pass/Fail/Crash/Timeout/NotSupported counts, the performance table, and the kernel GPU-error line count per window. Link the full results.
