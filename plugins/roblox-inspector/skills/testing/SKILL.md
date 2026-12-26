---
name: testing
description: "Plan and execute evidence-based Roblox QA, isolated Play, regression suites, mocks, real-device and multiplayer validation with safe test accounts."
---

**Operating rules:** Audit only by default; change game content only when the user explicitly authorizes scope. Never publish, spend, change paid rights or use the real owner save. Discover available tools; do not fabricate access/test results. Read [shared protocol](../../references/protocol.md) first for modes, evidence, approval and checkpoint requirements. Keep reports local and redacted.

# QA and test execution
Use [test matrix](../../references/test-matrix.md). Establish build, scope, approved test environment and isolated dummy profile. Never use creator's real save, real Robux or production service writes without separate authorization. Confirm isolation before each run, not only once.
- Define deterministic repro, test fixture, expected result and observable assertion. Prefer minimal critical smoke first (startup, core loop, save/load, purchases mocked, locale, devices). Then targeted integration, fault injection, negative/invalid input and concurrency tests. Use test doubles that exercise actual code paths and clearly label their limits.
- For each row capture test ID, domain, build, scope, inputs/fixture, device/service type, expected, actual, status, time and artifact. Fail if result deviates; mark blocked when environment prevents test. No empty "all passed".
- Verify patches with original reproduction and adjacent scenarios; test migration, rollback, event cleanup, camera restoration, retries, duplicate clicks, late joins and data safety. Avoid automated stress in real servers.
- Respect Studio memory and single-writer rules, checkpoint after batches. If interrupted, retain failed/unknown status and resume from checkpoint instead of reclassifying. Do not repeat valid unchanged checks except release smoke or changed dependencies.
- Deliver pass/fail/blocked/not-run coverage and reproducible commands. Note unsupported endpoints, devices, accounts or tooling. Separate test logic from observed Play.
