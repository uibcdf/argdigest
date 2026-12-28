import subprocess
import sys
import types

import pytest

from argdigest.cli import audit_module, main
from argdigest.core.decorator import DigestionPlan


def test_audit_module_import_error(capsys, monkeypatch):
    def _boom(_name):
        raise ImportError("missing")

    monkeypatch.setattr("argdigest.cli.importlib.import_module", _boom)

    audit_module("missing.module")
    out, _ = capsys.readouterr()
    assert "Could not import module 'missing.module'" in out


def test_audit_module_reports_digestion_plan(capsys, monkeypatch):
    module = types.ModuleType("fake_module")

    def decorated():
        return None

    decorated.digestion_plan = DigestionPlan(
        strictness="warn",
        skip_param="skip_digestion",
        profiling=False,
        contract_owner="definition",
        contract_caller="fake_module.decorated",
        digesters={"selection": object()},
        pipeline_targets={"syntax": {"kind": "std", "rules": ["is_str"]}},
    )
    module.decorated = decorated

    monkeypatch.setattr("argdigest.cli.importlib.import_module", lambda _name: module)

    audit_module("fake.module")
    out, _ = capsys.readouterr()
    assert "Audit Report for module: fake.module" in out
    assert "Function: decorated" in out
    assert "Argument Digestion Selection: None" in out
    assert "Argument Digestion Enabled: True" in out
    assert "Contract Owner: definition" in out
    assert "Declared Contract Caller: fake_module.decorated" in out
    assert "Argument Digesters: ['selection']" in out
    assert "kind='std'" in out


def test_cli_main_prints_help_without_command(capsys, monkeypatch):
    monkeypatch.setattr("sys.argv", ["argdigest"])
    main()
    out, _ = capsys.readouterr()
    assert "Available commands" in out


def test_cli_agent_error_path(capsys, monkeypatch):
    def _raise(_module):
        raise RuntimeError("generation failed")

    monkeypatch.setattr(
        "sys.argv", ["argdigest", "agent", "init", "--module", "argdigest"]
    )
    monkeypatch.setattr("argdigest.core.agent_docs.generate_agent_docs", _raise)
    assert main() == 1

    out, _ = capsys.readouterr()
    assert "Error: generation failed" in out


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        (["audit", "argdigest"], 0),
        (["audit", "absent_argdigest_project"], 1),
        (["agent", "init", "--module", "absent_argdigest_project"], 1),
    ],
)
def test_cli_process_exit_status(args, expected, tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "argdigest.cli", *args],
        text=True,
        capture_output=True,
        timeout=20,
        cwd=tmp_path,
    )
    assert result.returncode == expected, result.stdout + result.stderr
    assert ("Could not import module" in result.stdout) == bool(expected)


def test_cli_health_failure_returns_nonzero(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["argdigest", "health-check"])
    monkeypatch.setattr(
        "argdigest.cli.run_health_check",
        lambda: {"bad": {"ok": False}, "good": {"ok": True}},
    )
    assert main() == 1
    out = capsys.readouterr().out
    assert "bad: FAIL" in out and "good: PASS" in out


def test_explicit_audit_reports_unknown_rules_without_running_them(monkeypatch, capsys):
    from argdigest import arg_digest

    def never_run(value, context):
        pytest.fail("auditing must not execute a rule")

    class Model:
        @classmethod
        def model_validate(cls, value):
            pytest.fail("auditing must not construct a model")

    module = types.ModuleType("audited_module")
    monkeypatch.setitem(sys.modules, module.__name__, module)
    rules = ["strip", Model, never_run]
    module.read = arg_digest.map(path={"kind": "std", "rules": rules})(
        lambda path: path
    )
    assert audit_module(module.__name__) == 0
    assert "Unregistered" not in capsys.readouterr().out

    rules.append("strpi")
    assert audit_module(module.__name__) == 1
    output = capsys.readouterr().out
    assert "Unregistered rule 'strpi' for read.path" in output
    assert "kind='std'" in output
