# se:template se/software-python-library 1.0.0
"""The library's command line, `python -m se_pylib`: `--version` prints its version.

Slot: the library's own commands, one subcommand each.
"""

from __future__ import annotations

import argparse

from se_pylib import __version__


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="se-pylib", description="Shared Python code for every project SE serves.")
    parser.add_argument("--version", action="version", version=f"se-pylib {__version__}")
    parser.parse_args(argv)
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
