# wellmanifest/loop

Normative WellManifest domain pack (`wellmanifest.loop/v1`) for **continuous,
unbounded, fault-isolated multi-queue task execution loops** built around
`cotutorial` and complementary ecosystem packages (`planfile`, `koru`,
`nolimits`, `apifit`, `flowguard`, `subactor`, and `oqllm`).

## Repository boundary

This repository is a **standards pack** (`HOME = wellmanifest/loop`). It owns:

- the normative specification ([spec/LOOP_STANDARD.md](spec/LOOP_STANDARD.md));
- the documentation index ([docs/README.md](docs/README.md));
- the strict manifest schema ([schemas/loop-manifest.schema.json](schemas/loop-manifest.schema.json));
- canonical ecosystem package bindings ([standard/package-bindings.json](standard/package-bindings.json));
- the reference Co-Tutorial ecosystem profile ([profiles/cotutorial-ecosystem.profile.json](profiles/cotutorial-ecosystem.profile.json));
- a zero-dependency deterministic conformance checker ([standard/conformance.py](standard/conformance.py)).

It does **not** host runtime daemons, queue databases, or LLM gateways — those
HOME in `cotutorial/cotutorial`, `semcod/koru`, `semcod/planfile`, and `subactor/*`.

## Architecture

```mermaid
flowchart LR
    PF["planfile\n(ticket queues)"] --> IN["Idempotent Multi-Source Intake\n(dedupe + quarantine malformed)"]
    IB["Live Inbox / CLI / API\n(ad-hoc & dynamic queues)"] --> IN
    IN --> QS["Durable WAL Multi-Queue Store\n(cotutorial/queue_engine)"]
    QS --> SCH["Fair Round-Robin Scheduler\n(zero HOL blocking + flowguard)"]
    SCH --> EX["Resilient Executor\n(cotutorial / koru / apifit / oqllm)"]
    EX -->|ok| DONE["Done + UriBus Receipt"]
    EX -->|transient comm/429| RETRY["Exponential Backoff Retry"]
    EX -->|schema/data error| QUAR["Quarantine (isolated)"]
    EX -->|host limit LIM-*| NL["wellmanifest/nolimits\n(fixos/pactfix/testwins)"]
    EX -->|human/authority gate| HUM["Awaiting Human\n(non-blocking park)"]
    RETRY --> QS
    NL --> QS
```

## Core Invariants (`LOOP-INV-001`..`LOOP-INV-008`)

| ID | Invariant | Guarantee |
| :--- | :--- | :--- |
| `LOOP-INV-001` | Unbounded Dynamic Queues | Any number of named queues created on the fly in durable WAL storage |
| `LOOP-INV-002` | Fair Scheduling | Round-robin / fair queuing prevents heavy queues from starving live tasks |
| `LOOP-INV-003` | Idempotent Multi-Source Intake | Planfile, inbox, and live CLI/API intake deduplicate active tasks and isolate malformed entries |
| `LOOP-INV-004` | Fault Classification & Isolation | Schema errors quarantine immediately; transient comm errors retry with backoff; human gates park without blocking other queues |
| `LOOP-INV-005` | Crash-Safe Lease Reclamation | Expired worker leases are automatically reclaimed and rescheduled or quarantined |
| `LOOP-INV-006` | Constant O(1) Memory | Continuous loops (`max_cycles=0`, `max_ticks=0`) persist receipts and cap in-RAM history |
| `LOOP-INV-007` | Authority Boundary Preservation | Loop control schemas orchestrate work but never bypass independent Validator approval or human gates |
| `LOOP-INV-008` | Pinned CoTutorial Procedure Binding | Optional profile-level binding: tickets link pinned `*.cotutorial.md` artifacts with SHA-256 and receipt schema; inline ticket execution is forbidden |

## Conformance Verification

```bash
python3 standard/conformance.py
```
