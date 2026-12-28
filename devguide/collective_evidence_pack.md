# Collective Evidence Pack

This document is the cross-repo handoff artifact for collective validation with:
- `../smonitor`
- `../depdigest`
- `../pyunitwizard`

## What this is

`collective_evidence_pack.md` is the canonical checkpoint record for ArgDigest:
- local evidence already validated in this repository,
- required cross-library E2E evidence,
- pending items that cannot be closed locally.

## How to use this file

1. Before each RC/stabilization checkpoint:
- refresh local evidence and references.

2. During cross-repo synchronization:
- compare status notes across all four repositories.

3. At go/no-go decisions:
- use decision placeholders to record owner, date, blockers, and evidence links.

## How to update this file

1. Update metadata (`Date`, `baseline`, `head reference`).
2. Refresh local quality and integration evidence.
3. Keep only reproducible, in-repo references.
4. Do not mark collective closure from local-only evidence.

## Current local checkpoint · 2026-12-27

The [source receipt](evidence/release_0_18_0_source_2026-12-27.json) records
the annotated 0.18.0 tag, commit `35b40ab`, archive checks and private
evidence digests. The [validation report](https://git.uibcdf.org/MolI/argdigest/issues/42#issuecomment-19800)
includes the exact inputs and commands. See the [release record](pending_proposals/release_0_18_0.md)
for retrieval instructions and outstanding Conda checks.

The source and installed scientific suites passed the same 578 tests with
zero skips on Linux x86_64 and Python 3.14.10. Each included 28 nested-signal
checks and the collective error path. The installed core passed without NumPy
using SMonitor 0.16.0 and DepDigest 0.12.0. Both installations detected an
unregistered named rule and returned status 1. The three expected missing
digester warnings and three existing Sphinx heading warnings remain visible
in the logs.

### Cost and console output

The [benchmark](../devtools/README.md#measure-repeated-calls) compared the
verified public 0.17.1 files and the 0.18.0 wheel in the same scientific
environment on one logical CPU. Each value is the median thread CPU time
in microseconds per call across 28 samples of 2,400 calls. The two versions
ran in both orders using eight fresh interpreters.

| Call | 0.17.1 | 0.18.0 |
| --- | ---: | ---: |
| Decorated, no processing | 16.142 | 2.304 |
| Integer conversion | 18.235 | 10.892 |
| Strip pipeline | 30.138 | 19.020 |
| Strip with positional bypass | 9.413 | 2.341 |
| Strip with named bypass | 2.486 | 2.606 |

The named bypass in the last row took 0.120 µs longer on this host.
A separate probe checked 8,240 successful calls per version. Every return
value matched and both stdout and stderr stayed empty. Preserve these checks
when revisiting performance. Consumer acceptance and [1.0.0 approval](1.0.0_checklist.md)
remain with their respective owners.

## Earlier stabilization run · 2026-12-27

Public Conda baseline 0.17.1. Comparison source
[`7704029`](https://git.uibcdf.org/MolI/argdigest/commit/7704029e03c4fd4ac46c22164f6b6ea6f35b0314).
Runtime under review
[`aa54110`](https://git.uibcdf.org/MolI/argdigest/commit/aa54110c9f4dd4c512d23bf2da5debd08a3521ff).

Local validation ran serially on Ixtlilton, Linux, Python 3.14.10 in
`MolI_dev@3.14`, with Beartype 0.23.1 and Pytest Receptor 1.2.2.
The final test run used isolated source snapshots of SMonitor `6ff940c`,
DepDigest `4536f5b` and PyUnitWizard `e26492d`.

- `python -m pytest --receptor=llm tests/ devtools/tests/receive_smonitor_nested_signals.py`
  passed 578 tests including 28 SMonitor receiving checks. Three existing
  missing-digester warnings concern `syntax`, `items` and `suffix`.
- [Performance and reliability](completed_proposals/validated_call_overhead.md)
  covers CPU time, a real MolSysMT checkout and deterministic regression guards.
- All 17 dependency routes passed preflight. A local wheel
  `0.17.1+30.gaa54110` (SHA-256
  `6e16efe57077485a0d9d3b1fc43fd3ebde78961eca52b558ce751575d292cc9c`)
  passed `devtools/conda-build/core_runtime_probe.py` and
  `python -I -m argdigest.cli health-check` outside the checkout. Both
  isolated environments omitted NumPy and used SMonitor 0.16.0, with
  DepDigest 0.12.0 and 0.15.2 respectively. The installed command returned
  status 1 for an absent audit module.
- Ruff, the reporting index, the frozen policy and the separate current
  instruction audit passed. Sphinx produced HTML with the three previously
  observed heading warnings in `docs/index.md`.

The [release gates](1.0.0_checklist.md) require candidate-specific matrix
results, owner receiving and a collective decision. The following historical
notes preserve the earlier scope and remaining work at that time.

## Historical checkpoint · 0.9.x

Date: `2026-03-04`
ArgDigest baseline: `0.9.x` RC consolidation window
ArgDigest head reference for this pack: `f12d594` (`0.9.2-1-gf12d594`)

## 1. Local quality baseline (ArgDigest)

- Source status references:
  - `devguide/0.9.x_checklist.md`
  - `devguide/1.0.0_checklist.md`

## 2. Contract evidence index (ArgDigest)

Use this section to keep concrete, local references for:
- shared collective error-path E2E module: `tests/e2e/test_collective_error_path.py`,
- pipeline orchestration and validation contracts,
- unit error mapping from PyUnitWizard into ArgDigest errors,
- diagnostics profile behavior (`user` vs `dev`/`qa`),
- inspection caching/performance behavior.

## 3. Collective E2E target scenario (must be validated across repos)

Goal:
- PyUnitWizard-originated unit/conversion failures are mapped to ArgDigest
  contract errors and emitted with stable SMonitor diagnostics plus DepDigest
  remediation hints when relevant.

Minimum acceptance evidence:
- reproducible command/workflow,
- captured output/events or artifact,
- per-library references to tests/commits proving the path.

## 4. Shared status template

```md
Status note (YYYY-MM-DD):
- smonitor: <done locally|in progress|blocked|pending> (<reference>)
- depdigest: <done locally|in progress|blocked|pending> (<reference>)
- argdigest: <done locally|in progress|blocked|pending> (<reference>)
- pyunitwizard: <done locally|in progress|blocked|pending> (<reference>)
- collective validation: <pending|in progress|done> (<evidence>)
```

## 5. Status note (2026-03-04)

- smonitor: in progress (`0.11.4-16-ge0e1a8c`, profile-parity and collective finality still open)
- depdigest: in progress (`0.10.0-1-gcb93e7f`, stabilization line advanced but collective closure pending)
- argdigest: done locally (`0.9.2`, RC consolidation closed and go/no-go pack prepared)
- pyunitwizard: done locally (`0.21.1-1-g9fd9b46`, RC close completed and maintenance patch released)
- collective validation: in progress (shared E2E path is green, but `../molsyssuite/devguide/collective_v1_checklist.md` finality criteria are not closed)

## 6. Pending collective closures (from ArgDigest perspective)

- final collective approval of criteria #2 and #3 in `../molsyssuite/devguide/collective_v1_checklist.md`,
- explicit cross-repo evidence links in the final decision log (owner/date/blockers/resolution),
- criterion #1 closure once all four libraries reach `>=1.0.0`.

## 7. Decision log placeholders

- `go/no-go owner`:
- `date`:
- `collective evidence links`:
- `open blockers`:
- `resolution plan`:
