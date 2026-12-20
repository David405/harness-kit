#!/usr/bin/env python3
"""harness_publish.py — check that what reaches GitHub is exactly what was tested (KIT-WORKFLOW-003C).

  harness_publish.py --branch <ref> --base <ref> --tree <tested tree>
      before a PR is opened or reviewed: the branch shares history with base, is built on base's
      current tip, has exactly the tested tree, and no commit in base..branch carries attribution
  harness_publish.py --merged <commit> --into <base> --tree <tested tree> [--head <branch head>]
      after the merge: the commit is on base, its tree is the tested tree, its second parent is the
      branch head, and no merged commit carries attribution; prints the change's author for the human.
      A squash or rebase merge (one parent) is checked on the tree and on the merged commit; the
      branch's own commits were checked before the push

Compares git objects only: equal tree IDs mean byte-identical content, so a match can't be faked.
It can't say whether the tested tree was right (the gate and the reviewer do that), only that
nothing changed on the way. Called by scripts/publish-verify.sh. Exit 0 ok, 1 a problem, 2 usage.
"""
import re
import subprocess
import sys

sys.dont_write_bytecode = True  # no __pycache__ in the consumer's repo (finding F9)

USAGE = ("usage: publish-verify.sh --branch <ref> --base <ref> --tree <tested tree>\n"
         "       publish-verify.sh --merged <commit> --into <base> --tree <tested tree> [--head <branch head>]")
ATTRIBUTION = re.compile(r"^\s*(co-authored-by|assisted-by):|generated with \[?claude|claude-session|\bclaude\.ai/code\b"
                         r"|noreply@anthropic\.com",
                         re.I | re.M)
problems = []


def out(kind, msg):
    print(f"{kind:<4}  {msg}")
    if kind == "FAIL":
        problems.append(msg)


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True)


def rev(ref, kind="commit"):
    r = git("rev-parse", "--verify", "-q", f"{ref}^{{{kind}}}")
    return r.stdout.strip() if r.returncode == 0 else None


TREE_ID = re.compile(r"^[0-9a-f]{40}$")


def compare_tree(got_ref, tested, label=""):
    # Review 1, R3: only a tree ID names the tested tree. A ref (HEAD, the branch) would be
    # peeled to the very tree being checked, so the comparison would always pass.
    if not TREE_ID.match(tested) or git("cat-file", "-t", tested).stdout.strip() != "tree":
        if TREE_ID.match(tested) and git("cat-file", "-e", tested).returncode != 0:
            out("FAIL", f"the tested tree {tested} is not in this repo (wrong ID, or fetch first)")
        else:
            out("FAIL", f"--tree must be a 40-hex tree ID (got {tested})")
        return
    got = rev(got_ref, "tree")
    want = tested
    if got == want:
        out("PASS", f"tree equals the tested tree{label}: {want[:7]}")
        return
    lines = git("diff-tree", "-r", "--no-renames", want, got).stdout.splitlines()
    for l in lines:
        meta, _, path = l.partition("\t")
        _, _, a, b, status = meta.split()
        if status == "D":
            out("FAIL", f"file missing: {path} (tested {a[:7]})")
        elif status == "A":
            out("FAIL", f"file not in the tested tree: {path} ({b[:7]})")
        else:
            out("FAIL", f"file differs from the tested tree: {path} (tested {a[:7]}, got {b[:7]})")
    if not lines:  # only a mode or a tree-entry difference
        out("FAIL", f"tree {got[:7]} is not the tested tree {want[:7]}")


def attribution(rng):
    r = git("log", "--format=%H%x00%B%x01", rng)
    hits = []
    for entry in r.stdout.split("\x01"):
        sha, _, body = entry.strip("\n").partition("\x00")
        m = ATTRIBUTION.search(body)
        if sha and m:
            hits.append(f"{sha[:7]} ('{m.group(0).strip()}')")
    if hits:
        out("FAIL", "attribution in commit " + ", ".join(hits) + ": remove it and commit again")
    else:
        out("PASS", f"no attribution in {rng}")


def branch_mode(branch, base, tree):
    b, t = rev(branch), rev(base)
    if not b or not t:
        out("FAIL", f"{branch if not b else base} is not a commit here (fetch it first)")
        return
    mb = git("merge-base", t, b).stdout.strip()
    if not mb:
        out("FAIL", f"{branch} has no common history with {base} (an orphan branch): "
                    f"recreate it from {base} and apply the change again")
        return
    out("PASS", f"{branch} shares history with {base}")
    if mb != t:
        out("FAIL", f"{base} has moved since this was tested ({branch} is built on {mb[:7]}, {base} is at {t[:7]}): "
                    "rebase, re-test and review again")
    else:
        out("PASS", f"{branch} is built on the current tip of {base} ({t[:7]})")
    compare_tree(branch, tree, f" ({branch})")
    attribution(f"{base}..{branch}")


def merged_mode(merge, into, tree, head):
    m, b = rev(merge), rev(into)
    if not m or not b:
        out("FAIL", f"{merge if not m else into} is not a commit here (fetch it first)")
        return
    # Review 2, R6: a commit that matches the tree but was never merged proves nothing.
    if git("merge-base", "--is-ancestor", m, b).returncode != 0:
        out("FAIL", f"{merge} is not on {into}: it was never merged there")
        return
    if m == b:
        # Review 3, R2: the tip of base is trivially on base; the second-parent check ties it to the branch.
        out("INFO", f"{merge} is the tip of {into}: the on-base check is trivially true here; --head ties it to the branch")
    else:
        out("PASS", f"{merge} is on {into}")
    parents = git("rev-list", "--parents", "-n", "1", m).stdout.split()[1:]
    compare_tree(m, tree)
    if len(parents) == 1:
        out("INFO", "one parent (a squash or rebase merge): checked on the tree only")
        rng = f"{parents[0]}..{m}"
    elif len(parents) == 2:
        rng = f"{parents[0]}..{m}"
        h = rev(head) if head else None
        if not head:
            out("FAIL", "a merge commit: pass --head <the PR's head commit> to check its second parent")
        elif parents[1] != h:
            out("FAIL", f"second parent is {parents[1][:7]}, not the branch head {(h or head)[:7]}: "
                        "this merge isn't of the branch that was checked")
        else:
            out("PASS", f"second parent is the branch head ({h[:7]})")
    else:
        out("FAIL", f"{m[:7]} has {len(parents)} parents: not a merge of one branch")
        return
    attribution(rng)
    authors = git("log", "--no-merges", "--format=%an <%ae>", rng).stdout.splitlines()
    for a in dict.fromkeys(authors):
        out("INFO", f"author: {a} (confirm this is you)")


def main(argv):
    opts, i = {}, 0
    while i < len(argv):
        k = argv[i]
        if k in ("--branch", "--base", "--tree", "--merged", "--into", "--head") and i + 1 < len(argv):
            opts[k] = argv[i + 1]
            i += 2
        else:
            print(USAGE, file=sys.stderr)
            sys.exit(2)
    if "--branch" in opts and "--base" in opts and "--tree" in opts and "--merged" not in opts:
        branch_mode(opts["--branch"], opts["--base"], opts["--tree"])
    elif "--merged" in opts and "--into" in opts and "--tree" in opts and "--branch" not in opts and "--base" not in opts:
        merged_mode(opts["--merged"], opts["--into"], opts["--tree"], opts.get("--head"))
    else:
        print(USAGE, file=sys.stderr)
        sys.exit(2)
    if problems:
        print(f"publish-verify: {len(problems)} problem(s): what would merge is not what was tested")
        sys.exit(1)
    print("publish-verify: ok")


if __name__ == "__main__":
    main(sys.argv[1:])
