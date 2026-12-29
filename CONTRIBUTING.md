# Contributing
1. Fork and branch from the current revision.
2. Keep changes scoped, use evidence levels and preserve the default read-only contract.
3. Do not introduce live API credentials, hooks that auto-run writes, hard-coded assumptions about current APIs, copyrighted game assets, or real player data.
4. Test with `python -m unittest discover -s tests -v`; add synthetic fixtures for changes. For changes to skills, try prompts in Claude with isolated project data and describe exactly the evidence observed.
5. Update the changelog and manifest versions together when releasing.
6. Describe tool limitations, compatibility and reproducible test steps in the PR.

## Add a scanner rule in 10 minutes
False alarms are as important as missed bugs, so tests come first.

1. In `tests/test_scan.py`, add an `RGI0xx` entry to `CASES` with three lists: code to report, code not to report, and tricky code not to report (comments, strings, similar names).
2. In `plugins/roblox-inspector/scripts/scan.py`, describe the rule in `RULES`: name, domain, severity, confidence, why it matters and how to fix it.
3. Write a function that receives the parsed source `s` and yields `(token_index, message)`. Comments are already removed and strings never match `s.text(i)`. `invoke_client` is the shortest example; `s.ancestors(i)` lists the enclosing blocks.
4. Register it in `CHECKS` and add a row to the README table.
5. Run the tests, then run the scanner on a real project you are allowed to read, and mention the false alarms in the PR.

Rules can only suspect. Choose `high` confidence when the pattern itself is certain, not when the consequence is serious.
