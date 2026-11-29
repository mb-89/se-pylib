# se-pylib

Shared Python code for every project SE serves.

- [Upgrading](upgrading.md): the steps across each major release.
- [The agent guide](../AGENTS.md): the rules every change here follows.

## Features

Every feature has a consumer: a repository asks for it, and the feature's docstring names that
request, `Requested by: <owner>/<repository>#<issue>`, so nothing in the library is dead code. A
feature that reaches a door (a process, a shell, the network) ships its fake beside it, held to
the real door by one contract test. The library's tests hold both rules.

- `se_pylib.se_script`: the shared part of every script, its help and its logging. A script
  builds its parser with `se_script.parser(...)` and ends with
  `raise SystemExit(se_script.run(main))`; its docstring says the rest. Requested by SE.
