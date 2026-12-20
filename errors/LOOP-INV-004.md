# LOOP-INV-004 — Fault Classification & Isolation Violated

- **Code**: `LOOP-INV-004`
- **Severity**: error
- **Trigger**: A `schema_error` is retried instead of quarantined immediately, a `transient_comm_error` retries without positive backoff, or a `human_boundary` blocks other queues.

## Remediation

1. Set `quarantineOnSchemaError: true`, `backoffOnTransientError: true`, and `nonBlockingHumanPark: true` in `isolation`.
2. Ensure executors classify errors into `schema_error`, `transient_comm_error`, `host_limit`, or `human_boundary` before state transitions.
3. Re-run `python3 standard/conformance.py`.
