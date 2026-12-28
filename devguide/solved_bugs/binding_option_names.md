---
summary: Separate caller keywords from the internal argument binding options.
issue: https://git.uibcdf.org/MolI/argdigest/issues/34
status: resolved
opened: 2026-12-27
closed: 2026-12-27
severity: medium
verification: reproduced
area: [api, validation]
guard: tests/test_call_shape_errors.py::test_binder_option_names_remain_user_keywords
normative:
blocked_by: []
supersedes: []
---

# Separate caller keywords from the internal argument binding options

## What

Valid user arguments can raise an internal duplicate-keyword TypeError before contract enforcement.

## How

Call a decorated `process(fn=None, sig=None, **options)` with one of `fn`, `sig`, `extras_out`, `supplied_out` or `var_keyword_name` as a keyword. The plain function accepts all five.

[Source at the start of the review](https://git.uibcdf.org/MolI/argdigest/src/commit/7704029e03c4fd4ac46c22164f6b6ea6f35b0314/argdigest/core/decorator.py#L520-L528).
The audit used Linux and Python 3.14.10.

## Why

Internal helper names constrain consumer APIs and interfere with both ordinary calls and positional bypass.

## Acceptance criteria

Keep internal options separate from caller data and preserve contract refusals. Avoid binding or allocating per-call metadata on explicit bypass.

## Resolution

The decorator passes the caller's tuple and dictionary separately from binder
metadata. The regression checks all five formerly reserved keywords, their
identity through a pipeline and the typed refusal on a closed signature.
The quiet-path test in test_block_d_performance_reliability.py also ensures
that plain and explicitly bypassed calls can avoid the binder altogether.
