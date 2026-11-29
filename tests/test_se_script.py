"""se_script, the shared part of every script: its parser, run, logging, loader, route, dispatch
and swapped, moved from SE's scripts/se_script.py with its tests (SE's tests/test_code_templates.py)."""

from __future__ import annotations

import argparse
import ast
import logging
import sys
from pathlib import Path

import pytest

from se_pylib import se_script


class Router:
    """The consumer's router as `route` reaches it, `se_components.routed`: it answers `answer`
    and records each call."""

    def __init__(self, answer: int | None) -> None:
        self.answer, self.calls = answer, []

    def routed(self, script: Path, words: list[str], rest: list[str], interactive: bool,
               streamed: bool = False) -> int | None:
        self.calls.append((script, words, rest, interactive, streamed))
        return self.answer


@pytest.fixture
def router(monkeypatch):
    """A router that runs nothing, as SE's with SE_KERN=off, in place of the consumer's se_components."""
    found = Router(None)
    monkeypatch.setitem(sys.modules, "se_components", found)
    return found


def test_se_script_s_parser_adds_the_logging_help_after_the_epilog_and_its_level_reads_the_variable():
    assert se_script.parser(prog="x").epilog == se_script.LOG_HELP
    assert se_script.parser(prog="x", epilog="More.").epilog == f"More.\n\n{se_script.LOG_HELP}"
    assert se_script.level({}) == logging.WARNING
    assert se_script.level({"SE_LOG_LEVEL": " info "}) == logging.INFO
    assert se_script.level({"SE_LOG_LEVEL": "loud"}) == logging.WARNING


def test_se_script_s_help_names_the_log_level_in_the_scripts_own_help(capsys):
    with pytest.raises(SystemExit):
        se_script.parser(prog="probe", description="Probe a thing.").parse_args(["--help"])
    out = " ".join(capsys.readouterr().out.split())
    assert "Probe a thing." in out and " ".join(se_script.LOG_HELP.split()) in out


def test_se_script_run_configures_logging_once_and_answers_the_exit_code(capsys, monkeypatch):
    root = logging.getLogger()
    handlers, level = list(root.handlers), root.level
    monkeypatch.setattr(sys, "argv", ["probe.py"])
    try:
        assert se_script.run(lambda: None, {}) == 0
        assert se_script.run(lambda: 3, {}) == 3
        assert sum(handler.get_name() == "se_script" for handler in root.handlers) == 1
        with pytest.raises(SystemExit):
            se_script.run(lambda: sys.exit(4), {})
        with pytest.raises(ValueError):
            se_script.run(lambda: int("x"), {})
    finally:
        root.handlers[:], root.level = handlers, level
    assert capsys.readouterr().err == ""


def test_se_script_run_logs_the_start_and_the_exit_code_at_debug(capsys, monkeypatch):
    root = logging.getLogger()
    handlers, level = list(root.handlers), root.level
    root.handlers[:] = [handler for handler in handlers if handler.get_name() != "se_script"]
    monkeypatch.setattr(sys, "argv", ["probe.py", "go"])
    try:
        assert se_script.run(lambda: 2, {se_script.LEVEL_VARIABLE: "debug"}) == 2
    finally:
        root.handlers[:], root.level = handlers, level
    lines = capsys.readouterr().err.splitlines()
    assert lines[0] == "probe.py: DEBUG: start: go"
    assert lines[1].startswith("probe.py: DEBUG: exit 2 after ")


def test_se_script_imports_the_standard_library_only():
    """The scripts that may import nothing but the standard library (SE's story_check.py,
    cold_run.py) may import se_script, because it imports nothing else."""
    tree = ast.parse(Path(se_script.__file__).read_text(encoding="utf-8"))
    modules = {alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import)
               for alias in node.names}
    modules |= {node.module.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
    assert modules <= set(sys.stdlib_module_names) | {"__future__"}, modules


def test_se_script_s_loader_loads_a_sibling_once_and_answers_the_running_script(tmp_path, monkeypatch):
    """Every script's `sibling` is se_script's `loader`: the script beside it loaded once under
    its own name, the one running as __main__ where that is it, and nothing left half loaded where
    a module fails to load."""
    (tmp_path / "probe_sibling.py").write_text("LOADS = []\nLOADS.append(1)\n", encoding="utf-8")
    (tmp_path / "probe_broken.py").write_text("raise ValueError('broken')\n", encoding="utf-8")
    (tmp_path / "probe_main.py").write_text("", encoding="utf-8")
    monkeypatch.delitem(sys.modules, "probe_sibling", raising=False)
    sibling = se_script.loader(tmp_path / "caller.py")
    first = sibling("probe_sibling")
    assert sibling("probe_sibling") is first and first.LOADS == [1]
    with pytest.raises(ValueError):
        sibling("probe_broken")
    assert "probe_broken" not in sys.modules
    running = type(sys)("__main__")
    running.__file__ = str(tmp_path / "probe_main.py")
    monkeypatch.setitem(sys.modules, "__main__", running)
    assert sibling("probe_main") is running
    monkeypatch.delitem(sys.modules, "probe_sibling")


def test_se_script_s_loader_loads_a_sibling_from_the_snapshot_a_finder_holds(tmp_path, monkeypatch):
    """Where a finder on sys.meta_path holds a snapshot of the scripts (SE's ScriptSnapshot), the
    sibling comes from the snapshot, not from the file as it is now."""
    path = tmp_path / "probe_snapshot.py"
    path.write_text("NOW = 'file'\n", encoding="utf-8")

    class Snapshot:
        """A finder whose `sources` hold each script's path and source as a command started with them."""

        sources = {"probe_snapshot": (path.resolve(), "NOW = 'snapshot'\n")}

        def find_spec(self, *args):
            return None

        def create_module(self, spec):
            return None

        def exec_module(self, module):
            exec(self.sources[module.__name__][1], module.__dict__)

    monkeypatch.setattr(sys, "meta_path", [Snapshot(), *sys.meta_path])
    monkeypatch.delitem(sys.modules, "probe_snapshot", raising=False)
    assert se_script.loader(tmp_path / "caller.py")("probe_snapshot").NOW == "snapshot"
    monkeypatch.delitem(sys.modules, "probe_snapshot")


def test_se_script_s_route_hands_the_command_to_the_scripts_router(tmp_path, monkeypatch):
    """`route` asks the router beside the script with the words, the rest of argv (main's, else
    the process's) and whether the command is interactive."""
    router = Router(5)
    monkeypatch.setitem(sys.modules, "se_components", router)
    script = tmp_path / "probe.py"
    assert se_script.route(script, ["go"], ["go", "--now"], frozenset({"go"})) == 5
    monkeypatch.setattr(sys, "argv", ["probe.py", "run", "it", "x"])
    assert se_script.route(script, ["run", "it"], None, True, streamed=True) == 5
    assert router.calls == [(script, ["go"], ["--now"], True, False),
                            (script, ["run", "it"], ["x"], True, True)]


def test_se_script_s_dispatch_runs_the_command_and_answers_the_scripts_refusal(router, tmp_path, capsys):
    """`dispatch` runs the parsed command where the router does not; an error of the script's
    `refused` type is its answer, `<script>: <error>` and exit code 1, given as the type or as a
    callable that loads it; any other error is raised."""

    class Refusal(Exception):
        pass

    def refuse(args):
        raise Refusal("not now")

    script = tmp_path / "probe.py"
    ran = argparse.Namespace(command="go", run=lambda args: 7)
    assert se_script.route(script, ["go"], ["go"], frozenset({"go"})) is None
    assert se_script.dispatch(script, ran, ["go"], frozenset()) == 7
    refused = argparse.Namespace(command="go", run=refuse)
    assert se_script.dispatch(script, refused, ["go"], frozenset(), refused=Refusal) == 1
    assert se_script.dispatch(script, refused, ["go"], frozenset(), refused=lambda: Refusal) == 1
    assert capsys.readouterr().err == "probe.py: not now\nprobe.py: not now\n"
    with pytest.raises(Refusal):
        se_script.dispatch(script, refused, ["go"], frozenset(), refused=KeyError)


def test_se_script_s_dispatch_answers_what_the_router_ran(tmp_path, monkeypatch):
    monkeypatch.setitem(sys.modules, "se_components", Router(3))
    never = argparse.Namespace(command="go", run=lambda args: pytest.fail("ran by itself"))
    assert se_script.dispatch(tmp_path / "probe.py", never, ["go"], frozenset({"go"})) == 3


def test_se_script_s_swapped_sets_a_value_for_the_block_and_restores_it_on_an_error():
    """Each door's `use(backend)` is se_script's `swapped` of its BACKEND."""
    holder = type(sys)("holder")
    holder.BACKEND = "real"
    with pytest.raises(RuntimeError), se_script.swapped(holder, "BACKEND", "fake") as value:
        assert (value, holder.BACKEND) == ("fake", "fake")
        raise RuntimeError
    assert holder.BACKEND == "real"


def test_se_script_offers_each_name_its_consumer_uses():
    """SE's scripts and tests use these names of se_script; a rename breaks the consumer."""
    used = {"LEVEL_VARIABLE", "LOADING", "LOG_HELP", "dispatch", "level", "loader", "parser", "route",
            "run", "swapped", "configure"}
    assert used <= set(dir(se_script))
