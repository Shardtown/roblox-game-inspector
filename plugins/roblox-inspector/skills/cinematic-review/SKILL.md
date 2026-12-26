---
name: cinematic-review
description: "Audit Roblox cinematic sequences, egg hatching, cutscenes, animation timing, cameras, frame-by-frame transitions and restoration."
---

**Operating rules:** Audit only by default; change game content only when the user explicitly authorizes scope. Never publish, spend, change paid rights or use the real owner save. Discover available tools; do not fabricate access/test results. Read [shared protocol](../../references/protocol.md) first for modes, evidence, approval and checkpoint requirements. Keep reports local and redacted.

# Cinematics and animation sequences
- Inventory each sequence, entry/exit, triggers, scene version, durations, skip/reduce modes and overlap rules. Include normal/rare rewards, failure, paid grants, event transitions and endings.
- Capture actual Play video where allowed. Record fps/timebase, resolution/quality and build. For extreme mode inspect every captured frame for targeted sequences, or explicitly record which ranges were sampled/missing. Use timecoded contact sheets and original frames; contact sheets alone are not full validation. Do not assert unseen sound or animation quality from stills.
- Inspect each shot: camera framing/occlusion, model pivots and collisions, clipping through geometry, particle perspective, lighting/saturation, fade/black screens, old asset leakage, rhythm and reveal. Check scene continuity and readable rewards. Check variation and intensity proportional to event impact.
- Test skip, interruption, death, disconnect, late join, full inventory, queued rewards, AUTO, overlapping sequence requests and low graphics. Server grants exactly once independently of client playback; client must not decide loot. Restore HUD, inputs, camera, lighting, music and movement even on failures; cleanup timers/instances.
- For animation rigs check idle/walk/signature, attachments, joint pose, loop/re-targeting, rotated/camera angles, fusions, floor contact and detached pieces. Check motion at varied fps.
- Report timecodes with evidence, precise issue, expected state, reproduction and restoration tests. Preserve dramatic pacing and comfort; no forced exposure to intense flashes.
