# Pre-PR checklist

**Status: IN FORCE** (since 2026-11-21; aligned with the policies 2026-11-24). These are the checks Aurora Silicon's review agents apply to every PR. Anyone, human or agent, from any provider, may run them on a change before opening a PR.

Each item is a hard rule unless it says "default". If your change fails one, fix the change.

**Open the PR ready for review, not as a draft,** once the code is finished and builds. Hardware rows you can't run yourself (other Macs, peer boards) go under **Not yet** and are requested as described in [`policy/merge-policy.md`](policy/merge-policy.md) section 3; a missing row never makes a PR a draft. Reviewers and the readiness bot skip drafts, so a draft waits for nobody. Use a draft only while the code itself is unfinished, say in the PR what is left, and mark it ready as soon as it isn't.

## Before you request review

- [ ] Search open PRs and recent branches for overlapping work. Coordinate with the owner and link companion PRs, their required merge order and any stacked base.
- [ ] Build and test locally, then check that required CI is green at the current head and the PR integrates cleanly with its intended base. For DT changes run affected DTB builds and binding/schema checks. For bootloader changes check build and Stage 1 size limits as applicable.
- [ ] Test the feature on the target Mac at the PR head with the production defaults. For kernel, DT, Mesa, aura and installer runtime changes, add boot and smoke rows on at least two affected Mac families. Exercise display, input, networking, a permitted audio sink and GPU rendering. Cover the shared block and state which families remain untested. For distro and installer transitions test the built package or payload on an existing install, including upgrade, preserved user choices, interrupted or failed transactions and recovery as applicable.
- [ ] Coordinate compatible rows into one test boot per machine window. Use one owner for the window and publish a shared receipt each PR can cite. Identify the combined build and prove that it contains the PR's changed files byte-for-byte. For a later head, [compare the files and test dependencies](policy/merge-policy.md#3-hardware-rows). Rerun the affected rows if the built content changes.
- [ ] Fill in What, Tested, Risk and Not yet. Give the reason for the change and the revert procedure. Under Evidence paste each row's Mac family and board, PR SHA, booted kernel and Stage 2 hashes, exact command and result, and a short relevant dmesg excerpt. Give baseline numbers for performance claims and identify unrelated failures. Redact private identifiers. For docs or CI-only changes that leave the built artifact unchanged, write “no runtime change.”
- [ ] Read the full diff as a reviewer would. Reproduce the original failure where possible, show the regression test fails before the fix, and check missing capabilities, unsupported inputs, old configurations and partial failures. Confirm the proposed revert and leave any missing evidence visible while the PR is a draft.

## What reviewers will reject

- Red or unfinished required checks, unresolved conflicts or blocking findings, stale or unverifiable rows, and missing feature or required regression coverage.
- Crashes, hangs, boot fallback, data loss, security problems or measured regressions. Tests must exercise the claimed path. A fixture pass cannot prove hardware behaviour, and a fresh install cannot prove an upgrade works.
- Model gates, guessed hardware values, lab-only fixes, required boot flags, unsafe fallbacks, public Apple material (including copied tuning values in fixtures), private identifiers, broken authorship or attribution rules. See the checks below.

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
- Development boots (one-shot test boots) may use extra parameters. Remove them and re-prove on the default command line before the PR.
- One kernel tree and one command line for every Mac. Only the devicetrees differ.

## Safety (hard)

Follow the [hardware safety policy](policy/tracing-guidelines.md#safety-on-hardware). Extract per-model data on the user’s Mac from the [matching IPSW](policy/ip-and-tainted-data.md#never-in-public-apples-own-material). The same policy specifies the IPSW for speaker tuning. Read per-unit calibration from the machine.

## Public material and credit (hard)

Follow the [IP policy](policy/ip-and-tainted-data.md), [commit rules](policy/commits-and-performance.md#3-commits) and [PR policy](policy/pr-structure.md).

## Evidence (hard)

Apply the [merge criteria](policy/merge-policy.md#3-hardware-rows) and the
[GPU evidence criteria](policy/mesa-performance-claims.md) when relevant.

## Naming (hard)

- The Vulkan driver is **Borealis** (Aurora Silicon's Vulkan driver, in Mesa). Never call our work Honeykrisp or "hk" in prose: PR and issue text, commit messages, docs, reports and user-facing names.
- Code keeps the identifiers it has today. Until the rename in [aurora-silicon/mesa#591](https://github.com/aurora-silicon/mesa/pull/591) is merged, Borealis lives in `src/asahi/vulkan/` with `hk_`/`HK_` symbols; after it lands, new code uses its `brl_` prefix.
- Names shared with upstream or fixed by an interface stay as they are: the Gallium `asahi` driver, `src/asahi/`, the DRM UAPI (`asahi_drm.h`, `DRM_ASAHI_*`) and Asahi or m1n1 names in upstream code. New paths and names of our own use Aurora, not Asahi or m1n1.
