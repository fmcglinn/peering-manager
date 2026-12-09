# Working in this repository

This is a fork of Peering Manager. Its change workflow is in
`.github/FORK.md`; read the "Making a change" section before changing
anything. In short:

- Never commit on `main` and never push to it. Start every change on a new
  branch: `git switch -c <type>/<theme> origin/main`, where `<type>` is `fix`,
  `feat`, `ci`, `docs`, `refactor` and so on.
- A change meant for upstream goes on `up/<type>/<theme>`, cut from
  `upstream/main`, and follows "Offering a group upstream" in FORK.md.
- Open the pull request into `main` with exactly one label:
  `gh pr create --label upstream` or `gh pr create --label fork-only`.
  The `pr-label` check fails without one.
- Commit messages carry no tool attribution: no `Co-authored-by:`,
  `Assisted-by:` or "Generated with" lines.
- Don't edit upstream's own files for fork purposes. Fork-only files are
  `.github/workflows/fork-*.yml`, `.github/FORK.md`, `.github/CONTRIBUTING.md`
  and this file.
