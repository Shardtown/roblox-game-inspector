# Roblox Game Inspector

**Find save, security and performance problems in your Roblox game before your players do.**

A free, MIT-licensed plugin for Claude: a read-only Luau scanner, 16 review skills and a local evidence register. [Guide en français](docs/README.fr.md)

## See it work

This broken shop script lets the client choose its own reward:

```lua
sellRemote.OnServerEvent:Connect(function(player, amount)
	player.leaderstats.Coins.Value += amount
end)
```

The scanner points at the line and explains the fix:

```text
P0  Shop.server.luau:9  RGI004 client-value-in-arithmetic  (medium confidence)
    Client argument 'amount' is added or subtracted directly.
    Fix: Let the client send only an identifier or intent. Compute rewards and prices from server data.
```

Try it on the included example, or on your own Rojo project or exported scripts. You need Python 3.10+; nothing is uploaded and no file in your game is changed.

```bash
git clone https://github.com/Shardtown/roblox-game-inspector
cd roblox-game-inspector
python3 plugins/roblox-inspector/scripts/scan.py examples/buggy-game/src
```

[Full output for the example](examples/buggy-game/scan-output.txt)

## Install on Claude Code

Run in a Claude Code session:

```text
/plugin marketplace add shardtown/roblox-game-inspector
/plugin install roblox-inspector@roblox-game-tools
```

Local test (no GitHub account required): extract/clone this repository, then from your game workspace:

```bash
claude --plugin-dir /absolute/path/to/roblox-game-inspector/plugins/roblox-inspector
```

Or register the repository's root as a local marketplace using `/plugin marketplace add /absolute/path/to/roblox-game-inspector` followed by the install command above. Check the installed plugin and its skills in Claude. Reopen or reload when needed. See [official plugin documentation](https://code.claude.com/docs/en/plugins/overview).

This is a preview release and an independent community project, not affiliated with Roblox or Anthropic. It does not include a Roblox Studio connection: provide an authorized Studio MCP connection, source files, screenshots or Creator Hub exports separately.

### Claude chat / Cowork

Build the single modular custom skill archive:

```bash
python3 scripts/package.py
```

Upload `dist/roblox-game-inspector-skill.zip` from Claude's custom skill/plugin upload UI. Availability depends on plan/settings. The single skill routes to all 16 modules and includes the reference files. Unlike the Claude Code plugin, it does not depend on namespaced commands. Ask: "Use Roblox Game Inspector to review my onboarding in read-only mode." See [custom skill upload](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

## Scanner

| Rule | Severity | Looks for |
|---|---|---|
| RGI001 | P3 | Deprecated `wait`, `spawn` and `delay` |
| RGI002 | P1 | Data store requests without a visible `pcall` |
| RGI003 | P1 | Client arguments without a visible type check |
| RGI004 | P0 | Client values added or subtracted on the server |
| RGI005 | P0 | Purchases confirmed without a visible save |
| RGI006 | P1 | Endless loops without a visible yield |
| RGI007 | P2 | Connections piling up inside a loop |
| RGI008 | P1 | `loadstring` |
| RGI009 | P2 | Modules required by asset ID |
| RGI010 | P2 | `InvokeClient` |

Useful options: `--json`, `--rule RGI002`, `--min-confidence high`, `--fail-on P1` for CI, and `--run <folder>` to add results to an audit register. To accept one line, add `-- inspector: ignore RGI001` on it or just above it.

**Limits:** the scanner reads one file at a time and guesses from patterns. It produces false alarms, for example when a `pcall` or a check lives in another module, and it misses problems. A clean scan is not proof that a game is safe.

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
