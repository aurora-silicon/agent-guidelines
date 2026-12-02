# Maintainers

> **Status: IN FORCE** (since 2026-11-24). For the people who review, merge and triage (Owners, Core, Omarchy Mac, Aurora Maintainers) and the agents that do it for them. Contributors don't need this folder.

What may merge is set by the [merge policy](../policy/merge-policy.md). This page sets how fast we answer and how we work with contributors. Mechanics: [daily routine](daily-routine.md) (labels, queues, examples), [review handbook](../policy/review-and-merge-handbook.md). Agents doing this work: [agents.md](agents.md). New maintainers: [onboarding](onboarding.md).

Contributors have less time than we do. Every day a PR or issue waits on us is a day they lose.

## Maintain first

Clear the queue before your own development, in this order:

1. **Merge what's ready.** Do this when the gate holds, even if the bot or hosted CI hasn't caught up ([when only GitHub is in the way](../policy/merge-policy.md#when-only-github-is-in-the-way)).
2. **Unblock members' PRs.** Review them, get the missing row, and fix the small stuff yourself.
3. **Answer new issues.**
4. **Outside contributors' PRs.**
5. Then your own work.

**Members** are everyone in the `aurora-silicon` organisation, whatever their team (Core, Omarchy Mac, Aurora Maintainers, Aurora Dev). **Outside contributors** are everyone else.

## Response times

| | Target |
| --- | --- |
| New issue acknowledged | 24 hours |
| First review of a member's PR | 24 hours (aim for the same day) |
| First reply on an outside PR; its first review | 24 hours; 48 hours |
| Re-check after the author fixes the blockers | 24 hours |
| Merge once the gate holds | within the hour |

An acknowledgement says something real: a label plus what happens next and who has it, a question, or a close with the reason. "Thanks, we'll look" doesn't count.

Being requested on a PR doesn't make it yours. Once the time is up, any maintainer takes it.

## Members and outside contributors

**Members: trust them.**

- Review for blockers only. Take their `Tested:` line as true for the head it names, and don't ask them to re-run what they reported.
- Don't re-argue a design that works. Suggest the alternative as a follow-up.

**Outside contributors: welcome them, then check more.**

- Thank them, and tell them exactly what happens next.
- Read the whole diff: CI workflows, scripts, build files, binaries and download URLs too. Approve their CI runs (`action_required`) only after reading it.
- Before merging anything that sets a hardware-safety value, touches a boot path or writes registers, run a row yourself or have one run.
- Credit them with a thank-you on merge, and a `Reported-by:` or `Tested-by:` trailer on the fix commit (leave their own commits unchanged).

## One real review, from any maintainer

It doesn't matter which maintainer approves a PR, or whether a maintainer's agent did the review. Any maintainer, or an agent working for one, may review and approve any PR. Don't hold a PR for a particular person or team. The reviewer only has to be someone other than the author and the agent that wrote or planned the change.

A merge needs one real review plus hardware results ([merge policy](../policy/merge-policy.md#1-the-rule)). A real review reads the whole diff, checks the PR's claim against its evidence, and shows each blocker with its fix. It is not a rubber stamp, and not a list of nits.

## No ping-pong

Every round trip costs the author a day.

1. **One round.** Put every blocker in your first review. After that, re-check only those blockers and the new commits. You may raise a new blocker later only for what the new commits or a new row show, or for a crash, data loss, or a safety or hard-rule problem you missed.
2. **A blocker is a problem you can show:** a failing run, a measured regression, a code path that breaks (`file:line` and the input), a hard-rule break, or a missing row. A risk you suspect but haven't shown is a question or a row request, not a blocker. Style, structure, naming and more tests are nits: never send a PR back for them.
3. **Fix it yourself instead of sending it back.** Don't wait for the author to push a change you would request. This applies to every maintainer, Owners included, and to the agents working for them. If you can see the fix for a blocker you found, push it: a signed-off follow-up commit on top of the author's commits (never rewrite or force-push theirs), then say so in one line on the PR. Your push makes you the last pusher, so GitHub may stop counting your own approval; the [merge policy](../policy/merge-policy.md#when-only-github-is-in-the-way) covers that case. "Allow edits by maintainers" counts as agreement to push fix commits to the branch. Without it, open a carrier PR from a maintainer branch that keeps their commits unchanged and adds your fix, link it, and close the original once the carrier merges. This covers code blockers, not only small things: a missing check, a wrong error code, a leak on an error path, a broken test. Send a PR back to its author only for a real design decision that is theirs to make, and then only once.
   - The small things always: the PR body format, a `Tested:` or `Risk:` line the PR already answers, attribution in the body, a typo.
   - **Never ask the author to rebase or re-run CI.** Bring the branch up to date yourself (`gh pr update-branch`, or merge `main` into it) and re-run cancelled or infrastructure-failed jobs yourself (`gh run rerun --failed`). A row survives a merge-up that leaves the changed files byte-identical ([merge policy, section 7](../policy/merge-policy.md#7-keeping-the-open-queue-short)).
   - **Your own old change request is yours to clear.** When new commits arrive, re-check it within 24 hours and approve, or fix what is still open. A stale "changes requested" from a maintainer must never be what holds a PR.
4. **Get rows yourself, on your own Macs first.** If a row is missing, run it on a Mac you or your team have; don't send the author to chase it. Ask other teams, by regression request in the same pass, only for a chip none of your Macs has. "Waiting on a row" is not a status: book the row or post the request. The gate needs a row on the targeted Mac, plus one same-block row for shared code ([merge policy](../policy/merge-policy.md#1-the-rule)). Rows beyond that are checks after the merge, with a revert ready.
5. **Finish stalled work.** If the author is silent for 2 days after your FINISH, finish it on top of their commits (their authorship stays), or close it with thanks and the reason.
6. **Land the parent first.** When a PR is stacked on another open PR, "parent still open" is not a blocker for its author to fix. It is a merge for us to do. Merge the parent as soon as its gates hold. Then merge `main` into the child the same day, so its diff shrinks back to its own commits. Never let a child carry two versions of a parent's commits, or a pile of merges of `main`, for days while the review bot repeats the same HOLD. If the parent can't land, the child's author is not the one to unblock it: say who is.
7. **Never close and reopen a PR to re-run CI.** Use `gh run rerun --failed` or `gh pr update-branch`.
8. **Answer a review with less code, not more.** Neither a review bot's ask nor a reviewer's suspicion is a reason to add code. Add code only for a failure someone showed (a run, a row, a `file:line` with the input). When CI breaks after a review round, fix that break and nothing else. If a PR has grown well past its first tested version, cut it back to the last version that passed on hardware, plus the shown fixes, and drop the rest with revert commits on top.
9. **The bot is a helper, not a gate.** A wrong label never blocks a merge. Fix the body, set `hw-row-ok`, or merge on the policy, then report the bug in [`aurora-silicon/.github`](https://github.com/aurora-silicon/.github/issues).

## Write for people

- Say what is wrong and how to fix it, in plain words, at `file:line`. Never cite a rule by its number: "§5 violation" means nothing to a contributor. If a rule helps, link it after the sentence.
- Put the verdict first and post one comment per pass, with the detail folded. If a person can't read it in a minute, it is too long. Edit your earlier comment instead of adding status-only ones ("rebased", "CI re-run").
- Skip the preambles ("adversarial review against …") and the internal process.
- Don't request reviewers or re-reviews, and don't @-mention people: CODEOWNERS already routes every PR, and every ping notifies people. Mention someone only when that person must act, once (like the Owner hand-off below).

## AI attribution: there is nothing to add

The rule is **no AI attribution anywhere** ([`AGENTS.md`](../AGENTS.md#hard-rules)): never ask anyone to add it.

- In a PR body or a comment, delete it yourself.
- In commits, list it in the same review as everything else, and paste the fix below. The author may rewrite their own PR branch for this ([branching](../policy/branching-and-releases.md#2-branch-names)).
  - Human co-authors and sign-offs stay.
  - Use the PR's base branch: `main`, or `aurora-wip` on mesa.
  - Then set `hw-row-ok`: the hashes change, but the tested code does not.

```sh
git fetch origin
FILTER_BRANCH_SQUELCH_WARNING=1 git filter-branch -f --msg-filter "grep -viE '^(assisted-by:|(co-authored-by|signed-off-by):.*(claude|copilot|codex|gemini|cursor|openai|anthropic)|[^a-z]*generated with)' | git stripspace" origin/main..HEAD
git push --force-with-lease
```

## Keep the queue small and moving

- **A blocked PR names what blocks it.** Every HOLD, `hold` or `blocked` label comes with the concrete failure or missing evidence, who is advancing it, and what resumes it. A stale label, a queue report or a bare HOLD advances nothing: take the next step yourself, or hand it to someone who will.
- Your own PRs are part of the queue. When a PR is superseded, close it right away with a link. Keep one PR per topic, and push to the open PR instead of opening a new one.
- When two PRs do the same thing, close the later one with a link. If both are active, ask the authors which one carries on.
- Finish or close your own drafts once they have been idle for 14 days.

## Escalate, don't wait

Only the Owners change settings, rulesets, secrets or access, cut releases and tags, sign off on policy, and handle private repos. For those, leave one line on the PR mentioning an Owner and move to the next item. Decide everything else yourself.
