---
summary: Report unregistered pipeline rule names during explicit CLI audits.
issue: https://git.uibcdf.org/MolI/argdigest/issues/36
status: active
opened: 2026-12-27
closed:
verification: reproduced
area: [cli, pipelines]
guard:
normative:
blocked_by: []
supersedes: []
---

# Report unregistered pipeline rule names during explicit CLI audits

## What

An unknown named rule is skipped with a debug log. The CLI lists that name without indicating the missing registration.

## How

Use a `std` pipeline with `strpi` in place of `strip`. The padded string survives unchanged.

[Source at the start of the review](https://git.uibcdf.org/MolI/argdigest/src/commit/7704029e03c4fd4ac46c22164f6b6ea6f35b0314/argdigest/core/registry.py#L47-L53).
The audit used Linux and Python 3.14.10.

## Why

Developers need to catch invalid declarations before deploying a client without paying a cost or seeing repeated warnings during normal calls.

## Acceptance criteria

Check registrations in `argdigest audit`, report function, argument and rule, and signal failure. Preserve callable and model rules and existing runtime behavior.
