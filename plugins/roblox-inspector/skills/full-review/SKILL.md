---
name: full-review
description: "Audit an entire Roblox experience across code, gameplay, visuals, analytics, economy, security, performance and release readiness. Use for complete, deep, extreme, emergency or resumed game reviews."
---

**Operating rules:** Audit only by default; change game content only when the user explicitly authorizes scope. Never publish, spend, change paid rights or use the real owner save. Discover available tools; do not fabricate access/test results. Read [shared protocol](../../references/protocol.md) first for modes, evidence, approval and checkpoint requirements. Keep reports local and redacted.

# Full experience review
Determine requested mode (quick/deep/extreme/emergency/fix/verify/pre-launch/resume) from the user. Ask only for access or essential scope. Start with current build vs published build, last report and actual player evidence. Do not equate extensive code with a playable result.
1. Make a coverage plan; inventory client/server/shared scripts, services, player loop, assets, UI, events, paid features, saves and supported devices. List skipped/blocked scope. In extreme mode record every discovered unit inspected, including script paths, asset families, animation clips and scenario IDs. Work in safe batches.
2. Run P0 triage (startup, progression blockers, data, security, purchases). Then use domain modules below in the order suggested by evidence: analytics-review, tutorial-review, code-review, data-review, monetization-review, economy-review, game-design-review, ui-review, visual-review, cinematic-review, audio-review, performance-review, multiplayer-review, testing, pre-launch.
3. Load each relevant module by reading its sibling SKILL.md, not by guessing tool calls. Maintain a single stable findings registry and deduplicate by root cause. Prioritize metrics-backed friction without assuming causality; preserve existing creative choices.
4. In fix mode, address explicitly authorized findings in dependency order, backup, retest affected flow end to end. In resume/verify mode, do not redo verified checks except when dependency or build changed. No parallel live edits or uncontrolled long Play sessions.
5. Present a 3-sentence verdict, top risks, ranked plan, evidence coverage, unmet release gates, decisions, checkpoints. No global numeric score for unknown surfaces. Compare actual measured checks only.
