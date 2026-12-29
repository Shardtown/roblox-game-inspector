import importlib.util
import pathlib
import tempfile
import unittest
import json

S = pathlib.Path(__file__).resolve().parents[1] / "plugins/roblox-inspector/scripts"
def load(name):
    spec=importlib.util.spec_from_file_location(name,S/f"{name}.py")
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module
i=load("inspector")
m=load("metrics")

class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=pathlib.Path(self.temp.name)
        i.init(self.root,"Fictional test game <script>","r1","deep")
    def tearDown(self):
        self.temp.cleanup()
    def finding(self,title="Startup error"):
        return i.add(self.root,"tutorial","P0",title,"Speech:10","Visible","Error","Small screen","static","code.lua:10")
    def test_init_no_overwrite(self):
        with self.assertRaises(ValueError): i.init(self.root,"other","r2","quick")
    def test_id_and_checkpoint(self):
        self.assertEqual(self.finding(),"F-0001")
        self.assertEqual(self.finding(),"F-0002")
        i.checkpoint(self.root,"Reproduce on test phone","No real save")
        self.assertEqual(i.load(self.root)["checkpoint"]["next"],"Reproduce on test phone")
    def test_verified_needs_proof(self):
        ident=self.finding()
        with self.assertRaises(ValueError): i.set_status(self.root,ident,"verified","Fixed")
        with self.assertRaises(ValueError): i.set_status(self.root,ident,"verified","Fixed","studio","test.log","Pass","wrong")
        i.set_status(self.root,ident,"fixed-unverified","Patch done")
        self.assertEqual(i.summarize(i.load(self.root))["verdict"],"NOT READY")
        i.set_status(self.root,ident,"verified","Passed isolated play","studio","test.log","Pass","r1")
        self.assertEqual(i.load(self.root)["findings"][0]["status"],"verified")
    def test_required_gate(self):
        i.check(self.root,"C1","testing","not-run",True,"First loop")
        self.assertEqual(i.summarize(i.load(self.root))["verdict"],"NOT READY")
        with self.assertRaises(ValueError):i.check(self.root,"C1","testing","pass",True,"First loop")
        i.check(self.root,"C1","testing","pass",True,"First loop","studio","smoke.log","","r1")
        self.assertEqual(i.summarize(i.load(self.root))["verdict"],"REVIEW REQUIRED")
    def test_check_identity_preserved(self):
        i.check(self.root,"C1","testing","not-run",True,"First loop")
        with self.assertRaises(ValueError):i.check(self.root,"C1","testing","not-run",False,"First loop")
    def test_empty_never_ready(self):
        self.assertEqual(i.summarize(i.load(self.root))["verdict"],"NOT READY")
    def test_report_outputs_escaped(self):
        self.finding("=1+1 <script>alert(1)</script>")
        i.report(self.root)
        for f in ("findings.csv","checks.csv","report.md","dashboard.html"):
            self.assertTrue((self.root/f).is_file())
        self.assertNotIn("<script>",(self.root/"dashboard.html").read_text(encoding="utf-8"))
        self.assertIn("'=1+1",(self.root/"findings.csv").read_text(encoding="utf-8"))

class MetricsTests(unittest.TestCase):
    def test_rate(self):
        self.assertEqual(m.rate(0,100)["percent"],0)
        self.assertEqual(m.rate(50,100)["percent"],50)
        self.assertEqual(m.rate(100,100)["wilson_95_percent"][1],100)
        with self.assertRaises(ValueError):m.rate(1,0)
    def test_ordered_funnel(self):
        f=m.funnel([{"step":"join","count":"100"},{"step":"action","count":"50"}])
        self.assertEqual(f["rows"][1]["not_reached_from_prior"],50)
        with self.assertRaises(ValueError):m.funnel([{"step":"join","count":"50"},{"step":"action","count":"100"}])
    def test_cost(self):
        self.assertEqual(m.acquisition("4.00",200,"USD","attributed visits")["cost_per"],"0.020000")
        with self.assertRaises(ValueError):m.acquisition("NaN",2,"USD","visits")

if __name__=="__main__": unittest.main()
