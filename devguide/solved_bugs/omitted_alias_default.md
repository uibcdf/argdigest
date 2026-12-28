---
summary: Keep an omitted alias default from overwriting the canonical value.
issue: https://git.uibcdf.org/MolI/argdigest/issues/33
status: resolved
opened: 2026-12-27
closed: 2026-12-27
severity: high
verification: reproduced
area: [normalization]
guard: tests/test_normalization_rules.py::test_omitted_alias_never_replaces_the_canonical_value
normative:
blocked_by: []
supersedes: []
---

# Keep an omitted alias default from overwriting the canonical value

## What

A default-only alias participates in renaming and can overwrite an explicitly supplied canonical value.

## How

Map `coords` to `coordinates` for `read(coordinates="all", coords=None)`. Both `read(coordinates="one")` and `read()` see `coordinates=None`. The reverse declaration order can change the answer.

[Source at the start of the review](https://git.uibcdf.org/MolI/argdigest/src/commit/7704029e03c4fd4ac46c22164f6b6ea6f35b0314/argdigest/core/normalization.py#L143-L150).
The audit used Linux and Python 3.14.10.

## Why

Scientific inputs must depend on caller choices. A parameter inserted by binding carries no such choice.

## Acceptance criteria

Check both declaration orders, defaults, either spelling and the explicit collision. Keep single-pass renaming and supplied-name tracking.

## Resolution

Only supplied names participate in alias selection. The guard failed on the
baseline when the omitted alias followed the canonical argument. It verifies
both parameter orders, explicit None, defaults, either spelling and simultaneous
arguments. Defaulted context selectors remain available.
