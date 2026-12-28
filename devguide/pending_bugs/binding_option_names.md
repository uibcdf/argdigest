---
summary: Separate caller keywords from the internal argument binding options.
issue: https://git.uibcdf.org/MolI/argdigest/issues/34
status: active
opened: 2026-12-27
closed:
severity: medium
verification: reproduced
area: [api, validation]
guard:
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
