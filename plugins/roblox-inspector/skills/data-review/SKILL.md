---
name: data-review
description: "Audit Roblox DataStore persistence, session locks, migration, transaction durability, inventory and receipt idempotency; use for save loss, budget overload and rollback testing."
---

**Operating rules:** Audit only by default; change game content only when the user explicitly authorizes scope. Never publish, spend, change paid rights or use the real owner save. Discover available tools; do not fabricate access/test results. Read [shared protocol](../../references/protocol.md) first for modes, evidence, approval and checkpoint requirements. Keep reports local and redacted.

# Persistence and transactions
- Read actual data model, migrations, session ownership/locking, Save/Load, dirty state, autosave, budgets, retry/backoff, shutdown and failure paths. Inspect paths server authoritative; no real user profile testing. Never read or write production player data unless explicitly authorized for a narrowly safe read.
- Verify no write amplification from passive rewards; debounce/coalesce noncritical state while preserving transaction durability. Do not assume UpdateAsync alone prevents stale writers; check causal version/locks, conflict handling and retry bounds. Distinguish in-memory mocks from real authorized non-production services.
- Test missing/legacy/corrupt data, load failure (fail closed, not new profile overwriting old), concurrent session, disconnect/rejoin, crash, shutdown, budget depletion, stale write, partial transaction, retry and migration idempotency. Validate serialization, numeric limits and privacy.
- Inventory/currency operations: ownership, unique ids, duplicate requests, atomic changes or durable transaction ledger, full bag, reward reservation, failure rollback. Marketplace receipts: grant once on server, durable receipt deduplication before acknowledging success, retries/lost response, late receipts and retired SKUs; never real purchase. Preserve paid provenance.
- Review rollback and backup integrity: verify copies, restore in separate place, gated migrations and retention policies. Never delete archives or real data without explicit authorization. Log metadata, not player secrets.
- Deliver fault matrix with service type (mock vs real test), expected/actual, proof and open launch blockers. Any plausible loss risk is P0 until resolved/tested.

## Start with the scanner
If the source is available as files, run [scan.py](../../scripts/scan.py) on it with `--rule RGI002` `--rule RGI005`. Open each reported line: keep it, or discard it with a reason. Results are suspicions with `static` proof. If the source is only in Studio or Python is missing, review by hand and say the scanner was not run.

## Checklist
- [ ] A failed load never becomes a new profile that can be saved.
- [ ] Saves happen on leave and on shutdown (BindToClose), and the two cannot conflict.
- [ ] Two servers cannot write the same profile: locking or versioning is explained and tested.
- [ ] Retries are bounded, spaced out and aware of the request budget.
- [ ] Saved values are serializable: no Instance, Vector3, function or mixed-key table.
- [ ] Migrations have a version number, are idempotent and keep unknown fields.
- [ ] Trades and currency changes cannot half-complete.
- [ ] Fault tests cover read failure, write failure, a delayed write and a sudden stop.

Compare with the [avoid/prefer examples](../../references/luau-patterns.md).

## Output
One row per issue: `ID | severity | path:line | observed or suspected | impact | smallest fix | proof level`. Then list what was not reviewed and why. An empty table must still state the coverage.
