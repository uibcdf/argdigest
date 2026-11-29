# SMonitor Integration

ArgDigest uses SMonitor as its diagnostics backend.

For many users, this is transparent: you call a function in a host library and
receive structured, actionable validation output when an input is not accepted.

## What SMonitor provides in practice

- Consistent warning/error formatting across libraries.
- Structured metadata (codes, tags, context) when available.
- Better traceability when reporting issues to maintainers.

## Is SMonitor optional in ArgDigest?

In current ArgDigest releases, SMonitor is a runtime dependency.

This means diagnostics wiring is always active in normal use.

## What you may see in a message

Depending on how the host library configures output, messages can include:

- a diagnostic code,
- argument name and invalid value context,
- a short hint about how to fix input,
- links to docs or issue trackers.

These fields help maintainers reproduce and resolve problems faster.

### Missing optional Beartype

ArgDigest emits `ARG-WARN-TYPECHECK-001` when a function requests
`type_check=True` and Beartype is unavailable. With SMonitor's
`user_console_once` catalog support, the `user` console shows the installation
notice once per notebook kernel. Developer profiles and structured handlers
still receive a warning for each affected decoration, with its caller.
Older SMonitor versions can display the notice for each decoration.

## Do I need to configure SMonitor directly?

Usually no.

If you are integrating ArgDigest in your own library and need custom behavior,
configure SMonitor at the library level and keep catalog definitions in:

- `your_lib/_private/smonitor/catalog.py`
- `your_lib/_private/smonitor/meta.py`
- `your_lib/_smonitor.py`

For contributors working on ArgDigest itself, see the developer page:
[SMonitor integration](../developer/smonitor.md).

## Declaration-only registration (ArgDigest 0.16.0)

ArgDigest 0.16.0, tracked in `uibcdf/argdigest#32`, exposes
`register_diagnostics()` and `configure_diagnostics()`. With the public
`DiagnosticBundle(bootstrap_policy=False)` capability in SMonitor >=0.20.0
(`uibcdf/smonitor#48` and `uibcdf/smonitor#50`),
importing ArgDigest registers its catalogs without configuring the application.
Basic decorator/pipeline registration, execution and warning emission preserve
the application's hooks, handlers and scoped capture policy.

Applications choose bootstrap explicitly:

```python
from argdigest import configure_diagnostics

configure_diagnostics()  # preserve an already configured application
```

Only `use_provider_policy=True` deliberately selects ArgDigest's recommendations
over existing application policy. The CLI explicitly bootstraps its diagnostics
as an application. Optional external engines retain their own initialization
contracts and are imported only when requested; the registration route does not
promise control over their configuration.

SMonitor 0.16.0–0.19.0 do not provide the new bundle keyword. Those supported
providers retain import-time bootstrap, and explicitly requesting
`register_diagnostics()` raises an actionable error. ArgDigest 0.16.0 is public
and its exact Conda artifact passed the complete installed matrix with public
SMonitor 0.21.0 and DepDigest 0.15.1, plus a separate NumPy-free lower-bound
matrix. Release receipts are tracked in `uibcdf/argdigest#36`. Consumer adoption
remains independently owned. Existing dependency floors remain unchanged.

## Restrict collection before validation

Use `capture_policy="metadata_only"` when a boundary must not automatically
format argument values or native failures:

```python
from argdigest import arg_digest


@arg_digest.map(
    capture_policy="metadata_only",
    profile={"kind": "std", "rules": ["strip", "is_str"]},
)
def configure(profile):
    return profile
```

The option delegates to SMonitor's public `CapturePolicy` and `diagnostic_scope`.
`None` inherits the application's active scope and preserves detailed defaults
outside a scope. `"detailed"` requests detailed permissions but cannot relax a
stricter enclosing scope. A SMonitor `CapturePolicy` instance is also accepted.
Both decorator construction and the outermost digestion signal run under the
selected policy; registry calls and explicit failure events inherit it.

Restrictive capture prevents ArgDigest-owned diagnostic `repr`/`str` operations,
omits native error text and free-text details, and emits fixed catalog messages
with bounded public caller/argument identity when available. Values and `all_args`
remain available to validators through their normal `Context`; they are not
serialized into events. Contracts, aliases, digesters, pipelines and profiling
remain active. It is independent of `skip_digestion`.

Direct callable failures retain their original exception, cause and traceback.
Adapters retain their existing translated error types and original cause, using
fixed messages in restrictive mode. Diagnostic emission failures attempt a fixed
catalog fallback warning; a failed or promoted fallback cannot replace the
operation's outcome. Validation warnings promoted to errors still follow Python's
normal warning policy.

The policy spans the wrapped function's synchronous call. It does not govern
arbitrary formatting inside user validators or independently implemented
providers. ArgDigest does not await async bodies or drive generator iteration;
place an application scope around those executions. Async tasks inherit
SMonitor's context at creation. Thread-pool callers must propagate an ambient
scope explicitly with a fresh `copy_context().run` per submission; a per-decorator
policy applies when that decorator is invoked in any thread.

### Provider availability

SMonitor 0.19.0 provides scoped capture through its public Conda package.
Use that version or a compatible newer provider for restrictive diagnostics.
SMonitor 0.16.0–0.18.0 retain compatibility with detailed diagnostics but do not
provide the scoped API introduced by `uibcdf/smonitor#37`/#38.
Explicit restrictive selection raises `DigestError` with code
`ARG-ERR-CAPTURE-001` when the installed provider lacks the capability; ArgDigest
never silently substitutes detailed capture or changes global configuration.
Existing detailed use retains the declared SMonitor dependency floor.
ArgDigest's implementation is recorded in `uibcdf/argdigest#29`; the 0.15.0
release and installed qualification are tracked in `uibcdf/argdigest#31`.
Consumer applicability and receiving qualification remain with
`uibcdf/recorda#2` and `uibcdf/molsyssuite#106`.
