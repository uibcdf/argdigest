---
summary: Reduce repeated binding work for validated calls in client libraries.
issue: https://git.uibcdf.org/MolI/argdigest/issues/41
status: resolved
opened: 2026-12-27
closed: 2026-12-27
verification: measured
area: [performance, validation]
guard: tests/test_block_d_performance_reliability.py::test_validated_calls_reuse_signature_without_sharing_values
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

## Resolution

Prepare the parameter order and defaults of ordinary signatures at decoration.
Each call copies the template. Complex signatures, duplicate assignments and
incomplete calls use the general binder. The guard failed on the profiled
source because the ordinary pipeline walked its signature again. It now
checks quiet success, transformed values, defaults and literal keyword order
across successive calls. `tests/test_bind_arguments.py` compares 320 calls
against the general binder, including error messages and supplied names.

### Local measurements

Compare the working source of this change with `7704029` using the
[timing commands](../../devtools/README.md#measure-repeated-calls). On
Ixtlilton, Linux and Python 3.14.10, four fresh processes per workload ran
in baseline, candidate, candidate, baseline order on the same logical CPU.
The table gives median thread CPU microseconds per complete call across
14 samples per revision. SMonitor was at `6ff940c`, DepDigest at `4536f5b`
and MolSysMT at `942c848`.

| Call | Baseline | Candidate |
| --- | ---: | ---: |
| Plain Python control | 0.066 | 0.068 |
| No processing, positional | 16.416 | 2.241 |
| No processing, named | 16.290 | 2.638 |
| Literal bypass, named | 2.401 | 2.443 |
| Literal bypass, positional | 9.378 | 2.244 |
| Integer conversion | 18.114 | 11.296 |
| Strip pipeline | 30.020 | 19.507 |
| Strip pipeline, named bypass | 2.405 | 2.436 |
| Strip pipeline, positional bypass | 9.299 | 2.272 |
| Positional-only and variadic, no processing | 27.044 | 2.694 |
| MolSysMT get atom count | 422.803 | 358.820 |
| MolSysMT has attribute | 208.524 | 166.037 |
| MolSysMT get atom count, named bypass | 240.742 | 212.536 |
| MolSysMT has attribute, named bypass | 120.189 | 104.661 |

The few hundredths of a microsecond on named bypass varied between runs.
The client measurements include nested work. The upper-level bypass
still leaves work inside MolSysMT. These observations apply to the two
three-atom queries on this machine. Use the deterministic guards in CI.
