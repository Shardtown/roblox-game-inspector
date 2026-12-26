---
name: analytics-review
description: "Analyze Roblox Creator Hub, Ads Manager, user funnels, retention, session survival, thumbnails and cohort economics from authorized exports or APIs; use for data-driven player acquisition reviews."
---

**Operating rules:** Audit only by default; change game content only when the user explicitly authorizes scope. Never publish, spend, change paid rights or use the real owner save. Discover available tools; do not fabricate access/test results. Read [shared protocol](../../references/protocol.md) first for modes, evidence, approval and checkpoint requirements. Keep reports local and redacted.

# Analytics and acquisition
Read official definitions from [source map](../../references/roblox-sources.md) before invoking current metrics/APIs. Use authorized read-only access and exact universe/build; exclude dev/test and prior experiences where possible. Ask for dated screenshots/CSV when metrics unavailable.
- Cohort table: date range/timezone, first-play source, build, device, language, country, new/returning, numerator, denominator. Distinguish unique users, visits, sessions, events, impressions and clicks. Exclude incomplete days and immature D1/D7/D30 cohorts; note lag, segmentation and sample sizes.
- Reconstruct first-session survival only after verifying bucket semantics; if histogram of ended sessions, calculate documented survival, and mention last/open bucket/censoring. Funnel noncompletion is not exact exit timestamp. Check event deduplication and missing step instrumentation. For relevant loop measure ready, first action, first reward, first upgrade, second loop, failures and advanced milestones.
- Compare ads vs organic using first-play or documented attribution, apples-to-apples cohort mix, device and version. Compute CPC/CPM/CPA with correct units; CPA retained needs matched eligible acquired cohort, otherwise label estimate and limitations. ROAS needs attributed net revenue in same currency; no unsupported DevEx forecast. Compare ad creatives only with comparable placements/traffic, and quality as well as clicks.
- Use medians, quantiles and intervals; small samples are exploratory. Look for composition shifts, error spikes, performance correlation, pricing friction and instrumenting gaps; don't claim cause from timing overlap. Propose controlled single-variable tests and practical targets, not guarantees. Never change campaigns or spend.
- Use scripts/metrics.py for basic rate, Wilson interval and funnel validation; verify source interpretation manually. Deliver tables, charts if possible, top evidence-backed hypotheses, decisions and follow-up windows.
