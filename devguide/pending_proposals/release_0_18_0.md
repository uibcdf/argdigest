---
summary: Finish staged Conda qualification for the 0.18.0 source tag.
issue: https://git.uibcdf.org/MolI/argdigest/issues/42
status: partial
opened: 2026-12-27
closed:
verification: measured
area: [release, compatibility, performance]
guard:
normative:
blocked_by: []
supersedes: []
---

# ArgDigest 0.18.0

## What

The maintainer approved [source tagging only](https://git.uibcdf.org/MolI/argdigest/issues/42#issuecomment-19850)
on 2026-12-27. The annotated [0.18.0 tag](https://git.uibcdf.org/MolI/argdigest/src/tag/0.18.0)
points to `35b40ab21eac2a214711399fae8528d2b9cc6bfc`. All 421 paths and
file contents in the [Forgejo archive](https://git.uibcdf.org/MolI/argdigest/issues/42#issuecomment-19862)
matched that Git export. See the [upgrade notes](../0.18.0_release_notes_draft.md)
and [source receipt](../evidence/release_0_18_0_source_2026-12-27.json).

The public Conda baseline remains [0.17.1](../completed_proposals/release_0_17_1.md).
No 0.18.0 Conda file has been built or promoted. Keep this report open
through verification of the public file.

## How

The [plan](../../devtools/conda-build/release_plan.toml) retains a single
staged noarch artifact for Python 3.11–3.14 on Linux x86_64, macOS arm64
and Windows x86_64. Start from the tagged commit even when `main` advances.
Recheck all 17 dependency routes before building.
The [temporary operating policy](https://git.uibcdf.org/MolI/MolI/src/branch/main/devguide/policies/interim_linux_validation_and_conda.md)
only permits manual publication of a Linux/Python 3.14 build. Retain this
candidate's broader target and keep local validation separate from staging.

### Retrieving the evidence

The [0.18.0 validation comment](https://git.uibcdf.org/MolI/argdigest/issues/42#issuecomment-19800)
has the private archive `argdigest-0.18.0-35b40ab-local-validation.zip`.
Check the download against the source receipt, extract it and run
`sha256sum -c SHA256SUMS` inside `0.18.0-35b40ab/`. The final reports
are `evidence/source.xml` and `evidence/final-installed.xml`. Scripts
refer to disposable paths. Reserve a fresh Ixtlilton turn for full reruns.

The [earlier 0.17.2 rehearsal](https://git.uibcdf.org/MolI/argdigest/issues/42#issuecomment-19279)
at `a088543` has its own attachment. The initial audit at `7704029` is
attached to [#42](https://git.uibcdf.org/MolI/argdigest/issues/42).
Use those two only for historical comparisons.

### Installed integration coverage

The export of `1c94f78` skipped the collective error-path test solely because
the three sibling Git checkouts were absent. Reproduce with
`python -m pytest --receptor=llm tests/e2e/test_collective_error_path.py`
in an isolated export with the scientific providers available. The revised
test runs the same assertions against the selected environment, checking
that the ArgDigest import still resolves to the original file. Only a source
run can prepend sibling checkouts. The focused test passed with local
siblings and with the public full-profile provider files in a standalone
export. Revision `a088543` superseded `1c94f78` with this coverage.

## Why

The reduced binding work must preserve actual arguments, diagnostics and
client behavior. [Measured examples](../completed_proposals/validated_call_overhead.md)
include two small MolSysMT queries. The DepDigest minimum changes from
0.11.0 to 0.12.0. The [suite impact issue](https://git.uibcdf.org/MolI/MolSysSuite/issues/153)
records the [registry review](https://git.uibcdf.org/MolI/MolSysSuite/pulls/154)
and the consumer handoff. Follow [Praxis #30](https://git.uibcdf.org/MolI/praxis/issues/30)
for the client constraint that excludes 0.18.0.

## Acceptance criteria

- [x] Verify the source tag, archive, policy, dependency routes, CLI,
  local wheel, both local profiles and [quiet calls](../collective_evidence_pack.md).
- [x] Notify [MolSysSuite #157](https://git.uibcdf.org/MolI/MolSysSuite/issues/157)
  and [MolI #112](https://git.uibcdf.org/MolI/MolI/issues/112) of the source tag.
- [ ] Run the twelve source cells on the tagged commit. Stage noarch build 0
  through the reviewed route and record the exact inputs in Forgejo #42.
- [ ] Retain the original staged file, SHA-256, resource checks and producer
  receipts. Exercise that file across twelve full and twelve NumPy-free
  installed cells. Keep the 28 nested-signal tests in the full profile.
- [ ] Obtain a separate publication decision and promote the validated file.
  Verify its public digest, solver index and fresh installation. Record the
  actual publication date and update both notices and the public claims.
  If source changes are necessary, preserve the tag and qualify a new version.
