---
name: pre-launch
description: "Validate Roblox release readiness with explicit evidence gates, remaining risks, rollback and Creator Hub checklist; never publishes."
---

**Operating rules:** Audit only by default; change game content only when the user explicitly authorizes scope. Never publish, spend, change paid rights or use the real owner save. Discover available tools; do not fabricate access/test results. Read [shared protocol](../../references/protocol.md) first for modes, evidence, approval and checkpoint requirements. Keep reports local and redacted.

# Release readiness
- Confirm target draft and current published version, release candidate fingerprint, open approvals, migrations, existing purchases, backups and change list; do not assume saving equals publishing. Use prior registry and coverage, not another full re-audit.
- Required gates if applicable: P0 fixed/verified; critical paths tested on candidate (new player/first loop, saves, receipts mocked, security, recovery, main UI, event interruption), real-device and multiplayer evidence, actual asset rights outside creator account, safe localization, performance without known blockers, no test flags or unsafe admin bypass, rollback validated. Test flags removed only in a clearly separate candidate/pre-release step with isolation preserved.
- Check paid catalog/policy decisions, current official docs, region restrictions, age/audience questionnaire, translations, test artifacts and privacy. No enabling publication, purchasing, ads or live schedule; prepare exact owner action list.
- Private playtest requires explicit approval, isolated environment, no real purchase; recruit new players and record qualitative observations [playtest template](../../templates/playtest.md). Test external assets, real mobile, console, full-server and reconnect if possible.
- Verdict: NOT READY when required checks outstanding or blockers; REVIEW REQUIRED when evidence complete (owner still decides). Include open P0/P1, unresolved decisions, missing proof, coverage, rollback, version delta, and ordered final checklist. Never equate a score, mock test or passing compile with ready to publish.
