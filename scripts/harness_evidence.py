#!/usr/bin/env python3
"""harness_evidence.py — "done means proven": ledger PASS records and gate checks 15-17.

Called by verify-harness.sh. Python for the same reason as harness_trace.py: Markdown
tables and JSON, kept out of shell (finding F7).

  harness_evidence.py records  <base>                    check 1: PASS entries carry their proof
  harness_evidence.py evidence <contract> <state_dir>    check 15: one passing row per criterion
  harness_evidence.py stale    <contracts_dir> <base>    check 16: merged but never reviewed
  harness_evidence.py size                               check 17: AGENTS.md budget; no PASS in the active ledger
  harness_evidence.py verify   <contract>                --run-verify: run the feature's verify command
  harness_evidence.py red      <contract>                check 8 (v2.7): RED is a recorded run

Output: one or more lines "PASS|FAIL|SKIP|WARN <msg>" for the gate to report. Exit 0, or
2 on a usage error. WARN is a report that --strict turns into a failure.

Thresholds come from the repo, never the kit (ERD-KIT-027 CON-2): a ```budgets block in
AGENTS.md with `stale-days:` and `agents-lines:`. Undeclared means the check skips.
"""
import json
import os
import re
import subprocess
import sys
import time

sys.dont_write_bytecode = True  # no __pycache__ in the consumer's repo (finding F9)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness_trace import criteria_lines, read, section  # noqa: E402

ACTIVE, ARCHIVE = "FEATURES.json", "FEATURES.archive.json"
PRE27 = "pre-2.7"
SHA = re.compile(r"^[0-9a-f]{7,40}$")
SHA40 = re.compile(r"^[0-9a-f]{40}$")
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}(:\d{2})?(\.\d+)?(Z|[+-]\d{2}:?\d{2})?)?$")
RESULTS = {"pass": "Pass", "fail": "Fail", "waived": "Waived"}


def out(kind, msg):
    print(f"{kind} {msg}")


def features(path):
    """List of feature dicts, or None if the file is absent. Raises ValueError if it doesn't parse."""
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    return d.get("features", []) if isinstance(d, dict) else []


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True)


def budgets():
    if not os.path.isfile("AGENTS.md"):
        return {}
    m = re.search(r"^```budgets\s*\n(.*?)^```", read("AGENTS.md"), re.M | re.S)
    found = {}
    for line in (m.group(1).splitlines() if m else []):
        line = line.split("#", 1)[0]
        if ":" in line:
            k, v = (p.strip() for p in line.split(":", 1))
            if v.isdigit():
                found[k] = int(v)
    return found


def split_row(line):
    """Cells of a Markdown table row; a | inside backticks or escaped as \\| stays in its cell."""
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    cells, cur, tick = [], "", False
    i = 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            cur += "|"; i += 2; continue
        if c == "`":
            tick = not tick
        if c == "|" and not tick:
            cells.append(cur.strip()); cur = ""
        else:
            cur += c
        i += 1
    cells.append(cur.strip())
    return cells


# ---- check 1: PASS records ---------------------------------------------------

def cmd_records(base):
    if not os.path.isfile(ARCHIVE):
        out("SKIP", "PASS records (v2.6 ledger: no FEATURES.archive.json)")
        return
    try:
        archived = features(ARCHIVE)
        active = features(ACTIVE) or []
    except ValueError:
        out("FAIL", "PASS records: FEATURES.archive.json does not parse")
        return
    # The marker is frozen to the IDs that had it at base. The PR that first creates the
    # archive is the adoption: its markers are allowed, and visible in that PR's diff.
    at_base, adopting = set(), False
    shown = git("show", f"{base}:{ARCHIVE}")
    if shown.returncode != 0:
        adopting = git("rev-parse", "--verify", "-q", base).returncode == 0
    else:
        try:
            d = json.loads(shown.stdout)
            at_base = {f.get("id") for f in d.get("features", []) if f.get("evidence") == PRE27}
        except ValueError:
            pass
    problems, pre = [], 0
    for f in archived:
        fid = f.get("id", "<no id>")
        if f.get("status") != "PASS":
            problems.append(f"{fid}: the archive holds only PASS entries (status {f.get('status')})")
    for f in archived + [f for f in active if f.get("status") == "PASS"]:
        fid = f.get("id", "<no id>")
        if f.get("status") != "PASS":
            continue
        if f.get("evidence") == PRE27:
            if fid in at_base or adopting:
                pre += 1
            else:
                problems.append(f"{fid}: pre-2.7 marker added since base (only entries that had it at base may keep it)")
            continue
        if not ISO.match(str(f.get("passedAt", ""))):
            problems.append(f"{fid}: passedAt missing or not an ISO date")
        if not SHA40.match(str(f.get("mergeSha", ""))):
            problems.append(f"{fid}: mergeSha missing or not 40 hex")
        ref = str(f.get("reviewRef", ""))
        if not ref:
            problems.append(f"{fid}: reviewRef missing")
        elif not os.path.isfile(ref):
            problems.append(f"{fid}: reviewRef {ref} does not exist")
    if problems:
        out("FAIL", "PASS records: " + "; ".join(problems))
    else:
        note = "; archive created in this change" if adopting else ""
        out("PASS", f"PASS records ({len(archived)} in the archive; {pre} pre-2.7{note})")


# ---- check 15: evidence ------------------------------------------------------

def status_of(fid):
    for path in (ACTIVE, ARCHIVE):
        try:
            for f in features(path) or []:
                if f.get("id") == fid:
                    return f.get("status")
        except ValueError:
            pass
    return None


def cmd_evidence(contract, state_dir):
    crit = criteria_lines(read(contract))
    if crit is None:
        out("SKIP", "evidence (pre-2.7 contract: no criteria block)")
        return
    fid = os.path.splitext(os.path.basename(contract))[0]
    st = status_of(fid)
    if st is None:
        out("SKIP", f"evidence ({fid} is not in the ledger)")
        return
    if st == "FAIL":
        out("SKIP", f"evidence ({fid} is FAIL: work in progress)")
        return
    acs = [l.split("|", 1)[0].strip() for l in crit]
    path = os.path.join(state_dir, "evidence", fid + ".md")
    if not os.path.isfile(path):
        out("FAIL", f"evidence: no evidence file at {path}")
        return
    lines = [l for l in section(read(path), r"^#{2,3}\s+Criteria\s*$") if l.strip().startswith("|")]
    lines = [l for l in lines if not re.match(r"^\|[\s:|-]+\|$", l.strip())]
    if not lines:
        out("FAIL", f"evidence: {path} has no Criteria table")
        return
    head = [c.lower() for c in split_row(lines[0])]
    col = {}
    for name in ("ac", "sha", "utc", "result", "note"):
        if name not in head:
            out("FAIL", f"evidence: Criteria table has no '{name.upper() if name != 'note' else 'Note'}' column")
            return
        col[name] = head.index(name)
    problems, seen = [], {}
    for line in lines[1:]:
        cells = split_row(line)
        cells += [""] * (len(head) - len(cells))
        ac = re.sub(r"[*`]", "", cells[col["ac"]]).strip()
        seen[ac] = seen.get(ac, 0) + 1
        result = RESULTS.get(re.sub(r"[*`]", "", cells[col["result"]]).strip().split(" ")[0].lower())
        note = cells[col["note"]].strip()
        sha = cells[col["sha"]].strip("` ")
        utc = cells[col["utc"]].strip("` ")
        if ac not in acs:
            problems.append(f"row for {ac}, which the contract does not have")
            continue
        if result is None:
            problems.append(f"{ac}: Result must be Pass, Fail or Waived")
        elif result == "Fail":
            problems.append(f"{ac} says Fail")
        elif result == "Waived" and not note:
            problems.append(f"{ac} is Waived without a reason in Note")
        if not SHA.match(sha):
            problems.append(f"{ac}: SHA '{sha}' is not 7-40 hex")
        if not ISO.match(utc):
            problems.append(f"{ac}: UTC '{utc}' is not an ISO date")
    for ac in acs:
        if ac not in seen:
            problems.append(f"no row for {ac}")
        elif seen[ac] > 1:
            problems.append(f"two rows for {ac}")
    if problems:
        out("FAIL", "evidence: " + "; ".join(problems))
    else:
        out("PASS", f"evidence ({len(acs)} criteria, {sum(seen.values())} rows)")


# ---- check 16: stale reviews --------------------------------------------------

def cmd_stale(contracts_dir, base):
    days = budgets().get("stale-days")
    if days is None:
        out("SKIP", "stale review (no stale-days in the AGENTS.md budgets block)")
        return
    try:
        pending = [f["id"] for f in features(ACTIVE) or [] if f.get("status") == "PENDING_REVIEW"]
    except ValueError:
        out("SKIP", "stale review (FEATURES.json does not parse; check 1 reports it)")
        return
    now, stale = time.time(), []
    for fid in pending:
        path = os.path.join(contracts_dir, fid + ".md")
        log = git("log", "--format=%ct", "--diff-filter=A", base, "--", path).stdout.split()
        if not log:
            continue  # not merged yet: an open PR, not a stale review
        merged = int(log[-1])
        age = int((now - merged) // 86400)
        if age > days:
            day = time.strftime("%Y-%m-%d", time.gmtime(merged))
            stale.append(f"{fid} merged {day} ({age} days ago), still PENDING_REVIEW")
    if stale:
        for s in stale:
            out("WARN", f"stale review: {s} (stale-days {days})")
    else:
        out("PASS", f"stale review (no PENDING_REVIEW merged more than {days} days ago)")


# ---- check 17: size -----------------------------------------------------------

def cmd_size():
    lines = []
    limit = budgets().get("agents-lines")
    if limit is None:
        lines.append(("SKIP", "size: AGENTS.md (no agents-lines in the AGENTS.md budgets block)"))
    else:
        n = len(read("AGENTS.md").splitlines()) if os.path.isfile("AGENTS.md") else 0
        if n > limit:
            lines.append(("WARN", f"size: AGENTS.md is {n} lines, budget {limit}"))
        else:
            lines.append(("PASS", f"AGENTS.md {n}/{limit} lines"))
    if not os.path.isfile(ARCHIVE):
        lines.append(("SKIP", "size: active ledger (v2.6 ledger: no FEATURES.archive.json)"))
    else:
        try:
            done = [f.get("id") for f in features(ACTIVE) or [] if f.get("status") == "PASS"]
        except ValueError:
            done = []
        if done:
            lines.append(("WARN", "size: active ledger holds PASS entries (move them to FEATURES.archive.json): " + " ".join(done)))
        else:
            lines.append(("PASS", "active ledger holds no PASS"))
    if all(k == "PASS" for k, _ in lines):
        out("PASS", "size (" + "; ".join(m for _, m in lines) + ")")
        return
    for k, m in lines:
        out(k, m if k != "PASS" else "size: " + m)


# ---- check 8 for v2.7 contracts: RED is a recorded run -------------------------

NO_BEHAVIOUR = ("ops-docs", "code-audit", "product-erd")
DATETIME = re.compile(r"\b\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?(\.\d+)?(Z|[+-]\d{2}:?\d{2})?")
EXIT_NONZERO = re.compile(r"\bexit(?:\s+code)?\b[*:=\s`]*([1-9]\d*)\b|\bexit=([1-9]\d*)\b", re.I)
PLACEHOLDER = re.compile(r"<[^<>\n]{2,}>")


def cmd_red(contract):
    from harness_trace import profile  # noqa: E402
    text = read(contract)
    body = section(text, r"^#{2,4}\s+RED\b")
    if not body and not re.search(r"^#{2,4}\s+RED\b", text, re.M):
        out("FAIL", "RED: no RED section (record the failing run before EXECUTE)")
        return
    joined = "\n".join(body)
    prof = profile(text) or "unknown"
    if re.search(r"^\s*(\*\*)?N/A\b", joined, re.M):
        if prof in NO_BEHAVIOUR:
            out("PASS", f"RED: declared N/A (profile {prof} changes no behaviour)")
        else:
            out("FAIL", f"RED: N/A is only for ops-docs, code-audit or product-erd (profile: {prof})")
        return
    holes = sorted(set(PLACEHOLDER.findall(joined)))
    if holes:
        out("FAIL", "RED: unfilled placeholder(s): " + ", ".join(holes))
        return
    missing = []
    when = DATETIME.search(joined)
    ex = EXIT_NONZERO.search(joined)
    if not when:
        missing.append("no date-time")
    if not ex:
        missing.append("no non-zero exit")
    if missing:
        out("FAIL", "RED: not a recorded run: " + "; ".join(missing) +
            " (record the real command, its exit code and when it ran)")
        return
    out("PASS", f"RED: recorded run ({when.group(0)}, exit {ex.group(1) or ex.group(2)})")


# ---- --run-verify ---------------------------------------------------------------

def cmd_verify(contract):
    here = os.path.realpath(os.getcwd())
    if os.environ.get("HARNESS_RUN_VERIFY") == here:
        return  # a verify command that runs the gate on this same repo must not recurse
    fid = os.path.splitext(os.path.basename(contract))[0]
    cmd = None
    try:
        for f in features(ACTIVE) or []:
            if f.get("id") == fid:
                cmd = (f.get("verify") or "").strip()
    except ValueError:
        pass
    if not cmd:
        out("FAIL", f"verify command for {fid}: no feature with a verify field in {ACTIVE}")
        return
    env = dict(os.environ, HARNESS_RUN_VERIFY=here)
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=env)
    if r.returncode == 0:
        out("PASS", f"verify command for {fid} ({cmd}) exited 0")
    else:
        tail = (r.stdout + r.stderr).strip().splitlines()[-5:]
        for t in tail:
            print(f"INFO {t}")
        out("FAIL", f"verify command for {fid} ({cmd}) exited {r.returncode}")


def main(argv):
    cmds = {("records", 1): cmd_records, ("evidence", 2): cmd_evidence, ("stale", 2): cmd_stale,
            ("size", 0): cmd_size, ("verify", 1): cmd_verify, ("red", 1): cmd_red}
    fn = cmds.get((argv[0], len(argv) - 1)) if argv else None
    if fn is None:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    fn(*argv[1:])


if __name__ == "__main__":
    main(sys.argv[1:])
