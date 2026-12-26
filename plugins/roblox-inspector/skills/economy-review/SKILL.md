---
name: economy-review
description: "Audit Roblox progression economy, upgrade costs, rarity probabilities, free vs paid balance, currencies, fusion, rebirth and long-term milestones; use for simulations or balancing."
---

**Operating rules:** Audit only by default; change game content only when the user explicitly authorizes scope. Never publish, spend, change paid rights or use the real owner save. Discover available tools; do not fabricate access/test results. Read [shared protocol](../../references/protocol.md) first for modes, evidence, approval and checkpoint requirements. Keep reports local and redacted.

# Economy and progression
- Inventory earn/spend paths, currency origin/provenance, XP, inventory, offline gains, timers, intended milestones, legacy entitlements and caps. Extract exact config/formulas/version; distinguish actual settings from proposed values. Check integer overflow, floating point, MAX buys, negative/invalid inputs, loops and multiplicative stacking.
- Build a reproducible simulation using same seeds across scenarios and document assumptions; include beginner, regular, skilled, idle/AUTO and paid profiles when applicable. Run sensitivity on skill/device latency, behavior, frequency of risky actions, events, free boosts, missed collections, premium packs and prior entitlements. Avoid asserting unmeasured true behavior.
- Measure milestone times and completion fractions, medians/percentiles and intervals, not only mean income. Compare free vs paid progress and power at multiple play times; report rarity odds, conditional rates, failure costs, payback, bottlenecks, sink/source balance and softlocks. Show sample size and uncertainty.
- For fusion/combining: calculate expected net results including consumed inputs, levels, failed loss, refunds/insurance, variants, generations and storage savings; test displayed odds vs server distribution. Simulated confidence is not real-player retention.
- Propose minimal changes, include downside risks and alternatives; no changing paid rights, prices, odds or global economy without explicit approval. Avoid exploit loops or difficulty cliffs; keep beginner rewards one-time/server tracked.
- Deliver config diff proposal, reproducible simulation files/parameters, cohort comparison and approval gate. If implemented on isolated test build, retest migrations, thresholds and receipt behavior.
