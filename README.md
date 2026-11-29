# se-pylib

```sh
git clone https://github.com/<owner>/<repository> se-pylib && cd se-pylib && ./RUNME.sh --version
```

That line gets se-pylib, installs what the machine lacks and prints the library's version; it
exits non-zero when anything is broken. The [full documentation](docs/index.md) starts there;
`<owner>/<repository>` is where you got se-pylib from.

## What it is

Shared Python code for every project SE serves. A project takes it as a uv dependency pinned to a release tag, so its scripts share one
library and depend on nothing above them.

## Read on

- [Upgrading](docs/upgrading.md): the steps across each major release.
- [The agent guide](AGENTS.md): everything here stays publishable.

License: MIT, see [LICENSE](LICENSE).
