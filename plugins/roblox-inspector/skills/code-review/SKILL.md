---
name: code-review
description: "Inspect Roblox Luau scripts, RemoteEvents, modular architecture, resource lifecycle, security and regressions; use for script-level or exhaustive code reviews and approved bug fixes."
---

**Operating rules:** Audit only by default; change game content only when the user explicitly authorizes scope. Never publish, spend, change paid rights or use the real owner save. Discover available tools; do not fabricate access/test results. Read [shared protocol](../../references/protocol.md) first for modes, evidence, approval and checkpoint requirements. Keep reports local and redacted.

# Luau and architecture
- Map active server/client/shared modules, entrypoints, package versions, disabled scripts, permissions, remotes, bindings, data dependencies. Separate runtime code from backups and tools. Trace network inputs end to end.
- Inspect syntax, nil/type/range/NaN handling, race conditions, yield and lifecycle, stale references, repeated connections, unbounded collections, cleanup, exception paths, asynchronous cancellation and failure recoverability. Examine localization and initialization ordering. For line-by-line audits record path, line range and build for every reviewed unit.
- Server owns reward calculations, RNG, money, permissions, stock and inventory; validate identity, ownership, proximity, state, rate and transaction id; never trust client reward claims or UI visibility. Check replay, concurrent requests, duplicated clicks and disconnect. Only test authorized isolated instances; no exploit scripts against strangers.
- Detect dead or redundant code with call/reference checks, including dynamic requires and runtime asset use. Keep backups and do not remove files merely for count. Profile before optimizing.
- For an approved fix, reproduce original defect, use minimal diff, run parser/type tests if available, then exercise actual affected client/server behavior and neighboring paths.
- Output code coverage, concrete paths, observed vs suspected risks, small patches and regression evidence. Compilation is not runtime validation.
