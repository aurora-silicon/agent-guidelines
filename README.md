# Aurora Silicon agent guidelines

[AGENTS.md](AGENTS.md) is the entry point for contributors.
[Maintainers](maintainers/README.md) own review and triage.
The [technical knowledge base](docs/kb/README.md) records hardware facts
and qualified behaviour.

The [organisation templates](https://github.com/aurora-silicon/.github)
set the shared PR and issue format. Repository workflows run the available
checks. Owners apply repository roles and rulesets with
[`tools/gh-access-apply.sh`](tools/gh-access-apply.sh). Propose policy changes
in this repository and obtain a human Owner's sign-off for Owner-level changes.

## Open questions

1. *(Resolved 2026-11-25.)* The `aura` testing and collaboration notes stay in aura as repo specifics; their general points are rulebook defaults ("Test end to end first").
2. **Licensing:** licensing is stated as GPL-2.0-only for all Aurora contributions. Is that right for repos whose base licence differs (mesa is MIT, u-boot is GPL-2.0-or-later)?
3. **Kernel upstreaming:** if a project we submit to requires an AI-disclosure tag, does its rule override ours for that submission?
4. **Undefined terms:** speaker protection is a hard rule with one line. Does it need detail (what counts as weakening protection)? ("Shared branches" is now defined in [`policy/branching-and-releases.md`](policy/branching-and-releases.md).)
5. **Dead-man:** the example is macOS-side (`shutdown -r +N`, `caffeinate`, `pmset`). What is the required dead-man for a Linux or bare aura test boot?
6. **Firmware pin:** the firmware pin (macOS 27.2) has no linked decision document.
7. **Safety's home:** hardware safety lives in `policy/tracing-guidelines.md`, which is an odd place for it. Should it move to its own page?
8. **Asahi naming:** the Borealis rename is decided; the rename of the remaining Asahi/m1n1-derived names (for example the `m1n1` repo) is still in progress.
9. **Glossary:** the Stage 1/2, 1TR, stub, proxyclient and fleet-kernel entries need a check by someone who owns the boot chain.

## Licence

The text in this repository is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reuse and adapt it in your own projects; please credit Aurora Silicon.
