import contextlib
import importlib.util
import io
import json
import pathlib
import re
import tempfile
import unittest

S = pathlib.Path(__file__).resolve().parents[1] / "plugins/roblox-inspector/scripts"
spec = importlib.util.spec_from_file_location("scan", S / "scan.py")
scan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scan)

STORE = 'local store = game:GetService("DataStoreService"):GetDataStore("x")\n'

# rule: (must be reported, must not be reported, tricky cases that must not be reported)
CASES = {
    "RGI001": (["wait(1)", "spawn(function() end)", "delay(1, f)"],
               ["task.wait(1)", "task.spawn(f)"],
               ["-- wait(1)", 'print("wait(1)")', "--[==[\nwait(1)\n]==]", "signal:wait()", "print(`wait(1)`)",
                "local function wait(n) end\nwait(1)", "local x = [[ spawn(f) ]]"]),
    "RGI002": ([STORE + 'store:SetAsync("k", 1)',
                STORE + 'pcall(function() task.spawn(function() store:SetAsync("k", 1) end) end)',
                STORE + 'game.Players.PlayerAdded:Connect(function(p)\n local d = store:GetAsync(p.UserId)\nend)'],
               [STORE + 'local ok, e = pcall(function() return store:GetAsync("k") end)',
                STORE + 'pcall(store.SetAsync, store, "k", 1)'],
               [STORE + 'HttpService:GetAsync(url)', 'cache:GetAsync("k")',
                STORE + 'function Wrapper:GetAsync(k) end', STORE + 'self:GetAsync("k")',
                STORE + 'Promise.async(function(resolve) resolve(store:GetAsync("k")) end)',
                STORE + 'local function save() store:SetAsync("k", 1) end\npcall(save)',
                STORE + 'xpcall(function() if a then store:SetAsync("k", 1) end end, warn)',
                STORE + 'pcall(function()\n for _, k in keys do\n  local v = if k then 1 else 2\n  store:SetAsync(k, v)\n end\nend)']),
    "RGI003": (["r.OnServerEvent:Connect(function(player, item) give(player, item) end)",
                "r.OnServerInvoke = function(player, item) return shop[item] end",
                "local function buy(player, item: string) give(item) end\nr.OnServerEvent:Connect(buy)"],
               ['r.OnServerEvent:Connect(function(player, item) if typeof(item) ~= "string" then return end give(item) end)',
                "r.OnServerEvent:Connect(function(player) hit(player) end)"],
               ["r.OnServerEvent:Connect(function(player, item) if not isValidItem(item) then return end give(item) end)",
                "r.OnServerEvent:Connect(function(player, unused) hit(player) end)",
                "r.OnClientEvent:Connect(function(item, n) show(item, n) end)"]),
    "RGI004": (["r.OnServerEvent:Connect(function(p, amount) p.leaderstats.Coins.Value += amount end)",
                "r.OnServerEvent:Connect(function(p, n) coins[p] = coins[p] - n end)"],
               ["r.OnServerEvent:Connect(function(p, id) coins[p] += PRICES[id] end)"],
               ["r.OnClientEvent:Connect(function(n) label.Text = total + n end)",
                "r.OnServerEvent:Connect(function(p, n) coins[p] += n.value and 1 or 0 end)"]),
    "RGI005": (["M.ProcessReceipt = function(info) give(info) return Enum.ProductPurchaseDecision.PurchaseGranted end",
                "M:BindReceiptHandler(Enum.ReceiptType.DeveloperProduct, function(i) give(i) return Enum.ReceiptDecision.Processed end)",
                "local function onBuy(info) give(info) return D.PurchaseGranted end\nM.ProcessReceipt = onBuy"],
               ["M.ProcessReceipt = function(i) if not saveProfile(i) then return D.NotProcessedYet end return D.PurchaseGranted end"],
               ["M.ProcessReceipt = function(i) return D.NotProcessedYet -- PurchaseGranted\nend"]),
    "RGI006": (["while true do x += 1 end", "repeat tick() until false",
                "while true do task.spawn(function() task.wait(1) end) end"],
               ["while true do task.wait(1) end", "while alive do step() end"],
               ["while true do if done() then break end end", "while true do RunService.Heartbeat:Wait() end",
                "repeat step() until false or done()"]),
    "RGI007": (["while true do part.Touched:Connect(f) task.wait(1) end",
                "repeat game.Players.PlayerAdded:Connect(f) task.wait() until done"],
               ["part.Touched:Connect(f)", "for _, p in parts do p.Touched:Connect(f) end"],
               ["while true do local c = part.Touched:Connect(f) task.wait(1) c:Disconnect() end",
                "while true do table.insert(list, get(1).Touched:Connect(f)) task.wait(1) end",
                "while true do\n later(function() part.Touched:Connect(f) end)\n task.wait(1)\nend"]),
    "RGI008": (["loadstring(code)()"], ["load(code)"], ['print("loadstring(x)")', "sandbox.loadstring(x)"]),
    "RGI009": (["require(1234567)"], ["require(script.Parent.Module)"], ["require(modules[1])", "-- require(123)"]),
    "RGI010": (["r:InvokeClient(player)"], ["r:FireClient(player)"], ['print(":InvokeClient(")']),
}


def hits(rule, src):
    return scan.scan_text(src, rules=[rule])[0]


class RuleTests(unittest.TestCase):
    def test_every_rule_has_cases(self):
        self.assertEqual(set(CASES), set(scan.RULES))
        self.assertEqual(set(CASES), set(scan.CHECKS))

    def test_cases(self):
        for rule, (bad, good, tricky) in CASES.items():
            for src in bad:
                with self.subTest(rule=rule, bad=src):
                    self.assertTrue(hits(rule, src))
            for src in good + tricky:
                with self.subTest(rule=rule, good=src):
                    self.assertEqual(hits(rule, src), [])
            for src in bad + good + tricky:
                with self.subTest(structure=src):
                    self.assertFalse(scan.scan_text(src)[1])


class ParserTests(unittest.TestCase):
    def test_lines_after_multiline_tokens(self):
        found = hits("RGI001", "--[[\n\n]]\nlocal s = [[\n\n]]\nwait(1)")
        self.assertEqual([f["line"] for f in found], [7])

    def test_if_expressions(self):
        src = ("local a = if x then 1 elseif y then 2 else if z then 3 else 4\n"
               "local b: Array<string>\nif a then print(if b then 1 else 2) else print(1) end\n"
               "local function f<T>(v: T): (T, number) return v, 1 end\nwait(1)")
        found, uncertain = scan.scan_text(src)
        self.assertFalse(uncertain)
        self.assertEqual([f["rule"] for f in found], ["RGI001"])

    def test_broken_source_is_flagged_not_fatal(self):
        for src in ("end end", "function f(", 'print("open', "--[[ open", "while true do", "repeat"):
            scan.scan_text(src)
        self.assertTrue(scan.scan_text("if x then")[1])

    def test_ignore_comment(self):
        self.assertEqual(hits("RGI001", "wait(1) -- inspector: ignore RGI001"), [])
        self.assertEqual(hits("RGI001", "-- inspector: ignore RGI008, RGI001\nwait(1)"), [])
        self.assertTrue(hits("RGI001", "wait(1) -- inspector: ignore RGI002"))
        self.assertTrue(hits("RGI001", "wait(1) -- inspector: ignore"))

    def test_crlf_and_bom(self):
        self.assertEqual(hits("RGI001", "\ufeffprint(1)\r\nwait(1)\r\n")[0]["line"], 2)


class ExampleTests(unittest.TestCase):
    def test_documented_patterns_match_the_rules(self):
        """Avoid snippets trigger, prefer snippets stay clean."""
        text = (S.parent / "references/luau-patterns.md").read_text(encoding="utf-8")
        blocks = re.findall(r"^(Avoid|Prefer):.*?\n```lua\n(.*?)```", text, re.M | re.S)
        self.assertEqual(len(blocks), 8)
        for label, code in blocks:
            found, uncertain = scan.scan_text("local DataStoreService\n" + code)
            with self.subTest(label=label, code=code):
                self.assertFalse(uncertain)
                if label == "Prefer":
                    self.assertEqual(found, [])
                elif "newProfile()" not in code:   # logic error that no rule can see
                    self.assertTrue(found)


class ShowcaseTests(unittest.TestCase):
    ROOT = pathlib.Path(__file__).resolve().parents[1]

    def test_saved_output_is_current(self):
        result = scan.scan(self.ROOT / "examples/buggy-game/src")
        saved = (self.ROOT / "examples/buggy-game/scan-output.txt").read_text(encoding="utf-8")
        self.assertEqual(scan.render(result), saved.rstrip("\n"))

    def test_readme_lists_every_rule_with_its_severity(self):
        readme = (self.ROOT / "README.md").read_text(encoding="utf-8")
        for r in scan.RULES.values():
            self.assertIn(f"| {r.id} | {r.severity} |", readme)
        self.assertIn("\n".join(scan.render(scan.scan(self.ROOT / "examples/buggy-game/src")).splitlines()[:3]), readme)


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.temp.name)
        self.game = self.root / "game"
        (self.game / "Packages").mkdir(parents=True)
        (self.game / "main.server.luau").write_text("wait(1)\nwait(1)\nloadstring(x)()\n", encoding="utf-8")
        (self.game / "Packages/lib.lua").write_text("wait(1)", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = scan.main([str(a) for a in args])
        return code, out.getvalue(), err.getvalue()

    def test_json_order_and_vendored_code(self):
        code, out, _ = self.run_cli(self.game, "--json")
        data = json.loads(out)
        self.assertEqual((code, data["files_scanned"]), (0, 1))
        self.assertEqual([f["rule"] for f in data["findings"]], ["RGI008", "RGI001", "RGI001"])
        self.assertEqual(len({f["fingerprint"] for f in data["findings"]}), 3)

    def test_fail_on_and_confidence(self):
        self.assertEqual(self.run_cli(self.game, "--fail-on", "P0")[0], 0)
        self.assertEqual(self.run_cli(self.game, "--fail-on", "P1")[0], 1)
        self.assertNotIn("RGI008", self.run_cli(self.game, "--min-confidence", "high")[1])

    def test_empty_folder_is_not_a_pass(self):
        empty = self.root / "empty"
        empty.mkdir()
        self.assertIn("No Luau source was scanned", self.run_cli(empty)[1])

    def test_missing_path(self):
        with self.assertRaises(SystemExit) as e:
            self.run_cli(self.root / "nope")
        self.assertEqual(e.exception.code, 2)

    def test_ledger_is_static_open_and_not_duplicated(self):
        import inspector
        run = self.root / "run"
        inspector.init(run, "Test", "r1", "quick")
        before = (self.game / "main.server.luau").read_bytes()
        self.assertIn("3 added", self.run_cli(self.game, "--run", run)[2])
        self.assertIn("0 added, 3 already", self.run_cli(self.game, "--run", run)[2])
        for f in inspector.load(run)["findings"]:
            self.assertEqual((f["proof"], f["status"]), ("static", "open"))
        self.assertEqual((self.game / "main.server.luau").read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
