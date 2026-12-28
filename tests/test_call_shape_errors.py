"""Call-shape refusals retain the Python TypeError catch family."""

import copy
import pickle

import pytest

from argdigest import (
    DigestConfig,
    MissingArgumentError,
    UnknownArgumentError,
    arg_digest,
)
from argdigest.core.errors import (
    ArgumentConsistencyError,
    DigestError,
    FunctionContractError,
)


@pytest.mark.parametrize(
    ("args", "kwargs", "expected_error"),
    [
        ((), {}, UnknownArgumentError),
        ((), {"skip_digestion": False}, UnknownArgumentError),
        ((False,), {}, UnknownArgumentError),
        ((), {"skip_digestion": True}, TypeError),
        ((True,), {}, TypeError),
    ],
)
@pytest.mark.parametrize("mapping", [False, True])
def test_closed_signature_unknown_keyword_is_typeerror_before_body(
    args, kwargs, expected_error, mapping
):
    seen = []
    decorator = arg_digest.map if mapping else arg_digest

    @decorator(
        config=DigestConfig(argument_digestion=False, contract_owner="definition")
    )
    def read(file_name, skip_digestion=False):
        seen.append(file_name)

    with pytest.raises(TypeError, match="typo") as caught:
        read("file.json", *args, typo=True, **kwargs)
    assert seen == []
    assert type(caught.value) is expected_error
    if expected_error is UnknownArgumentError:
        assert isinstance(caught.value, FunctionContractError)
        assert caught.value.code == "ARG-ERR-CONTRACT-001"
        assert caught.value.extra["argname"] == "typo"


def test_positional_bypass_preserves_positional_only_names_in_kwargs():
    @arg_digest(
        skip_param="raw",
        argument_digestion=False,
        map={"path": {"kind": "std", "rules": ["strip"]}},
    )
    def read(path, raw, /, *parts, **options):
        return path, parts, options

    # Python allows the same name in a positional-only slot and in **options.
    assert read(" demo ", True, 1, 2, path="metadata") == (
        " demo ",
        (1, 2),
        {"path": "metadata"},
    )


@pytest.mark.parametrize(
    "keyword", ["fn", "sig", "var_keyword_name", "supplied_out", "extras_out"]
)
def test_binder_option_names_remain_user_keywords(keyword):
    @arg_digest.map(argument_digestion=False, value={"kind": "std", "rules": ["strip"]})
    def read(value, *, fn=None, sig=None, **options):
        return value, fn, sig, options

    payload = object()
    assert read(" data ", **{keyword: payload}) == read.__wrapped__(
        "data", **{keyword: payload}
    )

    @arg_digest()
    def closed(value):
        pytest.fail("unknown keywords must be checked before the call")

    with pytest.raises(UnknownArgumentError, match=keyword):
        closed(1, **{keyword: payload})


@pytest.mark.parametrize("error_type", [UnknownArgumentError, MissingArgumentError])
def test_typed_catalog_errors_keep_existing_catches_and_rebuild(error_type):
    error = error_type(detail="Invalid call shape")
    assert isinstance(error, (TypeError, DigestError))
    assert isinstance(error, TypeError) and isinstance(error, DigestError)
    for rebuilt in (
        type(error)(*error.args),
        copy.deepcopy(error),
        pickle.loads(pickle.dumps(error)),
    ):
        assert type(rebuilt) is error_type
        assert isinstance(rebuilt, TypeError)
        assert rebuilt.code == error.code
        assert rebuilt.args == error.args
    assert not isinstance(ArgumentConsistencyError(), TypeError)
