# Contributing to this fork

This repository is a fork of Peering Manager that runs in its own right.
Every change, by a person or a coding agent, goes through the same steps:

1. Make a new branch named by type, for example `fix/<theme>`, `feat/<theme>`,
   `ci/<theme>` or `docs/<theme>`. A change meant for upstream goes on
   `up/<type>/<theme>`, cut from upstream's `main`.
2. Never commit to `main` or push to it. Its ruleset refuses pushes.
3. Open a pull request into `main`.
4. Give it exactly one label: `upstream` if it is meant to be offered
   upstream, `fork-only` if it stays here. The `pr-label` check fails until
   one is set.
5. Merge with a merge commit once the checks pass.

Commits carry no tool attribution (no `Co-authored-by:` or "Generated with"
lines). The full workflow, including how changes are offered upstream, is in
[FORK.md](FORK.md).
