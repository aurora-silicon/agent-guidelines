# Access Tiers

> **Status: IN USE** (since 2026-11-24). Applied by [`tools/gh-access-apply.sh`](../tools/gh-access-apply.sh).

Kind: hard rules. Which GitHub team gets which role on which repository, and which rulesets every public product repository carries. What each role may do under policy is [`governance-and-roles.md`](governance-and-roles.md); how to review and merge is the [review and merging handbook](review-and-merge-handbook.md).

## 1. The teams

| Team | Who they are | What they do here |
| --- | --- | --- |
| **Core** (`@aurora-silicon/core`) | the Owners plus the core developers | review and merge everywhere; the only ruleset bypass actor (through pull requests only) |
| **Maintainers** (`@aurora-silicon/maintainers`) | maintainers of the whole project | review and merge; they hold maintain on every repository |
| **Repo teams** (the table below) | the people who run one distribution, project or component | review and merge on their own repositories |
| **Contributors team** (`@aurora-silicon/contributors`) | regular contributors | develop fast: branches, PRs, CI, lab rows, reviews on the shared repositories; they do not merge into default branches |

Repo teams sit under three parent teams that hold no repositories themselves:

| Parent | Team | Repositories |
| --- | --- | --- |
| `distros` | `arch-linux-arm` | alarm-aurora |
| `distros` | `debian-ubuntu` | debian-aurora, ubuntu-aurora |
| `distros` | `fedora` | fedora-aurora |
| `distros` | `nixos` (no members yet) | nixos-aurora |
| `distros` | `omarchy` | omarchy-aurora, omarchy, omarchy-mac, omarchy-mac-installer, omarchy-pkgs, omarchy-mac-pkgs, omarchy-mac-pkgs-1, omarchy-ane, omarchy-mlx |
| `projects` | `glass` | Glass, mu, mu_basecore, mu_plus, mu_silicon_arm_tiano |
| `projects` | `lily` | aurora-lily |
| `projects` | `vane` | vane |
| `components` | `mesa` | mesa |

A parent team must stay without repositories: a child team inherits everything its parent can reach.

Occasional contributors are outside collaborators on the public repositories they work on. They get no private repositories, because one private repository makes an outside collaborator a paid seat.

Everyone, in every team, is bound by the same rules: the [merge policy](merge-policy.md), the [pre-PR checklist](../pre-pr-checklist.md) and the [IP and tainted-data policy](ip-and-tainted-data.md). Owners and agents included.

## 2. Roles per repository class

| Repository class | Core | Maintainers | Repo team | Contributors team |
| --- | --- | --- | --- | --- |
| **A repo team's repositories** | admin | maintain | **maintain** on its own only | write on mesa, public read on the rest |
| **Shared repositories** (linux, aura, fex, aurora-installer, aurora-platform, aurora-distributions, speakerguardd, pipewire) | admin | maintain | public read | write |
| **Other public repositories** | admin | maintain | public read | public read |
| **Private repositories** (tainted or internal) | per repo, decided by an Owner | maintain | none | none |

The lists live in [the access tool](../tools/gh-access-apply.sh).

In `agent-guidelines` itself CODEOWNERS asks Core and the Owners. Maintainers open and review policy PRs; an Owner signs off owner-level changes ([governance](governance-and-roles.md#4-changing-policy)).

## 3. Rulesets on every public product repo

The same repository rulesets, on the repo's **default branch** whatever it is called (`main`, or `aurora-wip` on mesa until its trunk cutover). None of them needs a bypass click for a normal merge:

| Ruleset | Rules | Bypass |
| --- | --- | --- |
| `default branch: reviewed PRs` | no deletion, no force push; changes by PR with **1 approving review**, approval after the last push, stale approvals dismissed, **code-owner review** | Owners and Core, **through a pull request only** |
| `default branch: mergers only (Core, Omarchy Mac)` | **disabled** (kept for reference): restrict updates made every merge a bypass click, which slowed the people it was meant to empower | n/a (its list names Core and Maintainers, for when it is redesigned) |
| `release tags: v* aurora-* (owners only)` | `v*` and `aurora-*` tags cannot be created, moved or deleted | Owners |

**How merge rights are enforced without a bypass click:** each public repo carries `.github/CODEOWNERS`, and code-owner review is required wherever the reviewed-PRs ruleset is on (section 4 lists the team repos without it, where CODEOWNERS only requests the review). **Core is on every line of every CODEOWNERS file.** The default line adds the repo's own team where it has one, and Maintainers on linux, aura, m1n1, u-boot, aurora-installer, aurora-platform, speakerguardd, alsa-ucm-conf-asahi, asahi-audio and gpubench; every other repo lists Core alone. So the one approval that counts must come from **a team that file lists**; after that, the merge button works for everyone who can merge, with no override. A Contributors team review is welcome and is read, but it does not satisfy the requirement alone. Stricter lines below the default (`.github/`, signing keys, release scripts) need Core or an Owner for those paths; a repo team's approval does not count there. Older `Protect main` rulesets on aura, aurora-installer and nixos-aurora (no deletion, no force push) stay; they add nothing the reviewed-PRs ruleset lacks. Exceptions: the website (Core and designated owners) and `agent-guidelines` (Core and the Owners: owner-level policy changes need a human Owner's sign-off).

What that means in practice:

- The **Contributors team** pushes `feat/`, `fix/` and `wip/` branches, opens PRs, re-runs CI and reviews. A PR cannot merge until a code owner approves it; by policy the merge itself is then done by a merger.
- **Core**, **Maintainers** and **repo teams** (on their own repos) merge a PR once the [merge policy](merge-policy.md) holds and a code owner other than the author has approved it.
- **Nobody** pushes straight to a default branch, force-pushes it or deletes it. Owners and Core bypass the review requirement only by merging a pull request, and only when the merge policy holds (for example: an agent's PR reviewed by an independent agent, which cannot press GitHub's approve button on the same account).
- The kernel (`linux`) has stricter rulesets on top: merge commits only, owner-only `hotfix/` and `archive/` branches, retired branch names locked. See [`governance-and-roles.md`](governance-and-roles.md), section 3.

## 4. Repos not fully covered yet

Some repos run workflows that push to the default branch or create release tags with the workflow token. GitHub does not let that token bypass a repository ruleset, so those rulesets are deferred until the workflow moves to a pull request or a deploy key:

| Repo | Deferred | Why |
| --- | --- | --- |
| aurora-distributions | branch rulesets, tag ruleset | adoption workflows push to `main`; payload workflow creates release tags |
| fedora-aurora, alarm-aurora | branch rulesets, tag ruleset | the Firefox tracker merges its proposal into `main`; publish workflows create release tags |
| ubuntu-aurora, vane, Glass, the mu repos, and every `omarchy` team repo except omarchy-aurora | branch rulesets | not applied yet; an Owner decides |
| .github | branch rulesets | the Discord sync workflow pushes to `main` |
| aurora-installer, nixos-aurora, omarchy-aurora | tag ruleset | publish workflows create release tags |

On **mesa** the review ruleset asks for 1 approval only (no code-owner, last-push or stale-dismiss rule): an Owner relaxed it on 2026-11-24 so the merge train keeps moving, and the script keeps it that way (`NO_CODEOWNER_REVIEW`). There, who approves is policy only.

Until then the policy still applies there: the Contributors team does not merge into the default branch.

Repos whose default branch is not `main` yet (protected as they are, trunk cutover pending): mesa (`aurora-wip`), FFmpeg, pipewire, aurora-bless (`master`), libva-v4l2_request (`avd-fixes`). `recovery-ssh` (`j813`, idle since September) is treated as an archive.

## 5. Limits of the free plan

The organisation is on GitHub's free plan:

- rulesets and branch protection work only on **public** repositories; private repos have none, so access to them is kept narrow;
- there are no organisation-wide rulesets, so `tools/gh-access-apply.sh` writes the same rulesets into each repo.

A paid organisation plan would add organisation rulesets (one place, new repos covered automatically) and protection on private repos. That is an Owner decision.

## 6. Changing access

- Owners add and remove people and teams, and run `tools/gh-access-apply.sh` (dry run first; it logs every change).
- A Contributors team member who has reviewed and landed work well over time can be proposed for Core, Maintainers or a repo team by any Core member; Core decides, an Owner applies it.
- New repositories are created by Owners (recommended organisation setting: members cannot create repositories). Each new one gets maintain for Maintainers, admin for Core, and a CODEOWNERS file with Core on every line.
- An organisation-wide repository role bypasses every team limit on this page. Owners check who holds one whenever teams change.
