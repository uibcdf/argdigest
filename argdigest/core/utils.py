from __future__ import annotations

import inspect
from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True, slots=True)
class BindingTemplate:
    """Signature order and defaults for ordinary parameters with optional **kwargs."""

    names: tuple[str, ...]
    required: int
    defaults: dict[str, Any]

    @classmethod
    def prepare(cls, sig: inspect.Signature) -> BindingTemplate | None:
        if type(sig) is not inspect.Signature:
            return None
        defaults = {}
        required = 0
        for param in sig.parameters.values():
            if param.kind is param.VAR_KEYWORD:
                continue
            if param.kind is not param.POSITIONAL_OR_KEYWORD:
                return None
            defaults[param.name] = param.default
            if param.default is param.empty:
                required += 1
        return cls(tuple(defaults), required, defaults)

    def bind(
        self, args: tuple[Any, ...], kwargs: dict[str, Any], supplied: set[str]
    ) -> dict[str, Any] | None:
        # Leave errors and partially supplied signatures to inspect. A later
        # standardizer or alias may still provide an absent required argument.
        count = len(args)
        if count > len(self.names):
            return None
        positional = self.names[:count]
        if kwargs and count and not kwargs.keys().isdisjoint(positional):
            return None
        if count < self.required:
            for name in self.names[count : self.required]:
                if name not in kwargs:
                    return None
        bound = self.defaults.copy()
        for name, value in zip(positional, args):
            bound[name] = value
        bound.update(kwargs)
        supplied.update(positional, kwargs)
        return bound


def bind_arguments(
    fn: Callable[..., Any],
    /,
    *args: Any,
    sig: inspect.Signature | None = None,
    var_keyword_name: str | None = None,
    extras_out: dict[str, Any] | None = None,
    supplied_out: set[str] | None = None,
    **kwargs: Any,
) -> dict[str, Any]:
    """Bind a call to a signature, setting aside what the signature cannot take.

    A closed signature cannot be called with a keyword it does not declare, so those
    keywords are held back here. They are *set aside*, not judged: pass `extras_out` to
    receive them, so the function-contract stage can decide whether they are a typo, a
    legitimate open-domain keyword, or something to tolerate. Deciding that here would
    put a policy in a binding step, and would make the decision invisible to the layer
    designed to take it.

    The returned mapping has defaults applied, so it cannot say which names the caller
    actually wrote. Pass `supplied_out` to receive exactly those: this is the only point
    in the pipeline where the distinction still exists, and later stages need it — an
    alias rule, for one, must not treat a parameter resting on its default as a second
    name for the same argument.

    The VAR_KEYWORD container is flattened exactly once here. A returned key equal
    to that parameter's name is a literal caller keyword and must stay untouched.
    """

    if sig is None:
        sig = inspect.signature(fn)
        # Check if the function accepts **kwargs
        var_keyword_name = next(
            (p.name for p in sig.parameters.values() if p.kind == p.VAR_KEYWORD), None
        )

    return bind_call(sig, args, kwargs, var_keyword_name, extras_out, supplied_out)


def bind_call(
    sig: inspect.Signature,
    args: tuple[Any, ...],
    kwargs: dict[str, Any],
    var_keyword_name: str | None,
    extras_out: dict[str, Any] | None,
    supplied_out: set[str] | None,
    template: BindingTemplate | None = None,
) -> dict[str, Any]:
    """Keep caller keywords in their own mapping, separate from binding options."""
    if not var_keyword_name and kwargs:
        parameters = sig.parameters
        if not kwargs.keys() <= parameters.keys():
            if extras_out is not None:
                extras_out.update(
                    (k, v) for k, v in kwargs.items() if k not in parameters
                )
            kwargs = {k: v for k, v in kwargs.items() if k in parameters}

    if template is not None and supplied_out is not None:
        prepared = template.bind(args, kwargs, supplied_out)
        if prepared is not None:
            return prepared

    bound = sig.bind_partial(*args, **kwargs)
    # Recorded before defaults are applied: afterwards the two are indistinguishable.
    if supplied_out is not None:
        supplied_out.update(bound.arguments)
    bound.apply_defaults()

    arguments = bound.arguments

    # Flatten var_keyword arguments if present
    if var_keyword_name and var_keyword_name in arguments:
        extra = arguments.pop(var_keyword_name)
        if isinstance(extra, dict):
            arguments.update(extra)
            # Keywords the caller wrote, so they count as supplied even though they
            # arrived through **kwargs rather than a declared parameter.
            if supplied_out is not None:
                supplied_out.discard(var_keyword_name)
                supplied_out.update(extra)

    return arguments


def build_call(
    sig: inspect.Signature,
    arguments: dict[str, Any],
) -> tuple[list[Any], dict[str, Any]]:
    """Rebuild the call shape from the flat mapping `bind_arguments` produced.

    Digestion works on a flat `name -> value` mapping, which is what makes a digester
    reachable by argument name. Calling the function back with `**mapping` would undo
    that flatness at the worst moment: a var-positional parameter has no keyword form
    at all, and a positional-only one refuses to be named. Both would arrive wrong, or
    not arrive. Reconstructing the split here keeps digestion flat without making the
    shape of the call a casualty of it.

    A var-positional parameter is bound as a single tuple and is *unpacked* here, so
    `*items` receives its operands as operands rather than one keyword carrying a tuple.
    """

    args: list[Any] = []
    kwargs: dict[str, Any] = {}
    consumed: set[str] = set()

    parameters = list(sig.parameters.values())
    var_positional = next(
        (p.name for p in parameters if p.kind is inspect.Parameter.VAR_POSITIONAL), None
    )
    # A non-empty `*rest` forces every parameter before it to travel positionally: there
    # is no way to pass a later positional value while naming an earlier one. When it is
    # empty, the earlier parameters stay keywords, which keeps the common call unchanged.
    positional_required = bool(var_positional and arguments.get(var_positional))
    # A parameter missing from the mapping opens a gap no later value can be passed
    # across, so positional filling stops there. Such a call was already going to fail
    # for want of a required argument, and it now fails the same way.
    positional_open = True

    for parameter in parameters:
        name = parameter.name
        if parameter.kind is inspect.Parameter.VAR_KEYWORD:
            continue
        if name not in arguments:
            positional_open = False
            continue
        value = arguments[name]
        consumed.add(name)
        if positional_open and parameter.kind is inspect.Parameter.VAR_POSITIONAL:
            args.extend(value)
            continue
        if positional_open and (
            parameter.kind is inspect.Parameter.POSITIONAL_ONLY
            or (
                parameter.kind is inspect.Parameter.POSITIONAL_OR_KEYWORD
                and positional_required
            )
        ):
            args.append(value)
            continue
        # Either the parameter has a keyword form, or the gap above left no way to pass
        # it positionally. Naming it then raises — but it raises about the argument that
        # is actually missing, which beats dropping these values in silence.
        kwargs[name] = value

    # Whatever the signature does not declare is carried through untouched, exactly as
    # `fn(**bound)` did: an open signature is entitled to it, and a closed one never
    # reaches here with extras because `bind_arguments` already set them aside.
    for name, value in arguments.items():
        if name not in consumed and name not in kwargs:
            kwargs[name] = value

    return args, kwargs
