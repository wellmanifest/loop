# `LOOP-INV-008` — Pinned CoTutorial Procedure Binding (Profile-Level)

## Trigger

A `wellmanifest.loop/manifest/v1` manifest enables `ticketProcedureBinding` with
unsafe settings, or an autonomous/operational ticket references a procedure
without an immutable pinned `*.cotutorial.md` artifact, or a worker attempts to
execute raw Markdown, shell commands, or arbitrary links embedded inside a
ticket body.

## Contract

- CoTutorial binding is **profile-level** in `wellmanifest/loop` (aligned with
  the `PROPOSED` cross-cutting rule with `HOME: wellmanifest/autonomy` and
  planning order `A0–A7`).
- Every bound ticket reference MUST carry either a normalized relative
  `*.cotutorial.md` `artifactPath` or an approved `sharedProfileId`, plus
  `repository` (`owner/repo`), `revision` (40-hex commit SHA), `sha256` (64-hex
  digest), `scopeUri` (`proc://...`), `contractId`, and
  `expectedReceiptSchema`.
- Missing scenario/profile bindings MUST stay durably marked `NEEDS_SCENARIO`
  (never false `READY`). Rollout uses `enforcementMode: "warn" | "shadow"`
  before `"enforce"`.
- Inline ticket execution MUST remain disabled (`executeInlineTicketContent: false`).
- Receipts never grant merge, review, or deployment authority
  (`grantAuthorityFromReceipt: false`). Outcome classes remain distinct:
  `CHECK_PASS`, `BLOCKED`, `OUTCOME_UNKNOWN`, and `ACCEPTED`.

## Remediation

1. Replace inline shell/Markdown snippets in the ticket with a reference to a
   reviewed, committed `*.cotutorial.md` artifact inside an approved repository.
2. Pin the exact 40-hex `revision`, lowercase 64-hex `sha256`, `scopeUri`,
   `contractId`, and `expectedReceiptSchema`.
3. On missing artifact, wrong repository, digest mismatch, missing `PLAN → LOG`
   evidence, or timeout, fail closed as `UNKNOWN` / `HOLD` (`quarantined` or
   `awaiting_human`).
4. Re-run `python3 standard/conformance.py`.
