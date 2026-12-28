---
summary: The integration guide contradicts its example of a domain selected by a call argument.
issue: https://git.uibcdf.org/MolI/argdigest/issues/29
status: resolved
opened: 2026-12-27
closed: 2026-12-27
severity: low
verification: inspected
area: [documentation, contracts]
guard: tests/test_function_contract.py::test_a_delegating_domain_reaches_the_call
normative: standards/ARGDIGEST_GUIDE.md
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

## Resolution

[Section 4.5](../../standards/ARGDIGEST_GUIDE.md#a-domain-that-depends-on-another-argument)
now shows all three results of `admits` and explains why expensive derived
selectors need a different design. The specification, showcase and API
documentation agree on separate selector validation.

The guide and showcase examples passed locally against the test fixture's
table. The guard checks that `platform` belongs to OpenMM and fails for both
an explicit and a default MolSysMT engine. The adjacent unknown-engine test
shows that a caller can reach the body without a separate selector digester.
MolSysSuite owns distribution of the canonical guide to registered clients.
