# Development Notes

## Current checkpoint

The [0.18.0 release record](pending_proposals/release_0_18_0.md) tracks
preparation and outstanding qualification. Public claims still refer to
0.17.1. The candidate keeps the staged noarch route.

On 2026-12-27, the [stabilization review](collective_evidence_pack.md)
verified the maintenance changes through `aa54110` on Linux and Python
3.14.10. Forgejo #31–39 cover configuration errors, call shape, aliases,
CLI behavior, developer examples, the DepDigest minimum and release evidence.
[Forgejo #41](completed_proposals/validated_call_overhead.md) records
the timings and quiet-call guards. On two three-atom MolSysMT queries the
median time dropped by 15% and 20%. The named bypass stayed near 2.4 µs.
Run the [benchmarks](../devtools/README.md#measure-repeated-calls) when
changing binding or diagnostics.

On 2026-12-27, [Forgejo #28](solved_bugs/positional_bypass_arguments.md)
restored Python's original call on positional bypass and
[Forgejo #29](solved_bugs/delegating_domain_guidance.md) corrected the
delegating-domain example. These are source changes. MolSysSuite owns
distribution of the revised guide.

## Previous maintenance checkpoint

Reviewed on 2026-11-28. Forgejo owns internal development and issue tracking.
The most recent verified public release in the repository is
[0.17.1](completed_proposals/release_0_17_1.md), qualified for Python 3.11–3.14
on Linux, macOS arm64, and Windows. ArgDigest enters a maintenance pause
after the README refresh. Tagging 1.0.0 requires collective
receiving evidence and explicit release-owner confirmation.
[Issue tracking](ISSUE_TRACKING.md) · [Stability checklist](1.0.0_checklist.md)

### Work completed and evidence

| Work | Checkpoint state |
| --- | --- |
| [#1 · PyUnitWizard installation hint](https://git.uibcdf.org/MolI/argdigest/issues/1) | Commit [`cd277cd`](https://git.uibcdf.org/MolI/argdigest/commit/cd277cd44ae9a6913dcb2e9c596702b70afed17d) declares the optional `uibcdf` Conda route. All 31 focused compatibility and PyUnitWizard boundary tests passed. DepDigest's current source renders `conda install -c uibcdf pyunitwizard` and omits pip. The source audit is closed in Forgejo. The DepDigest 0.11.0 renderer ignores the configured channel and remains in scope for the dependency-floor review. |
| [#23 · Beartype notice in MolSysViewer](https://git.uibcdf.org/MolI/argdigest/issues/23) | Consumer commit [`399d4e2`](https://git.uibcdf.org/MolI/argdigest/commit/399d4e27a08ac24b19221ace53af44e03a42c3d4) declares `user_console_once` for `ARG-WARN-TYPECHECK-001`. [SMonitor PR #44](https://git.uibcdf.org/MolI/smonitor/pulls/44) integrated the provider change at [`39b93d4`](https://git.uibcdf.org/MolI/smonitor/commit/39b93d4de8c7ba4aa0f64a20c9c87ac973aebbaf). The fresh-kernel guard and all five diagnostics tests passed on the verified development revisions. [MolSysViewer #349](https://git.uibcdf.org/MolI/molsysviewer/issues/349) records the accepted JupyterLab check. |
| [#2 · MolSysSuite policy adoption](https://git.uibcdf.org/MolI/argdigest/issues/2) | Commit [`e306797`](https://git.uibcdf.org/MolI/argdigest/commit/e306797184d72fb461419130c2a125928cb87b91) pins `policy-v1.6.0` and records the reviewed workflow digest in `devtools/dependency_routes.toml`. The frozen conformance and separate current-guide audit passed on that commit. |
| [#25 · Configuration resolution](https://git.uibcdf.org/MolI/argdigest/issues/25) | Commit [`86c8c3f`](https://git.uibcdf.org/MolI/argdigest/commit/86c8c3fed53f69fdc103aa9d392472b5219e474d) keeps module lookups cached and reads global defaults and explicit `DigestConfig` objects directly. [Public API regressions](../tests/test_api_contract.py) cover changing the defaults object and passing a list of digester sources or a PyUnitWizard context dictionary. |
| [#27 · README release and coverage](https://git.uibcdf.org/MolI/argdigest/issues/27) | The [README](../README.md) identifies the public 0.17.1 release, its installed Conda qualification, its Zenodo version DOI, and the scope of the last uploaded Codecov report. |

### Reproducing the Beartype checkpoint

SMonitor's existing coalescing and duplicate policies rendered two notices in
a probe with two different callers. The candidate applies the one-time rule
at delivery to the user console. Structured events, developer output, and
diagnostic severity are covered by the provider and consumer tests.

The saved patch was re-applied and tested on SMonitor source
`4201be63513c13d9859b1a78c1a43fa8a5a8e655`, observed on its Forgejo `main`
on 2026-11-28. Patch SHA-256 is
`f5a7c1d3ebbfbd119ec97b7bbd0f06d42c5ac3f4a9d48252ef02a6339c820772`.
Use an isolated SMonitor checkout at that revision and apply the saved patch
there. Run the tests in the checkout of the project named below, under
`MolI_dev@3.14` with Python 3.14.10. For the ArgDigest candidate run, put the
patched SMonitor checkout on `PYTHONPATH` and make Beartype 0.23.1 available
for the installed-dependency test. The absence, broken import, and transitive
import cases use controlled fresh processes.

- SMonitor candidate, 104 passed with
  `python -m pytest --receptor=llm tests/test_core.py tests/test_policy.py tests/test_capture_policy.py tests/test_hardening.py tests/test_config_extended.py tests/test_integrations.py tests/test_console_handler_extended.py`.
- ArgDigest with patched SMonitor, 59 passed with
  `python -m pytest --receptor=llm tests/test_optional_typecheck_diagnostics.py tests/test_capture_policy.py tests/test_diagnostic_registration.py tests/test_smonitor_contracts.py tests/test_beartype.py`.
- ArgDigest with the existing SMonitor checkout at `0319f65`, four passed and
  one skipped in `tests/test_optional_typecheck_diagnostics.py`. The skipped
  test requires the new console option.

For the notebook smoke, start a fresh kernel with the patched SMonitor and
without Beartype. Run `import molsysviewer as msv`, then evaluate
`view = msv.demo["dialanine"]` and display `view`. In a second cell, load the
demo again. Check for widget MIME output and exactly one Beartype notice with
one installation hint across both cells. Close both views and the kernel.
The smoke on 2026-11-28 passed this check with MolSysViewer
`2a58c31d1eb6a190401d6b77f86d6e738992526e`. The kernel emitted
`application/vnd.jupyter.widget-view+json` and `text/plain`.

The checkpoint checks are focused source evidence. The complete validation
for this checkpoint belongs to the weekly manual Linux/Python 3.14 cycle
on Ixtlilton.
[MolI Git operations](https://git.uibcdf.org/MolI/MolI-git/src/branch/main/MOLI_GIT_GUIDE.md#interim-manual-linux-validation)

The reporting index check, all six reporting tests, and Ruff passed. The
Sphinx HTML build rendered the new Beartype section. Strict Sphinx builds
for both the checkpoint and its baseline `cd277cd` reported the same three
heading warnings in [the documentation index](../docs/index.md).

### Follow-up validation

SMonitor PR #45 tested the patch at `9e9b060`, based on `ff489d6`. Its
Linux/Python 3.14.10 suite passed all 991 tests with the sibling checkouts
present and `SMONITOR_REQUIRE_COLLECTIVE_E2E=1`.

The three new ArgDigest configuration regressions failed on `6ab0b8b` and
passed with the fix. The local ArgDigest candidate passed 513 tests with
SMonitor at `ff489d6` and skipped the one-time notice test. With `9e9b060`
all 514 tests passed. These runs used Beartype 0.23.1 and Pydantic 2.12.5
from an isolated dependency directory.

The ordered reproduction also passed on the committed candidate `86c8c3f`.
Its focused check had 52 passes and one optional Beartype skip in
`MolI_dev@3.14` with Python 3.14.10 and SMonitor at `ff489d6`. Ruff lint
and format passed.
[Exact test selection](https://git.uibcdf.org/MolI/argdigest/pulls/26)

### MolSysSuite policy validation

The published `policy-v1.6.0` tag object `4d20cfc2e6d2aff783561410f23f69d660bca92e`
resolves to `698fbdfd4b0a53b6b7cc49815e1102cd9c117749` in Forgejo and GitHub.
On ArgDigest `e306797`, that frozen checker passed. The separate guide and
instruction audit at MolSysSuite `115f9a8` verified the common guide and
both contributor instruction files. The live inventory found the policy caller
and all five registered guide copies current using the registered checkout names.

The dependency preflight at `43b9f94` verified all 17 declared routes.
Ruff 0.16.5, the report index check, and 27 administrative tests passed on
Ixtlilton with Python 3.14.10 in `MolI_dev@3.14`. Complete source validation
follows the weekly manual cycle.
[MolSysSuite rollout](https://git.uibcdf.org/MolI/molsyssuite/issues/17)

### README and coverage verification

On 2026-11-28, public Codecov showed the complete `main` report for
`7e92a06ebbfe8ab7bbb142fe01bf5dc10427d939` at 94.75% and rendered a 95% badge.
The Linux and Python 3.14 job completed its upload in GitHub Actions run
`42963336059` for that source commit. The upload was checked with native
GitHub CLI metadata because the available CLI was 2.46.0 and GH Run Receptor
requires 2.48.0 or newer.
[Codecov report](https://app.codecov.io/gh/uibcdf/argdigest/commit/7e92a06ebbfe8ab7bbb142fe01bf5dc10427d939) · [GitHub Actions run](https://github.com/uibcdf/argdigest/actions/runs/42963336059)

### Git source receiving for #23

SMonitor's next delivery will be a Git tag during the MolI Conda publication pause.
The latest SMonitor tag observed in Forgejo was `0.23.0`, at `ed3231c`, which
precedes the merged console change at `39b93d4`.

On 2026-11-28 the receiving check used `MolI_dev@3.14`, Python 3.14.10 and
ipykernel 7.4.0 without Beartype. It used ArgDigest
`74b15e350d1ef42d0b202d26f8b57641f5ae4c27`, SMonitor
`39b93d4de8c7ba4aa0f64a20c9c87ac973aebbaf`, and MolSysViewer
`caf46f76a6758d96b4a63a8a393588a2670ff968`. The SMonitor and MolSysViewer
imports came from temporary snapshots of their verified `origin/main` commits.

The MolSysViewer fresh-kernel guard passed. Its two `dialanine` cells emitted
distinct widget references, with one Beartype notice and its hint in the first
cell and zero copies in the second. The five ArgDigest tests in
`tests/test_optional_typecheck_diagnostics.py` passed, including separate
structured warning events for each caller. The MolSysViewer maintainer's
independent JupyterLab check records both rendered canvases.
[MolSysViewer receiving evidence](https://git.uibcdf.org/MolI/molsysviewer/issues/349)

### Maintenance and resumption

The [DepDigest minimum](solved_bugs/depdigest_hint_floor.md) is now 0.12.0
in development. Check pinned environments before adopting this change.
The public release remains 0.17.1. Recheck the release matrix and collective
acceptance before tagging. As of 2026-12-27 the
[reporting protocol](reporting_protocol.md) and index support
Forgejo issue URLs alongside historical GitHub identifiers.

The [type-stub generator proposal](pending_proposals/build_stubs_compiler.md)
remains deferred to the post-1.0 plan.

### Reproducing the defaults-cache defect on the baseline

Run these tests on `6ab0b8b` in the given order. On 2026-11-28 the first
passed and the second raised `DigestNotDigestedError` after inheriting
cached strictness.
The second test passed in isolation during the initial investigation.

```bash
python -m pytest --receptor=llm \
  tests/test_api_contract.py::test_decorator_explicit_strictness_overrides_defaults \
  tests/test_argument_digestion_selection.py::test_unspecified_selection_preserves_historical_inference
```

## Historical implementation notes

### Caller-aware digester helpers

- Added `argdigest.core.caller.normalize_caller`, `argdigest.core.caller.caller_matches`, `argdigest.core.caller.caller_is_one_of`, and `argdigest.core.caller.caller_startswith` as lightweight helper APIs for downstream digester authors.
- What changed in practice: downstream digesters can now express callable-specific optional semantics without open-coding fragile string logic such as repeated `caller.endswith(...)` or ad-hoc `caller.startswith(...)` branches.
- Why this was necessary: MolSysMT now exposes `MolSysBuilder` and `build.editable(...)` as normal public APIs. Those APIs legitimately accept values such as `molecular_system=None`, `atom_type=None`, `group_type=None`, or `entity_name=None` depending on the callable. Treating these as exceptional cases outside digestion would have weakened both ArgDigest and the downstream API contract.
- Design decision: the correct place to solve this is the digestion layer, not the downstream API. ArgDigest therefore grows a slightly richer caller helper surface while keeping the public top-level API stable.
- These helpers remain outside the top-level public surface so the stable `argdigest.__all__` contract does not change during the pre-1.0 hardening window.

### Axis 1 and the function argument contract

- Added `argdigest.core.function_contract` (`Domain`, `FunctionContract`, resolution and
  checking) and `argdigest.core.function_loader` (discovery), plus the
  `unknown_argument` policy, the `FUNCTION_SOURCE` / `DOMAIN_SOURCE` configuration, and
  the `UnknownArgumentError` / `MissingArgumentError` / `ArgumentConsistencyError` /
  `FunctionContractWarning` catalogued diagnostics.
- What changed in practice: ArgDigest covered one axis only — *given an argument name, is
  its value valid?* It had no way to ask *may this function receive this argument at
  all?*, and `bind_arguments` silently discarded any keyword a closed signature did not
  declare. A mistyped argument therefore ran with the default and returned a plausible
  wrong answer. Measured in MolSysMT: a one-letter slip in `structure_indices` returned
  all 5000 structures of a trajectory instead of the three requested, with no
  diagnostic. 22 of its 26 public callables behaved that way, and the other four failed
  with a raw `KeyError` or a `TypeError` naming a private converter.
- Why this was necessary now: **ArgDigest was more permissive than the language it
  wraps.** Plain Python raises `TypeError` for an unexpected keyword; a decorated
  function accepted it. Stabilizing `1.0.0` on top of that would have frozen the
  anomaly into the contract every downstream library depends on.
- Design decision: the consumer declares only data — a `Domain` pointing at its own
  source of truth and a `FunctionContract` per function or family. Discovery, the
  resolution order (exact caller, then longest matching pattern, then default),
  enforcement, diagnostics and introspection stay in ArgDigest. A closed signature is
  held to its own parameters with no declaration at all, which is why MolSysMT gained
  protection on 19 functions without writing a rule for any of them.
- Continuity with the previous note: `caller.endswith(...)` in downstream digesters,
  which the `argdigest.core.caller` helpers made safer to write, was the symptom of this
  missing axis. Function-dependent rules had nowhere to live and lodged inside
  per-argument digesters — 102 of MolSysMT's 392 branch on `caller`. Axis 1 gives those
  rules a home; the helpers remain the right tool for the value-digestion cases that
  legitimately depend on the caller.
- Gap at that checkpoint: a *delegating* domain, whose admissible keywords depend on values resolved
  at call time (a converter chosen by `to_form`, for instance), is not expressible,
  because a `Domain` decides membership from the keyword alone. Such functions keep the
  permissive default. `molsysmt.basic.convert` is the live example.
- Evidence: 148 ArgDigest tests, ~8300 MolSysMT tests with the policy set to `error`
  plus its fast release gate at 12/12, and 1296 MolSysViewer tests with nothing declared
  on its side. No downstream call in either consumer had to change, which is what a
  defect that only reaches users looks like.

### Call shape and passport removal (2026-08-12/13)

- **A decorated function is now called back the way it was declared.** `fn(**bound)` lost
  `*args` entirely and mishandled positional-only parameters; `core/utils.build_call`
  reconstructs the split, and `DigestionPlan.requires_call_shape` decides once at
  decoration time so signatures with neither feature pay nothing. Reported from
  MolSysViewer; the suspected positional-only failure was confirmed and fixed by the same
  change. The var-positional digestion semantics — one tuple, one digester, named for the
  parameter — are now written down rather than discoverable from a warning.
- **`ValidatedPayload` is removed, not replaced.** Two live defects, both consequences of
  its shape: declared twice so the decorator could never match a payload from the
  PyUnitWizard pipelines, and honoured by argument *name* with no record of which
  verification it represented, so one library's claim silenced another's digester.
- **A replacement was built, measured, and declined.** Value certification by identity,
  claim bound to the issuing digester, 3.5 µs to issue and 0.46 µs to consult, 27 tests
  green. Declined because it asked every digester author to learn `by`, `guard` and
  `source` for a problem no consumer had — the mechanism it replaced had zero users
  across MolSysMT, MolSysViewer and PyUnitWizard. Preserved with its code in
  `pending_proposals/value_certification/`.
- **The root cause was not ours.** A digester cannot cheaply short-circuit because
  `puw.get_unit` costs 363 µs where pint's own attribute answers in 0.88, and the cost is
  flat with array size. Filed as a proposal in PyUnitWizard. **The lesson worth keeping:
  we nearly added a caching layer to compensate for a missing predicate upstream.**
- **And the upstream fix landed the same day, which settles it.** PyUnitWizard
  implemented the predicate: `puw.check(q, unit='nm')` went from 887 µs to 10.26, and
  MolSysMT's `digest_coordinates` from 0.659 ms to 0.026 on already-canonical input — 25x
  on the exact case certification was designed for, with nothing new for a digester
  author to learn. Declining the mechanism was not a trade-off; the alternative was
  simply better.
- **Measurement discipline paid twice, and cost once.** The one performance defect
  actually found (`uibcdf/molsysmt#147`, a digester on an internal predicate called 434
  times per user action) came from refusing to accept a benchmark's own diagnosis. But
  two of my own counts were wrong the same way — enumerating `(module, name)` pairs
  instead of object identities inflated 13 319 decorated callables to 26 519. Count
  identities.
