---
name: ui-review
description: "Inspect Roblox HUD, menus, cards, shop, localization, touch and gamepad UX; use for interface reviews, screenshots and responsive layout testing."
---

**Operating rules:** Audit only by default; change game content only when the user explicitly authorizes scope. Never publish, spend, change paid rights or use the real owner save. Discover available tools; do not fabricate access/test results. Read [shared protocol](../../references/protocol.md) first for modes, evidence, approval and checkpoint requirements. Keep reports local and redacted.

# UI, interaction and accessibility
- Inventory every ScreenGui, controller and state; map opening/closing triggers, ordering/priority, auto popups, modals, camera overlays and gamepad focus. Review action relevance and information hierarchy: obvious next action, readable reward/cost and clear disabled/error feedback.
- Verify at actual screenshots across narrow phone landscape/portrait as supported, tablet, desktop and gamepad; safe insets, dynamic resizing, scrolling, text wrapping, large/translated strings, RTL and controller navigation. A simulated device is not a real performance test. Reproduce invalid sizing/clamp ranges, stale callbacks and race conditions.
- Inspect menus in every state: empty, loading, insufficient funds, full inventory, equipped/locked, rare reward, confirmation/cancel, interruptions, reconnect and data delays. Confirm real odds/price data, no fake urgency or purchase pressure.
- Check consistent icons, typography, spacing, animation easing and sound; avoid repeated cards, decorative clutter, excessive neon and intrusive overlaps. Preserve project style and do not copy proprietary UI exactly. Ask for missing design permission/constraints when relevant.
- Tests: repeated opens, switching menus, resize mid-animation, language change, controller back, touch target size, camera/build mode, rewards arriving during modal. Check actual action completion, not just appearance.
- Output screenshots by device/version, precise object paths, usability issues and smallest changes; implement only approved scope.
