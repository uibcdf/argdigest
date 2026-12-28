---
summary: Make the developer guide examples apply their decorators and align diagnostic codes.
issue: https://git.uibcdf.org/MolI/argdigest/issues/37
status: resolved
opened: 2026-12-27
closed: 2026-12-27
severity: low
verification: reproduced
area: [documentation]
guard: tests/test_api_reference_contract.py::test_developer_guide_validates_the_feature_dictionary
normative: devguide/DEVELOPER_GUIDE.md
blocked_by: []
supersedes: []
---

# Make the developer guide examples apply their decorators and align diagnostic codes

## What

The two `arg_digest.map` examples in sections 2.2 and 8 omit the decorator marker. The observability section still names a retired diagnostic.

## How

Run the minimal example with a feature dictionary. The undecorated function raises `AttributeError`. Applying the decorator converts the same dictionary into the model.

[Source at the start of the review](https://git.uibcdf.org/MolI/argdigest/src/commit/7704029e03c4fd4ac46c22164f6b6ea6f35b0314/devguide/DEVELOPER_GUIDE.md#L22-L36).
The audit used Linux and Python 3.14.10.

## Why

Users copying the guide get no validation. A stale diagnostic code can hide the source of failures.

## Acceptance criteria

Exercise the examples, align codes with the catalog and document quiet fast paths accurately.

## Resolution

Both examples now apply their decorators. The model test exercises a dictionary
and an invalid input. The adjacent mapping test checks the two independently
transformed strings. Both failed before the correction. The guide also names
the catalog events and explains how to keep repeated calls quiet.
