---
name: performance-review
description: "Profile Roblox client/server performance, memory leaks, frame times, streaming, replication, asset cost and mobile or tablet optimization."
---

**Operating rules:** Audit only by default; change game content only when the user explicitly authorizes scope. Never publish, spend, change paid rights or use the real owner save. Discover available tools; do not fabricate access/test results. Read [shared protocol](../../references/protocol.md) first for modes, evidence, approval and checkpoint requirements. Keep reports local and redacted.

# Performance profiling
- Baseline target build, actual device vs emulator/Studio, graphics level, player count, resolution, scenario, duration and recording overhead. Separate Studio process memory from client/server runtime. Use authorized profiler and actual measurements; never invent metrics.
- Measure fps, frame-time p50/p95/p99/worst, 1% lows, client/server memory trend, instances, scripts, physics/replication, network, load and crashes where available. Repeat under comparable conditions, annotate outliers. Do not use absolute universal FPS targets without device constraints.
- Inspect loops, connections, listeners, tweens, heartbeat/render-step tasks, temporary assets, particle/lighting overdraw, UI thumbnails/ViewportFrames, meshes/texture reuse, distant animations, streaming, pooling, replication payloads and server budgets.
- Stress long sessions, concurrent players, busy inventories, large structures, repeated scenes, event overlap and disconnect cleanup. Track memory after warm-up; sustained growth with repeated scenario needs investigation, not automatic leak claim. Stop unsafe runs, checkpoint and recover.
- Test candidate improvements one at a time; don't remove verified behavior/paid rights for speed. Archive before removing backups, verify runtime dependencies. Compare before/after same build change, repeat on real low-device when authorized.
- Provide measured bottleneck, trace artifact, patch and regression proof; list missing device observations.

## Start with the scanner
If the source is available as files, run [scan.py](../../scripts/scan.py) on it with `--rule RGI001` `--rule RGI006` `--rule RGI007`. Open each reported line: keep it, or discard it with a reason. Results are suspicions with `static` proof. If the source is only in Studio or Python is missing, review by hand and say the scanner was not run.

## Checklist
- [ ] Baseline recorded: build, device, player count, scenario and duration.
- [ ] Heartbeat, RenderStepped and Stepped handlers are listed with their cost per frame.
- [ ] Memory is compared after warm-up over several identical cycles.
- [ ] Connections and instances return to their starting count after a cycle.
- [ ] Per-frame work does not call GetDescendants, FindFirstChild chains or create instances.
- [ ] Remotes are not sent every frame or with full tables when a change would do.
- [ ] Each optimization has a before and after measurement on the same setup.
- [ ] Anything not measured on a real phone is written down as not measured.

Compare with the [avoid/prefer examples](../../references/luau-patterns.md).

## Output
One row per issue: `ID | severity | path:line | observed or suspected | impact | smallest fix | proof level`. Then list what was not reviewed and why. An empty table must still state the coverage.
