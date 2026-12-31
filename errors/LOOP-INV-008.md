# `LOOP-INV-008` — Pinned CoTutorial Procedure Binding (Profile-Level)

## Trigger

A `wellmanifest.loop/manifest/v1` manifest enables `ticketProcedureBinding` with
unsafe settings, or an autonomous/operational ticket references a procedure
without an immutable pinned `*.cotutorial.md` artifact, or a worker attempts to
execute raw Markdown, shell commands, or arbitrary links embedded inside a
ticket body.

## Contract

- CoTutorial binding is **profile-level** in `wellmanifest/loop` (never a
  global hard mandate in `wellmanifest/autonomy`).
- Every bound ticket reference MUST carry: `repository` (`owner/repo`),
  `revision` (40-hex commit SHA), `artifactPath` (normalized relative
  `*.cotutorial.md`), `sha256` (64-hex digest), `scopeUri` (`proc://...`),
  `contractId`, and `expectedReceiptSchema`.
- Inline ticket execution MUST remain disabled (`executeInlineTicketContent: false`).
- Receipts never grant merge, review, or deployment authority
  (`grantAuthorityFromReceipt: false`).

## Remediation

1. Replace inline shell/Markdown snippets in the ticket with a reference to a
   reviewed, committed `*.cotutorial.md` artifact inside an approved repository.
2. Pin the exact 40-hex `revision`, lowercase 64-hex `sha256`, `scopeUri`,
   `contractId`, and `expectedReceiptSchema`.
3. On missing artifact, wrong repository, digest mismatch, missing `PLAN → LOG`
   evidence, or timeout, fail closed as `UNKNOWN` / `HOLD` (`quarantined` or
   `awaiting_human`).
4. Re-run `python3 standard/conformance.py`.
