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
