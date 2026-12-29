import json
import pathlib
import re
import unittest

R=pathlib.Path(__file__).resolve().parents[1]
P=R/"plugins/roblox-inspector"
class LayoutTests(unittest.TestCase):
    def test_manifests(self):
        m=json.loads((R/".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        p=json.loads((P/".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(m["plugins"][0]["name"],p["name"])
        self.assertEqual(m["plugins"][0]["version"],p["version"])
        self.assertEqual((R/m["plugins"][0]["source"]).resolve(),P.resolve())
    def test_all_sixteen_skills(self):
        skills=list((P/"skills").glob("*/SKILL.md"))
        self.assertEqual(len(skills),16)
        for f in skills:
            s=f.read_text(encoding="utf-8")
            self.assertRegex(s,r"^---\nname: "+re.escape(f.parent.name)+r"\ndescription: \"[^\n]+\"\n---\n")
            self.assertIn("Audit only by default",s)
            for url in re.findall(r"\]\(([^)]+)\)",s):
                if not url.startswith(("https://","http://","#")):
                    self.assertTrue((f.parent/url).exists(),f"{f}: {url}")
            self.assertLess(len(s.splitlines()),500)
if __name__=="__main__": unittest.main()
