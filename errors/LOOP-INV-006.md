# LOOP-INV-006 — Constant O(1) Memory Bound Violated

- **Code**: `LOOP-INV-006`
- **Severity**: error
- **Trigger**: `memoryBounds.unboundedCyclesSupported` is false or `maxRetainedInMemory` is outside `[1, 10000]`.

## Remediation

1. Support unbounded cycles (`max_cycles=0`, `max_ticks=0`) with bounded ring-buffer retention (`maxRetainedInMemory` in `[1, 10000]`).
2. Stream execution receipts/events to SQLite/UriBus JSONL and periodically prune completed tasks + checkpoint WAL.
3. Re-run `python3 standard/conformance.py`.
