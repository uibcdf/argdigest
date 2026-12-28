---
summary: Reduce repeated binding work for validated calls in client libraries.
issue: https://git.uibcdf.org/MolI/argdigest/issues/41
status: active
opened: 2026-12-27
closed:
verification: measured
area: [performance, validation]
guard:
normative:
blocked_by: []
supersedes: []
---

# Reduce repeated binding work for validated calls in client libraries

## What

The explicit bypass and unconfigured paths are fast, but every ordinary validated call still walks its signature and fills in defaults again.

## How

A local profile of 180 pairs of `molsysmt.get(mol, n_atoms=True)` and `molsysmt.has_attribute(mol, 'n_atoms')` with a three-atom native MolSys reaches ArgDigest binding 720 times. Measure with `python -m devtools.benchmark_calls` and compare identical workloads in fresh interpreters.

[Profiled source](https://git.uibcdf.org/MolI/argdigest/src/commit/06d60d3ed59391af50e3751b0095b1b3036cc666/argdigest/core/utils.py#L46-L70). MolSysMT at `942c8483cfcd63ad5dc864c6caf76323359f27c1`, Linux and Python 3.14.10.

## Why

Client libraries call decorated functions inside other public operations. Keep correct validation, quiet success and accurate diagnostics without retaining client data.

## Acceptance criteria

Prepare reusable signature metadata at decoration. Match the general binder for values, ordering, explicit names, errors and extras. Exercise a real client and provide a reproducible performance comparison without an absolute CI time target.
