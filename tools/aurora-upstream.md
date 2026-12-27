# Compare Aurora with upstream

Run [aurora-upstream](aurora-upstream) in a Linux checkout with Python 3.9+
and Git with `--no-lazy-fetch` support. It reads committed objects locally.
It leaves the worktree, index and refs alone. Missing objects require a
better populated checkout. In a shallow repository, history can be incomplete.

Choose a verified upstream release commit with `--base` before the subcommand
or set the environment variable below. Use the release that Aurora carries
for that topic. A merge base can include downstream work.

```sh
export AURORA_UPSTREAM_BASE=87b69755cfd30f028f8f8822a7f1ea88036f7d88
aurora-upstream diff mm/memory.c
aurora-upstream imports --since 8cd9520d35a6 mm/damon/
aurora-upstream review HEAD
aurora-upstream review --target origin/main HEAD
```

* **diff** shows the net change between the upstream tree and HEAD.
  Use `--head REF` for another committed version. Paths are literal and
  relative to the current directory.
* **imports** shows source markers and possible repeats among single-parent
  commits in the full selected path history, including side branches that
  a normal path log can hide. Root commits and shallow boundaries lack
  a parent for comparison and are skipped. With `--since REF` it also compares
  patches from `REF..BASE`. Use an earlier upstream tag or commit present
  locally. Keep paths and history narrow for speed. Matching uses stable Git
  patch IDs over whole commits, even if only one file selected the commit.
  A source marker may point to another downstream branch. A matching patch
  may have been reverted. Conflict resolution, changed context and split
  patches can hide matches. Inspect the actual diff before dropping anything.
* **review** lists commits and file statistics since the first parent or the
  merge base with the supplied PR target. It then shows the upstream-relative
  totals for those files. A file restored to upstream disappears from the
  second report. Use **diff** to examine individual changes.

Run `python3 tools/test_aurora_upstream.py` from this repository for tests.
