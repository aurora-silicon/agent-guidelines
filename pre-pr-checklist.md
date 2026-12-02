# Pre-PR checklist

**Status: IN FORCE** (since 2026-11-21; aligned with the policies 2026-11-24). These are the checks Aurora Silicon's review agents apply to every PR. Anyone, human or agent, from any provider, may run them on a change before opening a PR.

Each item is a hard rule unless it says "default". If your change fails one, fix the change, or say in the PR why it can't be done yet and keep the PR a draft.

## No model gating (hard)

The change works on every Mac that has the hardware.

- **No chip, SoC, board or firmware-version gates** unless truly unavoidable. Decide from what the machine reports: ADT/DT properties of the block, its compatible, capability or feature bits, probed registers, firmware capability fields, ALSA control ranges. Never `if chip == …`, `if board == …`, `if fw == 27.2`, or a per-chip table where a property can carry the value.
- If a gate really is unavoidable, the commit message says why, and the gate uses the narrowest hardware property.
- **No hardware fact as a literal.** Read it from the machine and cite the source at the point of use. For public changes, cite only public-clean provenance, such as ALSA control info, TLV metadata or ADT/DT properties. Keep private source details, Apple tuning values and firmware artifacts in private evidence storage under the [IP policy](policy/ip-and-tainted-data.md). Name and document intentional policy constants.
- Prove the change on every Mac you have that contains the block, not only the one you wrote it for. Ask for test runs on the ones you don't have.
- **Chicken and egg:** if the property must first come from the boot loader or DT, land that side first. The consumer reads it with today's behaviour as the fallback when it is absent, and the fallback is removed after a release has carried the property.

## No hacks (hard)

- Works on the **default kernel command line**: no new cmdline or module parameters, environment variables or manual steps needed for a feature to work.
- No sleeps or retries over a race, no magic delay or depth ("the value that worked"), no disabled checks, no lab-only code paths.
- **No switches left in.** A/B switches (module parameters, debugfs knobs, environment variables) belong in test builds only. The PR carries the chosen behaviour unconditionally, with no switch, even one that defaults to the right value.
- Development boots (one-shot test boots) may use extra parameters. Remove them and re-prove on the default command line before the PR.
- One kernel tree and one command line for every Mac. Only the devicetrees differ.

## Safety (hard)

- **Safety values come from the machine, never from hardcoding.** Limits, caps, thresholds, timings and filters that protect hardware (speaker excursion and thermal limits, gain caps, high-pass corners, power and thermal limits, voltage and current ceilings) are read from what the Mac hands over: its ADT/DT, its own firmware or tuning bundle on the ESP, or control ranges the driver reports. No per-model safety tables or magic numbers in code. If the machine doesn't provide a value, the feature stays off or muted; it never falls back to a guessed constant.
- Speakers: **speakerguardd v2 only**. Never weaken or bypass protection. If a capability or limit can't be established from the machine, stay muted.
- Every test boot has a dead-man. Read registers before writing them.
- No Stage 1, boot-object, LocalPolicy or 1TR change without the machine's owner.
- Before any USB-C VDM or HPM reset, confirm which Mac is on the far end of the cable.

## No Apple material, no AI attribution (hard)

- No copyrighted Apple material in public code, PRs, issues or channels: no verbatim Apple code, decompiled or disassembled listings, copied strings or symbol dumps beyond the names needed to interoperate, firmware or tuning files. Reverse-engineered understanding written as our own code with named fields is welcome ([`policy/ip-and-tainted-data.md`](policy/ip-and-tainted-data.md)). Our own traces and measurements are fine.
- **A value found by static analysis of an Apple binary needs a public basis:** the machine reports it, it is a protocol constant under its kernel name, or it is our own measurement written up in the PR. Never justify a value with Apple function or symbol names, code offsets, or "the stock driver does X" ([values from static analysis](policy/ip-and-tainted-data.md#values-from-static-analysis)).
- **No AI attribution anywhere.** Commits carry the human author and a human `Signed-off-by` (DCO) only. No `Assisted-by`, `Co-Authored-By` naming a tool, agent `Signed-off-by`, "Generated with" lines, model or tool names, or session links in commits, PR titles and bodies, comments or reviews. The upstream kernel does not list tools as authors, and neither do we. There is nothing to add: the old `Assisted-by` rule is withdrawn, whatever your tool's defaults say.
- Carry other people's commits unchanged. No force pushes to shared branches, except an author fixing their own PR's commit metadata.

## Evidence (hard)

- A run on the affected hardware **at the PR head** with the numbers ([`policy/merge-policy.md`](policy/merge-policy.md)): what ran, on which Mac, kernel and build, and the result. Include a regression run: 0 SELinux denials, 0 failed units, 0 new kernel errors.
- **Shared code needs a second generation.** If the code path is shared between chips or GPU generations, add a row on a Mac of another generation before merge. Shared code includes Mesa's compiler, Gallium asahi, Borealis common code, layout and tilebuffer; the kernel's drm/asahi common code (MMU, file, queue, GEM), DCP, ATC/USB4/tipd, PCIe, DART, SPMI, SMC, PMP and cpufreq/thermal; and aura's common code.
- **"Compile-time only" needs identical binaries.** A refactor or a change you call compile-time only shows that its build output is byte-identical between base and head (for Mesa, the compiled shaders for the same cases). CI and a few checksums can miss a real codegen change.
- Performance claims: a same-machine A/B with conformance unchanged on every GPU generation the change applies to.
- The PR body has `Tested:` (Macs at the head SHA, result) and `Risk:` (one-way or two-way door, which Macs) ([`policy/pr-structure.md`](policy/pr-structure.md)); CI checks both lines are there.
- **One line per row**, with the head SHA, the Mac and the result on it (`J413 M2 Air at 3f2a9c1: boots, 0 failed units`), and the head SHA never on a **Not yet** line. The readiness bot reads line by line ([PR structure](policy/pr-structure.md#rules)).

## Build and base

- **Build the exact head (hard).** A change isn't ready for review or hardware until its exact head has built: the code you touched and its tests (for the kernel, the driver and its KUnit tests). Reviews don't compile anything, and not every CI job builds the kernel.
- **Run CI's checks locally first (default).** Run the local equivalents of the hosted checks that cover your change on the exact head, and put the commands and results under Evidence. Hosted runners can be slow or off, and a reviewer should never find a break your own run would have caught.
- **Build warm (default).** Rebuild only what changed, in an existing build tree, not a cold build in a fresh clone, so each re-check takes seconds.
- **Stay mergeable on the latest base (default).** Start from the latest `main` (`aurora-wip` on mesa) and keep the PR free of conflicts with it. When it conflicts, merge the base in; don't rebase or force-push a PR that has reviews. A merge-up that leaves your changed files byte-identical keeps your rows ([merge policy](policy/merge-policy.md#7-keeping-the-open-queue-short)).

## Naming (hard)

- The Vulkan driver is **Borealis** (Aurora Silicon's Vulkan driver, in Mesa). Never call our work Honeykrisp or "hk" in prose: PR and issue text, commit messages, docs, reports and user-facing names. Its commit subjects start `borealis:`, not `hk:`.
- Code keeps the identifiers it has today. Until the rename in [aurora-silicon/mesa#591](https://github.com/aurora-silicon/mesa/pull/591) is merged, Borealis lives in `src/asahi/vulkan/` with `hk_`/`HK_` symbols; after it lands, new code uses its `brl_` prefix.
- Names shared with upstream or fixed by an interface stay as they are: the Gallium `asahi` driver, `src/asahi/`, the DRM UAPI (`asahi_drm.h`, `DRM_ASAHI_*`) and Asahi or m1n1 names in upstream code. New paths and names of our own use Aurora, not Asahi or m1n1.
