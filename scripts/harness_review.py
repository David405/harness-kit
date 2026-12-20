#!/usr/bin/env python3
"""harness_review.py — review by someone who didn't build it (ERD-KIT-027 slice 4).

  harness_review.py tree  <contract> [--worktree]          the reviewed tree: the change with its review record left out
  harness_review.py pack  <contract> <base> <out>          the review packet (contract, diff, evidence, AGENTS.md only)
  harness_review.py check <contract> <state> [<base>]      check 26: an independent review covers exactly this tree

The reviewed tree is a git tree hash: the repository as it will merge, minus the review record
itself and the shared findings ledger (append-only, check 25). A review names the tree it read; any later change gives a different tree, so the review no
longer covers what merges (D1). `--worktree` computes it from the working tree (before commit, for
the packet); the gate computes it from HEAD.
"""
import os
import re
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True  # no __pycache__ in the consumer's repo (finding F9)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness_trace import criteria_lines, read, section  # noqa: E402
from harness_evidence import split_row, status_of  # noqa: E402

FIELDS = ["Reviewer", "Context", "Executor", "Base", "Reviewed tree", "Verdict"]
CONTEXTS = {"fresh", "human"}
VERDICTS = {"ship", "changes", "block"}
# Fail closed (review 2, R6): a finding blocks unless its severity is clearly minor, or its status
# clearly closed. "Blocker", "High (security)", "still open", "tbd" all block.
MINOR = {"medium", "low", "info", "informational", "nit", "minor", "trivial"}
CLOSED = ("fixed", "disputed", "resolved", "closed")
# "### Critical: …", "### High — …", "### High - …"; not "## High-level summary"
SEVERITY_HEADING = re.compile(r"^#{2,4}\s+(critical|high|major|blocker)\b\s*(?::|—|–|\s-\s).*$", re.I | re.M)


def out(kind, msg):
    print(f"{kind} {msg}")


def fid_of(contract):
    return os.path.splitext(os.path.basename(contract))[0]


def state_of(contract):
    # <state>/contracts/<ID>.md -> <state>
    return os.path.dirname(os.path.dirname(contract)) or "."


def record_path(contract, state=None):
    return os.path.join(state or state_of(contract), "reviews", fid_of(contract) + ".md")


def git(*args, env=None):
    return subprocess.run(["git", *args], capture_output=True, text=True, env=env)


def excluded(contract):
    """Paths the review does not cover: the record itself, and the shared findings ledger (the
    reviewer appends to it after reviewing; check 25 keeps it append-only)."""
    st = state_of(contract)
    return [os.path.relpath(record_path(contract)), os.path.relpath(os.path.join(st, "reviews", "findings.events.jsonl"))]


def reviewed_tree(contract, worktree=False):
    fd, idx = tempfile.mkstemp(prefix="harness-index-")
    os.close(fd)
    os.unlink(idx)
    env = dict(os.environ, GIT_INDEX_FILE=idx)
    try:
        git("read-tree", "HEAD", env=env)
        if worktree:
            git("add", "-A", env=env)
        git("rm", "-q", "--cached", "--ignore-unmatch", "--", *excluded(contract), env=env)
        return git("write-tree", env=env).stdout.strip()
    finally:
        if os.path.exists(idx):
            os.unlink(idx)


def cmd_tree(contract, worktree):
    print(reviewed_tree(contract, worktree))


def dirty(contract):
    skip = set(excluded(contract))
    lines = git("status", "--porcelain", "--untracked-files=all").stdout.splitlines()
    return [l[3:].split(" -> ")[-1] for l in lines if l[3:].split(" -> ")[-1] not in skip]


def cmd_pack(contract, base, outp):
    fid = fid_of(contract)
    left = dirty(contract)
    if left:
        shown = ", ".join(left[:5]) + (f" and {len(left) - 5} more" if len(left) > 5 else "")
        print(f"review-pack: the working tree has uncommitted changes ({shown}); commit the change first, "
              "so the packet is exactly what will merge")
        sys.exit(2)
    tree = reviewed_tree(contract)
    # the merge base, not the tip of base: commits added to base later are not this change's (R5)
    sha = git("merge-base", base, "HEAD").stdout.strip() or git("rev-parse", base).stdout.strip()
    rec = os.path.relpath(record_path(contract))
    ex = [f":(exclude){p}" for p in excluded(contract)]
    diff = git("diff", "--no-color", sha, tree, "--", ".", *ex).stdout
    ev = os.path.join(state_of(contract), "evidence", fid + ".md")
    tpl = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "harness-review", "templates", "REVIEW.md")
    parts = [f"# REVIEW PACKET — {fid}", "",
             "You are reviewing a change you did not build. This packet is **everything** you get: the",
             "contract, the evidence, the repo's AGENTS.md and the diff. You do not get the builder's",
             "conversation or notes. Judge the change against its contract (REVIEW §0 first), then",
             f"write the record at `{rec}` with this header, copied exactly:", "",
             f"- **Reviewer:** <you: agent and model, or your name>",
             "- **Context:** fresh   (or `human`)",
             "- **Executor:** <who built it, from the contract or evidence>",
             f"- **Base:** {sha}",
             f"- **Reviewed tree:** {tree}",
             "- **Verdict:** ship | changes | block", "",
             "Findings go in a `## Findings` table: `| ID | Severity | Finding | Status |` (Status `open`,",
             "`fixed` or `disputed`). An open High or Critical blocks the merge (gate check 26).", ""]
    if os.path.isfile(tpl):
        parts += ["## Review template", "", read(tpl), ""]
    parts += ["## Contract", "", f"`{contract}`", "", read(contract), ""]
    parts += ["## Evidence", "", f"`{ev}`", "", read(ev) if os.path.isfile(ev) else "(no evidence file)", ""]
    parts += ["## AGENTS.md", "", read("AGENTS.md") if os.path.isfile("AGENTS.md") else "(no AGENTS.md)", ""]
    parts += ["## Diff", "", f"`git diff {sha[:7]} {tree[:7]}` (the review record left out)", "", "```diff", diff.rstrip(), "```", ""]
    open(outp, "w", encoding="utf-8").write("\n".join(parts))
    files = git("diff", "--name-only", sha, tree, "--", ".", *ex).stdout.split()
    print(f"packet: {outp}")
    print(f"Base: {sha}")
    print(f"Reviewed tree: {tree}")
    print(f"{len(files)} changed file(s), {len(diff.encode())} bytes of diff")


def header(text):
    found = {}
    for f in FIELDS:
        m = re.search(r"^\s*[-*]\s*\*\*" + re.escape(f) + r":\*\*[ \t]*(.*?)[ \t]*$", text, re.M)
        if m and m.group(1).strip().strip("`").strip():
            found[f] = m.group(1).strip().strip("`").strip()
    return found


def clean(cell):
    return re.sub(r"[*`]", "", cell).strip()


def status_at(path_text, fid):
    try:
        for f in __import__("json").loads(path_text).get("features", []):
            if f.get("id") == fid:
                return f.get("status")
    except ValueError:
        pass
    return None


def blocks(severity, status):
    sev = re.split(r"[^a-z]+", severity.lower().strip())
    sev = next((w for w in sev if w), "")
    st = status.lower().strip()
    return sev not in MINOR and not st.startswith(CLOSED)


def norm_name(s):
    return re.sub(r"[\s]+", " ", s).strip().rstrip(".,;:").strip().lower()


def bookkeeping(state, path):
    p = path.replace(os.sep, "/")
    st = os.path.normpath(state).replace(os.sep, "/")
    return p in ("FEATURES.json", "FEATURES.archive.json", f"{st}/STATE.md") or \
        p.startswith((f"{st}/evidence/", f"{st}/reviews/"))


def work_files(state, base):
    mb = git("merge-base", base, "HEAD").stdout.strip()
    if not mb:
        return []
    # --no-renames (review 3, REV-0002): a work file moved into evidence/ shows as deleted
    files = git("diff", "--no-renames", "--name-only", mb, "HEAD").stdout.split()
    return [f for f in files if not bookkeeping(state, f)]


def base_status(fid, base):
    for p in ("FEATURES.json", "FEATURES.archive.json"):
        r = git("show", f"{base}:{p}")
        if r.returncode == 0:
            st = status_at(r.stdout, fid)
            if st:
                return st
    return None


HEAD_SYNONYMS = {"sev": "severity", "state": "status"}


def head_cell(cell):
    """A header cell as a plain lower-case name (review 3, REV-0001): bold, backticks and a trailing
    parenthetical such as 'Status (open/fixed)' don't hide a findings table."""
    c = re.sub(r"\s*\([^)]*\)\s*$", "", clean(cell)).strip().lower()
    return HEAD_SYNONYMS.get(c, c)


def tables(text):
    """Every Markdown table in the text: (lower-cased header, rows)."""
    found, block = [], []
    for line in text.splitlines() + [""]:
        if line.strip().startswith("|"):
            block.append(line)
            continue
        rows = [l for l in block if not re.match(r"^\|[\s:|-]+\|$", l.strip())]
        if len(rows) >= 1:
            found.append(([head_cell(c) for c in split_row(rows[0])], [split_row(l) for l in rows[1:]]))
        block = []
    return found


def cmd_check(contract, state, base=""):
    if criteria_lines(read(contract)) is None:
        out("SKIP", "independent review (pre-2.7 contract: no criteria block)")
        return
    fid = fid_of(contract)
    st = status_of(fid)
    if st in (None, "FAIL"):
        why = "is not in the ledger" if st is None else "is FAIL: work in progress"
        out("SKIP", f"independent review ({fid} {why})")
        return
    if st == "PASS":
        # A PASS contract covers no new work (review 2, R1/R2). Only bookkeeping may change with it.
        if not base or git("rev-parse", "--verify", "-q", base).returncode != 0:
            return
        work = work_files(state, base)
        shown = ", ".join(work[:5]) + (f" and {len(work) - 5} more" if len(work) > 5 else "")
        if base_status(fid, base) != "PASS":
            if work:
                out("FAIL", f"independent review: {fid} is set to PASS in the same change as its work ({shown}): "
                            "PASS is recorded after merge, by a human")
            else:
                out("PASS", f"independent review ({fid} set to PASS; this change touches only bookkeeping)")
        elif work:
            out("FAIL", f"independent review: this change touches {shown}, but its active contract {fid} was "
                        "already PASS at base: point STATE.md at a contract for this work")
        else:
            out("PASS", f"independent review ({fid} already PASS at base; this change touches only bookkeeping)")
        return
    path = record_path(contract, state)
    if not os.path.isfile(path):
        out("FAIL", f"independent review: no review record at {path} "
                    "(build a packet with scripts/review-pack.sh and have someone who did not build it review it)")
        return
    text = read(path)
    h = header(text)
    lacking = [f for f in FIELDS if f not in h]
    if lacking:
        out("FAIL", "independent review: review record lacks: " + ", ".join(lacking))
        return
    problems = []
    for f in ("Reviewer", "Executor"):
        if "<" in h[f] or ">" in h[f]:
            problems.append(f"{f} is a placeholder: fill it in")
    ctx = h["Context"].lower()
    if ctx == "self":
        problems.append("Context is self: a self-review doesn't count; get a fresh-context or human review")
    elif ctx not in CONTEXTS:
        problems.append(f"Context must be exactly fresh or human (got '{h['Context']}')")
    if norm_name(h["Reviewer"]) == norm_name(h["Executor"]):
        problems.append(f"the Reviewer is the Executor ({h['Reviewer']})")
    ev = os.path.join(state, "evidence", fid + ".md")
    if os.path.isfile(ev):
        m = re.search(r"\*\*Executor:\*\*\s*(.+?)\s*$", read(ev), re.M)
        if m and norm_name(m.group(1)) != norm_name(h["Executor"]):
            problems.append(f"Executor is '{h['Executor']}', but the evidence says '{m.group(1).strip()}'")
    b = h["Base"]
    if git("rev-parse", "--verify", "-q", b + "^{commit}").returncode != 0 or \
            git("merge-base", "--is-ancestor", b, "HEAD").returncode != 0:
        problems.append(f"Base {b[:7]} is not a commit this change is built on")
    elif base and git("rev-parse", "--verify", "-q", base).returncode == 0:
        mb = git("merge-base", base, "HEAD").stdout.strip()
        if mb and git("rev-parse", b).stdout.strip() != mb:
            problems.append(f"Base {b[:7]} is not the merge base with {base} ({mb[:7]}): "
                            "build the packet against the PR's base (scripts/review-pack.sh --base)")
    now = reviewed_tree(contract)
    if h["Reviewed tree"] != now:
        problems.append(f"the change moved since it was reviewed (reviewed tree {h['Reviewed tree'][:7]}, now {now[:7]}): review again")
    verdict = h["Verdict"].lower()
    if verdict not in VERDICTS:
        problems.append(f"Verdict must be exactly ship, changes or block (got '{h['Verdict']}')")
    elif verdict != "ship":
        problems.append(f"Verdict is {verdict}: only ship passes")
    for m in SEVERITY_HEADING.finditer(text):
        problems.append(f"findings must be rows in the Findings table (found the heading '{m.group(0).strip()}')")
    for head, rows in tables(text):
        if "severity" not in head or "status" not in head:
            continue
        si, ti = head.index("severity"), head.index("status")
        fi = head.index("finding") if "finding" in head else min(2, len(head) - 1)
        for r in rows:
            r = r + [""] * (len(head) - len(r))
            sev, stat = clean(r[si]), clean(r[ti])
            if (sev or stat) and blocks(sev, stat):
                problems.append(f"open {sev or '(no severity)'} finding: {clean(r[0])} {clean(r[fi])}")
    if problems:
        out("FAIL", "independent review: " + "; ".join(problems))
    else:
        out("PASS", f"independent review ({ctx}: {h['Reviewer']}; verdict ship; covers this tree)")


def main(argv):
    wt = "--worktree" in argv
    argv = [a for a in argv if a != "--worktree"]
    if len(argv) == 2 and argv[0] == "tree":
        cmd_tree(argv[1], wt); sys.exit(0)
    if len(argv) == 4 and argv[0] == "pack":
        cmd_pack(argv[1], argv[2], argv[3]); sys.exit(0)
    if len(argv) in (3, 4) and argv[0] == "check":
        cmd_check(*argv[1:]); sys.exit(0)
    print(__doc__, file=sys.stderr)
    sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
