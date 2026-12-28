---
summary: Positional bypass loses unexpected keywords and can overwrite positional-only arguments.
issue: https://git.uibcdf.org/MolI/argdigest/issues/28
status: resolved
opened: 2026-12-27
closed: 2026-12-27
severity: high
verification: reproduced
area: [api, validation]
guard: tests/test_call_shape_errors.py::test_closed_signature_unknown_keyword_is_typeerror_before_body
normative:
blocked_by: []
supersedes: []
---

# Preserve the original call on positional bypass

## What

On `81f1c55`, a decorated function with signature
`read(path, skip_digestion=False, *, selection="all")` receives the default
selection when called as `read("demo", True, seletion="one")`. Python rejects
the typo when the caller passes the bypass flag by name.

## How

Both decorators rebuild the positional bypass call from a flat argument map.
Binding sets aside unknown keywords on a closed signature. With `**kwargs`,
the map can also merge a positional-only argument and a keyword of the same name.

## Why

The function can run on all data when the caller requested a subset.

## Acceptance criteria

- Both bypass forms raise Python's `TypeError` naming the typo before the body runs.
- An omitted or disabled flag keeps the typed ArgDigest refusal.
- A custom flag preserves raw operands and legitimate extra keywords.

## Resolution

Once binding identifies a literal `True`, the wrapper forwards the original
arguments to the same callable as the keyword bypass. Python checks the
signature and retains each positional and keyword value.

The guard failed for both decorators before the fix because the body ran.
It checks the exact exception type, the misspelled keyword and the untouched
body for each route. In the same module,
`test_positional_bypass_preserves_positional_only_names_in_kwargs` also failed
before the fix and now verifies both values survive alongside variadic operands.
