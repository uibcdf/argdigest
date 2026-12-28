from __future__ import annotations

import inspect
import threading
from collections.abc import Mapping
from dataclasses import dataclass, field
from functools import wraps
from typing import Any, Callable

from smonitor import signal

from .._private.smonitor.emitter import diagnostic_failure, type_check_skipped, warn
from .argument_loader import load_argument_digesters, resolve_standardizer
from .argument_registry import ArgumentRegistry
from .caller import resolve_contract_owner
from .config import DigestConfig, discover_config, resolve_config
from .context import Context
from .diagnostics import detailed_diagnostics, diagnostic_scope, resolve_capture_policy
from .errors import (
    ArgumentConsistencyError,
    DigestNotDigestedError,
    DigestNotDigestedWarning,
    DigestValueError,
    FunctionContractError,
    FunctionContractWarning,
    MissingArgumentError,
    StandardizerContractError,
    UnknownArgumentError,
)
from .function_contract import ContractRegistry, check_contract, default_contract
from .function_loader import load_domains, load_function_contracts, load_normalization
from .logger import get_logger
from .normalization import NormalizationRegistry, apply_normalization
from .registry import Registry
from .utils import BindingTemplate, bind_call, build_call

_UNSET = object()
logger = get_logger()


def _resolve_owner_module(fn: Callable[..., Any], args: tuple[Any, ...]) -> str:
    """Resolve the logical owner module of a decorated callable.

    For methods (``__qualname__`` is ``Class.method``) the logical owner is the
    *runtime* class of the bound instance, which may differ from the module where
    the function was physically defined — e.g. classes assembled from mixins
    living in separate modules. Resolving from ``type(self)`` reports the class's
    real module without requiring module-level ``__name__`` spoofing in the
    defining files. Free functions keep their defining module.
    """
    qualname = getattr(fn, "__qualname__", "") or ""
    if args and "." in qualname and "<locals>" not in qualname:
        owner = type(args[0])
        if isinstance(owner, type) and hasattr(owner, fn.__name__):
            module = getattr(owner, "__module__", None)
            if isinstance(module, str) and module:
                return module
    return fn.__module__


def _display_qualname(
    fn: Callable[..., Any], args: tuple[Any, ...], implicit_receiver: str | None
) -> str:
    """Name the runtime method owner without changing the contract lookup key."""
    if implicit_receiver and args:
        owner = args[0] if isinstance(args[0], type) else type(args[0])
        return f"{owner.__module__}.{owner.__name__}.{fn.__name__}"
    name = fn.__qualname__.split(".<locals>.")[-1]
    return f"{fn.__module__}.{name}"


# Global cache for digester metadata to avoid redundant inspect.signature calls
# (fn_dig, argname) -> (sig, value_param)
_DIGESTER_METADATA_CACHE: dict[tuple[Callable, str], tuple[inspect.Signature, str]] = {}
_DIGESTER_METADATA_LOCK = threading.RLock()


def _normalize_strictness(strictness: str) -> str:
    value = strictness.lower()
    if value in ("error", "raise"):
        return "error"
    if value in ("warn", "warning"):
        return "warn"
    if value in ("ignore", "silent", "none"):
        return "ignore"
    raise ValueError(
        "strictness must be one of: error/raise, warn/warning, ignore/silent/none"
    )


def _resolve_value_param(
    sig: inspect.Signature,
    argname: str,
    *,
    caller: str | None = None,
    digester: Callable | None = None,
) -> str:
    if argname in sig.parameters:
        return argname
    candidates = [p for p in sig.parameters if p not in {"caller", "qualname"}]
    if len(candidates) == 1:
        return candidates[0]
    identity = "configured digester"
    if digester is not None and detailed_diagnostics():
        # Diagnostic-only attributes must not reject a valid signature or
        # replace the intended configuration error when a label is unavailable.
        try:
            owner = digester if inspect.isroutine(digester) else type(digester)
            module = getattr(owner, "__module__", "")
            name = getattr(owner, "__qualname__", "configured digester")
            identity = (
                ".".join(part for part in (module, name) if type(part) is str)
                or identity
            )
        except Exception:
            pass
    raise DigestNotDigestedError(
        code="ARG-ERR-DIGESTER-001",
        context=Context(
            function_name=caller or "digester metadata inspection",
            argname=argname,
            value=None,
        ),
        digester=identity,
        parameters=", ".join(sig.parameters),
    )


def get_digester_metadata(
    fn_dig: Callable, argname: str, *, caller: str | None = None
) -> tuple[inspect.Signature, str]:
    key = (fn_dig, argname)
    with _DIGESTER_METADATA_LOCK:
        if key not in _DIGESTER_METADATA_CACHE:
            sig_dig = inspect.signature(fn_dig)
            value_param = _resolve_value_param(
                sig_dig, argname, caller=caller, digester=fn_dig
            )
            _DIGESTER_METADATA_CACHE[key] = (sig_dig, value_param)
        return _DIGESTER_METADATA_CACHE[key]


@dataclass
class DigestionPlan:
    """Stores pre-calculated digestion logic for a specific function."""

    digesters: dict[str, Callable[..., Any]] = field(default_factory=dict)
    # Target arguments for pipelines: argname -> {kind, rules}
    pipeline_targets: dict[str, dict[str, Any]] = field(default_factory=dict)
    # Metadata for the plan
    strictness: str = "warn"
    skip_param: str = "skip_digestion"
    standardizer: Callable[[str, dict], dict] | None = None
    enable_argument_digestion: bool = True
    profiling: bool = False
    var_keyword_name: str | None = None
    signature: inspect.Signature | None = None
    # Axis 1: the function argument contract.
    normalization: "NormalizationRegistry | None" = None
    contracts: "ContractRegistry | None" = None
    domains: dict[str, Any] = field(default_factory=dict)
    unknown_argument: str = "error"
    # Precomputed once per decorated function; rebuilding it per call was measurable.
    signature_parameter_names: frozenset[str] = field(default_factory=frozenset)
    # Whether calling back with `**bound` would lose part of the call. Decided once at
    # decoration time so the common signature keeps the single dict unpack it had.
    requires_call_shape: bool = False
    capture_policy: Any = None
    argument_digestion: bool | None = None
    contract_owner: str | None = None
    contract_caller: str | None = None


def _hashable_source(source: Any) -> Any:
    """lru_cache keys must be hashable; a list of sources becomes a tuple."""

    if isinstance(source, list):
        return tuple(source)
    return source


_CONTRACT_ERRORS = {
    "unknown_argument": UnknownArgumentError,
    "missing_argument": MissingArgumentError,
    "mutually_exclusive": ArgumentConsistencyError,
    "co_required": ArgumentConsistencyError,
}


def _invoke(
    plan: "DigestionPlan",
    fn_to_wrap: Callable[..., Any],
    bound: dict[str, Any],
    extras: dict[str, Any],
    original_kwargs: dict[str, Any],
) -> Any:
    """Call the wrapped function with the arguments digestion produced.

    Most signatures can be called back with `**bound`, and are: one dict unpack. A
    signature carrying `*args` or a positional-only parameter cannot, because neither
    has a keyword form, so its call is reconstructed instead. Which of the two applies
    is a property of the signature, decided once at decoration time.
    """

    if not plan.requires_call_shape or plan.signature is None:
        return fn_to_wrap(**bound)
    call_args, call_kwargs = build_call(plan.signature, bound)
    if extras and plan.var_keyword_name:
        # These literal keywords share names with positional slots. Restore
        # their values and insertion order only on calls with such overlaps.
        call_kwargs.update(extras)
        ordered = {k: call_kwargs.pop(k) for k in original_kwargs if k in call_kwargs}
        ordered.update(call_kwargs)
        call_kwargs = ordered
    return fn_to_wrap(*call_args, **call_kwargs)


def _enforce_function_contract(
    plan: "DigestionPlan",
    caller: str,
    fn: Callable[..., Any],
    bound: dict[str, Any],
    extras: dict[str, Any],
    supplied: set[str],
    display_name: str | None = None,
) -> None:
    """Axis 1: hold the call to the function's argument contract.

    Runs after the standardizer, so aliases have already become their canonical names
    and a legitimate alias is never mistaken for a typo, and before digestion, because
    there is no point validating the value of an argument that should not be there.
    """

    if plan.contracts is None or plan.signature is None:
        return

    contract = plan.contracts.resolve(caller)
    if contract is None:
        contract = default_contract(caller, plan.var_keyword_name is not None)

    signature_parameters = plan.signature_parameter_names
    candidate_extras = list(extras)
    if plan.var_keyword_name is not None:
        # Only a function declaring **kwargs can carry extras inside `bound`; for a closed
        # signature they were already set aside by bind_arguments, so scanning `bound`
        # would be a guaranteed-empty pass over every argument on every call.
        candidate_extras.extend(
            name for name in bound if name not in signature_parameters
        )

    # The overwhelmingly common call is a correct one to a closed signature: no extra
    # keyword, and a contract with nothing else to assert. There is then nothing that
    # could be violated, so the stage costs one lookup and returns.
    if not candidate_extras and not contract.has_rules_beyond_admission():
        return

    defaulted = signature_parameters - supplied
    present = (set(bound) - defaulted) | set(extras)

    violations = check_contract(
        contract,
        display_name or caller,
        signature_parameters,
        candidate_extras,
        plan.domains,
        present,
        bound=bound,
    )
    if not violations:
        return

    for violation in violations:
        ctx_error = Context(
            function_name=display_name or caller,
            argname=violation.keyword or "unknown",
            value=bound.get(violation.keyword) if violation.keyword else None,
            all_args=bound,
        )
        # A contract naming a domain nobody registered is a declaration bug in the
        # consumer library, not a mistake by whoever made the call. Silencing it would
        # quietly weaken every check that contract was meant to perform.
        if violation.kind == "unknown_domain":
            raise FunctionContractError(
                context=ctx_error, detail=violation.message, guess=violation.hint
            )
        if plan.unknown_argument == "ignore":
            continue
        if plan.unknown_argument == "warn":
            warn(
                FunctionContractWarning(
                    context=ctx_error, detail=violation.message, guess=violation.hint
                )
            )
            continue
        raise _CONTRACT_ERRORS[violation.kind](
            context=ctx_error, detail=violation.message, guess=violation.hint
        )


def arg_digest(
    *,
    kind: str | None = None,
    rules: list[str] | None = None,
    map: dict[str, dict] | None = None,
    digestion_source: str | list[str] | None | object = _UNSET,
    digestion_style: str | object = _UNSET,
    standardizer: Any | object = _UNSET,
    strictness: str | object = _UNSET,
    unknown_argument: str | object = _UNSET,
    function_source: str | list[str] | None | object = _UNSET,
    normalization_source: str | list[str] | None | object = _UNSET,
    domain_source: str | list[str] | None | object = _UNSET,
    skip_param: str | object = _UNSET,
    config: DigestConfig | str | None | object = _UNSET,
    type_check: bool = False,
    puw_context: dict[str, Any] | None = None,
    profiling: bool | object = _UNSET,
    capture_policy: Any | object = _UNSET,
    argument_digestion: bool | None | object = _UNSET,
    **digestion_params: Any,
):
    def deco(fn: Callable[..., Any]):
        if isinstance(fn, classmethod):
            return classmethod(deco(fn.__func__))
        if isinstance(fn, staticmethod):
            return staticmethod(deco(fn.__func__))
        # Resolve effective parameters
        if (
            config is _UNSET
            and digestion_source is _UNSET
            and digestion_style is _UNSET
        ):
            cfg = discover_config(fn.__module__.split(".", 1)[0])
        else:
            cfg = resolve_config(None if config is _UNSET else config)

        selected_policy = (
            cfg.capture_policy if capture_policy is _UNSET else capture_policy
        )
        policy = resolve_capture_policy(selected_policy)
        # Provider/dependency instrumentation during construction must inherit the
        # same restriction as the callable's outermost signal.
        with diagnostic_scope(policy):
            return build(fn, cfg, policy)

    def build(fn, cfg, policy):
        fn_to_wrap = fn
        if type_check:
            type_checker = _load_beartype()
            if type_checker is None:
                type_check_skipped(f"{fn.__module__}.{fn.__name__}")
            else:
                fn_to_wrap = type_checker(fn)

        eff_source = (
            cfg.digestion_source if digestion_source is _UNSET else digestion_source
        )
        eff_style = (
            cfg.digestion_style if digestion_style is _UNSET else digestion_style
        )
        eff_standardizer = cfg.standardizer if standardizer is _UNSET else standardizer
        eff_strictness = _normalize_strictness(
            cfg.strictness if strictness is _UNSET else strictness
        )
        eff_skip_param = cfg.skip_param if skip_param is _UNSET else skip_param
        eff_profiling = cfg.profiling if profiling is _UNSET else profiling
        eff_argument_digestion = (
            cfg.argument_digestion
            if argument_digestion is _UNSET
            else argument_digestion
        )
        if (
            eff_argument_digestion is not None
            and type(eff_argument_digestion) is not bool
        ):
            raise DigestValueError(
                detail="argument_digestion must be None, True or False."
            )
        eff_function_source = (
            cfg.function_source if function_source is _UNSET else function_source
        )
        eff_domain_source = (
            cfg.domain_source if domain_source is _UNSET else domain_source
        )
        eff_normalization_source = (
            cfg.normalization_source
            if normalization_source is _UNSET
            else normalization_source
        )
        eff_unknown_argument = _normalize_strictness(
            cfg.unknown_argument if unknown_argument is _UNSET else unknown_argument
        )

        effective_puw_context = {**(cfg.puw_context or {}), **(puw_context or {})}

        # Pre-load digesters
        if eff_argument_digestion is False:
            available_digesters = {}
        elif eff_style == "decorator":
            available_digesters = ArgumentRegistry.get_all()
        else:
            available_digesters = load_argument_digesters(eff_source, eff_style)

        # Default behavior for pure pipeline usage:
        # when users do not configure argument-centric digestion and no digesters are discovered,
        # skip argument digestion pass to avoid non-actionable warnings.
        explicit_argdigestion_config = any(
            x is not _UNSET
            for x in (
                digestion_source,
                digestion_style,
                standardizer,
                strictness,
                config,
            )
        )
        enable_argument_digestion = not (
            not explicit_argdigestion_config
            and eff_style == "auto"
            and eff_source is None
            and not available_digesters
            and eff_standardizer is None
        )
        if eff_argument_digestion is not None:
            enable_argument_digestion = eff_argument_digestion

        # Axis 1 declarations. lru_cache needs hashable sources.
        contracts = load_function_contracts(_hashable_source(eff_function_source))
        domains = load_domains(_hashable_source(eff_domain_source))
        normalization = load_normalization(_hashable_source(eff_normalization_source))

        # Inspect signature once
        signature = inspect.signature(fn)
        var_keyword_name = next(
            (
                p.name
                for p in signature.parameters.values()
                if p.kind == inspect.Parameter.VAR_KEYWORD
            ),
            None,
        )
        # `*args` has no keyword form and a positional-only parameter refuses one, so
        # calling back with `**bound` would lose them. Only those two signatures pay for
        # the reconstruction.
        positional_names = frozenset(
            p.name
            for p in signature.parameters.values()
            if p.kind in (p.POSITIONAL_ONLY, p.VAR_POSITIONAL)
        )

        # Method receivers are supplied by Python's descriptor, not the caller.
        # A free function named ``cls`` is still an ordinary argument.
        implicit_receiver = next(iter(signature.parameters), None)
        owner_name = (
            fn.__qualname__.rsplit(".", 2)[-2] if "." in fn.__qualname__ else ""
        )
        if implicit_receiver != "self" and not (
            implicit_receiver == "cls" and owner_name != "<locals>" and owner_name
        ):
            implicit_receiver = None

        # Build pipeline targets
        pipeline_targets = map or {}
        if kind is not None:
            for p in signature.parameters.values():
                if p.name != implicit_receiver and p.kind not in (
                    inspect.Parameter.VAR_KEYWORD,
                    inspect.Parameter.VAR_POSITIONAL,
                ):
                    if p.name not in pipeline_targets:
                        pipeline_targets[p.name] = {"kind": kind, "rules": rules or []}

        plan = DigestionPlan(
            digesters=available_digesters,
            pipeline_targets=pipeline_targets,
            strictness=eff_strictness,
            skip_param=eff_skip_param,
            standardizer=resolve_standardizer(eff_standardizer),
            enable_argument_digestion=enable_argument_digestion,
            profiling=bool(eff_profiling),
            var_keyword_name=var_keyword_name,
            signature=signature,
            normalization=normalization,
            contracts=contracts,
            domains=domains,
            unknown_argument=eff_unknown_argument,
            signature_parameter_names=frozenset(
                name for name in signature.parameters if name != var_keyword_name
            ),
            requires_call_shape=bool(positional_names),
            capture_policy=policy,
            argument_digestion=eff_argument_digestion,
            contract_owner=cfg.contract_owner,
            contract_caller=resolve_contract_owner(fn, cfg.contract_owner),
        )

        # Resolve the named and positional bypass routes once. A keyword with
        # the same name as a positional-only flag belongs to **options.
        skip_parameter = signature.parameters.get(eff_skip_param)
        skip_index = None
        if skip_parameter is not None and skip_parameter.kind in (
            inspect.Parameter.POSITIONAL_ONLY,
            inspect.Parameter.POSITIONAL_OR_KEYWORD,
        ):
            skip_index = tuple(signature.parameters).index(eff_skip_param)
        keyword_skip = eff_skip_param not in positional_names

        # For a plain signature with no transformations or extra policy, Python
        # can perform binding itself. Keep custom refusals for unknown keywords.
        plain_signature = not (
            enable_argument_digestion
            or pipeline_targets
            or plan.standardizer
            or normalization
            or eff_function_source
            or effective_puw_context
            or plan.profiling
        )
        binding = None if plain_signature else BindingTemplate.prepare(signature)
        signal_options = {"capture_policy": policy} if policy is not None else {}

        @wraps(fn)
        @signal(tags=["digestion"], exception_level="DEBUG", **signal_options)
        def wrapper(*args: Any, **kwargs: Any):
            # Only the literal boolean True may bypass the flag's own digester.
            if (keyword_skip and kwargs.get(eff_skip_param) is True) or (
                skip_index is not None
                and len(args) > skip_index
                and args[skip_index] is True
            ):
                return fn_to_wrap(*args, **kwargs)
            if plain_signature and (
                not kwargs
                or var_keyword_name
                or plan.signature_parameter_names.issuperset(kwargs)
            ):
                return fn_to_wrap(*args, **kwargs)

            logger.debug("Digesting arguments for %s", fn.__name__)
            if plan.profiling:
                wrapper.audit_log = []

            def _run_digestion():
                extras: dict[str, Any] = {}
                # Which names the caller actually wrote, as opposed to the ones
                # `bind_arguments` fills in from the signature's defaults.
                supplied: set[str] = set()
                # A flat name-to-value map cannot hold both a positional value
                # and a literal keyword with the same name. Keep the latter for
                # domain admission and invocation, outside value digestion.
                keywords = kwargs
                if (
                    var_keyword_name
                    and positional_names
                    and not positional_names.isdisjoint(kwargs)
                ):
                    keywords = kwargs.copy()
                    for name in kwargs:
                        if name in positional_names:
                            extras[name] = keywords.pop(name)
                bound = bind_call(
                    signature,
                    args,
                    keywords,
                    var_keyword_name,
                    extras,
                    supplied,
                    binding,
                )
                if bound.get(plan.skip_param, False) is True:
                    # The flag can also default to True in a consumer signature.
                    return fn_to_wrap(*args, **kwargs)
                closed_extras = not var_keyword_name and bool(extras)
                if closed_extras:
                    supplied.update(extras)

                caller = plan.contract_caller
                if caller is None:
                    caller = f"{_resolve_owner_module(fn, args)}.{fn.__name__}"
                qualname = _display_qualname(fn, args, implicit_receiver)
                display_name = qualname if plan.contract_caller is not None else caller

                if plan.normalization:
                    # Binding holds unknown names aside for closed signatures.
                    # Declared aliases must translate them before admission too.
                    normalization_input = (
                        {**bound, **extras} if closed_extras else bound
                    )
                    normalized_supplied: set[str] = set()
                    bound = apply_normalization(
                        plan.normalization,
                        caller,
                        normalization_input,
                        supplied,
                        supplied_out=normalized_supplied,
                    )
                    supplied = normalized_supplied
                    if closed_extras:
                        extras = {
                            name: value
                            for name, value in bound.items()
                            if name not in plan.signature_parameter_names
                        }
                        bound = {
                            name: value
                            for name, value in bound.items()
                            if name in plan.signature_parameter_names
                        }

                if plan.standardizer:
                    standardized = plan.standardizer(caller, bound)
                    if not isinstance(standardized, Mapping):
                        raise StandardizerContractError(
                            detail=f"It returned {type(standardized).__name__} "
                            f"instead of a mapping of arguments.",
                            context=Context(
                                function_name=display_name,
                                argname="-",
                                value=standardized,
                                all_args=bound,
                            ),
                        )
                    bound = dict(standardized)

                # Axis 1 runs here: after names are canonical, before any value is
                # digested.
                _enforce_function_contract(
                    plan,
                    caller,
                    fn,
                    bound,
                    extras,
                    supplied,
                    display_name=display_name,
                )

                digested: dict[str, Any] = {}
                visiting_path: list[str] = []

                def gut(argname: str, visit: Callable[[str, Any], None]) -> None:
                    if argname in digested:
                        return
                    if argname in visiting_path:
                        ctx_error = Context(
                            function_name=fn.__name__,
                            argname=argname,
                            value=bound.get(argname),
                            all_args=bound,
                        )
                        raise DigestNotDigestedError(
                            context=ctx_error,
                            detail=f"Cycle: {' -> '.join(visiting_path + [argname])}.",
                        )
                    visiting_path.append(argname)

                    fn_digest = plan.digesters.get(argname)
                    if fn_digest is None:
                        ctx_error = Context(
                            function_name=fn.__name__,
                            argname=argname,
                            value=bound.get(argname),
                            all_args=bound,
                        )
                        if plan.strictness == "error":
                            raise DigestNotDigestedError(
                                context=ctx_error,
                                detail=f"No digester for '{argname}'.",
                            )
                        if plan.strictness == "warn":
                            # `warn` emits the catalog event and raises the standard
                            # Python warning, so ARG-WARN-MISS-001 reaches SMonitor
                            # while `pytest.warns` and user filters keep working.
                            warn(
                                DigestNotDigestedWarning(
                                    context=ctx_error,
                                    detail=f"No digester for '{argname}'.",
                                )
                            )
                        digested[argname] = bound.get(argname)
                        visiting_path.pop()
                        return

                    # Fetch metadata ON DEMAND (Cached)
                    sig, value_param = get_digester_metadata(
                        fn_digest, argname, caller=display_name
                    )

                    kwargs_for_digest = {}
                    for p_name in sig.parameters:
                        if p_name == value_param:
                            kwargs_for_digest[p_name] = bound.get(argname)
                        elif p_name == "caller":
                            kwargs_for_digest[p_name] = caller
                        elif p_name == "qualname":
                            kwargs_for_digest[p_name] = qualname
                        elif p_name in bound:
                            visit(p_name, visit)
                            kwargs_for_digest[p_name] = digested[p_name]
                        elif p_name in digestion_params:
                            kwargs_for_digest[p_name] = digestion_params[p_name]
                        else:
                            kwargs_for_digest[p_name] = None

                    try:
                        digested[argname] = fn_digest(**kwargs_for_digest)
                    except Exception as e:
                        diagnostic_failure(
                            e, stage="digestion", caller=caller, argname=argname
                        )
                        raise

                    visiting_path.pop()

                if plan.enable_argument_digestion:
                    for argname in bound:
                        if argname != implicit_receiver:
                            gut(argname, gut)
                    bound.update(digested)
                for argname, cfg_pipe in plan.pipeline_targets.items():
                    if argname not in bound:
                        continue
                    # Pass the wrapper's audit_log to the context
                    audit_log = getattr(wrapper, "audit_log", None)
                    ctx = Context(
                        function_name=fn.__name__,
                        argname=argname,
                        value=bound[argname],
                        all_args=bound,
                        audit_log=audit_log,
                        _profiling=plan.profiling,
                    )
                    # Use the kind and rules from the specific target config
                    eff_kind = cfg_pipe.get("kind")
                    eff_rules = cfg_pipe.get("rules")
                    try:
                        bound[argname] = Registry.run(
                            eff_kind, eff_rules, bound[argname], ctx
                        )
                    except Exception as e:
                        diagnostic_failure(
                            e, stage="pipeline", caller=caller, argname=argname
                        )
                        raise

                return _invoke(plan, fn_to_wrap, bound, extras, kwargs)

            if effective_puw_context:
                from ..contrib.pyunitwizard_support import context as puw_ctx_manager

                with puw_ctx_manager(**effective_puw_context):
                    return _run_digestion()
            return _run_digestion()

        wrapper.digestion_plan = plan
        wrapper.audit_log = [] if plan.profiling else None
        return wrapper

    return deco


def _arg_digest_map(
    type_check=False,
    puw_context=None,
    profiling=_UNSET,
    config=_UNSET,
    capture_policy=_UNSET,
    argument_digestion=_UNSET,
    **map_config,
):
    return arg_digest(
        map=map_config,
        type_check=type_check,
        puw_context=puw_context,
        profiling=profiling,
        config=config,
        capture_policy=capture_policy,
        argument_digestion=argument_digestion,
    )


arg_digest.map = _arg_digest_map


def _load_beartype():
    """Return the optional checker, or None for absence; broken imports propagate.

    Availability belongs to DepDigest. Absence disables this optional feature,
    so a required-dependency decorator would emit the wrong error classification.
    Keep the provider import at the feature's actual use boundary.
    """
    from depdigest import is_installed

    if not is_installed("beartype"):
        return None
    from beartype import beartype

    return beartype
