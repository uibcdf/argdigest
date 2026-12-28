"""Real providers distinguish optional absence from broken and required imports."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
import smonitor

import argdigest

PROBE = """
import importlib.abc, importlib.machinery, json, sys
from io import StringIO

mode = sys.argv[1]
class Broken(importlib.abc.Loader):
    def create_module(self, spec): return None
    def exec_module(self, module):
        if mode == "transitive":
            raise ModuleNotFoundError("missing transitive dependency", name="missing_transitive")
        raise ImportError("BROKEN_BEARTYPE")
class Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname == "beartype":
            if mode in ("absent", "console", "required"):
                raise ModuleNotFoundError("controlled absence", name="beartype")
            return importlib.machinery.ModuleSpec(fullname, Broken())
sys.meta_path.insert(0, Finder())
import smonitor
from smonitor.handlers.console import ConsoleHandler
from smonitor.handlers.memory import MemoryHandler
handler = MemoryHandler()
console = StringIO()
handlers = [ConsoleHandler(console), handler] if mode == "console" else [handler]
smonitor.configure(
    profile="user", level="WARNING" if mode == "console" else "DEBUG",
    handlers=handlers, capture_logging=False, capture_warnings=False,
)
from argdigest import arg_digest, DigestConfig
if mode == "required":
    from depdigest import check_dependency
    try:
        check_dependency("beartype")
    except ImportError:
        pass
    else:
        raise AssertionError("Required dependency did not refuse absence")
else:
    def first(value): return value
    def second(value): return value

    try:
        for function in (first, second):
            target = arg_digest(type_check=True, config=DigestConfig(argument_digestion=False))(function)
            assert target(3) == target(3) == 3
    except ImportError as error:
        assert mode in ("broken", "transitive"), (mode, error)
        assert str(error) == ("BROKEN_BEARTYPE" if mode == "broken" else "missing transitive dependency")
    else:
        assert mode in ("absent", "console"), "Broken optional engine was silently disabled"
events = [
    {"code": event.get("code"), "level": event.get("level"), "caller": event["extra"].get("caller")}
    for event in handler.events
]
codes = [event["code"] for event in events]
if mode in ("absent", "console"):
    warnings = [event for event in events if event["code"] == "ARG-WARN-TYPECHECK-001"]
    assert [(event["level"], event["caller"]) for event in warnings] == [
        ("WARNING", "__main__.first"),
        ("WARNING", "__main__.second"),
    ], warnings
    assert "DEP-ERR-MISS-001" not in codes, events
    assert "beartype" not in sys.modules
elif mode == "required":
    assert "DEP-ERR-MISS-001" in codes, events
else:
    assert "ARG-WARN-TYPECHECK-001" not in codes, events
print(json.dumps({"mode": mode, "events": events, "console": console.getvalue()}))
"""


def _run_probe(tmp_path, mode):
    environment = dict(os.environ)
    source = str(Path(argdigest.__file__).resolve().parents[1])
    environment["PYTHONPATH"] = os.pathsep.join(
        filter(None, (source, environment.get("PYTHONPATH")))
    )
    result = subprocess.run(
        [sys.executable, "-c", PROBE, mode],
        cwd=tmp_path,
        env=environment,
        text=True,
        capture_output=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return json.loads(result.stdout.splitlines()[-1])


@pytest.mark.parametrize("mode", ["absent", "broken", "transitive", "required"])
def test_optional_typecheck_diagnostics_in_fresh_process(tmp_path, mode):
    assert _run_probe(tmp_path, mode)["mode"] == mode


def test_missing_beartype_console_notice_respects_provider_capability(tmp_path):
    # Two decorations and four successful calls produce exactly two structured
    # events on every provider. Only the user console may combine the notices.
    console = _run_probe(tmp_path, "console")["console"]
    validate = getattr(smonitor, "validate_project_config", None)
    invalid_notice = {"user_message": "Notice", "user_console_once": "yes"}
    supports_once = validate is not None and any(
        "user_console_once" in error
        for error in validate({"CODES": {"TEST-W001": invalid_notice}})
    )
    notices = console.count("Type checks are disabled")
    if supports_once:
        assert notices == 1, console
    else:
        assert 1 <= notices <= 2, console
    assert console.count("Install 'beartype'") == notices, console
