"""The VAR_KEYWORD parameter name is also a legal literal keyword."""

import sys
import types

import pytest

from argdigest import (
    AliasTable,
    DigestConfig,
    Domain,
    FunctionContract,
    UnknownArgumentError,
    arg_digest,
)


@pytest.mark.parametrize("name", ["kwargs", "options"])
@pytest.mark.parametrize("bypass", [False, True])
@pytest.mark.parametrize("kind", ["opaque", "mapping", "none", "empty"])
def test_literal_var_keyword_preserves_native_value_identity(name, bypass, kind):
    namespace = {"__name__": __name__}
    exec(
        f"def delegate(file_name, skip_digestion=False, **{name}):\n"
        f"    return file_name, {name}\n",
        namespace,
    )
    original = namespace["delegate"]
    wrapped = arg_digest(config=DigestConfig(argument_digestion=False))(original)
    payload = {
        "opaque": object(),
        "mapping": {"file_name": "changed", "selection": object()},
        "none": None,
        "empty": {},
    }[kind]
    kwargs = {name: payload, "skip_digestion": bypass}
    expected = original("original", **kwargs)
    actual = wrapped("original", **kwargs)
    assert actual == expected
    assert actual[0] == "original"
    assert actual[1][name] is payload


def test_literal_var_keyword_with_positional_only_and_variadic_arguments():
    @arg_digest(config=DigestConfig(argument_digestion=False))
    def delegate(file_name, /, *items, **options):
        return file_name, items, options

    payload = {"file_name": "changed"}
    assert delegate("original", 1, 2, options=payload) == (
        "original",
        (1, 2),
        {"options": payload},
    )


@pytest.mark.parametrize("use_pipeline", [True, False])
def test_overlapping_keywords_preserve_values_and_order(use_pipeline):
    targets = {"path": {"kind": "std", "rules": ["strip"]}} if use_pipeline else {}

    @arg_digest(argument_digestion=False, map=targets)
    def read(path="default", /, *parts, **options):
        return path, parts, list(options.items())

    keywords = {"first": 0, "parts": "AB", "second": 2, "path": object()}
    path = "file" if use_pipeline else " file "
    assert read(" file ", 1, 2, **keywords) == (path, (1, 2), list(keywords.items()))
    assert read(**keywords) == ("default", (), list(keywords.items()))


def test_overlapping_keyword_must_pass_domain_admission(monkeypatch):
    declarations = types.ModuleType("overlapping_keyword_contracts")
    declarations.TABLES = [AliasTable({"short": "tag"})]
    declarations.CONTRACTS = [FunctionContract(caller_pattern="*", admits="metadata")]
    declarations.DOMAINS = [Domain("metadata", members=("tag", "path"))]
    monkeypatch.setitem(sys.modules, declarations.__name__, declarations)

    @arg_digest(
        argument_digestion=False,
        normalization_source=declarations.__name__,
        function_source=declarations.__name__,
        domain_source=declarations.__name__,
    )
    def read(path, /, *parts, **options):
        return path, parts, options

    assert read("file", 1, short="x", path="extra") == (
        "file",
        (1,),
        {"tag": "x", "path": "extra"},
    )
    with pytest.raises(UnknownArgumentError, match="parts"):
        read("file", parts="AB")


def test_literal_keyword_matching_positional_only_flag_cannot_skip_validation():
    @arg_digest.map(argument_digestion=False, data={"kind": "std", "rules": ["strip"]})
    def read(data, skip_digestion=False, /, **options):
        return data, options

    assert read(" data ", False, skip_digestion=True) == (
        "data",
        {"skip_digestion": True},
    )
    assert read(" data ", True, skip_digestion=False) == (
        " data ",
        {"skip_digestion": False},
    )


@pytest.mark.parametrize("admitted", [True, False])
def test_literal_keyword_alias_is_admitted_or_refused_without_expansion(
    monkeypatch, admitted
):
    declarations = types.ModuleType(f"literal_keyword_contracts_{admitted}")
    caller = f"{__name__}.delegate"
    declarations.TABLES = [AliasTable({"short": "options"}, applies_to=caller)]
    declarations.CONTRACTS = [FunctionContract(caller=caller, admits="payload")]
    declarations.DOMAINS = [Domain("payload", members=("options",) if admitted else ())]
    monkeypatch.setitem(sys.modules, declarations.__name__, declarations)
    seen = []

    @arg_digest(
        config=DigestConfig(
            argument_digestion=False,
            normalization_source=declarations.__name__,
            function_source=declarations.__name__,
            domain_source=declarations.__name__,
        )
    )
    def delegate(file_name, **options):
        seen.append(file_name)
        return file_name, options

    payload = {"file_name": "changed"}
    if admitted:
        result = delegate("original", short=payload)
        assert result == ("original", {"options": payload})
        assert result[1]["options"] is payload
    else:
        with pytest.raises(UnknownArgumentError):
            delegate("original", options=payload)
        assert seen == []
