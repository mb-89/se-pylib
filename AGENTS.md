# Agent guide (se-pylib)

Shared Python code for every project SE serves.

- This repository is open source and publishable at any time: SE's public check runs on every
  commit and push (SE's AGENTS.md "Public safety"); use generic names (`<name>`, `alice`,
  `example.com`).
- One owner per fact; everything else links to it.
- No backwards compatibility unless asked.
- SE works on this repository at the SE that runs; `se.toml` holds its settings for it.
- Work arrives as work issues and leaves as pull requests whose description is the field report;
  only the integrator writes `main`.
- The tests, their command and their budget are `se.toml` `[tests]`; `.github/workflows/check.yml`
  runs them as `check`, the one check `main`'s ruleset requires.
- `.github/settings.toml` holds this repository's GitHub settings; `se new repo` applies them and
  reports each one GitHub holds differently.
- Upgrading across a major release is [docs/upgrading.md](docs/upgrading.md).
