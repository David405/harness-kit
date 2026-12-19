#!/usr/bin/env python3
"""harness_deliverables.py — deliverables are checked, findings are honest (ERD-KIT-027 slice 3b).

  harness_deliverables.py deliverables <contract> <state>   check 18: manifest files, sections, agent log, export scan
  harness_deliverables.py findings     <contract> <state>   check 22: the findings register

Output: "PASS|FAIL|SKIP|HUMAN <msg>" lines for the gate. HUMAN lines are human-only steps:
shown, never PASS, never blocking (CON-7, D4).
"""
import os
import re
import sys

sys.dont_write_bytecode = True  # no __pycache__ in the consumer's repo (finding F9)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness_trace import criteria_lines, profile, read, section  # noqa: E402
from harness_evidence import split_row, status_of  # noqa: E402
from harness_proof import proof_rows  # noqa: E402

TEMPLATES = {
    "@threat-model": ["Assets", "Actors", "Trust boundaries", "Entry points", "Threats", "Residual risk", "Out of scope"],
    "@findings": ["Findings", "Checked, nothing found"],
    "@agent-log": ["Steps"],
}
AUDIT_PROFILES = {"code-audit", "solidity-audit", "audit"}
STATUSES = {"confirmed", "suspected", "rejected"}
OUTCOMES = {"fixed", "not fixed", "accepted risk"}
# Patterns only; a hit fails and names the line, never the match (CON-8: the export is data).
SECRETS = [
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{30,}\b")),
    ("Slack token", re.compile(r"\bxox[abpr]-[A-Za-z0-9-]{10,}\b")),
    ("API key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("bearer token", re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{30,}")),
]


def out(kind, msg):
    print(f"{kind} {msg}")


def fid_of(contract):
    return os.path.splitext(os.path.basename(contract))[0]


def manifest(text):
    m = re.search(r"^```deliverables\s*\n(.*?)^```", text, re.M | re.S)
    if not m:
        return None
    items = []
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        parts = [p.strip() for p in line.split("|")]
        item = {"id": parts[0]}
        for p in parts[1:]:
            k, _, v = p.partition(":")
            item[k.strip()] = v.strip()
        secs = []
        for s in item.get("sections", "").split(","):
            s = s.strip()
            secs += TEMPLATES.get(s, [s] if s else [])
        item["sections"] = secs
        items.append(item)
    return items


def headings(path):
    return [m.group(1).strip().lower() for m in re.finditer(r"^#{1,6}\s+(.+?)\s*#*\s*$", read(path), re.M)]


def table(path, heading):
    lines = [l for l in section(read(path), heading) if l.strip().startswith("|")]
    lines = [l for l in lines if not re.match(r"^\|[\s:|-]+\|$", l.strip())]
    if not lines:
        return [], []
    return [c.lower() for c in split_row(lines[0])], [split_row(l) for l in lines[1:]]


def prereq(contract, labels):
    """Return True if the checks should run; print the SKIP lines otherwise."""
    if criteria_lines(read(contract)) is None:
        for l in labels:
            out("SKIP", f"{l} (pre-2.7 contract: no criteria block)")
        return False
    fid = fid_of(contract)
    st = status_of(fid)
    if st in (None, "FAIL"):
        why = "is not in the ledger" if st is None else "is FAIL: work in progress"
        for l in labels:
            out("SKIP", f"{l} ({fid} {why})")
        return False
    return True


def register_path(items, state, fid):
    for it in items or []:
        if "Findings" in it["sections"] and it.get("file"):
            return it["file"]
    return os.path.join(state, "findings", fid + ".md")


def findings_required(text, items):
    return any("Findings" in it["sections"] for it in items or []) or profile(text) in AUDIT_PROFILES


def cmd_deliverables(contract, state):
    text = read(contract)
    if criteria_lines(text) is None:
        prereq(contract, ["deliverables", "findings"])
        return
    items = manifest(text)
    if items is None:
        return
    if not prereq(contract, ["deliverables"]):
        return
    problems, files, sections, humans, exports = [], 0, 0, [], 0
    for it in items:
        if "human" in it:
            humans.append(it)
            continue
        f = it.get("file", "")
        if not f:
            problems.append(f"{it['id']} names no file or human step")
            continue
        if not os.path.isfile(f):
            problems.append(f"{it['id']} {f} is missing")
            continue
        files += 1
        have = headings(f)
        for s in it["sections"]:
            sections += 1
            if not any(h.startswith(s.lower()) for h in have):
                problems.append(f"{it['id']} {f} has no section '{s}'")
        if "Steps" in it["sections"] and "steps" in have:
            head, rows = table(f, r"^#{1,6}\s+Steps\b")
            vi = head.index("verified by") if "verified by" in head else None
            if not rows:
                problems.append(f"{it['id']} {f} has no steps (one row per step: agent, output, how it was verified)")
            for r in rows:
                if vi is None or len(r) <= vi or not r[vi].strip():
                    problems.append(f"{it['id']} {f} step {r[0]} has no 'Verified by'")
        exp = it.get("export")
        if exp:
            if not os.path.isfile(exp):
                problems.append(f"{it['id']} export {exp} is missing")
            else:
                exports += 1
                for n, line in enumerate(read(exp).splitlines(), 1):
                    for name, pat in SECRETS:
                        if pat.search(line):
                            problems.append(f"{it['id']} {exp}:{n} looks like a secret ({name}): redact it")
                            break
    ev = os.path.join(state, "evidence", fid_of(contract) + ".md")
    human_ids = {h["id"] for h in humans}
    if human_ids and os.path.isfile(ev):
        for line in read(ev).splitlines():
            if not line.strip().startswith("|"):
                continue
            cells = split_row(line)
            if cells and re.sub(r"[*`]", "", cells[0]).strip() in human_ids and \
                    any(c.strip().lower() in ("pass", "done") for c in cells[1:]):
                problems.append(f"{cells[0].strip()} is a human step: only a human marks it done")
    for h in humans:
        out("HUMAN", f"{h['id']}: {h['human']}")
    if problems:
        out("FAIL", "deliverables: " + "; ".join(problems))
        return
    parts = [f"{files} file{'s' if files != 1 else ''}", f"{sections} section{'s' if sections != 1 else ''}"]
    tail = []
    if humans:
        tail.append(f"{len(humans)} HUMAN")
    if exports:
        tail.append(f"{exports} export scanned")
    out("PASS", f"deliverables ({', '.join(parts)}{'; ' + '; '.join(tail) if tail else ''})")


def cmd_findings(contract, state):
    text = read(contract)
    if criteria_lines(text) is None:
        return  # reported once, by `deliverables`
    items = manifest(text)
    if not findings_required(text, items):
        return
    if not prereq(contract, ["findings"]):
        return
    path = register_path(items, state, fid_of(contract))
    if not os.path.isfile(path):
        out("FAIL", f"findings: no register at {path} (template: skills/sprint-contract/templates/FINDINGS.md)")
        return
    head, rows = table(path, r"^#{1,6}\s+Findings\s*$")
    need = ["f", "status", "outcome", "proof", "reason"]
    missing_cols = [c for c in need if c not in head]
    if missing_cols:
        out("FAIL", f"findings: {path} table lacks column(s): {', '.join(missing_cols)}")
        return
    col = {c: head.index(c) for c in need}
    proofs = {r["id"] for r in proof_rows(text) or []}
    problems, counts = [], {"confirmed": 0, "suspected": 0, "rejected": 0}
    for r in rows:
        r = r + [""] * (len(head) - len(r))
        f = re.sub(r"[*`]", "", r[col["f"]]).strip()
        st = r[col["status"]].strip().lower()
        oc = r[col["outcome"]].strip().lower()
        pf = r[col["proof"]].strip().strip("`")
        why = r[col["reason"]].strip()
        if st not in STATUSES:
            problems.append(f"{f}: Status must be confirmed, suspected or rejected")
            continue
        counts[st] += 1
        if st == "confirmed" and not (pf in proofs or (pf and os.path.isfile(pf))):
            problems.append(f"{f} is confirmed but has no proof (a P-n from the proof block, or a PoC file in the repo)")
        if st == "rejected":
            if not why:
                problems.append(f"{f} is rejected without a reason")
            continue
        if oc not in OUTCOMES:
            problems.append(f"{f} has no outcome (fixed, not fixed or accepted risk)")
        elif oc in ("not fixed", "accepted risk") and not why:
            problems.append(f"{f} is {oc} without a reason (state the residual risk)")
    if not re.search(r"^#{1,6}\s+Checked, nothing found", read(path), re.M | re.I):
        problems.append("no 'Checked, nothing found' section (list the areas you checked; it may say none)")
    if problems:
        out("FAIL", "findings: " + "; ".join(problems))
        return
    total = sum(counts.values())
    summary = ", ".join(f"{n} {k}" for k, n in counts.items() if n)
    out("PASS", f"findings ({total}: {summary or 'none'}; every finding has an outcome)")


def passing_findings(contract, state):
    """F-n IDs that are confirmed and fixed in the register (used by check 21)."""
    text = read(contract)
    path = register_path(manifest(text), state, fid_of(contract))
    if not os.path.isfile(path):
        return None
    head, rows = table(path, r"^#{1,6}\s+Findings\s*$")
    if not {"f", "status", "outcome"} <= set(head):
        return set()
    ok = set()
    for r in rows:
        r = r + [""] * (len(head) - len(r))
        if r[head.index("status")].strip().lower() == "confirmed" and r[head.index("outcome")].strip().lower() == "fixed":
            ok.add(re.sub(r"[*`]", "", r[head.index("f")]).strip())
    return ok


def main(argv):
    if len(argv) == 3 and argv[0] == "deliverables":
        cmd_deliverables(argv[1], argv[2]); sys.exit(0)
    if len(argv) == 3 and argv[0] == "findings":
        cmd_findings(argv[1], argv[2]); sys.exit(0)
    print(__doc__, file=sys.stderr)
    sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
