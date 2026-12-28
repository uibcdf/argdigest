# ArgDigest Developer Guide

[Issue tracking](ISSUE_TRACKING.md) records the internal tracker,
GitHub issue mappings and recovery status.

## 1. Introduction

ArgDigest is a toolkit for enforcing input argument consistency in scientific Python libraries.
It combines argument-centric digestion with reusable pipeline-based validation.

## 2. Core Concepts

### 2.1 `@arg_digest` decorator

`@arg_digest` can execute two validation layers:

- Argument digesters discovered by name (`package`, `registry`, `decorator`, or `auto` styles).
- Pipelines registered by `kind` and `rules`.

If both layers are configured, argument digestion runs first, then pipelines run on transformed values.

### 2.2 Explicit mapping

Use `@arg_digest.map` to give each argument its own pipeline.

```python
from argdigest import arg_digest


@arg_digest.map(
    argument_digestion=False,
    feature={"kind": "std", "rules": ["strip", "upper"]},
    parent={"kind": "std", "rules": ["strip"]},
)
def link(feature, parent):
    return feature, parent


assert link("  id  ", " parent ") == ("ID", "parent")
```

### 2.3 Configuration resolution

ArgDigest supports four configuration modes:

1. Explicit decorator arguments (`digestion_source`, `digestion_style`, etc.).
2. Explicit config module (`config="my_lib._argdigest"`).
3. Environment config module (`ARGDIGEST_CONFIG="my_lib._argdigest"`).
4. Auto-discovery of `<root_package>._argdigest` when no explicit config/overrides are passed.

## 3. Error and Diagnostics Model

ArgDigest exceptions and warnings are catalog-backed and include context/hints.
Main classes are exposed from `argdigest.core.errors`.

Diagnostics stack:

- `argdigest/_smonitor.py` for runtime profile.
- `argdigest/_private/smonitor/catalog.py` for codes/signals.
- `argdigest/_private/smonitor/meta.py` for URLs and hint metadata.

Instrumentation:

- Digestion wrapper uses `@smonitor.signal`.
- `Registry.run` uses `@smonitor.signal(tags=["pipeline"])`.

## 4. Configuration and CLI

### 4.1 Configuration loading

```python
from argdigest.config import load_from_file

cfg = load_from_file("my_config.yaml")
```

Supported formats: `.py`, `.yaml/.yml`, `.json`.

### 4.2 CLI commands

```bash
argdigest audit my_lib.api
argdigest health-check
argdigest agent init --module my_lib
argdigest agent update --module my_lib
```

`audit` inspects the functions exposed by the imported module. It reports
unregistered rule names with the function, argument and pipeline kind.
Import any registration modules before auditing the API. Audit never
executes the rules. Failed imports, missing named rules, failed health
checks and failed agent file generation return a nonzero exit status.

## 5. QA Checklist (Before Release)

1. Tests:

```bash
python -m pytest --receptor=llm
```

2. Lint:

```bash
ruff check .
ruff format --check .
```

3. Install + CLI sanity:

```bash
pip install -e .
argdigest --help
```

Release quality rule: tests, lint, and formatting must all pass.

## 6. Packaging Rules

- Use setuptools package discovery for releases:

```toml
[tool.setuptools.packages.find]
include = ["argdigest*"]
```

- Do not replace this with a single-package list (for example `packages = ["argdigest"]`),
  because that excludes subpackages such as `argdigest._private`, `argdigest.core`,
  and `argdigest.pipelines` from wheels.
- Always validate wheel contents when changing packaging settings.

## 7. CI Workflow Guardrails

- The import smoke-check steps in CI/docs workflows must fail hard on import errors.
- Keep `set -euo pipefail` in import-check run blocks.
- Keep import checks running from outside the repository root (`cd` to home)
  so they validate installed wheel behavior, not local source-tree fallback.

## 8. Minimal Example

```python
from pydantic import BaseModel
from argdigest import arg_digest


class Feature(BaseModel):
    feature_id: str
    shape_type: str


@arg_digest.map(
    feature={"kind": "feature", "rules": [Feature]},
    argument_digestion=False,
)
def register_feature(feature: Feature):
    return feature.feature_id


assert register_feature({"feature_id": "A", "shape_type": "cube"}) == "A"
```

## 9. Current Focus

Use the [current development checkpoint](notes_dev.md#current-checkpoint) for
priorities, validation evidence, and the handoff for each open item. The
[1.0.0 checklist](1.0.0_checklist.md) defines the stabilization and collective
receiving gates.

## 🥇 MolSysSuite Integration (March 2026 Updates)

### Scientific Coercers
The `sci` kind has been added to provide standardized normalization for scientific data types using `pyunitwizard`:
- `to_quantity_array`: Standardizes input to a numpy array, optionally converting units.
- `to_float64_array`: Shortcut for float64 precision (mandatory for Numba kernels).
- `to_int64_array`: Shortcut for int64 precision.

### Optional PyUnitWizard integration boundary

ArgDigest does not make PyUnitWizard part of its core argument engine. PyUnitWizard is
an optional dependency used by `argdigest.contrib.pyunitwizard_support` and by
scientific coercers when their input is a physical quantity. Installing and using the
core decorator must not require importing PyUnitWizard.

The integration layer is an adapter, not an independent units policy:

- host libraries own their standard units, accepted dimensionalities, and whether a
  public physical magnitude may be unitless;
- the adapter delegates unit parsing, compatibility, conversion, and standardization
  to PyUnitWizard's public API;
- PyUnitWizard exceptions are translated to ArgDigest contract errors with the
  original exception preserved as the cause and with argument/caller context intact;
- exact-unit optimization uses PyUnitWizard's public `has_unit()` or a registered
  `fast_track` normalizer, never direct Pint/Unyt/OpenMM/Astropy attributes;
- `has_unit() is False` only means that the exact unit differs. It does not prove
  dimensional compatibility. `False` and `None` require general validation unless the
  host has already established that invariant;
- `ensure_quantity()` is the preferred single operation when a pipeline owns the full
  parse/reject/validate/standardize boundary. Separate `check()` and `standardize()`
  factories remain valid composable primitives when a host intentionally builds those
  stages independently;
- `nm_float64()` and analogous canonical-array rules should delegate to registered
  PyUnitWizard fast tracks and then normalize only the array dtype/shape that belongs
  to ArgDigest.

Do not add identity passports or mutable-object certification caches merely to remember
that a quantity is canonical. Canonicality belongs to PyUnitWizard; trusted delegation
of an already digested complete argument set belongs to `skip_digestion=True` at the
host call boundary.

### Automatic observability

Digester and pipeline failures emit the SMonitor debug events
`ARG-DBG-DIGEST-001` and `ARG-DBG-PIPELINE-001` respectively. ArgDigest
re-raises the original error. The capture policy controls whether diagnostic
details include its message. Successful calls need no console output.

### Cost of repeated calls

Decoration resolves each signature and the position of its bypass flag.
Passing literal `True` by name or position avoids binding a second time.
With no active processing, Python binds valid calls directly. Unknown
keywords on closed signatures still reach contract enforcement during
normal operation. With validation enabled, ordinary signatures reuse
their parameter order and defaults. Each call gets a fresh mapping.
Keep rule discovery in explicit audits and avoid per-call logging or
repeated signature inspection. See the
[timing commands](../devtools/README.md#measure-repeated-calls) and the
[decorator design](../docs/content/developer/decorator_design.md).
