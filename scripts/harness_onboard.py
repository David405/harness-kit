#!/usr/bin/env python3
"""harness_onboard.py — learn a brownfield repo before working in it (ERD-KIT-027 slice 7a).

  harness_onboard.py detect   <state>               O1: facts with their sources -> <state>/onboard/DETECTED.md
  harness_onboard.py baseline <state> <command>     O2: run the repo's tests once -> <state>/onboard/BASELINE.md
  harness_onboard.py asis     <erd_dir>             check 23: as-is ERD rules quote their sources
  harness_onboard.py diverge  <erd_dir>             check 24: kit defaults the repo overrides are recorded
  harness_onboard.py triage   <state>               O4: one row per open ledger entry -> <state>/onboard/LEDGER_TRIAGE.md
  harness_onboard.py mode     <state_file>          print the gate mode: report-only | blocking
  harness_onboard.py modecheck <state_file> <base>  gate mode only tightens (O6)

Gate-facing commands print "PASS|FAIL|SKIP|BLOCK <msg>"; BLOCK is a failure report-only mode
can't hide. Repo files are read as data (CON-8); detection guesses nothing it can't point at.
"""
import json
import os
import re
import subprocess
import sys
import time

sys.dont_write_bytecode = True  # no __pycache__ in the consumer's repo (finding F9)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness_trace import read, section  # noqa: E402
from harness_tests import TEST_FILE, LANGUAGE_PLACED, tests_block  # noqa: E402
from harness_evidence import split_row  # noqa: E402

SKIP_DIRS = {".git", "node_modules", "vendor", "target", "dist", "build", ".venv", "venv", "__pycache__"}
STACKS = [("package.json", "node"), ("go.mod", "go"), ("Cargo.toml", "rust"), ("pyproject.toml", "python"),
          ("setup.cfg", "python"), ("foundry.toml", "solidity (foundry)"), ("hardhat.config.js", "solidity (hardhat)"),
          ("hardhat.config.ts", "solidity (hardhat)")]
LOCKS = [("package-lock.json", "npm"), ("yarn.lock", "yarn"), ("pnpm-lock.yaml", "pnpm"), ("bun.lockb", "bun"),
         ("poetry.lock", "poetry"), ("uv.lock", "uv"), ("Pipfile.lock", "pipenv"), ("Cargo.lock", "cargo"), ("go.sum", "go modules")]
CONVENTIONS = ["AGENTS.md", "CLAUDE.md", ".cursorrules", "CONTRIBUTING.md", ".editorconfig", "tsconfig.json",
               "ruff.toml", "rustfmt.toml", ".golangci.yml", ".golangci.yaml", "pyproject.toml"]
CONVENTION_GLOBS = [r"^\.cursor/rules/", r"^docs?/adrs?/", r"^docs?/decisions/", r"^\.eslintrc", r"^eslint\.config\.",
                    r"^\.prettierrc", r"^\.github/workflows/[^/]+\.ya?ml$", r"^\.gitlab-ci\.yml$"]
MODE_RE = re.compile(r"Gate mode:\**\s*`?(report-only|blocking)`?", re.I)


def out(kind, msg):
    print(f"{kind} {msg}")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True)


def files():
    found = []
    for root, dirs, names in os.walk("."):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for n in sorted(names):
            p = os.path.relpath(os.path.join(root, n), ".")
            if p.count(os.sep) <= 4:
                found.append(p.replace(os.sep, "/"))
    return found


def line_of(path, needle):
    for i, l in enumerate(read(path).splitlines(), 1):
        if needle in l:
            return i
    return 1


def default_branch():
    r = git("symbolic-ref", "-q", "--short", "refs/remotes/origin/HEAD").stdout.strip()
    if r:
        return r.split("/", 1)[-1]
    for b in ("origin/main", "origin/master"):
        if git("rev-parse", "--verify", "-q", b).returncode == 0:
            return b.split("/", 1)[1]
    return git("branch", "--show-current").stdout.strip() or "unknown"


def cmd_detect(state):
    fs = files()
    stacks = [(n, s) for f in fs for n, s in STACKS if f == n or f.endswith("/" + n)]
    stacks = [(next(f for f in fs if f == n or f.endswith("/" + n)), s) for n, s in dict.fromkeys(stacks)]
    locks = [(f, m) for f in fs for n, m in LOCKS if f == n or f.endswith("/" + n)]
    commands = []
    for f in fs:
        if f == "package.json" or f.endswith("/package.json"):
            try:
                scripts = json.loads(read(f)).get("scripts", {}) or {}
            except ValueError:
                scripts = {}
            for k, v in scripts.items():
                commands.append((k, v, f"{f}:{line_of(f, json.dumps(k) + ':')}"))
        elif os.path.basename(f) == "Makefile":
            lines = read(f).splitlines()
            for i, l in enumerate(lines):
                m = re.match(r"^([A-Za-z0-9_.-]+):(?!=)", l)
                if m and not m.group(1).startswith("."):
                    body = lines[i + 1].strip() if i + 1 < len(lines) and lines[i + 1].startswith("\t") else ""
                    commands.append((f"make {m.group(1)}", body, f"{f}:{i + 1}"))
        elif re.match(r"^\.github/workflows/[^/]+\.ya?ml$", f):
            for i, l in enumerate(read(f).splitlines(), 1):
                m = re.match(r"^\s*-?\s*run:\s*(\S.*)$", l)
                if m and not m.group(1).startswith("|"):
                    commands.append(("ci", m.group(1).strip(), f"{f}:{i}"))
    tests = [f for f in fs if any(re.search(p, f) for p in TEST_FILE + LANGUAGE_PLACED)]
    separate = sorted({f.split("/")[0] for f in tests if re.match(r"^(test|tests|__tests__|spec|e2e)(/|$)", f)})
    coloc = [f for f in tests if not re.match(r"^(test|tests|__tests__|spec|e2e)/", f) and "/__tests__/" not in f]
    conventions = [f for f in fs if f in CONVENTIONS or any(re.search(g, f) for g in CONVENTION_GLOBS)]
    o = ["# DETECTED — ONBOARD O1", "",
         f"> `scripts/onboard.sh detect`, {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}, at "
         f"`{git('rev-parse', '--short', 'HEAD').stdout.strip() or 'no commit'}`. Facts only, each with where it came",
         "> from. The human confirms them at the O1 gate before O2 runs anything.", "",
         f"- **Default branch:** {default_branch()}", ""]
    if not (stacks or locks or commands):
        o += ["Nothing detected: no stack file, lockfile or command. Ask the human before going on (O1 gate).", ""]
    o += ["## Stack", ""] + ([f"- {s} (`{f}`)" for f, s in stacks] or ["- none found"]) + [""]
    o += ["## Package manager", ""] + ([f"- {m} (`{f}`)" for f, m in locks] or ["- none found"]) + [""]
    o += ["## Commands", ""]
    if commands:
        o += ["| Name | Command | Source |", "|---|---|---|"] + [f"| {n} | `{c}` | `{s}` |" for n, c, s in commands]
    else:
        o += ["- none found"]
    o += ["", "## Test layout", ""]
    if not tests:
        o += ["- **Layout:** no test files found"]
    else:
        if coloc:
            o += [f"- **Layout:** colocated (`{coloc[0]}`" + (f" and {len(coloc) - 1} more" if len(coloc) > 1 else "") + ")"]
        if separate:
            o += [f"- **Layout:** separate roots: " + ", ".join(f"`{d}/`" for d in separate)]
    o += ["", "## Convention sources", "", "> Read for O3. Rules harvested from them are quoted in the as-is ERD (gate check 23).", ""]
    o += [f"- `{f}`" for f in conventions] or ["- none found"]
    path = os.path.join(state, "onboard", "DETECTED.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write("\n".join(o) + "\n")
    print(f"detect: {len(stacks)} stack(s), {len(commands)} command(s), {len(tests)} test file(s), "
          f"{len(conventions)} convention source(s) -> {path}")


def cmd_baseline(state, command):
    r = subprocess.run(command, shell=True, capture_output=True, text=True)
    tail = (r.stdout + r.stderr).rstrip().splitlines()[-20:]
    sha = git("rev-parse", "--short", "HEAD").stdout.strip() or "no commit"
    when = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    path = os.path.join(state, "onboard", "BASELINE.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    o = ["# BASELINE — ONBOARD O2", "", "> The repo's own tests, run once before any change. A red baseline is recorded",
         "> as it is: later work is compared against it, not blamed for it.", "",
         f"- **Command:** `{command}`", f"- **Exit:** {r.returncode}", f"- **SHA:** {sha}", f"- **UTC:** {when}", "",
         "## Last lines", "", "```"] + tail + ["```"]
    open(path, "w", encoding="utf-8").write("\n".join(o) + "\n")
    note = "" if r.returncode == 0 else " (recorded as it is, not fixed)"
    print(f"baseline: `{command}` exited {r.returncode}{note} -> {path}")


def cmd_triage(state):
    """O4. Facts and a proposal per open entry; never edits FEATURES.json (CON-7, D3)."""
    feats = []
    for p in ("FEATURES.json", "FEATURES.archive.json"):
        if os.path.isfile(p):
            try:
                feats += json.load(open(p, encoding="utf-8")).get("features", [])
            except ValueError:
                print(f"triage: {p} does not parse; fix it first")
                sys.exit(1)
    open_ = [f for f in feats if f.get("status") in ("PENDING_REVIEW", "FAIL")]
    bare_pass = [f for f in feats if f.get("status") == "PASS"
                 and not all(f.get(k) for k in ("passedAt", "mergeSha", "reviewRef")) and f.get("evidence") != "pre-2.7"]
    if not open_ and not bare_pass:
        print("triage: no open entries in FEATURES.json")
        return
    branch = default_branch()
    ref = f"origin/{branch}" if git("rev-parse", "--verify", "-q", f"origin/{branch}").returncode == 0 else branch
    contracts, evidence = os.path.join(state, "contracts"), os.path.join(state, "evidence")
    o = ["# LEDGER TRIAGE — ONBOARD O4", "",
         f"> `scripts/onboard.sh triage`, {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}, against `{ref}`.",
         "> Facts from git and the state folder, and a **proposal** per entry. The human fills **Decision**;",
         "> applying it to FEATURES.json is a separate change that credits them. This script changes nothing.", "",
         "## Open entries", "",
         "| ID | Status | Contract | Evidence | Merged | Last mention | Proposal | Reason | Decision |",
         "|---|---|---|---|---|---|---|---|---|"]
    for f in open_:
        fid = f.get("id", "?")
        c = os.path.join(contracts, fid + ".md")
        has_c, has_e = os.path.isfile(c), os.path.isfile(os.path.join(evidence, fid + ".md"))
        added = git("log", "--format=%cs", "--diff-filter=A", ref, "--", c).stdout.split()
        merged = bool(added)
        last = git("log", "-1", "--all", "--format=%h %cs", "-F", f"--grep={fid}").stdout.strip() or "none"
        if f.get("status") == "FAIL":
            prop, why = "keep FAIL", "open work"
        elif not has_c and not merged:
            prop, why = "propose FAIL", "no contract, never merged"
        elif merged and has_e:
            prop, why = "propose PASS", "merged, with evidence"
        elif merged:
            prop, why = "needs a look", "merged without evidence: was it reviewed?"
        else:
            prop, why = "keep PENDING_REVIEW", f"contract not on {branch} yet: open work"
        when = f"yes ({added[-1]})" if merged else "no"
        o.append(f"| {fid} | {f.get('status')} | {'yes' if has_c else 'no'} | {'yes' if has_e else 'no'} | {when} | {last} | {prop} | {why} |  |")
    o += ["", "## PASS entries without proof fields", "",
          "> No `passedAt`, `mergeSha` or `reviewRef`. The change that creates FEATURES.archive.json marks them",
          "> `\"evidence\": \"pre-2.7\"` (gate check 1); the human signs this list off here.", ""]
    o += [f"- {f.get('id')}: marked `pre-2.7` when the archive is created" for f in bare_pass] or ["- none"]
    path = os.path.join(state, "onboard", "LEDGER_TRIAGE.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write("\n".join(o) + "\n")
    print(f"triage: {len(open_)} open entr{'y' if len(open_) == 1 else 'ies'}, {len(bare_pass)} PASS without proof fields -> {path}")


def asis_erds(erd_dir):
    if not os.path.isdir(erd_dir):
        return []
    return sorted(os.path.join(erd_dir, f) for f in os.listdir(erd_dir) if re.match(r"^ERD-ASIS.*\.md$", f))


def norm(s):
    return re.sub(r"\s+", " ", s).strip().lower()


def rows(path, heading):
    lines = [l for l in section(read(path), heading) if l.strip().startswith("|")]
    lines = [l for l in lines if not re.match(r"^\|[\s:|-]+\|$", l.strip())]
    return [split_row(l) for l in lines[1:]] if lines else []


def cmd_asis(erd_dir):
    for erd in asis_erds(erd_dir):
        name = os.path.splitext(os.path.basename(erd))[0]
        problems, n = [], 0
        for r in rows(erd, r"^#{2,3}\s+Constraints and Rules"):
            r = r + [""] * (4 - len(r))
            con, src, quote = r[0].strip(), r[2].strip().strip("`"), r[3].strip().strip('"“”')
            if not re.match(r"^CON-\d+$", con):
                continue
            n += 1
            src = re.sub(r":\d+(-\d+)?$", "", src)
            if not quote:
                problems.append(f"{con} has no quote (a rule you cannot quote goes under Open questions)")
            elif not src or not os.path.isfile(src):
                problems.append(f"{con}: source {src or '(none)'} does not exist")
            elif norm(quote) not in norm(read(src)):
                problems.append(f"{con}: the quote is not in {src}")
        if problems:
            out("FAIL", f"as-is ERD sources: " + "; ".join(problems))
        else:
            out("PASS", f"as-is ERD sources ({name}: {n} rules, all quoted from their sources)")


def cmd_diverge(erd_dir):
    erds = asis_erds(erd_dir)
    if not erds:
        return
    _, overridden, _ = tests_block()
    if not overridden:
        out("PASS", "divergences recorded (no kit defaults overridden)")
        return
    recorded = {}
    for erd in erds:
        for r in rows(erd, r"^#{2,3}\s+Divergences"):
            if r and len(r) >= 3 and r[2].strip():
                recorded[r[0].strip().strip("`")] = r[2].strip()
    missing = [k for k in overridden if k not in recorded]
    name = os.path.splitext(os.path.basename(erds[0]))[0]
    if missing:
        out("FAIL", "divergences: the AGENTS.md Tests block overrides " + ", ".join(missing) +
            f", but {name} has no Divergences row for it (with the CON-n or source behind it)")
    else:
        out("PASS", "divergences recorded (" + ", ".join(overridden) + ")")


def mode_of(text):
    m = MODE_RE.search(text or "")
    return m.group(1).lower() if m else None


def cmd_mode(state_file):
    print(mode_of(read(state_file)) if os.path.isfile(state_file) else "blocking")


def cmd_modecheck(state_file, base):
    head = mode_of(read(state_file)) if os.path.isfile(state_file) else None
    shown = git("show", f"{base}:{state_file}")
    if shown.returncode != 0:  # no STATE.md at base: this change onboards the repo
        if head == "report-only":
            out("PASS", "gate mode: report-only (set at onboarding; a human makes it blocking)")
        return
    was = mode_of(shown.stdout) or "blocking"  # no line = blocking, as before 7a (CON-5)
    now = head or "blocking"
    if was == "blocking" and now == "report-only":
        out("BLOCK", "gate mode: blocking at base, report-only here (only a human relaxes it, on the default branch)")
    elif was == "report-only" and now == "blocking":
        out("PASS", "gate mode: blocking (was report-only at base)")
    elif now == "report-only":
        out("PASS", "gate mode: report-only (unchanged since base)")


def main(argv):
    cmds = {("triage", 1): cmd_triage, ("detect", 1): cmd_detect, ("baseline", 2): cmd_baseline, ("asis", 1): cmd_asis,
            ("diverge", 1): cmd_diverge, ("mode", 1): cmd_mode, ("modecheck", 2): cmd_modecheck}
    fn = cmds.get((argv[0], len(argv) - 1)) if argv else None
    if fn is None:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    fn(*argv[1:])


if __name__ == "__main__":
    main(sys.argv[1:])
