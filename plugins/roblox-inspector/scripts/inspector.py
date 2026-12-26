#!/usr/bin/env python3
"""Local evidence ledger; no Roblox/network access. Python 3.10+."""
import argparse
import csv
import datetime as dt
import html
import json
import os
from pathlib import Path
import tempfile

PROOF = ("unknown", "static", "simulation", "studio", "device", "private", "production")
STATUSES = ("open", "fixed-unverified", "verified", "deferred", "blocked")
SEVERITIES = ("P0", "P1", "P2", "P3")
RESULTS = ("not-run", "pass", "fail", "blocked", "not-applicable")
MODES = ("quick", "deep", "extreme", "emergency", "fix", "verify", "pre-launch", "resume")
DOMAINS = ("code", "analytics", "economy", "ui", "game-design", "cinematic", "visual", "audio", "performance", "data", "monetization", "multiplayer", "tutorial", "testing", "pre-launch")
SCHEMA = 1

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

def atomic_text(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".inspector-", dir=path.parent, text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fp:
            fp.write(data)
            fp.flush()
            os.fsync(fp.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def save(root, data):
    data["updated_at"] = now()
    atomic_text(Path(root) / "run.json", json.dumps(data, ensure_ascii=False, indent=2) + "\n")

def load(root):
    path = Path(root) / "run.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    if d.get("schema_version") != SCHEMA or not all(k in d for k in ("project", "build", "findings", "checks", "checkpoint")):
        raise ValueError("Unsupported or incomplete run state")
    return d

def require(*values):
    if any(not isinstance(x, str) or not x.strip() for x in values):
        raise ValueError("Required text must not be blank")

def init(root, project, build, mode):
    require(project, build)
    root = Path(root)
    if mode not in MODES:
        raise ValueError("Unknown mode")
    if (root / "run.json").exists():
        raise ValueError("Run exists; use checkpoint/report or another directory")
    root.mkdir(parents=True, exist_ok=True)
    (root / "evidence").mkdir(exist_ok=True)
    d = {"schema_version": SCHEMA, "project": project, "build": build, "mode": mode, "created_at": now(),
         "findings": [], "checks": [], "checkpoint": {"next": "Inventory scope; confirm isolation and approvals", "notes": ""}}
    save(root, d)
    return d

def add(root, domain, severity, title, location, expected, observed, reproduction, proof="unknown", evidence="", recommendation="", approval=""):
    require(title, location, expected, observed, reproduction)
    if domain not in DOMAINS or severity not in SEVERITIES or proof not in PROOF:
        raise ValueError("Invalid domain, severity or proof")
    if proof != "unknown":
        require(evidence)
    d = load(root)
    ids = [int(x["id"][2:]) for x in d["findings"]]
    ident = f"F-{max(ids, default=0)+1:04d}"
    item = dict(id=ident, domain=domain, severity=severity, title=title, location=location,
                expected=expected, observed=observed, reproduction=reproduction, proof=proof,
                evidence=evidence, recommendation=recommendation, approval=approval, status="open",
                build=d["build"], created_at=now(), history=[])
    d["findings"].append(item)
    save(root, d)
    return ident

def set_status(root, ident, status, note, proof="unknown", evidence="", retest="", build=""):
    require(note)
    if status not in STATUSES or proof not in PROOF:
        raise ValueError("Invalid status or proof")
    d = load(root)
    f = next((x for x in d["findings"] if x["id"] == ident), None)
    if f is None:
        raise ValueError(f"Unknown finding: {ident}")
    if status == "verified":
        require(evidence, retest, build)
        if proof in ("unknown", "static", "production"):
            raise ValueError("Verified fix needs a passing simulated or executed retest, not only inspection/production analytics")
        if build != d["build"]:
            raise ValueError("Retest build does not match target run")
    if proof != "unknown":
        require(evidence)
    f["history"].append(dict(status=status, time=now(), note=note, proof=proof, evidence=evidence, retest=retest, build=build or d["build"]))
    f["status"] = status
    save(root, d)

def check(root, ident, domain, result, required, title, proof="unknown", evidence="", note="", build=""):
    require(ident, title)
    if domain not in DOMAINS or proof not in PROOF or result not in RESULTS:
        raise ValueError("Invalid check fields")
    d = load(root)
    if result in ("pass", "fail"):
        require(evidence, build)
        if proof == "unknown":
            raise ValueError("Executed result needs a proof level")
        if build != d["build"]:
            raise ValueError("Check build does not match target")
    if result in ("blocked", "not-applicable"):
        require(note)
    row = dict(id=ident, domain=domain, title=title, result=result, required=required,
               proof=proof, evidence=evidence, note=note, build=build or d["build"], updated_at=now())
    existing = next((x for x in d["checks"] if x["id"] == ident), None)
    if existing is not None:
        if existing["domain"] != domain or existing["title"] != title or existing["required"] != required:
            raise ValueError("Check identity or required gate changed; create another check with a new ID")
        history = existing.get("history", []) + [{k:v for k,v in existing.items() if k != "history"}]
        row["history"] = history
        d["checks"][d["checks"].index(existing)] = row
    else:
        d["checks"].append(row)
    save(root, d)

def checkpoint(root, next_action, notes):
    require(next_action)
    d = load(root)
    d["checkpoint"] = {"next":next_action, "notes":notes, "timestamp":now()}
    save(root, d)

def summarize(d):
    counts = {s:sum(f["status"] == s for f in d["findings"]) for s in STATUSES}
    check_counts = {r:sum(c["result"] == r for c in d["checks"]) for r in RESULTS}
    blockers = [f["id"] for f in d["findings"] if f["severity"]=="P0" and f["status"]!="verified"]
    # This is only a gate for recorded checks, not a release certification.
    required = [c for c in d["checks"] if c["required"]]
    unmet = [c["id"] for c in required if c["result"] not in ("pass","not-applicable")]
    verdict = "NOT READY" if blockers or unmet or not required else "REVIEW REQUIRED"
    return dict(findings=counts, checks=check_counts, p0_blockers=blockers, required_unmet=unmet, verdict=verdict,
                required_planned=len(required), required_pass=sum(c["result"]=="pass" for c in required),
                caveat="Recorded gates only; verify coverage, proof relevance and owner approval. No automatic release.")

def csvsafe(v):
    if isinstance(v, (list, dict)):
        v = json.dumps(v, ensure_ascii=False)
    s = str(v)
    # Avoid spreadsheet formula injection from imported source/log text.
    return "'" + s if s.lstrip().startswith(("=", "+", "-", "@")) or s.startswith(("\t","\r")) else s

def csv_report(root, name, rows, columns):
    import io
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=columns, extrasaction="ignore")
    writer.writeheader()
    for r in rows:
        writer.writerow({k:csvsafe(r.get(k, "")) for k in columns})
    atomic_text(Path(root) / name, buf.getvalue())

def md(s):
    return str(s).replace("\\","\\\\").replace("|","\\|").replace("\n"," ").replace("<","&lt;").replace(">","&gt;")

def report(root):
    root = Path(root)
    d = load(root)
    s = summarize(d)
    fcols = ["id","domain","severity","title","status","build","proof","location","expected","observed","reproduction","evidence","recommendation","approval","history"]
    ccols = ["id","domain","title","required","result","proof","build","evidence","note","updated_at","history"]
    csv_report(root, "findings.csv", d["findings"], fcols)
    csv_report(root, "checks.csv", d["checks"], ccols)
    lines = [f"# Audit: {md(d['project'])}",f"Build: {md(d['build'])}  ", f"Mode: {d['mode']}  ",f"Updated: {d['updated_at']}", "",
             f"## {s['verdict']}", s["caveat"], "", "### Finding counts"]
    lines += [f"- {k}: {v}" for k,v in s["findings"].items()]
    lines += ["", "### Check counts"] + [f"- {k}: {v}" for k,v in s["checks"].items()]
    lines += ["", f"Required recorded checks: {s['required_pass']} passed of {s['required_planned']} planned.",
              f"Open P0: {', '.join(s['p0_blockers']) or 'none recorded'}",
              f"Unmet required checks: {', '.join(s['required_unmet']) or 'none recorded'}",
              "", "## Findings", "| ID | Severity | Domain | Title | Status | Original proof |", "|---|---|---|---|---|---|"]
    lines += ["| "+" | ".join(md(f[k]) for k in ("id","severity","domain","title","status","proof"))+" |" for f in d["findings"]]
    lines += ["", "## Check coverage", "| ID | Domain | Title | Result | Proof |", "|---|---|---|---|---|"]
    lines += ["| "+" | ".join(md(c[k]) for k in ("id","domain","title","result","proof"))+" |" for c in d["checks"]]
    lines += ["", "## Next action", md(d["checkpoint"]["next"]), md(d["checkpoint"]["notes"]),
              "", "Full details: findings.csv and checks.csv. Missing tests are not proof of success.", ""]
    atomic_text(root/"report.md", "\n".join(lines))
    esc = lambda x: html.escape(str(x), quote=True)
    rows = "".join("<tr>"+"".join("<td>"+esc(f[k])+"</td>" for k in ("id","severity","domain","title","status","proof"))+"</tr>" for f in d["findings"])
    checks = "".join("<tr>"+"".join("<td>"+esc(c[k])+"</td>" for k in ("id","domain","title","result","proof"))+"</tr>" for c in d["checks"])
    cards = "".join(f'<div class="tile"><span>{esc(k)}</span><strong>{v}</strong></div>' for k,v in s["findings"].items())
    dashboard = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(d["project"])} – Game Inspector</title>
<style>body{{margin:0;background:#111827;color:#f1f5f9;font:15px system-ui}}main{{max-width:1100px;margin:auto;padding:32px 18px}}h1{{font-size:clamp(24px,5vw,42px);margin-bottom:4px}}.muted{{color:#a6b0c2}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(125px,1fr));gap:10px}}.tile,section{{background:#1e293b;border:1px solid #334155;border-radius:12px;padding:14px}}.tile strong{{display:block;font-size:30px}}.tile span{{color:#a6b0c2}}section{{margin-top:20px;overflow:auto}}table{{border-collapse:collapse;width:100%;text-align:left}}td,th{{padding:10px;border-bottom:1px solid #334155;vertical-align:top}}th{{color:#93c5fd}}.state{{color:#fbbf24;font-weight:bold}}</style>
<main><p class="muted">ROBLOX GAME INSPECTOR / AUDIT REGISTER</p><h1>{esc(d["project"])}</h1><p class="muted">Build {esc(d["build"])} · {esc(d["mode"])} · {esc(d["updated_at"])}</p><p class="state">{esc(s["verdict"])}</p><p>{esc(s["caveat"])}</p><div class="grid">{cards}</div><section><h2>Findings</h2><table><thead><tr><th>ID</th><th>Severity</th><th>Domain</th><th>Title</th><th>Status</th><th>Original proof</th></tr></thead><tbody>{rows}</tbody></table></section>
<section><h2>Recorded checks</h2><p>{s["required_pass"]} passed / {s["required_planned"]} required recorded</p><table><thead><tr><th>ID</th><th>Domain</th><th>Title</th><th>Result</th><th>Proof</th></tr></thead><tbody>{checks}</tbody></table></section><section><h2>Next action</h2><p>{esc(d["checkpoint"]["next"])}</p><p class="muted">{esc(d["checkpoint"]["notes"])}</p></section><p class="muted">Missing evidence is not success. See the accompanying CSV files for detail.</p></main></html>'''
    atomic_text(root/"dashboard.html", dashboard)
    return s

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, help="Local audit directory; never a production data store")
    subs = parser.add_subparsers(dest="command", required=True)
    a = subs.add_parser("init")
    a.add_argument("--project", required=True); a.add_argument("--build", required=True); a.add_argument("--mode", choices=MODES, default="deep")
    a = subs.add_parser("add")
    a.add_argument("--domain", choices=DOMAINS, required=True); a.add_argument("--severity", choices=SEVERITIES, required=True)
    for k in ("title","location","expected","observed","reproduction"):
        a.add_argument("--"+k, required=True)
    a.add_argument("--proof", choices=PROOF, default="unknown")
    for k in ("evidence","recommendation","approval"):
        a.add_argument("--"+k, default="")
    a = subs.add_parser("status")
    a.add_argument("id"); a.add_argument("status", choices=STATUSES); a.add_argument("--note", required=True)
    a.add_argument("--proof", choices=PROOF, default="unknown")
    for k in ("evidence","retest","build"):
        a.add_argument("--"+k, default="")
    a = subs.add_parser("check")
    a.add_argument("id"); a.add_argument("--domain", choices=DOMAINS, required=True)
    a.add_argument("--result", choices=RESULTS, required=True)
    a.add_argument("--title", required=True); a.add_argument("--required", action="store_true")
    a.add_argument("--proof", choices=PROOF, default="unknown")
    for k in ("evidence","note","build"):
        a.add_argument("--"+k, default="")
    a = subs.add_parser("checkpoint"); a.add_argument("--next", required=True); a.add_argument("--notes", default="")
    subs.add_parser("summary"); subs.add_parser("report")
    a = parser.parse_args()
    try:
        root = a.run
        if a.command == "init": init(root,a.project,a.build,a.mode); print("Run created")
        elif a.command == "add": print(add(root,a.domain,a.severity,a.title,a.location,a.expected,a.observed,a.reproduction,a.proof,a.evidence,a.recommendation,a.approval))
        elif a.command == "status": set_status(root,a.id,a.status,a.note,a.proof,a.evidence,a.retest,a.build); print("Status updated")
        elif a.command == "check": check(root,a.id,a.domain,a.result,a.required,a.title,a.proof,a.evidence,a.note,a.build); print("Check recorded")
        elif a.command == "checkpoint": checkpoint(root,a.next,a.notes); print("Checkpoint saved")
        elif a.command == "summary": print(json.dumps(summarize(load(root)),indent=2))
        elif a.command == "report": print(json.dumps(report(root),indent=2))
    except (OSError,ValueError,KeyError,TypeError) as e:
        parser.exit(2, f"Error: {e}\n")

if __name__ == "__main__":
    main()
