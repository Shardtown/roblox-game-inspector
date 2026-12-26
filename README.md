<div align="center">

# Roblox Game Inspector

**Evidence-first audits, playtesting and game optimization for Claude.**

16 modular skills · 8 review modes · Local evidence ledger · MIT · v0.1.0

</div>

Roblox Game Inspector packages a practical game-review methodology for AI-assisted Roblox development. It inspects existing experiences without automatically changing them. Use it for your first release, a retention emergency, a code audit, or to resume a review after an interruption.

**Preview release.** It is an independent community project, not affiliated with Roblox or Anthropic. Skills are instructions, not a Roblox Studio connection. Provide an authorized Studio MCP connection, source files, screenshots, recordings or Creator Hub exports separately. The included Python tools run locally without network access.

## Install on Claude Code

Once hosted, run in a Claude Code session:

```text
/plugin marketplace add shardtown/roblox-game-inspector
/plugin install roblox-inspector@roblox-game-tools
```

Local test (no GitHub account required): extract/clone this repository, then from your game workspace:

```bash
claude --plugin-dir /absolute/path/to/roblox-game-inspector/plugins/roblox-inspector
```

Or register the repository's root as a local marketplace using `/plugin marketplace add /absolute/path/to/roblox-game-inspector` followed by the install command above. Check the installed plugin and its skills in Claude. Reopen or reload when needed. See [official plugin documentation](https://code.claude.com/docs/en/plugins/overview).

### Claude chat / Cowork

Build the single modular custom skill archive:

```bash
python3 scripts/package.py
```

Upload `dist/roblox-game-inspector-skill.zip` from Claude's custom skill/plugin upload UI. Availability depends on plan/settings. The single skill routes to all 16 modules and includes the reference files. Unlike the Claude Code plugin, it does not depend on namespaced commands. Ask: "Use Roblox Game Inspector to review my onboarding in read-only mode." See [custom skill upload](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

## Review commands

| Claude Code command | Purpose |
|---|---|
| `/roblox-inspector:full-review` | Orchestrate a complete review |
| `/roblox-inspector:code-review` | Luau architecture, runtime and security |
| `/roblox-inspector:analytics-review` | Funnels, acquisition, retention and ads |
| `/roblox-inspector:economy-review` | Progression, balance, simulations and odds |
| `/roblox-inspector:ui-review` | HUD, menus, shop, responsive UX |
| `/roblox-inspector:game-design-review` | Goals, loop and meaningful content |
| `/roblox-inspector:cinematic-review` | Cutscenes, animation and transitions |
| `/roblox-inspector:visual-review` | Models, textures, map, lighting, VFX |
| `/roblox-inspector:audio-review` | SFX, audio permissions, mix and comfort |
| `/roblox-inspector:performance-review` | FPS, memory, mobile, stress |
| `/roblox-inspector:data-review` | Saves, transactions and recovery |
| `/roblox-inspector:monetization-review` | Catalog, paid odds and entitlement safety |
| `/roblox-inspector:multiplayer-review` | Concurrency, late joins, cross-server |
| `/roblox-inspector:tutorial-review` | First minutes and beginner experience |
| `/roblox-inspector:testing` | Isolated test scenarios and regression |
| `/roblox-inspector:pre-launch` | Release gates and owner checklist |

Add the mode and scope in natural language after a command. Examples:

- "Deep, read-only. Compare the published build with my Studio draft."
- "Emergency: investigate phone startup errors and persistence warnings. Do not edit."
- "Extreme: audit every accessible script and inspect all recorded transition frames; record untested coverage."
- "Fix only F-0003 and F-0007 in an isolated test copy; no paid changes."
- "Resume the last run from its checkpoint without repeating unchanged verified tests."
- "Verify the candidate, prepare the release checklist, but never publish."

Approval scope and actual host permissions matter more than mode. See [protocol](plugins/roblox-inspector/references/protocol.md).

## Local evidence toolkit (optional)

Python 3.10+ and standard library only. From the repository directory:

```bash
python3 plugins/roblox-inspector/scripts/inspector.py --run .roblox-inspector/demo init --project "My test game" --build "candidate-1" --mode deep
python3 plugins/roblox-inspector/scripts/inspector.py --run .roblox-inspector/demo check T001 --domain tutorial --title "First loop on mobile" --result not-run --required
python3 plugins/roblox-inspector/scripts/inspector.py --run .roblox-inspector/demo report
```

Outputs: `run.json`, `findings.csv`, `checks.csv`, `report.md`, `dashboard.html`. The dashboard reports actual counts only; unknown checks never become passes, and recorded gates do not establish release readiness on their own. Run files are local and gitignored. Never store real player identities or secrets.

```bash
python3 plugins/roblox-inspector/scripts/metrics.py rate 42 100
python3 plugins/roblox-inspector/scripts/metrics.py funnel examples/funnel-fictional.csv
python3 examples/demo.py
python3 -m unittest discover -s tests -v
```

The example is intentionally synthetic. For a real audit use the actual build, cohort, devices and evidence. See [French guide](docs/README.fr.md).

## Why evidence matters
Code reading, isolated simulation, Studio Play, real hardware, private testing and production analytics are distinct evidence surfaces. The plugin tracks findings and missing coverage instead of promising all tests passed. It does not publish games, modify ads, spend Robux, override tool permissions, or use real saves for testing.

## Development
See [contributing](CONTRIBUTING.md) and [security](SECURITY.md). Keep project-specific data out of this public repository. Source and docs licensed under [MIT](LICENSE).
