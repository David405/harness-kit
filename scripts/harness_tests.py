#!/usr/bin/env python3
"""harness_tests.py — gate checks 11-13 (tests) and the test inventory.

Called by verify-harness.sh and test-inventory.sh. Python for the same reason as
harness_trace.py: Markdown tables and diffs, kept out of shell (finding F7).

  harness_tests.py notes     <contract>                 override notes from AGENTS.md
  harness_tests.py layout    <contract> <base>          check 11: test files under the test roots
  harness_tests.py plan      <contract> <base>          check 12: every added test is planned, within budget
  harness_tests.py focus     <contract> <base>          check 13a: no focused tests, no unexplained skips
  harness_tests.py mocks     <contract> <base>          check 13b: no module-path mocking (overridable)
  harness_tests.py inventory <before.json> <after.json> added / removed / renamed tests

Check results: one line "PASS|FAIL|SKIP <msg>", exit 0 / 1 / 3.

Precedence (ERD-KIT-027 CON-12/13): a repo's AGENTS.md ```tests block overrides the kit
defaults below, except the non-overridable controls (focused tests, unexplained skips,
the test plan itself).
"""
import json
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True  # no __pycache__ in the consumer's repo (finding F9)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness_trace import criteria_lines, read, section, table_rows  # noqa: E402

DEFAULTS = {
    "roots": "test/unit test/integration test/e2e test/live test/support",
    "budget.behaviour": "12",
    "budget.e2e": "5",
    "budget.integration": "4",
    "mocking.module-path": "banned",
}
NON_OVERRIDABLE = {
    "focused": "focused tests",
    "skips": "unexplained skips",
    "skip": "unexplained skips",
    "plan": "the test plan",
    "test-plan": "the test plan",
    "proof": "proof tests",
    "evidence": "evidence rows",
    "red": "the recorded RED",
    "amendments": "scope amendments",
    "pass": "human-only PASS",
    "gate-mode": "gate mode",
}
TEST_FILE = [
    r"\.(spec|test)\.(ts|tsx|js|jsx|mjs|cjs)$",
    r"\.e2e-spec\.(ts|js)$",
    r"(^|/)test_[^/]+\.py$",
    r"_test\.py$",
    r"\.t\.sol$",
]
# Language rules the kit can't override: Go tests live in their package; Rust integration
# tests live in tests/. Both are allowed wherever the language puts them.
LANGUAGE_PLACED = [r"_test\.go$", r"(^|/)tests/[^/]+\.rs$"]
PLAN_HEADING = r"^#{2,3}\s+Test plan\s*$"  # exact: not "### Test plan first"
LEDGER_ID = re.compile(r"\b[A-Z][A-Z0-9]+-\d+\b")


def result(kind, msg):
    print(f"{kind} {msg}")
    sys.exit({"PASS": 0, "FAIL": 1, "SKIP": 3}[kind])


def tests_block():
    """(settings, overridden-keys, refused-keys) from the repo's AGENTS.md ```tests block."""
    cfg, overridden, refused = dict(DEFAULTS), [], []
    if not os.path.isfile("AGENTS.md"):
        return cfg, overridden, refused
    m = re.search(r"^```tests\s*\n(.*?)^```", read("AGENTS.md"), re.M | re.S)
    if not m:
        return cfg, overridden, refused
    for line in m.group(1).splitlines():
        line = line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, val = (p.strip() for p in line.split(":", 1))
        if key in NON_OVERRIDABLE:
            refused.append(key)
        elif key in DEFAULTS:
            if val != DEFAULTS[key]:
                overridden.append(key)
            cfg[key] = val
    return cfg, overridden, refused


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout


def changed_test_files(base):
    files = [f for f in git("diff", "--name-only", "--diff-filter=AM", f"{base}...HEAD").splitlines() if f]
    return [f for f in files if any(re.search(p, f) for p in TEST_FILE + LANGUAGE_PLACED)]


def added_lines(base, path):
    out = []
    for l in git("diff", "-U0", f"{base}...HEAD", "--", path).splitlines():
        if l.startswith("+") and not l.startswith("+++"):
            out.append(l[1:])
    return out


def test_names(lines):
    names, prev_test_attr = [], False
    for l in lines:
        for m in re.finditer(r"\b(?:it|test)(?:\.(?:only|skip|todo|concurrent))?\s*\(\s*(['\"`])(.+?)\1", l):
            names.append(m.group(2))
        m = re.match(r"^\s*(?:async\s+)?def\s+(test_\w+)", l) or re.match(r"^func\s+(Test\w+)\s*\(", l) \
            or re.match(r"^\s*function\s+(test\w*)\s*\(", l)
        if m:
            names.append(m.group(1))
        if prev_test_attr:
            m = re.match(r"^\s*(?:pub\s+)?(?:async\s+)?fn\s+(\w+)", l)
            if m:
                names.append(m.group(1))
        prev_test_attr = bool(re.match(r"^\s*#\[(tokio::)?test", l))
    return names


def plan(contract_text):
    """(rows, na_reason, exception_line) from the contract's '## Test plan' section, or None."""
    lines = section(contract_text, PLAN_HEADING)
    if not lines and not re.search(PLAN_HEADING, contract_text, re.M):
        return None
    na = next((re.sub(r"^Test plan:\s*N/A\s*[—-]*\s*", "", l.strip()) for l in lines
               if re.match(r"^\s*Test plan:\s*N/A", l)), None)
    exc = next((l.strip() for l in lines if re.match(r"^\s*Exception:", l)), None)
    rows = [r for r in table_rows(lines) if r and re.match(r"^T\d+", r[0])]
    return rows, na, exc


def norm(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def v27_or_skip(contract, label):
    text = read(contract)
    if criteria_lines(text) is None:
        result("SKIP", f"{label} (pre-2.7 contract: no criteria block)")
    return text


def cmd_notes(contract):
    if criteria_lines(read(contract)) is None:
        return
    _, overridden, _ = tests_block()
    if overridden:
        print("tests: AGENTS.md overrides the kit default for: " + ", ".join(overridden))


def cmd_layout(contract, base):
    text = v27_or_skip(contract, "test layout")
    p = plan(text)
    if p is None:
        result("SKIP", "test layout (contract has no Test plan)")
    if p[1] is not None:
        result("PASS", f"test layout: declared N/A ({p[1]})")
    cfg, overridden, _ = tests_block()
    roots = cfg["roots"].split()
    where = f"repo roots from AGENTS.md: {' '.join(roots)}" if "roots" in overridden else "kit default roots"
    outside = [f for f in changed_test_files(base)
               if not any(re.search(p, f) for p in LANGUAGE_PLACED)
               and not any(f == r or f.startswith(r.rstrip("/") + "/") for r in roots)]
    if outside:
        result("FAIL", "test layout: outside the declared test roots: " + " ".join(outside))
    result("PASS", f"test layout ({where})")


def cmd_plan(contract, base):
    text = v27_or_skip(contract, "test plan")
    p = plan(text)
    if p is None:
        result("SKIP", "test plan (contract has no Test plan)")
    rows, na, exc = p
    if na is not None:
        result("PASS", f"test plan: declared N/A ({na})")
    cfg, _, _ = tests_block()
    planned = {norm(r[2]) for r in rows if len(r) > 2}
    problems = []
    for f in changed_test_files(base):
        for n in test_names(added_lines(base, f)):
            if norm(n) not in planned:
                problems.append(f"not in the plan: {n}")
    kind = lambda r: (r[4].strip().lower() if len(r) > 4 else "behaviour")
    level = lambda r: (r[1].strip().lower() if len(r) > 1 else "")
    behaviour = [r for r in rows if kind(r) != "proof"]
    proof = [r for r in rows if kind(r) == "proof"]
    over = []
    for label, count, key in (("behaviour", len(behaviour), "budget.behaviour"),
                              ("e2e", sum(level(r) == "e2e" for r in behaviour), "budget.e2e"),
                              ("integration", sum(level(r) == "integration" for r in behaviour), "budget.integration")):
        if count > int(cfg[key]):
            over.append(f"{count} {label} cases, budget {cfg[key]}")
    approved = exc is not None and any("exception" in " ".join(r).lower()
                                       for r in table_rows(section(text, r"^#{2,3}\s+Amendments")))
    if over and not approved:
        why = "an Exception: line needs an Amendments row recording its approval" if exc else "no approved Exception:"
        problems.append(f"{'; '.join(over)} ({why})")
    if problems:
        result("FAIL", "test plan: " + "; ".join(problems))
    tail = "; approved Exception)" if over else f", budget {cfg['budget.behaviour']})"
    result("PASS", f"test plan ({len(behaviour)} behaviour + {len(proof)} proof{tail}")


def cmd_focus(contract, base):
    v27_or_skip(contract, "focused/skipped tests")
    _, _, refused = tests_block()
    problems = [f"non-overridable: {NON_OVERRIDABLE[k]} (CON-13): the AGENTS.md Tests block may not set '{k}'"
                for k in refused]
    for f in changed_test_files(base):
        for l in added_lines(base, f):
            if re.search(r"\b(?:it|test|describe)\.only\s*\(|\bf(?:it|describe)\s*\(", l):
                problems.append(f"focused test added: {f}")
            if re.search(r"\b(?:it|test|describe)\.skip\s*\(|\bx(?:it|describe)\s*\(|#\[ignore\]|\bt\.Skip\(|pytest\.mark\.skip", l) \
                    and not LEDGER_ID.search(l):
                problems.append(f"skip without a ledger ID: {f}")
    if problems:
        result("FAIL", "focused/skipped tests: " + "; ".join(dict.fromkeys(problems)))
    result("PASS", "focused/skipped tests")


def cmd_mocks(contract, base):
    v27_or_skip(contract, "module-path mocking")
    cfg, _, _ = tests_block()
    if cfg["mocking.module-path"].lower() == "allowed":
        result("PASS", "module-path mocking (allowed by the AGENTS.md Tests block)")
    found = []
    for f in changed_test_files(base):
        for l in added_lines(base, f):
            for m in re.finditer(r"\b(?:jest|vi)\.mock\(\s*(['\"])(\.{1,2}/[^'\"]*)\1\s*\)?", l):
                found.append(f"{m.group(0).rstrip()}{'' if m.group(0).endswith(')') else ')'} in {f}")
    if found:
        result("FAIL", "module-path mocking: " + "; ".join(found) +
               " (use a fake; or set 'mocking.module-path: allowed' in the AGENTS.md Tests block)")
    result("PASS", "module-path mocking (none added)")


# ---- inventory -------------------------------------------------------------

def load_inventory(path):
    """{group: set(test names)} or None if the format isn't recognised."""
    raw = open(path, encoding="utf-8").read()
    # Resolve links on both sides: on macOS the temp dir is /var -> /private/var, so the
    # runner's paths and getcwd() can spell the same folder differently.
    cwd = os.path.realpath(os.getcwd()) + os.sep

    def rel(p):
        if not os.path.isabs(p):
            return p
        real = os.path.realpath(p)
        return real[len(cwd):] if real.startswith(cwd) else p
    try:
        data = json.loads(raw)
    except ValueError:
        data = None
    if isinstance(data, dict) and isinstance(data.get("testResults"), list):  # jest / vitest
        out = {}
        for tr in data["testResults"]:
            out.setdefault(rel(tr.get("name", "?")), set()).update(
                a.get("fullName") or a.get("title", "?") for a in tr.get("assertionResults", []))
        return out
    if isinstance(data, dict) and isinstance(data.get("tests"), list):  # pytest --json-report
        out = {}
        for t in data["tests"]:
            f, _, name = t.get("nodeid", "?::?").partition("::")
            out.setdefault(f, set()).add(name)
        return out
    out = {}
    for line in raw.splitlines():  # go test -json (one event per line)
        try:
            ev = json.loads(line)
        except ValueError:
            return None
        if isinstance(ev, dict) and ev.get("Test") and ev.get("Action") in ("pass", "fail", "skip", "run"):
            out.setdefault(ev.get("Package", "?"), set()).add(ev["Test"])
        elif not isinstance(ev, dict) or "Action" not in ev:
            return None
    return out or None


def cmd_inventory(before, after):
    a, b = load_inventory(before), load_inventory(after)
    if a is None or b is None:
        print("SKIP  test-inventory: unrecognised runner output (supported: jest/vitest --json, go test -json, pytest --json-report)")
        sys.exit(0)
    added = removed = renamed = 0
    for g in sorted(set(a) | set(b)):
        gone, new = sorted(a.get(g, set()) - b.get(g, set())), sorted(b.get(g, set()) - a.get(g, set()))
        if len(gone) == 1 and len(new) == 1:
            print(f"RENAMED  {g}: {gone[0]} -> {new[0]}")
            renamed += 1
            continue
        for n in gone:
            print(f"REMOVED  {g}: {n}")
        for n in new:
            print(f"ADDED  {g}: {n}")
        removed += len(gone)
        added += len(new)
    print(f"inventory: {added} added, {removed} removed, {renamed} renamed")


def main(argv):
    cmds = {"layout": cmd_layout, "plan": cmd_plan, "focus": cmd_focus, "mocks": cmd_mocks}
    if len(argv) == 2 and argv[0] == "notes":
        cmd_notes(argv[1]); sys.exit(0)
    if len(argv) == 3 and argv[0] in cmds:
        cmds[argv[0]](argv[1], argv[2])
    if len(argv) == 3 and argv[0] == "inventory":
        cmd_inventory(argv[1], argv[2]); sys.exit(0)
    print(__doc__, file=sys.stderr)
    sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
