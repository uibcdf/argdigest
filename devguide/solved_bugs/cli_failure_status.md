---
summary: Return a failing CLI exit code for failed audit and health checks.
issue: https://git.uibcdf.org/MolI/argdigest/issues/35
status: resolved
opened: 2026-12-27
closed: 2026-12-27
severity: medium
verification: reproduced
area: [cli]
guard: tests/test_cli_additional.py::test_cli_process_exit_status
normative:
blocked_by: []
supersedes: []
---

# Return a failing CLI exit code for failed audit and health checks

## What

The command line prints an error and still exits successfully when it cannot inspect the requested module or a required health check fails.

## How

Run `python -m argdigest.cli audit absent_argdigest_module` and inspect the exit code. An injected failed health report also prints `FAIL` and returns zero.

[Source at the start of the review](https://git.uibcdf.org/MolI/argdigest/src/commit/7704029e03c4fd4ac46c22164f6b6ea6f35b0314/argdigest/cli.py#L94-L111).
The audit used Linux and Python 3.14.10.

## Why

Automated checks cannot reliably act on the outcome. Human-readable messages should stay available.

## Acceptance criteria

Cover real process exit codes for failed and successful commands, including agent generation errors. Preserve normal quiet application imports.

## Resolution

The module and installed CLI now use the status returned by main. The guard
checks successful audit, import failure and agent generation failure in child
processes. A separate injected health failure checks the printed report and
exit status without making an optional provider mandatory.
