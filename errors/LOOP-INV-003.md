# LOOP-INV-003 — Idempotent Multi-Source Intake Violated

- **Code**: `LOOP-INV-003`
- **Severity**: error
- **Trigger**: Loop manifest declares no intake sources or omits `idempotent: true` / `isolateMalformed: true`.

## Remediation

1. Declare at least one intake source (`planfile`, `inbox-jsonl`, `cli-api`, or `watch-sensor`).
2. Enforce `idempotent: true` (per-queue `dedupe_key`) and `isolateMalformed: true` (quarantine bad files/lines without aborting valid entries).
3. Re-run `python3 standard/conformance.py`.
