import logging
import os
from unittest import mock

import pytest
from pint import get_application_registry

from ucumvert.cli import main_cli, run_cli_app
from ucumvert.xml_util import root


def test_run_cli_app_no_args_entrypoint(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["ucumvert"])
    run_cli_app()
    captured = capsys.readouterr()
    assert "usage: ucumvert" in captured.out


def test_run_cli_app_no_args(capsys):
    run_cli_app([])
    captured = capsys.readouterr()
    assert "usage: ucumvert" in captured.out


def test_main_unknown_arg(capsys):
    with pytest.raises(SystemExit) as exc_info:
        main_cli(["--unknown-arg"])
    assert exc_info.value.code == 2  # noqa: PLR2004
    captured = capsys.readouterr()
    assert "ucumvert: error: unrecognized arguments: --unknown-arg" in captured.err


def test_main_version(capsys):
    main_cli(["--version"])
    captured = capsys.readouterr()
    assert captured.out.startswith("ucumvert")


def test_run_interactive_eof_exits_cleanly(monkeypatch, capsys):
    def fake_input(_prompt=""):
        raise EOFError

    monkeypatch.setattr("builtins.input", fake_input)
    main_cli(["--interactive"])
    captured = capsys.readouterr()
    assert "Traceback" not in captured.out
    assert "Traceback" not in captured.err


def test_run_mapping_report_generation(tmp_path):
    dst = tmp_path / "mapping.txt"
    main_cli(["--mapping_report", str(dst)])
    report = dst.read_text(encoding="utf8").splitlines()
    # "G" is both a prefix (giga) and a unit (gauss); prefixes are listed by code.
    assert "#          G --> giga (default registry)" in report


def test_run_grammar_update(tmp_path):
    dst = tmp_path / "ucum_grammar.lark"
    main_cli(["--grammar_update", str(dst)])
    version, revision_date = root.attrib["version"], root.attrib["revision-date"]
    header = dst.read_text(encoding="utf8").splitlines()[0]
    assert (
        header == f"# Based on UCUM specification (Version {version}, {revision_date})"
    )


def test_grammar_update_runs_before_mapping_report_issue96(monkeypatch, tmp_path):
    # The mapping report parses all UCUM atoms, so it needs the updated grammar.
    calls = []
    monkeypatch.setattr(
        "ucumvert.cli.update_lark_ucum_grammar_file",
        lambda **_: calls.append("grammar_update"),
    )
    monkeypatch.setattr(
        "ucumvert.cli.find_matching_pint_definitions",
        lambda **_: calls.append("mapping_report"),
    )
    main_cli(
        [
            "--mapping_report",
            str(tmp_path / "report.txt"),
            "--grammar_update",
            str(tmp_path / "grammar.lark"),
        ]
    )
    assert calls == ["grammar_update", "mapping_report"]


@pytest.mark.parametrize(("pydot_installed"), [(True), (False)])
def test_run_interactive(monkeypatch, capsys, pydot_installed):
    if not pydot_installed:
        monkeypatch.setattr("ucumvert.HAS_PYDOT", False)
    inputs = ["kg", "missing", "q"]
    input_generator = (i for i in inputs)
    monkeypatch.setattr("builtins.input", lambda _: next(input_generator))
    main_cli(["--interactive"])
    captured = capsys.readouterr()
    kilogram = get_application_registry().Quantity(1, "kilogram")
    assert f"--> Pint {kilogram!r}" in captured.out


@mock.patch.dict(os.environ, {"LOGLEVEL": "ERROR"})
def test_valid_config(caplog, tmp_path):
    # Don't remove "temp_config". The fixture avoid global config change.
    dst = tmp_path / "grammar_log.txt"
    main_cli(["-g", str(dst)])
    with caplog.at_level(logging.ERROR):
        main_cli(["-g", str(dst)])
    assert not caplog.text
