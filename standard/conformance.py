"""WellManifest Loop Standard (`wellmanifest.loop/v1`) Conformance Checker.

Zero-dependency deterministic validator for loop manifests, ecosystem package
bindings, and runtime fault-isolation/authority-boundary invariants.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
REQUIRED_PROCEDURE_BINDING_FIELDS = frozenset({
    "repository",
    "revision",
    "artifactPath",
    "sha256",
    "scopeUri",
    "contractId",
    "expectedReceiptSchema",
})
_REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_HEX40_RE = re.compile(r"^[0-9a-f]{40}$")
_HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
REQUIRED_STAGES = frozenset({
    "control-schema",
    "queue-store",
    "ticket-intake",
    "closed-loop-heal",
    "limit-remediation",
    "contract-adapter",
    "concurrency-governor",
    "autonomy-gate",
    "llm-routing",
})


def load_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError(f"Expected JSON object in {path}")
    return data


def validate_package_bindings(data: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    if data.get("schema") != "wellmanifest.loop/package-bindings/v1":
        errors.append("Invalid package-bindings schema identifier")
    bindings = data.get("bindings")
    if not isinstance(bindings, list) or not bindings:
        return errors + ["package-bindings must contain a non-empty bindings list"]
    seen_stages: set[str] = set()
    for idx, item in enumerate(bindings):
        if not isinstance(item, dict):
            errors.append(f"binding[{idx}] must be an object")
            continue
        for key in ("stage", "invariant", "package", "role", "entrypoint"):
            if not str(item.get(key) or "").strip():
                errors.append(f"binding[{idx}] missing non-empty '{key}'")
        stage = str(item.get("stage") or "")
        if stage in seen_stages:
            errors.append(f"Duplicate binding stage: {stage}")
        seen_stages.add(stage)
    missing = sorted(REQUIRED_STAGES - seen_stages)
    if missing:
        errors.append(f"Missing required stages: {', '.join(missing)}")
    return errors


def validate_manifest(manifest: Dict[str, Any]) -> List[str]:
    errors: List[str] = []
    if manifest.get("schema") != "wellmanifest.loop/manifest/v1":
        errors.append("Manifest schema must be 'wellmanifest.loop/manifest/v1'")
    if not str(manifest.get("loopId") or "").strip():
        errors.append("loopId must be non-empty")

    storage = manifest.get("storage") or {}
    if storage.get("engine") not in {"sqlite-wal", "postgres"}:
        errors.append("storage.engine must be 'sqlite-wal' or 'postgres'")
    if storage.get("durableWal") is not True or storage.get("dynamicQueues") is not True:
        errors.append("LOOP-INV-001: durableWal and dynamicQueues must both be true")

    sched = manifest.get("scheduling") or {}
    if sched.get("policy") not in {"fair-round-robin", "weighted-fair-queue"}:
        errors.append("LOOP-INV-002: scheduling.policy must be fair-round-robin or weighted-fair-queue")
    if sched.get("reclaimExpiredLeases") is not True:
        errors.append("LOOP-INV-005: scheduling.reclaimExpiredLeases must be true")
    if not isinstance(sched.get("leaseSeconds"), (int, float)) or float(sched["leaseSeconds"]) < 1:
        errors.append("LOOP-INV-005: scheduling.leaseSeconds must be >= 1")

    iso = manifest.get("isolation") or {}
    for flag in ("quarantineOnSchemaError", "backoffOnTransientError", "nonBlockingHumanPark"):
        if iso.get(flag) is not True:
            errors.append(f"LOOP-INV-004: isolation.{flag} must be true")

    mem = manifest.get("memoryBounds") or {}
    if mem.get("unboundedCyclesSupported") is not True:
        errors.append("LOOP-INV-006: memoryBounds.unboundedCyclesSupported must be true")
    cap = mem.get("maxRetainedInMemory")
    if not isinstance(cap, int) or cap < 1 or cap > 10000:
        errors.append("LOOP-INV-006: memoryBounds.maxRetainedInMemory must be integer in [1, 10000]")

    auth = manifest.get("authorityBoundary") or {}
    for flag in ("forbidSelfMerge", "requireIndependentValidator", "preserveHumanGates"):
        if auth.get(flag) is not True:
            errors.append(f"LOOP-INV-007: authorityBoundary.{flag} must be true")

    tpb = manifest.get("ticketProcedureBinding")
    if tpb is not None:
        if not isinstance(tpb, dict):
            errors.append("LOOP-INV-008: ticketProcedureBinding must be an object")
        else:
            if tpb.get("mode") != "profile-pinned-artifact":
                errors.append("LOOP-INV-008: ticketProcedureBinding.mode must be 'profile-pinned-artifact'")
            if tpb.get("enforcementMode") not in {"warn", "shadow", "enforce"}:
                errors.append("LOOP-INV-008: enforcementMode must be 'warn', 'shadow', or 'enforce'")
            if tpb.get("missingScenarioStatus") != "NEEDS_SCENARIO":
                errors.append("LOOP-INV-008: missingScenarioStatus must be 'NEEDS_SCENARIO'")
            if tpb.get("artifactGlob") != "*.cotutorial.md":
                errors.append("LOOP-INV-008: ticketProcedureBinding.artifactGlob must be '*.cotutorial.md'")
            if not isinstance(tpb.get("allowSharedRoutineProfile"), bool):
                errors.append("LOOP-INV-008: allowSharedRoutineProfile must be boolean")
            req_fields = tpb.get("requiredFields")
            if not isinstance(req_fields, list) or set(req_fields) != REQUIRED_PROCEDURE_BINDING_FIELDS:
                errors.append("LOOP-INV-008: ticketProcedureBinding.requiredFields must list all 7 binding fields")
            if tpb.get("executeInlineTicketContent") is not False:
                errors.append("LOOP-INV-008: executeInlineTicketContent must be false")
            if tpb.get("requireTrustedRegistryPin") is not True:
                errors.append("LOOP-INV-008: requireTrustedRegistryPin must be true")
            if tpb.get("failClosedOnMismatch") is not True:
                errors.append("LOOP-INV-008: failClosedOnMismatch must be true")
            if tpb.get("grantAuthorityFromReceipt") is not False:
                errors.append("LOOP-INV-008: grantAuthorityFromReceipt must be false")

    intake = manifest.get("intake")
    if not isinstance(intake, list) or not intake:
        errors.append("LOOP-INV-003: intake must declare at least one source")
    else:
        for idx, src in enumerate(intake):
            if not isinstance(src, dict):
                errors.append(f"intake[{idx}] must be an object")
                continue
            if src.get("idempotent") is not True or src.get("isolateMalformed") is not True:
                errors.append(f"LOOP-INV-003: intake[{idx}] must enforce idempotent=true and isolateMalformed=true")

    return errors


def validate_ticket_procedure_binding(ref: Dict[str, Any]) -> List[str]:
    """Validate one pinned *.cotutorial.md or shared routine-profile reference (`LOOP-INV-008`)."""
    errors: List[str] = []
    if not isinstance(ref, dict):
        return ["LOOP-INV-008: procedure binding reference must be an object"]
    repo = str(ref.get("repository") or "")
    if not _REPO_RE.fullmatch(repo):
        errors.append("LOOP-INV-008: repository must match owner/repo")
    revision = str(ref.get("revision") or "")
    if not _HEX40_RE.fullmatch(revision):
        errors.append("LOOP-INV-008: revision must be a full 40-hex commit SHA")
    artifact_path = str(ref.get("artifactPath") or "")
    shared_profile = str(ref.get("sharedProfileId") or "").strip()
    if shared_profile and not artifact_path:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{1,127}", shared_profile):
            errors.append("LOOP-INV-008: sharedProfileId must be a bounded identifier")
    else:
        parts = artifact_path.split("/")
        if (
            not artifact_path.endswith(".cotutorial.md")
            or artifact_path.startswith("/")
            or "\\" in artifact_path
            or ".." in parts
            or "" in parts
        ):
            errors.append("LOOP-INV-008: artifactPath must be a normalized relative *.cotutorial.md path (or specify sharedProfileId)")
    digest = str(ref.get("sha256") or "")
    if not _HEX64_RE.fullmatch(digest):
        errors.append("LOOP-INV-008: sha256 must be a lowercase 64-hex digest")
    scope_uri = str(ref.get("scopeUri") or "")
    if not scope_uri.startswith("proc://") or len(scope_uri) <= len("proc://"):
        errors.append("LOOP-INV-008: scopeUri must be a non-empty proc:// URI")
    for field in ("contractId", "expectedReceiptSchema"):
        if not str(ref.get(field) or "").strip():
            errors.append(f"LOOP-INV-008: {field} must be non-empty")
    if ref.get("inlineContentExecuted") is True:
        errors.append("LOOP-INV-008: inline ticket content execution is forbidden")
    return errors


def classify_ticket_scenario_readiness(ref: Dict[str, Any] | None) -> Tuple[str, List[str]]:
    """Classify ticket scenario metadata without granting eligibility or execution authority."""
    if not ref:
        return "NEEDS_SCENARIO", ["LOOP-INV-008: missing scenario or shared routine-profile binding"]
    errs = validate_ticket_procedure_binding(ref)
    if errs:
        return "NEEDS_SCENARIO", errs
    return "METADATA_COMPLETE_OBSERVATION_ONLY", []


def evaluate_loop_transition(event: Dict[str, Any]) -> Tuple[bool, str]:
    """Deterministic admissibility check for a single loop runtime transition."""
    kind = str(event.get("kind") or "")
    if kind == "schema_error":
        if event.get("next_status") != "quarantined" or int(event.get("retries_scheduled", 0)) != 0:
            return False, "LOOP-INV-004 violation: schema_error must quarantine immediately with 0 retries"
        return True, "schema_error isolated to quarantine"
    if kind == "transient_comm_error":
        if event.get("next_status") not in {"pending", "quarantined"}:
            return False, "LOOP-INV-004 violation: transient_comm_error must backoff-retry or quarantine on exhaustion"
        if event.get("next_status") == "pending" and float(event.get("backoff_seconds", 0)) <= 0:
            return False, "LOOP-INV-004 violation: retry must specify positive backoff_seconds"
        return True, "transient_comm_error handled with backoff"
    if kind == "human_boundary":
        if event.get("next_status") != "awaiting_human" or event.get("blocked_other_queues") is True:
            return False, "LOOP-INV-004 violation: human_boundary must park in awaiting_human without blocking other queues"
        return True, "human_boundary parked non-blockingly"
    if kind == "merge_attempt":
        if event.get("self_merge") is True or event.get("independent_validator_approved") is not True:
            return False, "LOOP-INV-007 violation: self-merge or unvalidated merge is forbidden"
        return True, "merge respects independent Validator App boundary"
    if kind == "procedure_binding":
        if (
            event.get("inline_ticket_execution") is True
            or event.get("trusted_registry_pin") is not True
            or event.get("sha256_verified") is not True
        ):
            return False, "LOOP-INV-008 violation: procedure must be registry-pinned, SHA-256 verified, and never inline-executed"
        return True, "procedure binding verified from trusted pinned artifact"
    return False, f"Unknown transition event kind: {kind}"


def run_conformance() -> int:
    bindings = load_json(ROOT / "standard" / "package-bindings.json")
    profile = load_json(ROOT / "profiles" / "cotutorial-ecosystem.profile.json")
    schema = load_json(ROOT / "schemas" / "loop-manifest.schema.json")

    errors: List[str] = []
    if schema.get("properties", {}).get("schema", {}).get("const") != "wellmanifest.loop/manifest/v1":
        errors.append("Schema file const mismatch")
    errors.extend(validate_package_bindings(bindings))
    errors.extend(validate_manifest(profile))

    # Deterministic scenario checks (positive + negative)
    scenarios = [
        ({"kind": "schema_error", "next_status": "quarantined", "retries_scheduled": 0}, True),
        ({"kind": "schema_error", "next_status": "pending", "retries_scheduled": 3}, False),
        ({"kind": "transient_comm_error", "next_status": "pending", "backoff_seconds": 2.0}, True),
        ({"kind": "human_boundary", "next_status": "awaiting_human", "blocked_other_queues": False}, True),
        ({"kind": "human_boundary", "next_status": "awaiting_human", "blocked_other_queues": True}, False),
        ({"kind": "merge_attempt", "self_merge": True, "independent_validator_approved": False}, False),
        ({"kind": "merge_attempt", "self_merge": False, "independent_validator_approved": True}, True),
        ({"kind": "procedure_binding", "inline_ticket_execution": True, "trusted_registry_pin": True, "sha256_verified": True}, False),
        ({"kind": "procedure_binding", "inline_ticket_execution": False, "trusted_registry_pin": True, "sha256_verified": False}, False),
        ({"kind": "procedure_binding", "inline_ticket_execution": False, "trusted_registry_pin": False, "sha256_verified": True}, False),
        ({"kind": "procedure_binding", "inline_ticket_execution": False, "trusted_registry_pin": True, "sha256_verified": True}, True),
    ]
    for idx, (ev, expected) in enumerate(scenarios, start=1):
        ok, msg = evaluate_loop_transition(ev)
        if ok != expected:
            errors.append(f"Scenario {idx} mismatch: expected={expected} got={ok} ({msg})")

    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1

    print(
        f"PASS: wellmanifest.loop/v1 conformance verified "
        f"(bindings={len(bindings['bindings'])}, scenarios={len(scenarios)}, profile={profile['loopId']})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(run_conformance())
