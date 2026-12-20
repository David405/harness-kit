#!/usr/bin/env python3
"""harness_trace.py — traceability and containment for v2.7 contracts.

Called by verify-harness.sh. Kept in Python because it parses Markdown tables,
which in shell would need here-documents inside $( ), and bash 3.2 (macOS sh)
misparses those (finding F7).

  harness_trace.py is-v27  <contract>                 exit 0 if the contract has a criteria block
  harness_trace.py trace   <contract> <erd_dir>       check 14: requirement -> slice -> criteria
  harness_trace.py contain <contract> <base> <state>  check 7 for v2.7 contracts

Output: one result line ("PASS <msg>", "FAIL <msg>" or "SKIP <msg>"); exit 0 / 1 / 3.
"""
import fnmatch
import os
import re
import subprocess
import sys

EXEMPT_PROFILES = {"hotfix", "ops-docs", "audit", "code-audit", "solidity-audit"}
ID_RE = re.compile(r"^[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-?\d+[a-z]?$")
CRITERIA_RE = re.compile(
    r"^(AC-\d+[a-z]?)\s*\|\s*slice:\s*(\S+)\s*\|\s*traces:\s*([^|]*)\|\s*observable:\s*\S.*$"
)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def criteria_lines(text):
    m = re.search(r"^```criteria\s*\n(.*?)^```", text, re.M | re.S)
    if not m:
        return None
    return [l.strip() for l in m.group(1).splitlines() if l.strip()]


def section(text, heading_re):
    """Lines under the first heading matching heading_re, up to the next heading of any level."""
    out, inside = [], False
    for line in text.splitlines():
        if re.match(r"^#{1,6}\s+", line):
            if inside:
                break
            if re.match(heading_re, line, re.I):
                inside = True
            continue
        if inside:
            out.append(line)
    return out


def table_rows(lines):
    rows = []
    for line in lines:
        s = line.strip()
        if not s.startswith("|") or re.match(r"^\|[\s:|-]+\|$", s):
            continue
        rows.append([c.strip() for c in s.strip("|").split("|")])
    return rows


def first_token(cell):
    cell = re.sub(r"[*`]", "", cell).strip()
    return cell.split()[0] if cell else ""


def defined_ids(text):
    ids = set()
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("|"):
            tok = first_token(s.strip("|").split("|")[0])
            if ID_RE.match(tok):
                ids.add(tok)
        m = re.match(r"^-\s+\*\*([A-Z][A-Za-z0-9-]*\d+[a-z]?)\*\*", s)
        if m:
            ids.add(m.group(1))
    return ids


def profile(text):
    m = re.search(r"^-\s*\[x\]\s*`([a-z-]+)`", text, re.M | re.I)
    return m.group(1).lower() if m else ""


def result(kind, msg):
    print(f"{kind} {msg}")
    sys.exit({"PASS": 0, "FAIL": 1, "SKIP": 3}[kind])


def cmd_trace(contract, erd_dir):
    text = read(contract)
    lines = criteria_lines(text)
    if lines is None:
        result("SKIP", "traceability (pre-2.7 contract: no criteria block)")
    if not lines:
        result("FAIL", "traceability: criteria block is empty")
    problems, erds = [], {}
    exempt = profile(text) in EXEMPT_PROFILES
    for line in lines:
        m = CRITERIA_RE.match(line)
        if not m:
            problems.append(f"malformed criteria line: {line[:60]}")
            continue
        ac, slice_ref, traces = m.group(1), m.group(2), [t.strip() for t in m.group(3).split(",") if t.strip()]
        if slice_ref == "none":
            if not exempt:
                problems.append(f"{ac} has slice: none under build profile '{profile(text) or 'unknown'}' (D10)")
            continue
        if "#" not in slice_ref:
            problems.append(f"{ac}: slice must be <ERD-ID>#<slice>, got {slice_ref}")
            continue
        erd_id, slice_id = slice_ref.split("#", 1)
        path = os.path.join(erd_dir, erd_id + ".md")
        if erd_id not in erds:
            erds[erd_id] = read(path) if os.path.isfile(path) else None
        erd = erds[erd_id]
        if erd is None:
            problems.append(f"{ac}: no ERD {erd_id} at {path}")
            continue
        slices = {first_token(r[0]) for r in table_rows(section(erd, r"^#{2,3}\s+Implementation plan")) if r}
        if slice_id not in slices:
            problems.append(f"{ac}: slice {slice_id} is not in {erd_id}'s slices table")
        known = defined_ids(erd)
        for t in traces:
            if t not in known:
                problems.append(f"{ac}: traces {t}, which {erd_id} does not define")
    for erd_id, erd in erds.items():
        if erd is None:
            continue
        if re.search(r"^\s*BLOCKED: missing input", erd, re.M):
            problems.append(f"{erd_id} is BLOCKED: missing input (resolve it before contracting)")
        reqs = [first_token(r[0]) for r in table_rows(section(erd, r"^#{2,3}\s+Intake")) if r]
        reqs = [r for r in reqs if re.match(r"^R-\d+$", r)]
        ac_rows = [" | ".join(r) for r in table_rows(section(erd, r"^#{2,3}\s+Acceptance Criteria"))]
        for r in reqs:
            if not any(re.search(r"\b%s\b" % re.escape(r), row) for row in ac_rows):
                problems.append(f"{erd_id}: requirement {r} is traced by no acceptance criterion")
    if problems:
        result("FAIL", "traceability: " + "; ".join(problems))
    result("PASS", f"traceability ({len(lines)} criteria, {len(erds)} ERD(s))")


def declared_paths(text):
    """Paths named in Impact map first cells and anywhere in Amendments rows."""
    impact, amended = set(), set()
    for r in table_rows(section(text, r"^#{2,3}\s+Impact map")):
        m = re.search(r"`([^`]+)`", r[0]) if r else None
        if m:
            impact.add(m.group(1).strip())
    for r in table_rows(section(text, r"^#{2,3}\s+Amendments")):
        for cell in r:
            for p in re.findall(r"`([^`]+)`", cell):
                amended.add(p.strip())
    return impact, amended


def matches(path, patterns):
    return any(path == p or ("*" in p and fnmatch.fnmatchcase(path, p)) for p in patterns)


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True)


def cmd_contain(contract, base, state_dir):
    text = read(contract)
    impact, amended = declared_paths(text)
    cid = os.path.splitext(os.path.basename(contract))[0]
    bookkeeping = {
        os.path.normpath(contract),
        os.path.normpath(os.path.join(state_dir, "STATE.md")),
        os.path.normpath(os.path.join(state_dir, "evidence", cid + ".md")),
        os.path.normpath(os.path.join(state_dir, "reviews", cid + ".md")),
        # the shared findings ledger: appended by reviews and the daily review, append-only (check 25)
        os.path.normpath(os.path.join(state_dir, "reviews", "findings.events.jsonl")),
    }
    changed = [l for l in git("diff", "--name-only", f"{base}...HEAD").stdout.splitlines() if l]
    undeclared = [f for f in changed if os.path.normpath(f) not in bookkeeping and not matches(f, impact | amended)]
    problems = []
    if undeclared:
        problems.append("changed but not declared in the contract: " + " ".join(undeclared))
    old = git("show", f"{base}:{contract}")
    if old.returncode == 0:
        old_impact, _ = declared_paths(old.stdout)
        grew = sorted(p for p in impact - old_impact if not matches(p, amended))
        if grew:
            problems.append("impact map grew without an amendment: " + " ".join(grew))
    if problems:
        result("FAIL", "; ".join(problems))
    result("PASS", "diff is contained by the contract impact map")


def main(argv):
    if len(argv) >= 2 and argv[0] == "is-v27":
        sys.exit(0 if criteria_lines(read(argv[1])) is not None else 1)
    if len(argv) == 3 and argv[0] == "trace":
        cmd_trace(argv[1], argv[2])
    if len(argv) == 4 and argv[0] == "contain":
        cmd_contain(argv[1], argv[2], argv[3])
    print(__doc__, file=sys.stderr)
    sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
