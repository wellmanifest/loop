# LOOP-INV-005 — Crash-Safe Lease & Reclamation Violated

- **Code**: `LOOP-INV-005`
- **Severity**: error
- **Trigger**: `scheduling.reclaimExpiredLeases` is false or `scheduling.leaseSeconds < 1`.

## Remediation

1. Set `scheduling.reclaimExpiredLeases: true` and `scheduling.leaseSeconds >= 1`.
2. Run a background heartbeat while executing long-running tasks and reclaim expired leases on every cycle/restart.
3. Re-run `python3 standard/conformance.py`.
