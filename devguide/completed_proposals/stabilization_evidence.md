---
summary: Refresh 1.0 readiness evidence and record outstanding collective verification.
issue: https://git.uibcdf.org/MolI/argdigest/issues/39
status: resolved
opened: 2026-12-27
closed: 2026-12-27
verification: inspected
area: [release, documentation]
guard:
normative: devguide/1.0.0_checklist.md
blocked_by: []
supersedes: []
---

# Refresh 1.0 readiness evidence and record outstanding collective verification

## What

The 1.0 checklist marks release gates complete using 0.9.0 evidence. The collective handoff and migration narrative still use the 0.9.x baseline.

## How

Compare the checklist with `devguide/collective_evidence_pack.md` and the current maintenance checkpoint. Separate past release evidence from the current candidate and cross-component approval.

[Source at the start of the review](https://git.uibcdf.org/MolI/argdigest/src/commit/7704029e03c4fd4ac46c22164f6b6ea6f35b0314/devguide/1.0.0_checklist.md#L68-L81).
The audit used Linux and Python 3.14.10.

## Why

Local green tests cannot qualify a future release. Keep performance, quiet operation and interoperability visible to maintainers.

## Acceptance criteria

Record at-source validation and outstanding release gates, retain historical evidence and leave release and collective decisions with their owners.

## Resolution

The checklist now separates source implementation checks from the pending
release matrix and explicit owner decision. The evidence pack links the
exact tested runtime, Linux wheel checks and repeatable timings. The
migration draft starts at 0.17.1 and retains the historical notes.
The checklist is the normative record for future release decisions.
