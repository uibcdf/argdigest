---
summary: Align the DepDigest minimum with the supported PyUnitWizard installation hint.
issue: https://git.uibcdf.org/MolI/argdigest/issues/38
status: active
opened: 2026-12-27
closed:
severity: medium
verification: reproduced
area: [dependencies, diagnostics]
guard:
normative:
blocked_by: []
supersedes: []
---

# Align the DepDigest minimum with the supported PyUnitWizard installation hint

## What

DepDigest 0.11.x renders the disabled pip route as `pip install None` and uses the wrong Conda channel for optional PyUnitWizard. This is the remaining version-floor work from [#1](https://git.uibcdf.org/MolI/argdigest/issues/1).

## How

Inspect `depdigest.get_info("argdigest", format="dict")`. Source tags 0.11.0, 0.11.1 and 0.11.2 failed. Versions 0.12.0 and 0.15.2 honor the declared `uibcdf` channel and disable pip. All 548 baseline checks passed with the 0.12.0 source.

[Source at the start of the review](https://git.uibcdf.org/MolI/argdigest/src/commit/7704029e03c4fd4ac46c22164f6b6ea6f35b0314/pyproject.toml#L13).
The audit used Linux and Python 3.14.10.

## Why

Consumers installing a supported minimum should receive the declared command for PyUnitWizard.

## Acceptance criteria

Verify the candidate installed provider, test rendered guidance, align packaging and development routes and coordinate with MolSysSuite. Keep optional dependencies optional.
