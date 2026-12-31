# Error Catalog — wellmanifest/loop

Canonical error codes emitted by `wellmanifest/loop` conformance verification:

| Code | Meaning | Runbook |
| :--- | :--- | :--- |
| `LOOP-INV-001` | Unbounded dynamic WAL queues requirement violated | [LOOP-INV-001.md](LOOP-INV-001.md) |
| `LOOP-INV-002` | Fair scheduling / zero head-of-line blocking violated | [LOOP-INV-002.md](LOOP-INV-002.md) |
| `LOOP-INV-003` | Idempotent multi-source intake / malformed isolation violated | [LOOP-INV-003.md](LOOP-INV-003.md) |
| `LOOP-INV-004` | Fault classification / quarantine / backoff / human-park violated | [LOOP-INV-004.md](LOOP-INV-004.md) |
| `LOOP-INV-005` | Crash-safe lease / reclamation requirement violated | [LOOP-INV-005.md](LOOP-INV-005.md) |
| `LOOP-INV-006` | Constant O(1) memory bound requirement violated | [LOOP-INV-006.md](LOOP-INV-006.md) |
| `LOOP-INV-007` | Authority boundary / independent Validator requirement violated | [LOOP-INV-007.md](LOOP-INV-007.md) |
| `LOOP-INV-008` | Pinned CoTutorial procedure binding / zero inline execution violated | [LOOP-INV-008.md](LOOP-INV-008.md) |
