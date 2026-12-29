# Changelog

## Unreleased

## 0.2.0
- New read-only Luau scanner (`scripts/scan.py`) with 10 heuristic rules, text and JSON output, per-line ignores and optional import into the evidence ledger.
- `code-review`, `data-review`, `performance-review` and `monetization-review` now have a checklist, scanner step and output format.
- New avoid/prefer Luau examples in `references/luau-patterns.md`.
- Packaging reads the version from the plugin manifest.
- README rewritten around a real example; new deliberately broken sample game with tested scanner output.
- Tests run on Linux, Windows and macOS with Python 3.10 and the latest version.
- Issue forms, pull request template and a guide to adding a rule.

## 0.1.0 — Initial preview
- 16 focused Claude Code skills and one modular uploadable skill build.
- Deep, quick, extreme, emergency, fix, verify, pre-launch and resume workflows.
- Approval-gated changes, evidence levels, test matrix and player privacy rules.
- Local JSON ledger and CSV/Markdown/HTML reports; optional metrics utilities.
- Synthetic example and dependency-free Python tests.
- Preview: real Claude/Roblox Studio integration requires a user-side smoke test.
