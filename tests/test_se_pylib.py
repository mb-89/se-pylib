# se:template se/software-python-library 1.0.0
"""The library's own tests. Slot: one test file per module."""

from __future__ import annotations

import ast
import re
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


#: The library's own start, which no request added: the template's package and command line.
OWN = {"__init__.py", "__main__.py"}
#: The marker each feature's docstring carries: the request that added it, its consumer.
REQUESTED_BY = re.compile(r"^Requested by: [\w.-]+/[\w.-]+#\d+", re.MULTILINE)


def features() -> list[Path]:
    """Each module of the library a request added: every one but the library's own start."""
    return sorted(path for path in (ROOT / "src" / "se_pylib").glob("*.py") if path.name not in OWN)


def test_each_feature_names_the_request_that_added_it():
    """No feature without a consumer: each module's docstring names its request,
    `Requested by: <owner>/<repository>#<issue>`."""
    assert features()
    for path in features():
        docstring = ast.get_docstring(ast.parse(path.read_text(encoding="utf-8"))) or ""
        assert REQUESTED_BY.search(docstring), f"{path.name}: no `Requested by:` line in its docstring"
