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


def test_error_catalog_has_runbook_for_every_invariant() -> None:
    catalog = (ROOT / "errors" / "README.md").read_text(encoding="utf-8")
    for idx in range(1, 9):
        code = f"LOOP-INV-{idx:03d}"
        assert code in catalog
        runbook = ROOT / "errors" / f"{code}.md"
        assert runbook.is_file(), f"Missing runbook for {code}"
        assert code in runbook.read_text(encoding="utf-8")


def test_manifest_rejects_unsafe_ticket_procedure_binding() -> None:
    profile = conformance.load_json(ROOT / "profiles" / "cotutorial-ecosystem.profile.json")
    assert conformance.validate_manifest(profile) == []

    bad = copy.deepcopy(profile)
    bad["ticketProcedureBinding"]["executeInlineTicketContent"] = True
    bad["ticketProcedureBinding"]["grantAuthorityFromReceipt"] = True
    bad["ticketProcedureBinding"]["failClosedOnMismatch"] = False
    errs = conformance.validate_manifest(bad)
    assert any("executeInlineTicketContent" in e for e in errs)
    assert any("grantAuthorityFromReceipt" in e for e in errs)
    assert any("failClosedOnMismatch" in e for e in errs)

    # Backwards compatible: manifests without ticketProcedureBinding remain valid.
    legacy = copy.deepcopy(profile)
    del legacy["ticketProcedureBinding"]
    assert conformance.validate_manifest(legacy) == []


def test_ticket_procedure_binding_reference_validation() -> None:
    valid = {
        "repository": "cotutorial/cotutorial",
        "revision": "2ec61fc" + "0" * 33,
        "artifactPath": "docs/research/atlas-r699/ticket-evidence-0.1/ticket-evidence.cotutorial.md",
        "sha256": "a" * 64,
        "scopeUri": "proc://cotutorial/ticket/evidence/v1",
        "contractId": "atlas.ticket-evidence/v1",
        "expectedReceiptSchema": "cotutorial.run-receipt/v1",
        "inlineContentExecuted": False,
    }
    assert conformance.validate_ticket_procedure_binding(valid) == []

    bad = dict(
        valid,
        repository="bad",
        revision="2ec61fc",
        artifactPath="../evil.md",
        sha256="NOT_A_DIGEST",
        scopeUri="https://example.com/run",
        inlineContentExecuted=True,
    )
    errs = conformance.validate_ticket_procedure_binding(bad)
    assert len(errs) >= 6
    assert all("LOOP-INV-008" in e for e in errs)

