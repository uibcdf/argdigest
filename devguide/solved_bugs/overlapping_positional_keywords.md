---
summary: Preserve positional-only and variadic arguments that share names with extra keywords.
issue: https://git.uibcdf.org/MolI/argdigest/issues/32
status: resolved
opened: 2026-12-27
closed: 2026-12-27
severity: high
verification: reproduced
area: [api, validation]
guard: tests/test_literal_var_keyword.py::test_overlapping_keywords_preserve_values_and_order
normative:
blocked_by: []
supersedes: []
---

# Preserve positional-only and variadic arguments that share names with extra keywords

## What

On ordinary calls, flattening `**options` overwrites positional-only and variadic arguments. The bypass fixed in [#28](https://git.uibcdf.org/MolI/argdigest/issues/28) already preserves the original call.

## How

Decorate `def read(path, /, *parts, **options): return path, parts, options`. Pass `read("trajectory", 1, 2, path="AB")` or use `parts="AB"`. The first call loses the path. The second replaces `(1, 2)` with `("A", "B")`.

[Source at the start of the review](https://git.uibcdf.org/MolI/argdigest/src/commit/7704029e03c4fd4ac46c22164f6b6ea6f35b0314/argdigest/core/utils.py#L54-L67).
The audit used Linux and Python 3.14.10.

## Why

Valid Python calls silently operate on different values. Additional keywords must still satisfy the declared domain.

## Acceptance criteria

Preserve values and keyword order, check admission, and keep ordinary calls lightweight. Compare against Python and measure the common and bypass paths.

## Resolution

The wrapper separates literal overlapping keywords before binding and restores
them after admission. The guard checks both direct and pipeline calls, including
a defaulted positional slot and keyword order. The adjacent tests verify
domain refusal, normalization and a positional-only bypass flag. Four
overlap cases failed before the fix. A separate comparison of 5,620 calls
with the original Python function also passed.
