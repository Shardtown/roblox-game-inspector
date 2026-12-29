# Synthetic fixture examples
All numbers in this directory are fabricated for testing the tool, not extracted from any game. The sample funnel assumes one cohort of unique users with sequential, deduplicated steps. Run:
```bash
python3 plugins/roblox-inspector/scripts/metrics.py funnel examples/funnel-fictional.csv
```
For a full synthetic report, run `python3 examples/demo.py` from the repository. It creates a new temporary directory and prints its path. No access to Roblox/network or user data.

## Deliberately broken game
`buggy-game/src` contains three small scripts with known mistakes. The saved output in `buggy-game/scan-output.txt` is checked by the tests, so it always matches the real scanner:
```bash
python3 plugins/roblox-inspector/scripts/scan.py examples/buggy-game/src
```
