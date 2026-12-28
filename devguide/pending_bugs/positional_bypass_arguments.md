---
summary: Positional bypass loses unexpected keywords and can overwrite positional-only arguments.
issue: https://git.uibcdf.org/MolI/argdigest/issues/28
status: active
opened: 2026-12-27
closed:
severity: high
verification: reproduced
area: [api, validation]
guard:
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
