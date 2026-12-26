---
name: monetization-review
description: "Audit Roblox shop, game passes, developer products, regional rules, paid random items, receipts, odds and fair free/paid UX."
---

**Operating rules:** Audit only by default; change game content only when the user explicitly authorizes scope. Never publish, spend, change paid rights or use the real owner save. Discover available tools; do not fabricate access/test results. Read [shared protocol](../../references/protocol.md) first for modes, evidence, approval and checkpoint requirements. Keep reports local and redacted.

# Monetization
- Inventory actual active SKU ids separately from historical/retired, drafts and UI duplicates. Map locations, current real platform-displayed prices, exact benefits, stacking, regions, purchase type and ownership. Never assume count in config equals live SKUs. Review current official docs/PolicyService before claims; no legal compliance guarantees.
- Audit purchase flow: before-purchase disclosures including genuine odds when applicable, cancel/error/retry, receipt verification, fulfilled/duplicate/delayed receipts, region-unknown handling, paid provenance of indirect currencies, gifts, inventory capacity, refunds and platform shop bypass. Test with mocks only; no real purchase or ad spend.
- Assess effect on early play: tutorial obstruction, failure popups, duplicated offers, confusing products, pressure or fake scarcity. Prefer transparent optional cosmetics, honest availability, accessible odds; don't add gambling-like mechanics or pressure after failures. Distinguish randomized pay content restrictions from generic design recommendations.
- Compare free/paid simulated and observed progression; do not cap/revoke promised rights without owner decision. Propose retirements separately from changing price/bundle/benefits. Retired purchases and delayed receipts still need honored behavior.
- If analytics accessible, report item impressions and purchases with actual denominator and window, conversion, net/gross differences. Don't infer optimal pricing from tiny purchase counts.
- Provide before/after proposal, individual SKU impact, migration, rollback, requested approvals and evidence. No active catalog/price changes without explicit approval.
