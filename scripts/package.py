#!/usr/bin/env python3
"""Build a Claude Code repository ZIP and a standalone modular custom skill ZIP."""
from pathlib import Path
import zipfile
import json
import re
import tempfile

R=Path(__file__).resolve().parents[1]
P=R/"plugins/roblox-inspector"
DIST=R/"dist"
DIST.mkdir(exist_ok=True)
VERSION=json.loads((P/".claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]

def zip_dir(source,target,prefix):
    excluded={".git","dist","__pycache__",".roblox-inspector","audit-runs","reports-private"}
    with zipfile.ZipFile(target,"w",compression=zipfile.ZIP_DEFLATED) as z:
        for f in sorted(source.rglob("*")):
            rel=f.relative_to(source)
            if f.is_file() and not f.is_symlink() and not any(x in excluded for x in rel.parts) and f.suffix not in (".pyc",".rbxl",".rbxlx",".rbxm",".rbxmx") and not f.name.startswith(".env"):
                z.write(f,f"{prefix}/{rel.as_posix()}")

zip_dir(R,DIST/f"roblox-game-inspector-v{VERSION}.zip","roblox-game-inspector")
with tempfile.TemporaryDirectory() as td:
    import shutil
    skill=Path(td)/"roblox-game-inspector"
    skill.mkdir()
    for folder in ("references","scripts","templates"):
        shutil.copytree(P/folder,skill/folder,ignore=shutil.ignore_patterns("__pycache__"))
    modules=skill/"modules"; modules.mkdir()
    routes=[]
    for f in sorted((P/"skills").glob("*/SKILL.md")):
        name=f.parent.name
        content=f.read_text(encoding="utf-8")
        # Shared protocol and other resources become one level higher from modules.
        content=re.sub(r"^---\n.*?\n---\n", "", content, flags=re.S)
        content=content.replace("../../references/","../references/").replace("../../templates/","../templates/").replace("../../scripts/","../scripts/")
        content=content.replace("sibling SKILL.md","module Markdown file in modules/")
        (modules/f"{name}.md").write_text(content,encoding="utf-8")
        routes.append(f"- {name}: [instructions](modules/{name}.md)")
    (skill/"SKILL.md").write_text("""---
name: roblox-game-inspector
description: Evidence-led Roblox game reviews, bug triage, UI, economy, analytics, performance, data store safety, cinematics, and pre-launch QA. Use when asked to audit, fix, verify or resume a Roblox project.
---

# Roblox Game Inspector

Read [the operating protocol](references/protocol.md) first. Audit only by default; no real purchases, publication, creator's real save or unauthorized game changes. Discover actual available tools. If Studio is not connected, use uploaded sources and state limitations.

Select mode (quick/deep/extreme/emergency/fix/verify/pre-launch/resume) and only the relevant modules. The full-review module orchestrates the others. When its instructions mention a sibling SKILL.md, use the corresponding module below. Use local templates and optional Python scripts if available; do not fabricate results.

## Modules
"""+ "\n".join(routes)+"\n",encoding="utf-8")
    zip_dir(skill,DIST/"roblox-game-inspector-skill.zip","roblox-game-inspector")
for p in sorted(DIST.glob("*.zip")):
    with zipfile.ZipFile(p) as z: assert z.testzip() is None
    print(p, p.stat().st_size)
