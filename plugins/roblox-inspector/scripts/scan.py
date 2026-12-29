#!/usr/bin/env python3
"""Read-only heuristic scanner for Roblox Luau source. Python 3.10+, no network.

Every result is a suspicion to review, never a confirmed defect. A clean scan
does not prove that a game is safe.
"""
import argparse
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

SCHEMA = 1
MAX_BYTES = 2_000_000
SUFFIXES = (".lua", ".luau")
SKIP_DIRS = {".git", "node_modules", "Packages", "ServerPackages", "DevPackages", "_Index",
             ".roblox-inspector", "audit-runs", "reports-private"}
SEVERITIES = ("P0", "P1", "P2", "P3")
CONFIDENCES = ("low", "medium", "high")
CAVEAT = "Static heuristics only: review each result. No result does not mean no problem."


@dataclass(frozen=True)
class Rule:
    id: str
    name: str
    domain: str
    severity: str
    confidence: str
    why: str
    fix: str


RULES = {r.id: r for r in (
    Rule("RGI001", "legacy-scheduler", "code", "P3", "high",
         "The global wait, spawn and delay functions are deprecated.",
         "Use task.wait, task.spawn, task.defer or task.delay."),
    Rule("RGI002", "datastore-without-pcall", "data", "P1", "medium",
         "Data store requests can fail; an unprotected error can stop the save or load flow.",
         "Wrap the request in pcall, handle failure and retry with a limit. Never treat a failed load as a new profile."),
    Rule("RGI003", "remote-without-type-check", "code", "P1", "medium",
         "A client can send any value of any type to this handler; no visible check covers this argument.",
         "Check typeof, then range, ownership, state and rate on the server before using the value."),
    Rule("RGI004", "client-value-in-arithmetic", "economy", "P0", "medium",
         "A value sent by the client is added or subtracted on the server.",
         "Let the client send only an identifier or intent. Compute rewards and prices from server data."),
    Rule("RGI005", "receipt-without-visible-save", "monetization", "P0", "medium",
         "The receipt handler confirms the purchase, but no save is visible in it.",
         "Persist the purchase first and confirm it only if the save succeeded; otherwise return NotProcessedYet."),
    Rule("RGI006", "loop-without-yield", "performance", "P1", "medium",
         "This endless loop has no visible yield or exit and may freeze the script or time out.",
         "Add task.wait, or react to an event instead of polling."),
    Rule("RGI007", "connection-in-loop", "performance", "P2", "low",
         "A connection created on each pass of a while or repeat loop can accumulate.",
         "Connect once outside the loop, or store and disconnect the connection."),
    Rule("RGI008", "loadstring", "code", "P1", "medium",
         "loadstring runs text as code and becomes an injection risk if that text can be influenced.",
         "Replace it with a ModuleScript or a table of known functions."),
    Rule("RGI009", "require-by-asset-id", "code", "P2", "high",
         "Requiring an asset ID runs code stored outside this project.",
         "Review the module, then keep a versioned copy in the project."),
    Rule("RGI010", "invoke-client", "multiplayer", "P2", "medium",
         "InvokeClient depends on the client answering: it can error, or never return.",
         "Prefer a RemoteEvent with a server-side timeout."),
)}

TOKEN = re.compile(r"""
    (?P<ws>\s+)
  | (?P<num>0[xX][0-9a-fA-F_]+|0[bB][01_]+|(?:\d[\d_]*(?:\.(?!\.)[\d_]*)?|\.\d[\d_]*)(?:[eE][+-]?\d+)?)
  | (?P<name>[A-Za-z_]\w*)
  | (?P<op>\.\.\.|\.\.=|//=|\.\.|//|::|->|==|~=|<=|>=|\+=|-=|\*=|/=|%=|\^=|.)
""", re.X | re.S)
LONG = re.compile(r"\[(=*)\[")
IGNORE = re.compile(r"inspector:\s*ignore\s+((?:RGI\d{3}[\s,]*)+)")


@dataclass
class Token:
    kind: str
    text: str
    line: int


def _quoted_end(src, start):
    quote, i = src[start], start + 1
    while i < len(src):
        if src[i] == "\\":
            i += 2
            continue
        if src[i] == quote:
            return i + 1
        if src[i] == "\n" and quote != "`":
            return i
        i += 1
    return len(src)


def tokenize(src):
    """Return (tokens, ignores). Comments are dropped; strings are opaque."""
    tokens, ignores = [], {}
    i, line = 0, 1
    while i < len(src):
        start, kind = i, None
        if src.startswith("--", i):
            m = LONG.match(src, i + 2)
            if m:
                close = src.find("]" + m[1] + "]", m.end())
                i = len(src) if close < 0 else close + len(m[1]) + 2
            else:
                close = src.find("\n", i)
                i = len(src) if close < 0 else close
            found = IGNORE.search(src[start:i])
            if found:
                ignores.setdefault(line, set()).update(re.findall(r"RGI\d{3}", found[1]))
        elif src[i] in "\"'`":
            i, kind = _quoted_end(src, i), "str"
        elif LONG.match(src, i):
            m = LONG.match(src, i)
            close = src.find("]" + m[1] + "]", m.end())
            i, kind = (len(src) if close < 0 else close + len(m[1]) + 2), "str"
        else:
            m = TOKEN.match(src, i)
            i = m.end()
            if m.lastgroup != "ws":
                kind = m.lastgroup
        if kind:
            tokens.append(Token(kind, src[start:i], line))
        line += src.count("\n", start, i)
    return tokens, ignores


class Block:
    def __init__(self, kind, head, parent):
        self.kind, self.head, self.parent = kind, head, parent
        self.body = head + 1   # index of the first body token
        self.end = None        # index of the closing token
        self.params = []
        self.name = ""


EXPR_BEFORE_IF = set("= ( , { [ + - * / // % ^ .. == ~= < > <= >= += -= *= /= //= %= ^= ..=".split()) \
    | {"return", "and", "or", "not", "in", "if", "elseif", "until", "while"}


class Source:
    """Tokens plus a light block tree, enough for the heuristics below."""

    def __init__(self, text):
        self.lines = text.splitlines()
        self.t, self.ignores = tokenize(text)
        self.blocks, self.uncertain = [], False
        self.names = {x.text for x in self.t if x.kind == "name"}
        self._build()

    def text(self, i):
        return self.t[i].text if 0 <= i < len(self.t) and self.t[i].kind != "str" else ""

    def is_name(self, i):
        return 0 <= i < len(self.t) and self.t[i].kind == "name"

    def close(self, i):
        """Index of the bracket matching the one at i."""
        depth = 0
        for j in range(i, len(self.t)):
            if self.text(j) in ("(", "{", "["):
                depth += 1
            elif self.text(j) in (")", "}", "]"):
                depth -= 1
                if depth == 0:
                    return j
        return len(self.t) - 1

    def _build(self):
        stack, ifs = [], []      # ifs: [is_expression, index of its last then/else]
        pending = None           # a while/for header waiting for its do
        expr_else = -2

        def push(kind, head):
            b = Block(kind, head, stack[-1] if stack else None)
            stack.append(b)
            self.blocks.append(b)
            return b

        for i in range(len(self.t)):
            w = self.text(i)
            if not self.is_name(i) or self.text(i - 1) in (".", ":"):
                continue
            if w == "function":
                b = push("function", i)
                j = i + 1
                while j < len(self.t) and self.text(j) != "(":
                    if self.is_name(j):
                        b.name = self.text(j)
                    j += 1
                if not b.name and self.text(i - 1) == "=" and self.is_name(i - 2):
                    b.name = self.text(i - 2)
                end = self.close(j)
                b.params, b.body = self._params(j, end), end + 1
            elif w == "if":
                prev, same_line = self.text(i - 1), i and self.t[i - 1].line == self.t[i].line
                expr = i - 1 == expr_else or (prev in EXPR_BEFORE_IF and (prev != ">" or bool(same_line)))
                if ifs and ifs[-1][0] and ifs[-1][1] == i - 1:
                    expr = True
                ifs.append([expr, -1])
                if not expr:
                    push("if", i)
            elif w == "then" and ifs:
                ifs[-1][1] = i
            elif w == "else" and ifs and ifs[-1][0]:
                ifs.pop()
                expr_else = i
            elif w in ("while", "for"):
                pending = push(w, i)
            elif w == "do":
                if pending is not None and pending in stack:
                    pending.body, pending = i + 1, None
                else:
                    push("do", i)
            elif w == "repeat":
                push("repeat", i)
            elif w in ("end", "until"):
                if not stack or (stack[-1].kind == "repeat") != (w == "until"):
                    self.uncertain = True
                    if not stack:
                        continue
                b = stack.pop()
                b.end = i
                if b.kind == "if" and ifs:
                    ifs.pop()
        if stack:
            self.uncertain = True
        for b in self.blocks:
            if b.end is None:
                b.end = len(self.t)

    def _params(self, start, end):
        out, depth, expect = [], 0, True
        for j in range(start + 1, end):
            w = self.text(j)
            if expect and depth == 0 and self.is_name(j):
                out.append(w)
                expect = False
            if w in ("(", "{", "[", "<"):
                depth += 1
            elif w in (")", "}", "]", ">"):
                depth -= 1
            elif w == "," and depth == 0:
                expect = True
        return out

    def inside(self, i):
        """Innermost block containing token i in its body."""
        best = None
        for b in self.blocks:
            if b.body <= i < b.end and (best is None or b.head > best.head):
                best = b
        return best

    def ancestors(self, i):
        b = self.inside(i)
        while b:
            yield b
            b = b.parent

    def function_named(self, name):
        found = [b for b in self.blocks if b.kind == "function" and b.name == name]
        return found[-1] if found else None

    def handler(self, i):
        """Function literal or same-file function name that starts at token i."""
        if self.text(i) == "function":
            return next((b for b in self.blocks if b.head == i), None)
        if self.is_name(i) and self.text(i + 1) not in (".", ":", "("):
            return self.function_named(self.text(i))
        return None


def legacy_scheduler(s):
    for i, tok in enumerate(s.t):
        if tok.text in ("wait", "spawn", "delay") and tok.kind == "name" and s.text(i + 1) == "(" \
                and s.text(i - 1) not in (".", ":", "function"):
            shadowed = any(s.text(j) == tok.text and s.text(j - 1) in ("local", "function") for j in range(1, i))
            if not shadowed and not any(tok.text in b.params for b in s.ancestors(i)):
                yield i, f"Call to deprecated global {tok.text}()."


STORE_CALLS = {"GetAsync", "SetAsync", "UpdateAsync", "IncrementAsync", "RemoveAsync", "GetSortedAsync"}
DEFERRED = {"Connect", "Once", "ConnectParallel", "spawn", "defer", "delay"}


def _protected(s, i):
    for b in s.ancestors(i):
        if b.kind != "function":
            continue
        # Walk back to the call this function literal is an argument of.
        j, depth = b.head - 1, 0
        while j >= 0:
            w = s.text(j)
            if w in (")", "}", "]"):
                depth += 1
            elif w in ("(", "{", "["):
                if depth == 0:
                    break
                depth -= 1
            elif depth == 0 and w != "," and not s.is_name(j) and s.t[j].kind == "op" and w not in (".", ":"):
                j = -1
                break
            elif depth == 0 and w in ("local", "end", "then", "do", "return", "else"):
                j = -1
                break
            j -= 1
        callee = s.text(j - 1) if j > 0 and s.text(j) == "(" else ""
        if callee in ("pcall", "xpcall") or (callee in ("try", "new", "async") and s.text(j - 3) == "Promise"):
            return True
        if callee in DEFERRED:
            return False
        if b.name and any(s.text(k) in ("pcall", "xpcall") and s.text(k + 1) == "(" and s.text(k + 2) == b.name
                          for k in range(len(s.t))):
            return True
    return False


def _defines(s, i):
    while s.is_name(i) and s.text(i - 1) in (".", ":"):
        i -= 2
    return s.text(i - 1) == "function"


def datastore_without_pcall(s):
    if not s.names & {"DataStoreService", "GetDataStore", "GetOrderedDataStore", "GetGlobalDataStore"}:
        return
    for i, tok in enumerate(s.t):
        if tok.text in STORE_CALLS and s.text(i - 1) == ":" and s.text(i + 1) == "(":
            # self:GetAsync() and function X:GetAsync() belong to a wrapper, not to the data store API.
            if s.text(i - 2) == "self" or "http" in s.text(i - 2).lower() or _defines(s, i) or _protected(s, i):
                continue
            yield i, f"{tok.text} is called without a visible pcall."


def _remote_handlers(s):
    for i, tok in enumerate(s.t):
        b = None
        if tok.text == "OnServerEvent" and s.text(i + 1) == ":" and s.text(i + 2) in ("Connect", "Once") \
                and s.text(i + 3) == "(":
            b = s.handler(i + 4)
        elif tok.text == "OnServerInvoke" and s.text(i + 1) == "=":
            b = s.handler(i + 2)
        if b:
            yield i, b


GUARD = re.compile(r"^(?:typeof|type|assert)$|valid|check|sanit|guard|verify", re.I)


def _is_guard(name):
    return bool(GUARD.search(name) or re.match(r"is[A-Z_]", name))


def _uses(s, b, name):
    return [j for j in range(b.body, b.end) if s.text(j) == name and s.is_name(j)
            and s.text(j - 1) not in (".", ":") and not (s.text(j + 1) == "=" and s.text(j - 1) in ("{", ","))]


def remote_without_type_check(s):
    for i, b in _remote_handlers(s):
        guarded = set()
        for j in range(b.body, b.end):
            if s.text(j) == "(" and s.is_name(j - 1) and _is_guard(s.text(j - 1)):
                guarded.update(s.text(k) for k in range(j, s.close(j)))
        missing = [p for p in b.params[1:] if p not in guarded and _uses(s, b, p)]
        if missing:
            yield i, "Client arguments without a visible type check: " + ", ".join(missing) + "."


def client_value_in_arithmetic(s):
    for i, b in _remote_handlers(s):
        for p in b.params[1:]:
            for j in _uses(s, b, p):
                if s.text(j - 1) in ("+=", "-=", "+", "-") and s.text(j + 1) not in (".", ":", "[", "("):
                    yield j, f"Client argument '{p}' is added or subtracted directly."
                    break


SAVE = re.compile(r"save|store|persist|record|SetAsync|UpdateAsync|IncrementAsync", re.I)


def receipt_without_visible_save(s):
    for i, tok in enumerate(s.t):
        b, done = None, "PurchaseGranted"
        if tok.text == "ProcessReceipt" and s.text(i + 1) == "=":
            b = s.handler(i + 2)
        elif tok.text == "BindReceiptHandler" and s.text(i + 1) == "(":
            done = "Processed"       # Enum.ReceiptDecision.Processed
            for j in range(i + 2, s.close(i + 1)):
                b = s.handler(j)
                if b:
                    break
        if not b:
            continue
        body = range(b.body, b.end)
        if any(s.text(j) == done for j in body) and not any(
                s.is_name(j) and SAVE.search(s.text(j)) for j in body):
            yield i, f"{done} is returned with no visible save in the handler."


def loop_without_yield(s):
    for b in s.blocks:
        if b.kind == "while":
            endless = [s.text(j) for j in range(b.head + 1, b.body - 1)] == ["true"]
        elif b.kind == "repeat":
            endless = s.text(b.end + 1) == "false" and s.text(b.end + 2) not in ("or", "==", "~=")
        else:
            continue
        if not endless:
            continue
        nested = [f for f in s.blocks if f.kind == "function" and b.body <= f.head < b.end]
        own = [j for j in range(b.body, b.end) if not any(f.body <= j < f.end for f in nested)]
        exits = any(s.is_name(j) and (s.text(j) in ("break", "return", "error", "yield")
                    or re.search(r"wait|sleep|delay|async$|yield", s.text(j), re.I)) for j in own)
        if not exits:
            yield b.head, "Endless loop with no visible wait, yield or exit."


def connection_in_loop(s):
    for i, tok in enumerate(s.t):
        if tok.text != "Connect" or s.text(i - 1) != ":" or s.text(i + 1) != "(":
            continue
        loop = None
        for b in s.ancestors(i):
            if b.kind == "function":
                break
            if b.kind in ("while", "repeat"):
                loop = b
                break
        if not loop:
            continue
        j = i - 1                # walk back over a.b.c:Method(...) to the expression start
        while j >= 0:
            w = s.text(j)
            if w in (")", "]"):
                depth = 0
                while j >= 0:
                    depth += (s.text(j) in (")", "]")) - (s.text(j) in ("(", "["))
                    if depth == 0:
                        break
                    j -= 1
                j -= 1
            elif w in (".", ":"):
                j -= 1
            elif s.is_name(j) and s.text(j + 1) in (".", ":", "(", "["):
                if s.text(j - 1) not in (".", ":"):
                    j -= 1
                    break
                j -= 1
            else:
                break
        if s.text(j) not in ("=", "(", ",", "{", "return"):
            yield i, "Connection created inside a loop and not stored."


def loadstring_call(s):
    for i, tok in enumerate(s.t):
        if tok.text == "loadstring" and s.text(i + 1) == "(" and s.text(i - 1) not in (".", ":", "function"):
            yield i, "loadstring is called."


def require_by_id(s):
    for i, tok in enumerate(s.t):
        if tok.text == "require" and s.text(i + 1) == "(" and i + 3 < len(s.t) \
                and s.t[i + 2].kind == "num" and s.text(i + 3) == ")":
            yield i, "A module is required by numeric asset ID."


def invoke_client(s):
    for i, tok in enumerate(s.t):
        if tok.text == "InvokeClient" and s.text(i - 1) == ":" and s.text(i + 1) == "(":
            yield i, "The server waits for a client reply."


CHECKS = {
    "RGI001": legacy_scheduler, "RGI002": datastore_without_pcall, "RGI003": remote_without_type_check,
    "RGI004": client_value_in_arithmetic, "RGI005": receipt_without_visible_save, "RGI006": loop_without_yield,
    "RGI007": connection_in_loop, "RGI008": loadstring_call, "RGI009": require_by_id, "RGI010": invoke_client,
}


def scan_text(text, path="<memory>", rules=None):
    """Return (findings, structure_uncertain) for one source text."""
    s = Source(text.lstrip("\ufeff").replace("\r\n", "\n"))
    out, seen = [], {}
    for ident in sorted(rules or CHECKS):
        rule = RULES[ident]
        for index, message in CHECKS[ident](s):
            line = s.t[index].line
            if ident in s.ignores.get(line, ()) or ident in s.ignores.get(line - 1, ()):
                continue
            source = s.lines[line - 1].strip() if line <= len(s.lines) else ""
            key = (ident, source)
            seen[key] = seen.get(key, 0) + 1
            digest = hashlib.sha256("\0".join((ident, path, source, str(seen[key]))).encode()).hexdigest()[:12]
            out.append(dict(rule=ident, name=rule.name, domain=rule.domain, severity=rule.severity,
                            confidence=rule.confidence, path=path, line=line, message=message,
                            why=rule.why, fix=rule.fix, fingerprint=digest))
    return out, s.uncertain


def find_files(target):
    target = Path(target)
    if target.is_file():
        if target.suffix not in SUFFIXES:
            raise ValueError("Expected a .lua or .luau file, or a folder")
        return target.parent, [target]
    if not target.is_dir():
        raise ValueError(f"Path not found: {target}")
    files = []
    for folder, dirs, names in os.walk(target):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        files += [Path(folder) / n for n in sorted(names) if n.endswith(SUFFIXES)]
    return target, [f for f in files if not f.is_symlink()]


def scan(target, rules=None, min_confidence="low"):
    root, files = find_files(target)
    findings, skipped, uncertain = [], [], []
    for f in files:
        rel = f.relative_to(root).as_posix()
        try:
            if f.stat().st_size > MAX_BYTES:
                skipped.append(dict(path=rel, reason="larger than 2 MB"))
                continue
            found, unsure = scan_text(f.read_text(encoding="utf-8", errors="replace"), rel, rules)
        except OSError as e:
            skipped.append(dict(path=rel, reason=e.strerror or "unreadable"))
            continue
        findings += found
        if unsure:
            uncertain.append(rel)
    floor = CONFIDENCES.index(min_confidence)
    findings = [f for f in findings if CONFIDENCES.index(f["confidence"]) >= floor]
    findings.sort(key=lambda f: (f["severity"], f["path"], f["line"], f["rule"]))
    return dict(schema_version=SCHEMA, files_scanned=len(files) - len(skipped), skipped=skipped,
                structure_uncertain=uncertain, counts={s: sum(f["severity"] == s for f in findings) for s in SEVERITIES},
                findings=findings, caveat=CAVEAT)


def record(run, result):
    """Add new results to an inspector.py run as static evidence. Returns (added, already_known)."""
    import inspector
    known = " ".join(str(f.get("evidence", "")) for f in inspector.load(run)["findings"])
    added = 0
    for f in result["findings"]:
        if f"fp:{f['fingerprint']}" in known:
            continue
        inspector.add(run, f["domain"], f["severity"], f"{f['rule']} {f['name']}", f"{f['path']}:{f['line']}",
                      f["fix"], f"Suspected: {f['message']} {f['why']}",
                      f"Run scan.py on the same source with --rule {f['rule']}, then review the line.",
                      "static", f"scan.py {f['rule']} ({f['confidence']} confidence) fp:{f['fingerprint']}", f["fix"])
        added += 1
    return added, len(result["findings"]) - added


def render(result):
    out = []
    for f in result["findings"]:
        out += [f"{f['severity']}  {f['path']}:{f['line']}  {f['rule']} {f['name']}  ({f['confidence']} confidence)",
                f"    {f['message']}", f"    Fix: {f['fix']}", ""]
    counts = ", ".join(f"{k}: {v}" for k, v in result["counts"].items())
    out.append(f"{len(result['findings'])} suspicion(s) in {result['files_scanned']} file(s). {counts}")
    out += [f"Skipped: {x['path']} ({x['reason']})" for x in result["skipped"]]
    out += [f"Structure not fully understood, results may be incomplete: {x}" for x in result["structure_uncertain"]]
    if not result["files_scanned"]:
        out.append("No Luau source was scanned. Export scripts as .lua/.luau files or use a Rojo project.")
    out.append(result["caveat"])
    return "\n".join(out)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("path", nargs="?", help="Folder or .lua/.luau file; it is only read")
    p.add_argument("--rule", action="append", choices=sorted(RULES), help="Run only this rule; repeatable")
    p.add_argument("--min-confidence", choices=CONFIDENCES, default="low")
    p.add_argument("--json", action="store_true", help="Print JSON")
    p.add_argument("--run", help="Also add results to this existing inspector.py run")
    p.add_argument("--fail-on", choices=SEVERITIES, help="Exit 1 if a result has this severity or worse")
    p.add_argument("--list-rules", action="store_true")
    a = p.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    if a.list_rules:
        for r in RULES.values():
            print(f"{r.id}  {r.severity}  {r.confidence:<6}  {r.name}: {r.why}")
        return 0
    if not a.path:
        p.error("a path is required")
    try:
        result = scan(a.path, a.rule, a.min_confidence)
        print(json.dumps(result, indent=2) if a.json else render(result))
        if a.run:
            added, known = record(a.run, result)
            print(f"Ledger: {added} added, {known} already recorded", file=sys.stderr)
    except (OSError, ValueError, KeyError) as e:
        p.exit(2, f"Error: {e}\n")
    if a.fail_on:
        return int(any(f["severity"] <= a.fail_on for f in result["findings"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
