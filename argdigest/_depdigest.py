# DepDigest configuration for ArgDigest

LIBRARIES = {
    "beartype": {"type": "soft", "pypi": "beartype"},
    "pydantic": {"type": "soft", "pypi": "pydantic"},
    "pyunitwizard": {
        "type": "soft",
        "pypi": None,
        "conda": "pyunitwizard",
        "channel": "uibcdf",
    },
}

SHOW_ALL_CAPABILITIES = True
