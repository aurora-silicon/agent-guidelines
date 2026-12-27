# Pre-PR checklist

**Status: IN FORCE** (since 2026-11-21; aligned with the policies 2026-11-24). These are the checks Aurora Silicon's review agents apply to every PR. Anyone, human or agent, from any provider, may run them on a change before opening a PR.

Each item is a hard rule unless it says "default". If your change fails one, fix the change.

**Open the PR ready for review, not as a draft,** once the code is finished and builds. Hardware rows you can't run yourself (other Macs, peer boards) go under **Not yet** and are requested as described in [`policy/merge-policy.md`](policy/merge-policy.md) section 3; a missing row never makes a PR a draft. Reviewers and the readiness bot skip drafts, so a draft waits for nobody. Use a draft only while the code itself is unfinished, say in the PR what is left, and mark it ready as soon as it isn't.

## Writing code (default)

Before writing code, identify what must stay true, how often the path runs and where the logic belongs.

- **Correctness.** Trace a real caller to the result. Test a legal input or sequence that could break your assumption. Verify the test reaches the changed path and checks the result. For a bug fix, confirm it fails on the base for the expected reason and passes on the head.
- **Performance.** Count work added and removed per call, including work moved downstream. Who pays without benefiting? If a common path could slow down, measure that case on the base and head.
- **Cleanliness.** Read nearby code before adding a helper or state. Reuse existing interfaces where they fit. Give each rule one owner and remove duplication without sacrificing correctness or speed.

Before opening a PR, review the full diff as if someone else wrote it. Try to find a correctness bug, a performance regression and a simpler implementation. Challenge your original reasoning in each case. Fix confirmed problems and repeat the checks on the revised diff.

## No model gating (hard)

The change works on every Mac that has the hardware.

- **No chip, SoC, board or firmware-version gates** unless truly unavoidable. Decide from what the machine reports: ADT/DT properties of the block, its compatible, capability or feature bits, probed registers, firmware capability fields, ALSA control ranges. Never `if chip == …`, `if board == …`, `if fw == 27.2`, or a per-chip table where a property can carry the value.
- If a gate really is unavoidable, the commit message says why, and the gate uses the narrowest hardware property.
- **No hardware fact as a literal.** Read it from the machine and cite the source at the point of use. For public changes, cite only public-clean provenance, such as ALSA control info, TLV metadata or ADT/DT properties. Keep private source details, Apple tuning values and firmware artifacts in private evidence storage under the [IP policy](policy/ip-and-tainted-data.md). Name and document intentional policy constants.
- Prove the change on every Mac you have that contains the block, not only the one you wrote it for. Ask for test runs on the ones you don't have.
- **Chicken and egg:** if the property must first come from the boot loader or DT, land that side first. The consumer reads it with today's behaviour as the fallback when it is absent, and the fallback is removed after a release has carried the property.

## Idiomatic Linux kernel design (default)

- Study comparable upstream drivers before introducing new mechanisms.
- Prefer established subsystem interfaces and standard kernel helpers over private infrastructure or ad-hoc expressions (for example, `PAGE_ALIGN(vm_len) >> PAGE_SHIFT` rather than `(vm_len >> PAGE_SHIFT) + !!offset_in_page(vm_len)`).
- Do not introduce local convenience macros for patterns already covered by standard helpers plus brief boilerplate; extra local helpers add review and maintenance burden for upstream subsystem maintainers, especially in core code such as `mm/`.
- Keep hardware-specific operations in the appropriate provider driver. Describe wiring and capabilities through standard device-tree bindings.
- Choose the simplest implementation that meets demonstrated correctness, reliability and performance requirements, and treat code cleanup and upstreamability as first-class work alongside functionality.
- Explain departures from established conventions, including hardware constraints or measured performance benefits.

## No hacks (hard)

- Works on the **default kernel command line**: no new cmdline or module parameters, environment variables or manual steps needed for a feature to work.
- No sleeps or retries over a race, no magic delay or depth ("the value that worked"), no disabled checks, no lab-only code paths.
- Development boots (one-shot test boots) may use extra parameters. Remove them and re-prove on the default command line before the PR.
- One kernel tree and one command line for every Mac. Only the devicetrees differ.

## Safety (hard)

Follow the [hardware safety policy](policy/tracing-guidelines.md#safety-on-hardware).

## Public material and credit (hard)

Follow the [IP policy](policy/ip-and-tainted-data.md), [commit rules](policy/commits-and-performance.md#3-commits) and [PR policy](policy/pr-structure.md).

## Evidence (hard)

Apply the [merge criteria](policy/merge-policy.md#3-hardware-rows) and the
[GPU evidence criteria](policy/mesa-performance-claims.md) when relevant.

## Naming (hard)

- The Vulkan driver is **Borealis** (Aurora Silicon's Vulkan driver, in Mesa). Never call our work Honeykrisp or "hk" in prose: PR and issue text, commit messages, docs, reports and user-facing names.
- Code keeps the identifiers it has today. Until the rename in [aurora-silicon/mesa#591](https://github.com/aurora-silicon/mesa/pull/591) is merged, Borealis lives in `src/asahi/vulkan/` with `hk_`/`HK_` symbols; after it lands, new code uses its `brl_` prefix.
- Names shared with upstream or fixed by an interface stay as they are: the Gallium `asahi` driver, `src/asahi/`, the DRM UAPI (`asahi_drm.h`, `DRM_ASAHI_*`) and Asahi or m1n1 names in upstream code. New paths and names of our own use Aurora, not Asahi or m1n1.
