# LOOP-INV-001 — Unbounded Dynamic WAL Queues Violated

- **Code**: `LOOP-INV-001`
- **Severity**: error
- **Trigger**: Loop manifest disables `storage.durableWal` or `storage.dynamicQueues`, or selects an unsupported storage engine.

## Remediation

1. Configure `storage.engine` to `sqlite-wal` (or `postgres`).
2. Set `storage.durableWal: true` and `storage.dynamicQueues: true` so new named queues are created atomically on first enqueue and survive restarts.
3. Re-run `python3 standard/conformance.py`.
