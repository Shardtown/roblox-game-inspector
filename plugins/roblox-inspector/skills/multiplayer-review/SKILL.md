---
name: multiplayer-review
description: "Audit Roblox multi-player synchronization, server-authoritative gameplay, cross-server events, late join, concurrency, reservations and restoration."
---

**Operating rules:** Audit only by default; change game content only when the user explicitly authorizes scope. Never publish, spend, change paid rights or use the real owner save. Discover available tools; do not fabricate access/test results. Read [shared protocol](../../references/protocol.md) first for modes, evidence, approval and checkpoint requirements. Keep reports local and redacted.

# Multiplayer
- Map player cap, slots/base assignment, character lifecycle, session state, shared interactions, replicated state, remote validations, per-user vs per-server vs global operations. Verify capacity and joins/leaves, ownership and access.
- Test two then configured max players, rejected overflow, simultaneous actions and opposing inputs, owner leaves, co-op invites, reconnect, character reset, latency/order/duplicates, network failure, full inventory, handoff while transaction in progress.
- For global events, use authorized test scope only: durable event ID/start time, independent server clock, late joins catch-up without replaying important rewards, duplicate start/stop, offline servers, message loss and retry, version compatibility, sync and expiry. Reward once per eligible account regardless of server hops.
- Test local vs global admin scope, role quotas and explicit confirmation; cancel and cleanup all locks, camera, HUD, physics, map state, deferred rewards and restored normal gameplay. Do not schedule live events or broadcast without approval.
- Simulated two servers are not proof of real distributed services. Record server count, device count, build, delays and tests still inaccessible. No use of production profiles.
