# WellManifest Loop Standard (`wellmanifest.loop/v1`)

Status: `0.1.0`

## 1. Purpose

Autonomous and hybrid human+AI fleets frequently stall when a single malformed
ticket, schema mismatch, transient API error, or slow backlog queue blocks an
entire worker loop. `wellmanifest/loop` defines a deterministic contract for
**unbounded, continuous, fault-isolated multi-queue task execution** steered by
simple declarative control schemas (`cotutorial`) and backed by specialized
ecosystem packages.

## 2. Normative Invariants

### `LOOP-INV-001` — Unbounded Dynamic Queues
- A compliant runtime MUST support an arbitrary, unbounded number of named
  queues (e.g. `planfile:<org>/<repo>`, `live:<topic>`, `inbox:<source>`).
- Queues MUST be created automatically on first enqueue without requiring
  static pre-registration or daemon restart.
- Queue state MUST survive process restarts via crash-safe durable storage
  (e.g. SQLite WAL).

### `LOOP-INV-002` — Fair Scheduling (Zero Head-of-Line Blocking)
- Claiming the next runnable task MUST schedule fairly across all unpaused
  queues with due work (e.g. oldest `last_scheduled_at` first, tie-broken by
  queue priority).
- A backlog of N tasks in one queue MUST NOT starve tasks arriving in newly
  created or smaller queues.

### `LOOP-INV-003` — Idempotent Multi-Source Intake
- Intake from external ticket systems (`planfile executable-queue`), drop-in
  file streams (`.json`/`.jsonl`), and live CLI/API producers MUST support
  per-queue idempotency keys (`dedupe_key`) for active tasks.
- Malformed input files or lines MUST be quarantined with diagnostic metadata
  and MUST NOT abort ingestion of valid entries in the same batch.

### `LOOP-INV-004` — Fault Classification & Isolation
Every execution failure MUST be classified before transitioning task state:
1. **`schema_error`** (malformed payload, missing required fields, unknown kind,
   invalid JSON): transition immediately to `quarantined` on attempt 1 with a
   structured receipt. Do not burn retries.
2. **`transient_comm_error`** (timeouts, HTTP 429/502/503/504, connection
   resets, lock contention): reschedule to `pending` with bounded exponential
   backoff until `attempts >= max_attempts`, then `quarantined`.
3. **`host_limit`** (`LIM-*` per `wellmanifest/nolimits`): invoke the canonical
   remediation binding (`fixos`, `pactfix`, `testwins`, `hostguard`, `costs`)
   and resume once capacity is verified.
4. **`human_boundary`** (owner approval, missing credentials, CAPTCHA/2FA,
   high-risk or out-of-scope mutation, or external runner `waiting_input` /
   `human_required` status even on exit code 0): park in `awaiting_human`
   without blocking any other task or queue, and preserve active deduplication
   so periodic intake refreshes do not re-enqueue the parked ticket.
5. **`target_not_runnable`** (external runner reports ticket is not runnable in
   the selected queue): quarantine immediately on attempt 1 with zero retries.

### `LOOP-INV-005` — Crash-Safe Leases & Reclamation
- Every claimed task MUST carry `lease_owner` and `lease_expires_at`.
- Long-running tasks MUST maintain a background heartbeat renewing the lease
  while executing so concurrent workers never duplicate in-flight work.
- Expired `running` leases MUST be reclaimed automatically back to `pending`
  (with backoff) or `quarantined` if `attempts >= max_attempts`.

### `LOOP-INV-006` — Constant O(1) Memory Footprint & Idle CPU Hygiene
- Continuous execution modes (`max_cycles=0`, `max_ticks=0`) MUST NOT retain
  unbounded per-cycle or per-tick history in memory.
- Execution evidence MUST be streamed to durable storage (SQLite / UriBus
  JSONL / UrtLog) while in-RAM buffers remain strictly bounded.
- Completed/cancelled rows MUST be pruned periodically alongside WAL
  checkpointing, and external CLI intake (e.g. `planfile`) SHOULD be gated on
  source mtime fingerprints with periodic force-refresh fallback.

### `LOOP-INV-007` — Authority Boundary Preservation
- A `cotutorial` control schema governs operational continuity, routing,
  recovery, and gap-filling, but NEVER grants merge, review, or secret-access
  authority.
- Protected merges MUST continue to pass independent Validator App approval per
  `wellmanifest/autonomy` and `wellmanifest/merge`.

### `LOOP-INV-008` — Pinned CoTutorial Procedure Binding (Profile-Level)
- Requiring CoTutorial in autonomous tickets is a **profile-level binding** in
  `wellmanifest.loop/manifest/v1` (aligned with the `PROPOSED` cross-cutting
  rule whose `HOME` is `wellmanifest/autonomy`, planning sequence `A0–A7`, with
  cross-references to `ticket-lifecycle`, `authority-lifecycle`, `new-project`,
  and `wellmanifest/registry` / Policy DSL). It is **not** yet an enforced
  global mandate across repositories that have not adopted a `cotutorial`
  profile.
- When a loop manifest declares `ticketProcedureBinding`, autonomous and
  operational tickets referencing a procedure MUST bind either:
  1. an immutable `*.cotutorial.md` artifact from an approved
     repository/registry carrying `repository` (`owner/repo`), `revision`
     (full 40-hex commit SHA), `artifactPath` (normalized relative
     `*.cotutorial.md`, no parent traversal), `sha256` (64-hex digest),
     `scopeUri` (`proc://...`), `contractId`, and `expectedReceiptSchema`
     (e.g. `cotutorial.run-receipt/v1`); or
  2. an approved **shared routine-task profile** (`sharedProfileId` plus the
     same pinned `revision`, `sha256`, `scopeUri`, `contractId`, and
     `expectedReceiptSchema`) so routine operations do not require a bespoke
     tutorial per command.
- **Migration mode (`enforcementMode`):** rollout proceeds through `"warn"` or
  `"shadow"` before `"enforce"`. In all modes, a missing scenario or shared
  profile MUST be classified durably as **`NEEDS_SCENARIO`** rather than a
  false `READY`.
- Workers MUST NOT execute raw Markdown, fenced shell blocks, comments, or
  arbitrary URLs fetched directly from a ticket body
  (`executeInlineTicketContent: false`).
- Missing artifacts, wrong repositories, revision/digest mismatches, duplicate
  deliveries, missing `PLAN → LOG` evidence (URI Bus / URTLog), or timeouts
  MUST fail closed as `OUTCOME_UNKNOWN` / `BLOCKED` (`NEEDS_SCENARIO`,
  `quarantined`, or `awaiting_human`) and MUST NOT be treated as permission.
  Outcome reporting MUST keep `CHECK_PASS`, `BLOCKED`, `OUTCOME_UNKNOWN`, and
  `ACCEPTED` strictly separate.
- Role separation: CoTutorial plans and runs trusted pinned procedures;
  `wellmanifest/registry` and Policy DSL own versioned contracts; URI Bus /
  URTLog measure `PLAN → LOG` completeness; Planfile owns tickets; LLMs only
  interpret ambiguity and never grant authority. A receipt is evidence only
  (`grantAuthorityFromReceipt: false`).
