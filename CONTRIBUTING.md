# Contributing
1. Fork and branch from the current revision.
2. Keep changes scoped, use evidence levels and preserve the default read-only contract.
3. Do not introduce live API credentials, hooks that auto-run writes, hard-coded assumptions about current APIs, copyrighted game assets, or real player data.
4. Test with `python -m unittest discover -s tests -v`; add synthetic fixtures for changes. For changes to skills, try prompts in Claude with isolated project data and describe exactly the evidence observed.
5. Update the changelog and manifest versions together when releasing.
6. Describe tool limitations, compatibility and reproducible test steps in the PR.
