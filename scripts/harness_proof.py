#!/usr/bin/env python3
"""harness_proof.py — fixes that prove themselves (ERD-KIT-027 slice 3a).

  harness_proof.py prove   <contract> <base> [--report]  proof tests: fail on an assertion at base, pass at head
  harness_proof.py api     <contract> <base>             check 20: the API surface only grows
  harness_proof.py pending <contract>                    what --prove would run (for the SKIP lines)
  harness_proof.py changed <contract> <base> <state>     check 19: changed tests are explained
  harness_proof.py claims  <contract> <base> <state>     check 21: claims cite passing evidence

Output: "PASS|FAIL|SKIP|INFO <msg>" lines for the gate (see harness_evidence.run_ev). With
--report (prove-fix.sh), the same verdicts plus a Proof table for EVIDENCE.md, and exit 1 on
any failure.

`prove` and `api` run repository commands (from the contract) at base and head: the gate only
calls them under --prove, the same trust as --run-verify (CON-8).
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True  # no __pycache__ in the consumer's repo (finding F9)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness_trace import criteria_lines, read, section  # noqa: E402
from harness_tests import LANGUAGE_PLACED, TEST_FILE, test_names  # noqa: E402
from harness_evidence import split_row, status_of  # noqa: E402

# D2: a failing proof must fail on an assertion, not on setup. Repo-overridable in the
# AGENTS.md ```tests block: `proof.setup-errors:` / `proof.assertions:` (comma-separated).
SETUP_ERRORS = ["Cannot find module", "ModuleNotFoundError", "ImportError", "SyntaxError",
                "error TS", "command not found", "No tests found", "ENOENT", "No such file or directory"]
ASSERTIONS = ["AssertionError", "expect(", "Expected", "assert", "--- FAIL", "panicked at"]
CLAIM = re.compile(r"\b(fixed|fixes|mitigated|mitigates|verified|blocked|blocks|prevented|prevents|secured|resolved)\b", re.I)
IDS = re.compile(r"\b(AC|F|P)-\d+\b")
CLAIM_FILES = ("README.md", "THREAT_MODEL.md")


def out(kind, msg):
    print(f"{kind} {msg}")


def git(*args, cwd=None):
    return subprocess.run(["git", *args], capture_output=True, text=True, cwd=cwd)


def fid_of(contract):
    return os.path.splitext(os.path.basename(contract))[0]


def markers():
    setup, asserts = list(SETUP_ERRORS), list(ASSERTIONS)
    if os.path.isfile("AGENTS.md"):
        m = re.search(r"^```tests\s*\n(.*?)^```", read("AGENTS.md"), re.M | re.S)
        for line in (m.group(1).splitlines() if m else []):
            k, _, v = line.partition(":")
            vals = [x.strip() for x in v.split(",") if x.strip()]
            if k.strip() == "proof.setup-errors" and vals:
                setup = vals
            elif k.strip() == "proof.assertions" and vals:
                asserts = vals
    return setup, asserts


def proof_rows(text):
    m = re.search(r"^```proof\s*\n(.*?)^```", text, re.M | re.S)
    if not m:
        return None
    rows = []
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        parts = [p.strip() for p in line.split("|")]
        row = {"id": parts[0]}
        for p in parts[1:]:
            k, _, v = p.partition(":")
            row[k.strip()] = v.strip()
        row["files"] = [f.strip() for f in row.get("files", "").split(",") if f.strip()]
        rows.append(row)
    return rows


def api_command(text):
    m = re.search(r"^api-surface:\s*(.+?)\s*$", text, re.M)
    return m.group(1) if m else None


class Worktree:
    """A clean checkout of <base>, removed on exit."""

    def __init__(self, base):
        self.base, self.path = base, None

    def __enter__(self):
        self.path = tempfile.mkdtemp(prefix="harness-base-")
        r = git("worktree", "add", "-q", "--detach", self.path, self.base)
        if r.returncode != 0:
            shutil.rmtree(self.path, ignore_errors=True)
            raise RuntimeError(f"cannot check out base {self.base}: {r.stderr.strip()}")
        return self.path

    def __exit__(self, *exc):
        git("worktree", "remove", "--force", self.path)
        shutil.rmtree(self.path, ignore_errors=True)
        git("worktree", "prune")


def run(cmd, cwd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
    return r.returncode, r.stdout + r.stderr


def verdict_at_base(code, output, setup, asserts):
    if code == 0:
        return "passes", None
    hit = next((s for s in setup if s in output), None)
    if hit:
        return "setup", hit
    if any(a in output for a in asserts):
        return "assertion", None
    return "unclear", None


def cmd_pending(contract):
    text = read(contract)
    if criteria_lines(text) is None:
        return
    rows = proof_rows(text)
    if rows:
        out("SKIP", f"proof ({', '.join(r['id'] for r in rows)}: pass --prove to run the proof tests at base and head)")
    if api_command(text):
        out("SKIP", "api surface (declared: pass --prove to run it at base and head)")


def cmd_prove(contract, base, report=False):
    text = read(contract)
    rows = proof_rows(text) if criteria_lines(text) is not None else None
    if not rows:
        if report:
            print(f"SKIP  proof ({fid_of(contract)} has no proof block)")
        return 0
    setup, asserts = markers()
    sha = git("rev-parse", "--short", base).stdout.strip() or base
    table, failed = [], False
    try:
        with Worktree(base) as wt:
            for r in rows:
                for f in r["files"]:
                    dest = os.path.join(wt, f)
                    os.makedirs(os.path.dirname(dest) or wt, exist_ok=True)
                    shutil.copy2(f, dest)
                b_code, b_out = run(r.get("cmd", ""), wt)
                verdict, hit = verdict_at_base(b_code, b_out, setup, asserts)
                h_code, h_out = run(r.get("cmd", ""), ".")
                when = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
                head_v = "pass" if h_code == 0 else "fail"
                table.append(f"| {r['id']} | {r.get('proves', '')} | {b_code} | {verdict} | {h_code} | {head_v} | {sha} | {when} |")
                if verdict == "passes":
                    msg, ok = f"proof {r['id']}: passes at base (exit 0), so it doesn't reproduce the bug", False
                elif verdict == "setup":
                    msg, ok = f"proof {r['id']}: at base it fails on a setup error ({hit}), not an assertion", False
                elif verdict == "unclear":
                    msg, ok = f"proof {r['id']}: fails at base (exit {b_code}) with no assertion in its output", False
                elif h_code != 0:
                    msg, ok = f"proof {r['id']}: fails at head (exit {h_code})", False
                else:
                    msg, ok = f"proof {r['id']}: fails at base on an assertion (exit {b_code}), passes at head", True
                failed |= not ok
                if report:
                    print(("PASS  " if ok else "FAIL  ") + msg)
                    if not ok:
                        for t in (b_out if verdict != "assertion" else h_out).strip().splitlines()[-5:]:
                            print(f"        {t}")
                else:
                    out("PASS" if ok else "FAIL", msg)
    except RuntimeError as e:
        if report:
            print(f"FAIL  proof: {e}")
        else:
            out("FAIL", f"proof: {e}")
        return 1
    if report:
        print("\n## Proof\n")
        print("| P | Proves | Base exit | Base verdict | Head exit | Head verdict | SHA | UTC |")
        print("|---|---|---|---|---|---|---|---|")
        for t in table:
            print(t)
    return 1 if failed else 0


def cmd_api(contract, base):
    text = read(contract)
    cmd = api_command(text) if criteria_lines(text) is not None else None
    if not cmd:
        return
    try:
        with Worktree(base) as wt:
            b_code, b_out = run(cmd, wt)
    except RuntimeError as e:
        out("FAIL", f"api surface: {e}")
        return
    h_code, h_out = run(cmd, ".")
    if b_code or h_code:
        out("FAIL", f"api surface: `{cmd}` exited {b_code} at base, {h_code} at head")
        return
    before = [l.strip() for l in b_out.splitlines() if l.strip()]
    after = [l.strip() for l in h_out.splitlines() if l.strip()]
    added = [l for l in after if l not in before]
    removed = [l for l in before if l not in after]
    amended = "\n".join(section(text, r"^#{2,3}\s+Amendments"))
    unapproved = [l for l in removed if l not in amended]
    if unapproved:
        out("FAIL", "api surface: removed or changed since base: " + "; ".join(unapproved) +
            " (approve each in an Amendments row, or keep it)")
        return
    rm = f"{len(removed)} removed with an amendment" if removed else "none removed"
    out("PASS", f"api surface ({len(before)} at base, {len(after)} at head: "
                f"{len(added) or 'none'} added, {rm})")


def gate_prereq(contract, label):
    """Skip reason, or None if the evidence-based check should run."""
    if criteria_lines(read(contract)) is None:
        return f"{label} (pre-2.7 contract: no criteria block)"
    fid = fid_of(contract)
    st = status_of(fid)
    if st is None:
        return f"{label} ({fid} is not in the ledger)"
    if st == "FAIL":
        return f"{label} ({fid} is FAIL: work in progress)"
    return None


def evidence_table(state, fid, heading):
    path = os.path.join(state, "evidence", fid + ".md")
    if not os.path.isfile(path):
        return [], []
    lines = [l for l in section(read(path), heading) if l.strip().startswith("|")]
    lines = [l for l in lines if not re.match(r"^\|[\s:|-]+\|$", l.strip())]
    if not lines:
        return [], []
    return [c.lower() for c in split_row(lines[0])], [split_row(l) for l in lines[1:]]


def is_test(path):
    return any(re.search(p, path) for p in TEST_FILE + LANGUAGE_PLACED)


def cmd_changed(contract, base, state):
    skip = gate_prereq(contract, "changed tests")
    if skip:
        if "pre-2.7" in skip:
            for label in ("changed tests", "api surface", "claims"):
                out("SKIP", f"{label} (pre-2.7 contract: no criteria block)")
            return
        out("SKIP", skip)
        return
    changes = []  # (keys that may name it, description)
    for line in git("diff", "-M", "--name-status", f"{base}...HEAD").stdout.splitlines():
        parts = line.split("\t")
        st = parts[0]
        if st.startswith("D") and is_test(parts[1]):
            changes.append(([parts[1]], f"{parts[1]} (deleted)"))
        elif st.startswith("R") and (is_test(parts[1]) or is_test(parts[2])):
            changes.append(([parts[1], parts[2]], f"{parts[2]} (renamed from {parts[1]})"))
        elif st.startswith("M") and is_test(parts[1]):
            diff = git("diff", "-U0", f"{base}...HEAD", "--", parts[1]).stdout.splitlines()
            minus = [l[1:] for l in diff if l.startswith("-") and not l.startswith("---")]
            plus = [l[1:] for l in diff if l.startswith("+") and not l.startswith("+++")]
            kept = set(test_names(plus))
            for n in test_names(minus):
                if n not in kept:
                    changes.append(([n], f"{n} (removed from {parts[1]})"))
            for l in plus:
                if re.search(r"\b(?:it|test|describe)\.skip\s*\(|\bx(?:it|describe)\s*\(|#\[ignore\]|\bt\.Skip\(|pytest\.mark\.skip", l):
                    for n in test_names([l]) or ["(a test)"]:
                        changes.append(([n], f"{n} (skip added in {parts[1]})"))
    if not changes:
        out("PASS", "changed tests (none)")
        return
    head, rows = evidence_table(state, fid_of(contract), r"^#{2,3}\s+Changed tests\s*$")
    ti = head.index("test") if "test" in head else 0
    wi = head.index("why") if "why" in head else 2
    explained = [(r[ti].lower(), r[wi] if len(r) > wi else "") for r in rows]
    missing = [d for keys, d in changes
               if not any(why.strip() and any(k.lower() in cell for k in keys) for cell, why in explained)]
    if missing:
        out("FAIL", "changed tests: no Changed tests row for: " + "; ".join(missing) +
            " (add | Test | Change | Why | rows to the evidence file)")
    else:
        out("PASS", f"changed tests ({len(changes)}, all explained)")


def passing_ids(state, fid):
    ok = set()
    h, rows = evidence_table(state, fid, r"^#{2,3}\s+Criteria\s*$")
    if "ac" in h and "result" in h:
        ok |= {re.sub(r"[*`]", "", r[h.index("ac")]).strip() for r in rows
               if len(r) > h.index("result") and r[h.index("result")].strip().lower().startswith("pass")}
    h, rows = evidence_table(state, fid, r"^#{2,3}\s+Proof\s*$")
    if {"p", "base verdict", "head verdict"} <= set(h):
        ok |= {r[h.index("p")].strip() for r in rows
               if len(r) > h.index("head verdict") and r[h.index("base verdict")].strip() == "assertion"
               and r[h.index("head verdict")].strip() == "pass"}
    h, rows = evidence_table(state, fid, r"^#{2,3}\s+Findings\s*$")
    if h and "status" in h:
        ok |= {re.sub(r"[*`]", "", r[0]).strip() for r in rows
               if len(r) > h.index("status") and r[h.index("status")].strip().lower().startswith("fixed")}
    return ok


def cmd_claims(contract, base, state):
    skip = gate_prereq(contract, "claims")
    if skip:
        if "pre-2.7" not in skip:  # pre-2.7 is reported once, by `changed`
            out("SKIP", skip)
        return
    good = passing_ids(state, fid_of(contract))
    from harness_deliverables import passing_findings  # here, not at the top: the two import each other
    reg = passing_findings(contract, state)
    if reg is not None:  # a findings register exists: F-n counts only when confirmed and fixed (slice 3b)
        good = {i for i in good if not i.startswith("F-")} | reg
    problems, count = [], 0
    for path in CLAIM_FILES:
        if not os.path.isfile(path):
            continue
        added = set()
        for l in git("diff", "-U0", f"{base}...HEAD", "--", path).stdout.splitlines():
            m = re.match(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@", l)
            if m:
                start, n = int(m.group(1)), int(m.group(2) or 1)
                added |= set(range(start, start + n))
        fence = False
        for i, line in enumerate(read(path).splitlines(), 1):
            if line.lstrip().startswith("```"):
                fence = not fence
                continue
            prose = re.sub(r"`[^`]*`", "", line)  # `fixed` in backticks names the word, it claims nothing
            if fence or i not in added or not CLAIM.search(prose):
                continue
            count += 1
            ids = IDS.findall(line)
            cited = [m.group(0) for m in IDS.finditer(line)]
            if not ids:
                problems.append(f"{path}:{i} claims without an ID: {line.strip()}")
            for c in cited:
                if c not in good:
                    problems.append(f"{path}:{i} cites {c}, which has no passing evidence row")
    if problems:
        out("FAIL", "claims: " + "; ".join(problems))
    elif count:
        out("PASS", f"claims ({count} added, all cite passing evidence)")
    else:
        out("PASS", "claims (none added)")


def main(argv):
    report = "--report" in argv
    argv = [a for a in argv if a != "--report"]
    if len(argv) == 3 and argv[0] == "prove":
        sys.exit(cmd_prove(argv[1], argv[2], report) if report else (cmd_prove(argv[1], argv[2]) and 0))
    if len(argv) == 3 and argv[0] == "api":
        cmd_api(argv[1], argv[2]); sys.exit(0)
    if len(argv) == 2 and argv[0] == "pending":
        cmd_pending(argv[1]); sys.exit(0)
    if len(argv) == 4 and argv[0] in ("changed", "claims"):
        (cmd_changed if argv[0] == "changed" else cmd_claims)(argv[1], argv[2], argv[3]); sys.exit(0)
    print(__doc__, file=sys.stderr)
    sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
