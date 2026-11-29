# se:template se/software-python-library 1.0.0
"""The library's own tests. Slot: one test file per module."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

from se_pylib import __version__
from se_pylib.__main__ import main

ROOT = Path(__file__).resolve().parents[1]


def test_its_version_is_the_one_release_toml_names():
    release = tomllib.loads((ROOT / "release.toml").read_text(encoding="utf-8"))
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert __version__ == release["version"] == project["project"]["version"]


def test_its_command_line_prints_its_version(capsys):
    with pytest.raises(SystemExit) as done:
        main(["--version"])
    assert done.value.code == 0
    assert capsys.readouterr().out.strip() == f"se-pylib {__version__}"
