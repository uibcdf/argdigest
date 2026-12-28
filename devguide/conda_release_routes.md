# Conda release routes

## 0.18.0 source tagged, Conda pending

[Forgejo #42](https://git.uibcdf.org/MolI/argdigest/issues/42) tracks the
staged noarch build-0 candidate for the [0.18.0 source](pending_proposals/release_0_18_0.md).
Use the tagged commit `35b40ab` for that version. Keep all 12 source, 12 full installed and
12 minimal installed cells. The full profile retains SMonitor 0.22.1,
DepDigest 0.15.1 and PyUnitWizard 0.27.0. The NumPy-free profile uses
SMonitor 0.16.0 and DepDigest 0.12.0. The temporary manual publication
route is restricted to `linux-64` and Python 3.14. This candidate awaits
the full release route. Local wheel checks are preparation evidence only.

## Released 0.17.1

Release ownership is `uibcdf/argdigest#51`; release-specific consumer coordination
is `uibcdf/molsyssuite#169`, with contract/guide follow-up in #164. Canonical tag
and GitHub Release title `0.17.1` identify original qualified source
`c9c9ee623dab5331fdfa4227bd784dd38620e18b`. Public
`argdigest-0.17.1-py_0.tar.bz2` is 55,828 bytes and retains SHA-256
`5af09e12b0c3d344337f2a2d90ac8b5fcea5be8a8467694c41e3daac018c3899`
from staging through main promotion and fresh public receiving.

Source `42071223440`, original producer `42094355330`, full installed
`42111095969`, minimal core `42111100594` and same-file promotion
`42127310186` passed their native required steps. Both installed matrices
retain all twelve Linux/macOS arm64/Windows and Python 3.11–3.14 cells. Full
fixtures select public SMonitor 0.22.1 / DepDigest 0.15.1 / PyUnitWizard 0.27.0,
the complete scientific selection and the 28 nested-signal receiving controls.
The separate NumPy-free core matrix retains SMonitor 0.16.0 / DepDigest 0.11.0.
The optional PyUnitWizard API minimum is corrected to >=0.22.0; general required
runtime floors remain unchanged.

Independent public registry/index/download and fresh Linux/Python 3.14 receiving
verify the same file, CLI, installed import origins and unchanged payload.
Public scientific receiving passed 533 tests with one absent-sibling E2E skip;
all 28 SMonitor receiving controls passed. Source-only Zenodo record `23991088`
matches all 362 files of the original tagged Git export; it does not archive the
Conda binary. The accidentally duplicated producer `42094355382` failed at
staging upload and qualifies no file; its distinct unaccepted private digest and
original unverified receipt remain in the qualification evidence.

Records: `completed_proposals/release_0_17_1.md`,
`evidence/release_0_17_1_qualification_2026-11-05.json`,
`evidence/release_0_17_1_publication_2026-11-05.json` and
`evidence/release_0_17_1_receiving_20261105/`.

## Released 0.17.0

Release ownership is `uibcdf/argdigest#40`; consumer coordination is
`uibcdf/molsyssuite#123`. The staged build-0 plan retains Python 3.11–3.14 on
Linux, macOS arm64 and Windows, public full-suite providers and the existing
NumPy-free dependency floors. It adds declared contract ownership and the
alias-presence/staticmethod repairs from #37, #38 and #39. The complete installed
selection includes their tests; the separate core probe exercises explicit
ownership, runtime identity and both staticmethod orders without NumPy.

The maintainer authorized publication after exact staged qualification. Stable
tag/release title `0.17.0` identifies original producer
`c7128f09b2fe064b6c5603d1077dbd2cec52223d`. Public
`argdigest-0.17.0-py_0.tar.bz2` retains SHA-256
`9c35fa297b5a85dc65ac49ccd108f60f08dbeac4f745d6c369a767c0a0b3a3e1`.
Source `39878899217`, producer `39879184044`, full installed `39879578589`,
core installed `39879578248` and exact-file promotion `39881036506` passed
their required native steps. Independent registry and solver-index checks
confirm the public file. Source-only Zenodo record `23583152` matches all
338 files of the original tagged Git tree; it does not archive the Conda file.
Complete receipts and public closeout:
`completed_proposals/release_0_17_0.md`,
`evidence/release_0_17_0_qualification_2026-10-22.json` and
`evidence/release_0_17_0_publication_2026-10-22.json`.

## Released 0.16.0

The released profile prepared under `uibcdf/argdigest#32` selects public
SMonitor 0.21.0 and DepDigest 0.15.1 and requires both
`--require-registration-only` and `--require-scoped-capture`. An actual child
pytest guard proves that missing registration capability fails this profile
rather than silently skipping it. Nine declared resources include the public
`argdigest/diagnostics.py` module. The separate minimal-core matrix retains
SMonitor 0.16.0 / DepDigest 0.11.0; its probe explicitly checks refusal of both
restrictive capture and registration-only diagnostics on the older provider.

The maintainer authorized release 0.16.0 on 2026-10-14 under
`uibcdf/argdigest#36`. The committed plan selects staged build 0 and preserves
the existing complete source/full installed/minimal-core gates. Publication
completed on 2026-10-14 and was reconciled on 2026-10-20. Public
`argdigest-0.16.0-py_0.tar.bz2` has SHA-256
`e82d82680d79ae3d5df9917b1662d2855ed8485128943b72ddec87a5769a467d`.
Producer `38567520662`, full installed `38568051160`, minimal-core
`38568053243` and promotion `38572471948` passed. Complete receipts:
`completed_proposals/release_0_16_0.md` and
`evidence/release_0_16_0_public_receiving_2026-10-20.json`.
The historical release plans remain available in their immutable tags.

## Released 0.15.0

Release ownership: `uibcdf/argdigest#31`; consumer coordination:
`uibcdf/molsyssuite#106`. Its original staged route and provider pins are retained
in the immutable tag and receipts. Full installed qualification required public SMonitor 0.19.0
and `--require-scoped-capture`, making an unavailable scoped API fail rather than
skip. All eight declared resources are checked before and after scientific
tests. The independent NumPy-free matrix retains the public SMonitor 0.16.0 /
DepDigest 0.11.0 floors and adds explicit digestion selection and restrictive
capture refusal checks.

Public `argdigest-0.15.0-py_0.tar.bz2` has SHA-256
`b0f22038a8ad1c888dca10adedaca0fa14d2383a685a97c0602b7ca05f29d6a1`.
Original producer and tag identify `57447cc4ec1f7ce85078f8a939892efd075bc919`.
Producer `37524900085`, full installed `37525789576`, minimal-core
`37525794773` and promotion `37526759902` passed. Public metadata, solver index,
fresh installation, published documentation and source-only Zenodo record
`23197285` were independently verified. Complete receipts:
`completed_proposals/release_0_15_0.md` and
`evidence/release_0_15_0_2026-10-06.json`.

## Shared route adopted in 0.14.0

Release ownership: `uibcdf/argdigest#24`; consumer notice:
`uibcdf/molsyssuite#98`. The reviewed plan and resource inventory now use the
shared producer, promoter and archival workflows at
`5090a656cd8223826947575f329ee52aa664c725`. Installed qualification pins
`13a661e348275496a677a1bfe9650d68a03713a3`, the accepted native Windows Conda
repair in `uibcdf/molsyssuite#99` / `uibcdf/molsyssuite#100`.
This adopts the qualified build/upload repairs without requesting the deferred
general provider v2.3.0 rollout.

The build checks every declared source job and test step, builds once, inspects
embedded metadata/resources, then seals and uploads the exact file. The full
installed workflow runs all `tests/` outside source with public scientific
dependencies and checks provenance before/after. A separate twelve-cell
minimal-core matrix checks public dependency lower bounds without NumPy and
exercises classmethods, runtime `qualname` and literal-True bypass behavior.
Both matrices must pass before promotion. The promoter binds the full installed
run, verifies the public GitHub release and minimal-core matrix, then adds the
main label to the same SHA-256 and independently checks registry and solver index.

Use the committed build number. Package repairs require a new candidate and
additive build number. Administrative workflow repairs can qualify the unchanged
artifact under a separate full `qualification_sha`; preserve the original
producer, scientific selection, file digest and numeric tag. Never retry an
uncertain upload or promotion. Read-only public
verification may be repeated independently. Zenodo uses the pinned resumable
workflow, exact-tag manual probes and six-hour discovery from the fixed
2026-10-04 adoption cutoff. Pending ingestion is not an archival claim.

Public 0.14.0 is `argdigest-0.14.0-py_0.tar.bz2`, SHA-256
`983dca0f6bd0944d81fb1efc01e1dfa5c951e95abac6e7a0a08a13b7370d3b9e`.
The producer/tag identify `0fa776af2d271065c60727c28480b20c3ce09aee`;
installed workflow qualification identifies
`be39e899f3b9fef2d4ce705799ae19770f41f769`. Full installed run `37213239915`
and minimal-core run `37211211381` passed all twelve cells each. Promotion run
`37215001335` published the same digest; fresh public installation and source-only
Zenodo record `23139769` were independently verified. Complete receipts:
`completed_proposals/release_0_14_0.md`.

## Historical local route through 0.13.0

ArgDigest follows the two-route contract being developed in
`uibcdf/molsyssuite#27`. Before tagging, the committed
`devtools/conda-build/release_plan.toml` names one canonical version, direct or
staged route, reason, decision owner, and required exact-commit workflows.
The workflow checks that plan and GitHub's successful runs at the candidate
SHA. A package coordinate never denotes two byte sequences; never use
`--force` to repair a build.

The direct route is for a release with no pre-public installed-package gate or
staged file. It requires an empty version across the registry before building,
testing, and uploading to `main` once. The staged route is required when Python
or platform support, package topology, or dependency resolution needs installed
verification before public visibility. It uploads one `noarch: python` file to
`uibcdf/label/staging`, tests the exact file off-checkout, then promotes its
existing digest to `main` after a public GitHub Release. A higher build number
supersedes a defective staged candidate without overwriting it.
For a staged release, the release-triggered workflow validates the exact plan
and gates but deliberately skips the direct build; the explicit promotion
workflow performs publication. This avoids a misleading red direct-route job
without silently rebuilding a staged coordinate.

GH Run Receptor is the first inspection path for CI and Conda runs. Its compact
report is not registry evidence: retain exact GitHub run conclusions, producer
and route receipts, Anaconda file name/SHA-256 records, public package
installation, and Zenodo source-archive verification separately. The public
Python badge and central `admitted` state change only after those gates pass.

The 0.13.0 plan selected `staged`. Candidate commit
`9880fa7b990fd0987ff0de715b665eb9e11c11b2` passed the 12-cell source
matrix (`35695504353`) and policy gate (`35695504851`). Staging producer run
`35695683898` created `argdigest-0.13.0-py_1.tar.bz2`; run `35696336418`
verified its receipts and twelve clean installations. GitHub Release 0.13.0
is public, and release run `35697325021` skipped rebuilding. Promotion run
`35697373110` moved the same file to `uibcdf/noarch`. Independent public
registry inspection matched SHA-256
`273ae5053d0aaa2d207ec9a2c684588fe3da539219b1d91cdea3b1f8dd265007`.
A fresh Linux Python 3.14.7 environment installed `argdigest=0.13.0=py_1`
from public `uibcdf` and `conda-forge`, imported the package off-checkout,
and ran its CLI. Zenodo record `22892326` verified the source snapshot only;
it does not claim Conda archival.
