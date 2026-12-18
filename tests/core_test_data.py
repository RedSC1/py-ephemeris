"""Resolve the moved DE441 test fixture, including pinned older cores."""

from pathlib import Path


def de441_fixture_path(source_root):
    root = Path(source_root)
    fixture = root / "tests/data/de441-600y"
    if fixture.is_dir():
        return fixture
    # The currently pinned C++ v1.3.0 uses the pre-relocation layout.
    legacy = root / "data/ephemerides/opm2/major-bodies/600y"
    return legacy if legacy.is_dir() else fixture
