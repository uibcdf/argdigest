from __future__ import annotations

import importlib
from textwrap import dedent

import pytest

from argdigest import arg_digest, argument_digest
from argdigest.core.config import DigestConfig


def test_runtime_config_overrides_env_config(monkeypatch):
    monkeypatch.setenv("ARGDIGEST_CONFIG", "tests.mock_molsysmt._argdigest")

    @argument_digest("selection")
    def digest_selection(selection, caller=None):
        return f"decorator:{selection}"

    @arg_digest(config=DigestConfig(digestion_style="decorator", strictness="ignore"))
    def f(selection):
        return selection

    assert f("A") == "decorator:A"


def test_env_config_overrides_auto_module_config(tmp_path, monkeypatch):
    pkg_dir = tmp_path / "tmpautopkg"
    pkg_dir.mkdir()
    (pkg_dir / "__init__.py").write_text("", encoding="utf-8")
    (pkg_dir / "_argdigest.py").write_text(
        dedent(
            """
            DIGESTION_STYLE = "decorator"
            STRICTNESS = "ignore"
            """
        ),
        encoding="utf-8",
    )
    (pkg_dir / "api.py").write_text(
        dedent(
            """
            from argdigest import arg_digest

            @arg_digest()
            def f(selection):
                return selection
            """
        ),
        encoding="utf-8",
    )

    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.setenv("ARGDIGEST_CONFIG", "tests.mock_molsysmt._argdigest")

    api = importlib.import_module("tmpautopkg.api")
    assert api.f("protein") == "Selection: protein, Syntax: None"


@pytest.mark.parametrize("mode", ["auto", "env", "explicit"])
@pytest.mark.parametrize(
    "failure",
    ["import missing_argdigest_dependency", "raise ImportError('broken setting')"],
)
def test_existing_config_import_error_propagates(tmp_path, monkeypatch, mode, failure):
    name = f"review_config_{mode}_{failure.split()[0]}"
    package = tmp_path / name
    package.mkdir()
    (package / "__init__.py").touch()
    (package / "_argdigest.py").write_text(failure, encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.delenv("ARGDIGEST_CONFIG", raising=False)

    def read(selection="all", **options):
        pytest.fail("a broken configuration must never reach the body")

    module = f"{name}._argdigest"
    if mode == "auto":
        read.__module__ = name
    elif mode == "env":
        monkeypatch.setenv("ARGDIGEST_CONFIG", module)
    settings = {"config": module} if mode == "explicit" else {}
    with pytest.raises(
        ImportError, match="missing_argdigest_dependency|broken setting"
    ):
        arg_digest(**settings)(read)


def test_explicit_missing_config_is_an_error():
    with pytest.raises(ModuleNotFoundError, match="absent_argdigest_config"):
        arg_digest(config="absent_argdigest_config")(lambda: None)


def test_missing_environment_config_preserves_discovery(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGDIGEST_CONFIG", "absent_argdigest_project.settings")
    package = tmp_path / "fallback_host"
    package.mkdir()
    (package / "__init__.py").touch()
    (package / "_argdigest.py").write_text('SKIP_PARAM = "raw"', encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))

    def query(selection):
        return selection

    query.__module__ = "fallback_host.api"
    assert arg_digest()(query).digestion_plan.skip_param == "raw"
