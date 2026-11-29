# Reporting protocol

This repository implements the common lifecycle accepted in `uibcdf/molsyssuite#11`.
That central policy owns the shared meanings; this document maps them to ArgDigest.

## Ownership and identity

Use the [ArgDigest Forgejo tracker](https://git.uibcdf.org/MolI/argdigest/issues)
for internal bugs and proposals. Public and historical reports retain their
GitHub references. Use a full URL for new cross-repository Forgejo references
and the original identifier for historical records.
[Issue tracking and migration mappings](ISSUE_TRACKING.md)

The queue validator currently accepts `uibcdf/argdigest#<number>` in report
metadata. Imported issues can be linked through the migration mappings.
Forgejo-only reports still need validator support. The current development
checkpoint carries the issue links and handoff evidence for that work.

Every queued document must have an owning issue. Not every incoming issue needs a
document: create one after triage when the theme needs durable analysis.

## Local paths

- `pending_bugs/`: open defects;
- `pending_proposals/`: open proposals;
- `solved_bugs/`: resolved defects;
- `completed_proposals/`: implemented proposals;
- `archive/withdrawn_proposals/`: withdrawn or superseded proposals.

These three resolved locations together are ArgDigest's permanent archive. Historical
files listed by `devtools/devguide_reports.py::LEGACY_ARCHIVE` predate adoption and remain
immutable without retrofitted issue metadata. No queued report is exempt.

## Filing and closing

Open the issue first, copy `templates/report.md`, fill the common metadata, expand the
What / How / Why analysis, and regenerate indexes. At closure, set a closed status and
date, cite a test in `guard` or a durable rule in `normative` for resolved work, move the
record to its mapped archive, regenerate indexes, and close the issue with the outcome,
guard, and final record path.

For reports resolved on or after 2026-09-20, the local validator applies the default
Python guard profile defined by MolSysSuite: one addressable pytest module, function, or
class-method selector under `tests/` or `devtools/tests/`. This mechanical check proves
addressability, not relevance; the resolution must explain why the selected assertion
protects the reported failure mechanism. See `MOLSYSSUITE_GUIDE.md` and the canonical
`uibcdf/molsyssuite` reporting protocol for the complete contract.

**Archive, never delete.** Correct open reports in place. Append a dated correction to
an archived report rather than rewriting the original historical claim.

The owning tracker and report state must agree after filing and closing.
Tracker operations remain manual. The repository guard runs offline.

## Checks

```bash
python devtools/devguide_index.py
python devtools/devguide_index.py --check
python -m pytest --receptor=llm tests/test_reporting_protocol.py
```
