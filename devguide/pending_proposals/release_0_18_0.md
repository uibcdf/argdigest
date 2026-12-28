---
summary: Prepare and qualify the 0.18.0 release for every supported platform.
issue: https://git.uibcdf.org/MolI/argdigest/issues/42
status: active
opened: 2026-12-27
closed:
verification: inspected
area: [release, compatibility, performance]
guard:
normative:
blocked_by: []
supersedes: []
---

# ArgDigest 0.18.0

## What

Prepare build 0 from the [reviewed changes](../collective_evidence_pack.md)
since 0.17.1. The [release notes](../0.18.0_release_notes_draft.md) describe
the named-rule audit, CLI exit codes, DepDigest minimum and upgrade steps.
On 2026-12-27 the maintainer selected 0.18.0 for these client-visible changes.
The public release remains 0.17.1. Publication requires a separate decision
on the qualified candidate.

The 0.17.2 wheel from [`a088543`](https://git.uibcdf.org/MolI/argdigest/commit/a08854335b965bf34572268aca62e950f3d72e19)
was a local rehearsal. Repeat the checks with the 0.18.0 source and artifact.

## How

The [plan](../../devtools/conda-build/release_plan.toml) retains a single
staged noarch artifact for Python 3.11–3.14 on Linux x86_64, macOS arm64
and Windows x86_64. Check all 17 dependency routes before building.
The [temporary operating policy](https://git.uibcdf.org/MolI/MolI/src/branch/main/devguide/policies/interim_linux_validation_and_conda.md)
only permits manual publication of a Linux/Python 3.14 build. Retain this
candidate's broader target and keep local validation separate from staging.

Record immutable source, command, environment, exits, skipped tests and
artifact hashes in [Forgejo #42](https://git.uibcdf.org/MolI/argdigest/issues/42).
For a local rehearsal, export the exact tree, apply
`devtools/conda-build/freeze_project_version.py 0.18.0` in the disposable
export, build a wheel and run the installed checks from a separate directory.
Use the approved Ixtlilton turn and isolated prefixes. Keep the public
provider profile distinct from editable siblings.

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
and [registry review](https://git.uibcdf.org/MolI/MolSysSuite/pulls/154)
track adoption separately.

## Acceptance criteria

- Verify the exact source, policy, dependency routes, CLI, wheel and all
  twelve source cells. Run the quiet-call guards with real provider versions.
- Retain the original staged file, SHA-256, resource checks and producer
  receipts. Exercise that file across twelve full and twelve NumPy-free
  installed cells. Keep the 28 nested-signal tests in the full profile.
- Confirm release approval before tagging. Recheck citation metadata and
  record the actual release date when known. If a source change is needed,
  repeat qualification on that revision.
- Verify the original file on the public channel and in its solver index,
  exercise a fresh installation, check the source archive separately and
  send the release-specific MolSysSuite notice. Update public claims only
  with verified results.
