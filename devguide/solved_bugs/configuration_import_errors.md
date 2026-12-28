---
summary: Propagate import failures inside ArgDigest configuration modules.
issue: https://git.uibcdf.org/MolI/argdigest/issues/31
status: resolved
opened: 2026-12-27
closed: 2026-12-27
severity: high
verification: reproduced
area: [configuration, validation]
guard: tests/test_config_precedence_env.py::test_existing_config_import_error_propagates
normative:
blocked_by: []
supersedes: []
---

# Propagate import failures inside ArgDigest configuration modules

## What

An existing `_argdigest.py` can lose its contract when one of its imports fails. Both automatic discovery and an explicit `config` fall back to defaults.

## How

Declare `FUNCTION_SOURCE=__name__` and a `FunctionContract(caller_pattern="*", admits="signature")`. A decorated `read(selection="all", **options)` rejects `seletion="one"`. Add an import of a missing dependency inside the configuration. The call now returns `"all"`, silently on the automatic path.

[Source at the start of the review](https://git.uibcdf.org/MolI/argdigest/src/commit/7704029e03c4fd4ac46c22164f6b6ea6f35b0314/argdigest/core/decorator.py#L330-L340).
The audit used Linux and Python 3.14.10.

## Why

An invalid selection can reach the body and a consumer may process a whole data set.

## Acceptance criteria

Keep an absent optional configuration quiet. Propagate errors inside existing modules with the original cause and cover explicit, environment and automatic loading.

## Resolution

Discovery now skips only an absent target or its missing parent package.
Explicit configuration must resolve. Six import-failure cases and the missing
explicit target failed on the baseline. The guard verifies that both a missing
dependency and an ordinary ImportError stop declaration on all three routes.
A separate test preserves fallback from an absent environment target.
