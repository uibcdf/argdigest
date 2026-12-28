---
summary: The integration guide contradicts its example of a domain selected by a call argument.
issue: https://git.uibcdf.org/MolI/argdigest/issues/29
status: active
opened: 2026-12-27
closed:
severity: low
verification: inspected
area: [documentation, contracts]
guard:
normative:
blocked_by: []
supersedes: []
---

# Clarify how delegating domains choose keywords

## What

On `81f1c55`, the canonical guide shows `depends_on` and `by_value` in
section 4.5, then says that call-dependent domains cannot be expressed.

## How

Compare the example with `Domain.admits` and the decorated calls in
`tests/test_function_contract.py`. A known engine selects a set of keywords.
An unknown engine defers admission and can reach the function body.

## Why

Consumers could leave a check disabled or assume that their engine name is
validated automatically.

## Acceptance criteria

- Show membership, rejection and deferral for a direct selector.
- Explain where to validate the selector and how to handle expensive derivations.
- Verify the guide example against the contract tests and hand off distribution
  to MolSysSuite.
