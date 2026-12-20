# LOOP-INV-002 — Fair Scheduling Violated

- **Code**: `LOOP-INV-002`
- **Severity**: error
- **Trigger**: Loop manifest uses a non-fair scheduling policy that permits head-of-line blocking across queues.

## Remediation

1. Set `scheduling.policy` to `fair-round-robin` or `weighted-fair-queue`.
2. Ensure the queue claimer orders eligible queues by a monotonic logical sequence (`schedule_seq`) so clock jumps or heavy backlogs never starve newly arriving queues.
3. Re-run `python3 standard/conformance.py`.
