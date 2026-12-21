# Autonomous Task Dispatch Guide (`wellmanifest/loop`)

How to submit and continuously execute tickets and live/ad-hoc tasks across the
verified local autonomy stack (`cotutorial`, `planfile`, `willman`, `koru`, and
`subactor`) without blocking on individual failures or schema mismatches.

## 1. Live Local Dispatch Endpoints

| Layer | Local Endpoint / CLI | Purpose |
| :--- | :--- | :--- |
| **Co-Tutorial Multi-Queue** | `python3 -m cotutorial.queue_cli` | Unbounded SQLite WAL named queues, live inbox, fair round-robin, quarantine & human parking |
| **Planfile REST API** | `http://127.0.0.1:18769` | Persistent ticket CRUD (`/tickets`), DAG deps, `/tickets/next`, `/tickets/{id}/claim`, `/complete-if-current` |
| **Willman Hub** | `http://127.0.0.1:8780` (`willman --hub http://127.0.0.1:8780`) | Mesh coordinator (3 active workers), `submit`, `stimulate`, `projects` |
| **Koru Autonomous** | `http://127.0.0.1:8765` (`koru --queue --loop`) | Closed-loop detect → plan → execute → verify → heal |
| **Subactor Control Plane** | `http://127.0.0.1:8777` (supervisor), `http://127.0.0.1:18081` (org-control) | Fleet observation, PR controller (`subactor-pr-controller.timer`), independent Validator App routing |

## 2. Continuous Dispatch Patterns

### A. Dispatch ad-hoc or live tasks via Co-Tutorial (creates queues on the fly)
```bash
# Enqueue into any new or existing queue:
python3 -m cotutorial.queue_cli enqueue \
  --queue live:ops \
  --title "Check service health" \
  --kind shell \
  --payload '{"command":"curl -fsS http://127.0.0.1:8780/health"}'

# Or run the full autonomous normalized daemon (Koru + Willman + mtime-gated Planfile + hourly WAL prune):
python3 -m cotutorial.queue_autonomous run \
  --dispatcher auto \
  --willman-hub http://127.0.0.1:8780 \
  --workers 3 \
  --planfile-refresh-seconds 600 \
  --prune-interval 3600 \
  --inbox-dir .subactor/recovery/cotutorial/inbox \
  --interval 1.0
```

### B. Dispatch governed project tickets via Planfile REST API
```bash
# Inspect next executable ticket:
curl -sS http://127.0.0.1:18769/tickets/next

# Create a ticket (picked up by cotutorial, koru, and subactor-coding-agent):
curl -sS -X POST http://127.0.0.1:18769/tickets \
  -H "Content-Type: application/json" \
  -d '{"title":"Fix schema drift","priority":"high","labels":["autonomy"]}'
```

### C. Dispatch mesh/campaign tasks via Willman Hub
```bash
willman --hub http://127.0.0.1:8780 status
willman --hub http://127.0.0.1:8780 stimulate
```

## 3. Continuous Operation Without Human Stalling

1. **Never block all queues on one broken item**: `cotutorial.queue_cli` parks
   unbound/approval-gated tasks in `awaiting_human` and malformed data in
   `quarantined` while all other queues continue in fair round-robin order.
2. **Keep disk & memory bounded**: run `cotutorial.queue_cli prune` periodically
   (or schedule via systemd user timer) so SQLite WAL and completed task rows
   stay bounded over multi-day runs.
3. **Preserve merge authority**: agents push ticket branches and open PRs (or
   let `subactor-pr-controller` reconcile them); only the independent Validator
   App approves and merges exact-head PRs.
