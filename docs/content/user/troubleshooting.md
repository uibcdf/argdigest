# Troubleshooting

Use this page for fast diagnosis of common integration failures.

## First step: run health check

Before investigating individual failures, run:

```bash
argdigest health-check
```

This validates core integration points for SMonitor, DepDigest, diagnostics
codes/hints, and profile-level message behavior. A failed check returns a
nonzero exit code.

## A pipeline rule seems to have no effect

Run `argdigest audit mylib.api` with the module that exposes the decorated
functions. Import the library's pipeline registrations in that module first.
The audit names any unregistered string rule, its kind and the affected
argument. It returns a nonzero exit code for missing rules or a failed
import. Callable rules and model classes require no registry entry.
The audit runs only on request. Normal calls keep their existing behavior.

## Decorator runs but digesters are never called

This usually means discovery is misconfigured. In most cases, either
`digestion_source` points to the wrong module/package, `digestion_style` does
not match the actual layout, or digester names do not follow the required
`digest_<argument>` pattern.

## Missing-digester warnings are noisy

Noisy warnings typically indicate migration is in progress without clear
prioritization. Confirm which arguments are intentionally raw, then cover
high-frequency arguments first. Keep `strictness="warn"` as a temporary
migration setting, not a permanent endpoint for mature modules.

## Standardizer is not applied

If standardization seems ignored, verify the standardizer is actually configured
in the decorator or `_argdigest.py`, confirm the callable signature is
`(caller, kwargs)`, and make sure it returns a dictionary instead of relying on
in-place side effects.

## Pipeline rule is registered but not found

When a pipeline rule cannot be found, the root cause is often one of three:
`kind`/`name` mismatch, registration code not executed before the decorated
function call, or circular imports that hide registration side effects.

## Circular digestion dependency error

A cycle means two or more digesters depend on each other in a closed loop.
Break the loop by making one argument independent, or move shared logic to a
pipeline step where ordering is explicit and easier to reason about.

## Practical debugging strategy

When in doubt, reduce scope first: test one decorated function with minimal
inputs, confirm discovery and standardization, then re-enable pipelines and
cross-argument dependencies. This stepwise approach isolates the failing layer
quickly.

## Next

Run the [Production Checklist](production-checklist.md) before release.
For user-facing message interpretation, see
[For End Users of Integrating Libraries](end-users.md).

## `UnknownArgumentError`: the function does not accept that argument

Usually a typo, and the message suggests the intended name when one is close. If the
argument is legitimate, the function's contract needs widening: a closed signature must
declare the parameter, and a function taking `**kwargs` must admit the domain the keyword
belongs to.

If it appears after upgrading, the call was probably always wrong — earlier versions
discarded the keyword silently and ran with the default.

## `MissingArgumentError` / `ArgumentConsistencyError`

The call satisfies no required argument group, or it combines arguments that exclude each
other. Both come from a `FunctionContract`, so the rule is declared in the library's
`FUNCTION_SOURCE` package rather than buried in the function body.
