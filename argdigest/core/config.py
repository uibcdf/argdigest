from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from importlib import import_module
from pathlib import Path
from typing import Any

from .caller import validate_contract_owner


@dataclass(frozen=True)
class DigestConfig:
    digestion_source: str | list[str] | None = None
    digestion_style: str = "auto"
    standardizer: Any = None
    strictness: str = "warn"
    skip_param: str = "skip_digestion"
    puw_context: dict[str, Any] | None = None
    profiling: bool = False
    # Axis 1: the function argument contract.
    function_source: str | list[str] | None = None
    domain_source: str | list[str] | None = None
    # Declared argument-name aliases, applied before both axes.
    normalization_source: str | list[str] | None = None
    # What to do when a call breaks its function contract. The default is 'error'
    # because plain Python already raises TypeError for an unexpected keyword, and
    # ArgDigest must not be more permissive than the language it wraps.
    unknown_argument: str = "error"
    # None inherits the active SMonitor scope; named policies also work in files.
    capture_policy: Any = None
    # None preserves automatic inference; False disables only value digesters.
    argument_digestion: bool | None = None
    # None retains runtime lookup; 'definition' or an exact key fixes the contract.
    contract_owner: str | None = None

    def __post_init__(self) -> None:
        validate_contract_owner(self.contract_owner)


_DEFAULTS: DigestConfig = DigestConfig()


def set_defaults(config: DigestConfig | None = None, **kwargs: Any) -> None:
    global _DEFAULTS

    if config is not None:
        if kwargs:
            raise ValueError(
                "Cannot specify both 'config' object and keyword arguments."
            )
        _DEFAULTS = config
        return

    if kwargs:
        from dataclasses import replace

        _DEFAULTS = replace(_DEFAULTS, **kwargs)


def get_defaults() -> DigestConfig:
    return _DEFAULTS


def get_env_config_module() -> str | None:
    """
    Return the module path configured via environment, if present.
    """
    value = os.getenv("ARGDIGEST_CONFIG")
    if value is None:
        return None
    value = value.strip()
    return value or None


def discover_config(module_root: str) -> DigestConfig:
    """Skip absent discovery targets, preserving import errors inside a config."""
    for name in (get_env_config_module(), f"{module_root}._argdigest"):
        if not name:
            continue
        try:
            return _from_module(name)
        except ModuleNotFoundError as exc:
            # An absent package in the requested path also makes the target absent.
            if not exc.name or not (
                name == exc.name or name.startswith(exc.name + ".")
            ):
                raise
    return get_defaults()


@lru_cache(maxsize=128)
def _from_module(module_path: str) -> DigestConfig:
    module = import_module(module_path)
    return DigestConfig(
        digestion_source=getattr(module, "DIGESTION_SOURCE", None),
        digestion_style=getattr(module, "DIGESTION_STYLE", "auto"),
        standardizer=getattr(module, "STANDARDIZER", None),
        strictness=getattr(module, "STRICTNESS", "warn"),
        skip_param=getattr(module, "SKIP_PARAM", "skip_digestion"),
        puw_context=getattr(module, "PUW_CONTEXT", None),
        profiling=getattr(module, "PROFILING", False),
        function_source=getattr(module, "FUNCTION_SOURCE", None),
        domain_source=getattr(module, "DOMAIN_SOURCE", None),
        normalization_source=getattr(module, "NORMALIZATION_SOURCE", None),
        unknown_argument=getattr(module, "UNKNOWN_ARGUMENT", "error"),
        capture_policy=getattr(module, "CAPTURE_POLICY", None),
        argument_digestion=getattr(module, "ARGUMENT_DIGESTION", None),
        contract_owner=getattr(module, "CONTRACT_OWNER", None),
    )


def load_from_file(path: str | Path) -> DigestConfig:
    """
    Load configuration from a Python, YAML, or JSON file path.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    ext = path.suffix.lower()

    if ext == ".py":
        import importlib.util

        spec = importlib.util.spec_from_file_location("_argdigest_ext", str(path))
        if spec is None or spec.loader is None:
            raise ImportError(f"Could not load config from {path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return DigestConfig(
            digestion_source=getattr(module, "DIGESTION_SOURCE", None),
            digestion_style=getattr(module, "DIGESTION_STYLE", "auto"),
            standardizer=getattr(module, "STANDARDIZER", None),
            strictness=getattr(module, "STRICTNESS", "warn"),
            skip_param=getattr(module, "SKIP_PARAM", "skip_digestion"),
            puw_context=getattr(module, "PUW_CONTEXT", None),
            profiling=getattr(module, "PROFILING", False),
            function_source=getattr(module, "FUNCTION_SOURCE", None),
            domain_source=getattr(module, "DOMAIN_SOURCE", None),
            normalization_source=getattr(module, "NORMALIZATION_SOURCE", None),
            unknown_argument=getattr(module, "UNKNOWN_ARGUMENT", "error"),
            capture_policy=getattr(module, "CAPTURE_POLICY", None),
            argument_digestion=getattr(module, "ARGUMENT_DIGESTION", None),
            contract_owner=getattr(module, "CONTRACT_OWNER", None),
        )

    if ext in (".yaml", ".yml"):
        import yaml

        with open(path, "r") as f:
            data = yaml.safe_load(f)
        return DigestConfig(**data)

    if ext == ".json":
        import json

        with open(path, "r") as f:
            data = json.load(f)
        return DigestConfig(**data)

    raise ValueError(f"Unsupported config file extension: {ext}")


def resolve_config(config: Any) -> DigestConfig:
    """Read defaults and explicit objects directly, caching only module lookups."""
    if config is None:
        return get_defaults()
    if isinstance(config, DigestConfig):
        return config
    if isinstance(config, str):
        return _from_module(config)
    raise TypeError("config must be a DigestConfig, a module path string, or None")
