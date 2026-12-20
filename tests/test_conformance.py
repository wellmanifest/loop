"""Tests for wellmanifest/loop standard conformance."""

from __future__ import annotations

import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "standard"))

import conformance  # noqa: E402


def test_conformance_cli_passes() -> None:
    assert conformance.run_conformance() == 0


def test_manifest_rejects_unbounded_memory_or_self_merge() -> None:
    profile = conformance.load_json(ROOT / "profiles" / "cotutorial-ecosystem.profile.json")
    bad = copy.deepcopy(profile)
    bad["authorityBoundary"]["forbidSelfMerge"] = False
    bad["memoryBounds"]["unboundedCyclesSupported"] = False
    errs = conformance.validate_manifest(bad)
    assert any("LOOP-INV-006" in e for e in errs)
    assert any("LOOP-INV-007" in e for e in errs)
