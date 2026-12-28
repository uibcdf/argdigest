# Release notes

## 0.18.0 (source tag)

Tagged on 2026-12-27. Conda qualification is pending. The verified
package in the UIBCDF Conda channel remains 0.17.1.

- `argdigest audit` now identifies the function, argument and pipeline kind
  for each unregistered named rule without running the pipeline. Failed
  audits and health checks return a nonzero exit status.
- Preserve positional-only values and variadic arguments when extra keywords
  have the same name. Caller keywords such as `sig` and `fn` remain available.
- Apply aliases only when supplied. Respect changes to global defaults and
  accept explicit configuration objects containing lists or dictionaries.
- Surface broken imports in configuration modules. If you provide a module
  explicitly with `config=`, it must be importable.
- Reuse argument order and defaults for common validated calls. Passing
  literal `True` to the bypass flag forwards the original call by position
  or by name. Successful calls stay quiet.
- Require DepDigest 0.12.0 or newer for correct optional PyUnitWizard
  installation advice. SMonitor's `user_console_once` support limits the
  missing-Beartype notice to one per user console. Earlier providers can
  show it once for each decorated function.

## 0.17.1

Published 2026-11-05 in the UIBCDF Conda channel. Exact-file qualification and
public receiving are recorded in [#51](https://github.com/uibcdf/argdigest/issues/51).

- Preserve literal keywords matching a function's `**kwargs` parameter, including
  opaque and mapping values, instead of expanding/removing them a second time.
- Preserve the Python `TypeError` catch family for unknown and missing argument
  refusals through compatible exception inheritance, retaining ArgDigest codes.
- Optional Beartype absence warns at decoration without a required-dependency
  error; broken/transitive imports propagate rather than disabling validation.
- Correct the optional PyUnitWizard API floor to >=0.22.0 for `fast_track`.
- Use SPDX MIT/license-file metadata with a compatible Setuptools >=77.0.3
  backend. Existing license bytes and published packages are unchanged.
- Diagnose ambiguous consumer digester signatures with `ARG-ERR-DIGESTER-001`,
  preserving `DigestNotDigestedError` and rejection while identifying the
  consumer/argument/digester and corrective parameter-naming rule. Never format
  signature defaults or restricted values for this diagnostic.
  Valid callables do not require diagnostic label metadata; unavailable labels
  cannot replace the intended configuration error (#53).
- Qualify nested exception observation with public SMonitor 0.22.1 in the full
  installed profile. Existing core dependency floors remain; the corrected
  filtered/silenced-inner signal guarantee requires SMonitor >=0.22.1.

## 0.17.0

`DigestConfig.contract_owner` optionally fixes contract lookup independently of
runtime diagnostic identity. `None` preserves existing resolution;
`"definition"` uses each decorated function's defining `module.function`;
an exact dotted key selects a logical owner. The selected key drives aliases,
standardizers, function/domain contracts and digester `caller`. Bound methods
retain their runtime class in `qualname`. Configuration loaders, both decorator
forms, digestion plans and CLI audit support the option. Supply it through
configuration: a decorator keyword named `contract_owner` keeps its existing
meaning as arbitrary digester context.

Alias normalization preserves canonical supplied names for required,
co-required and exclusive rules, including aliases on closed signatures.
Variadic positional arguments no longer make omitted keyword-only defaults
appear supplied. Staticmethod descriptors are preserved in both decorator
orders, for access through class and instance.

Python 3.11–3.14 and core dependency floors remain unchanged. The exact noarch
package passed full installed qualification and a separate NumPy-free lower-bound
matrix before same-file public promotion. Consumer adoption remains independently owned.

## 0.16.0

With SMonitor 0.20.0 or newer, importing ArgDigest registers its diagnostic
catalog without configuring application policy, handlers or exception hooks.
The public `register_diagnostics()` helper exposes this idempotent operation.
`configure_diagnostics()` preserves existing application configuration by
default; `use_provider_policy=True` explicitly requests provider recommendations
when supported. The CLI configures its own diagnostic session.

Optional type-check engine loading is deferred until use. Older supported
providers retain legacy initialization and reject explicit registration-only
requests with an actionable capability error. Python 3.11–3.14 and the core
dependency floors remain unchanged.

The staged release requires full installed qualification with public SMonitor
0.21.0 and DepDigest 0.15.1 and a separate NumPy-free lower-bound matrix before
exact-file promotion. Consumer adoption remains independently owned.

## 0.15.0

`capture_policy="metadata_only"` delegates diagnostic collection restrictions
to SMonitor before ArgDigest instrumentation and formatting. Values and native
error text are omitted from library telemetry, while contracts, normalization,
pipelines and native failure behavior remain active. Nested scopes cannot relax
an enclosing restriction. Scoped capture requires public SMonitor 0.19.0 or a
compatible newer version; older providers reject an explicit restrictive
request. Detailed defaults and the core dependency floors remain unchanged.

`argument_digestion=None/True/False` selects argument digesters independently
of configuration. `None` preserves historical inference, `True` retains strict
missing-digester checks, and `False` selects pipelines while retaining signature
binding, function/domain contracts, aliases, standardization and type checks.
Both decorator forms, configuration loaders, plans and CLI audit support it.

The noarch package is qualified using the complete installed suite with public
SMonitor 0.19.0 and a separate NumPy-free lower-bound compatibility matrix on
Linux, macOS ARM64 and Windows with Python 3.11–3.14 before promotion. Consumer
adoption remains independent of this provider release.

## 0.14.0

NumPy is now optional for basic installation. Scientific consumers should
declare NumPy directly or install the `science` extra from source. The
`pyunitwizard` extra includes NumPy and PyUnitWizard.

Only literal `skip_digestion=True` bypasses validation. Replace truthy strings
or integers with an explicit boolean when bypass is intended.

Classmethods work in both decorator orders without digesting their `cls`
receiver. Digesters can accept optional `qualname` to identify the runtime
class-qualified method; existing `caller` registry keys are preserved.
Contract refusals show the cause and allowed arguments more clearly.

PyUnitWizard adapter and factory creation defer importing the provider until
an operation runs. Missing-provider diagnostics and original transitive import
exceptions are preserved. Python 3.11–3.14 and core dependency floors remain
unchanged.
