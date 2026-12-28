# ArgDigest maintenance checkpoint

**27 December 2026 · Feature development paused.** Resume for a reproducible
regression, a client request, a guide review or the next Conda qualification
window. No open defect was recorded in the [local queue](pending_bugs/README.md)
or the [Forgejo tracker](https://git.uibcdf.org/MolI/argdigest/issues) at handoff.

| What to use | State at handoff |
| --- | --- |
| Source | [0.18.0](https://git.uibcdf.org/MolI/argdigest/src/tag/0.18.0) points to [`35b40ab`](https://git.uibcdf.org/MolI/argdigest/commit/35b40ab21eac2a214711399fae8528d2b9cc6bfc). Later documentation commits belong to `main`. |
| Public installation | [0.17.1](completed_proposals/release_0_17_1.md) remains the verified Conda release. The 0.18.0 wheel was for local testing only. |
| Client migration | [0.18.0 notes](0.18.0_release_notes_draft.md) cover DepDigest ≥ 0.12.0, argument binding, configuration imports and CLI exit codes. |

## Where to resume

1. **Packaging.** Continue [ArgDigest #42](https://git.uibcdf.org/MolI/argdigest/issues/42)
   from the [release record](pending_proposals/release_0_18_0.md). The source
   tag is complete. The planned noarch package needs the full matrix and a
   separate publication decision. Keep the original tag fixed.
2. **Documentation.** Review [PR #40](https://git.uibcdf.org/MolI/argdigest/pulls/40)
   against the latest base for [ArgDigest #30](https://git.uibcdf.org/MolI/argdigest/issues/30).
   It updates only `DEPDIGEST_GUIDE.md`. The registered guide comes from
   [MolSysSuite's rollout](https://git.uibcdf.org/MolI/MolSysSuite/issues/150).
3. **Consumers.** [Praxis #30](https://git.uibcdf.org/MolI/praxis/issues/30)
   owns the `argdigest<0.18` conflict. [MolI #113](https://git.uibcdf.org/MolI/MolI/issues/113)
   tracks the review of dependency bounds. [MolSysSuite #151](https://git.uibcdf.org/MolI/MolSysSuite/issues/151)
   tracks distribution of ArgDigest's own guide. Check owner responses before
   treating a client as upgraded.
4. **Later milestones.** [1.0.0](1.0.0_checklist.md) still needs collective
   validation and owner approval. The [stub generator](pending_proposals/build_stubs_compiler.md)
   stays deferred until after 1.0.

## What passed

On Linux x86_64 and Python 3.14.10 the tagged source and the installed
scientific wheel each passed the same 578 tests with zero skips. The
NumPy-free core also passed. All 8,240 successful calls in the separate
console check returned the expected values and produced no output.
See the [measurements and limits](collective_evidence_pack.md) and the
[validation record](https://git.uibcdf.org/MolI/argdigest/issues/42#issuecomment-19800).

## Check a fresh clone

Run from the repository root in the development environment with
[Pytest Receptor](../PYTEST_RECEPTOR_GUIDE.md) installed.

```bash
git status --short --branch
git rev-parse 'refs/tags/0.18.0^{commit}'
python -B devtools/devguide_index.py --check
python -B -m pytest --receptor=llm tests/test_reporting_protocol.py
```

The tag must resolve to `35b40ab21eac2a214711399fae8528d2b9cc6bfc`.
Check `git diff 0.18.0..HEAD -- argdigest` for later runtime changes.
These quick checks cover the handoff. For changes to binding or diagnostics,
also run the [call benchmarks](../devtools/README.md#measure-repeated-calls)
and the [quiet-call guards](completed_proposals/validated_call_overhead.md).

[Guide index](index.md) · [Open proposals](pending_proposals/README.md) ·
[Issue mappings](ISSUE_TRACKING.md) · [Reporting protocol](reporting_protocol.md)
