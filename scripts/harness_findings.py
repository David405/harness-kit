#!/usr/bin/env python3
"""harness_findings.py — finding fingerprints and the append-only findings ledger.

Shared by ONBOARD O5 (slice 7b) and the daily review (slice 6). Design: KIT-WORKFLOW-003 §6.2-6.4.

  harness_findings.py fp                          read one finding (JSON) on stdin, print its fingerprint
  harness_findings.py fingerprint <state> <input> O5: record pre-existing findings as `baseline` events
  harness_findings.py record <state> <source> <input>  a review or the daily review: new findings as `open` events
  harness_findings.py resolve <state> <REV-id> <source> <sha>  mark a recorded finding fixed (a `fixed` event)
  harness_findings.py check <state> [<base>]      check 25: the ledger is well-formed and append-only

fp = sha256(category | path | symbol | sha256(normalised snippet)). The snippet is normalised by
dropping comments and all whitespace; line numbers are never part of it, so code that moves keeps
its ID. Ledger: <state>/reviews/findings.events.jsonl, one JSON event per line, never rewritten.
Input files are read as data (CON-8).
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time

sys.dont_write_bytecode = True  # no __pycache__ in the consumer's repo (finding F9)

LEDGER = os.path.join("reviews", "findings.events.jsonl")
FIELDS = ("id", "event", "fp", "category", "path", "symbol", "snippet_hash", "severity", "claim", "sha", "at", "by")
LINT = re.compile(r"^(?P<path>[^:\s][^:]*):(?P<line>\d+)(?::\d+)?:?\s+(?P<msg>\S.*)$")
ANSI = re.compile(r"\x1b\[[0-9;]*m")
SYMBOL = [re.compile(p) for p in (
    r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s*\*?\s*([A-Za-z_$][\w$]*)",
    r"^\s*(?:async\s+)?def\s+([A-Za-z_]\w*)",
    r"^\s*func\s+(?:\([^)]*\)\s*)?([A-Za-z_]\w*)",
    r"^\s*(?:pub\s+)?(?:async\s+)?fn\s+([A-Za-z_]\w*)",
    r"^\s*(?:export\s+)?(?:abstract\s+)?class\s+([A-Za-z_$][\w$]*)",
    r"^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z_$][\w$]*)\s*=>",
)]


def norm_snippet(s):
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    s = "\n".join(re.sub(r"(//|#|--).*$", "", l) for l in s.splitlines())
    return re.sub(r"\s+", "", s)


def snippet_hash(snippet):
    return hashlib.sha256(norm_snippet(snippet).encode()).hexdigest()


def fingerprint(category, path, symbol, s_hash):
    return hashlib.sha256(f"{category}|{path}|{symbol}|{s_hash}".encode()).hexdigest()


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True)


def ledger_path(state):
    return os.path.join(state, LEDGER)


def read_events(path):
    if not os.path.isfile(path):
        return []
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def enclosing_symbol(lines, idx):
    for i in range(idx, -1, -1):
        for pat in SYMBOL:
            m = pat.match(lines[i])
            if m:
                return m.group(1)
    return "<file>"


def parse_input(path):
    """List of findings dicts, or (None, error)."""
    raw = open(path, encoding="utf-8", errors="replace").read()
    try:
        data = json.loads(raw)
    except ValueError:
        data = None
    if isinstance(data, dict) and isinstance(data.get("findings"), list):
        data = data["findings"]
    if isinstance(data, list):
        out = []
        for n, f in enumerate(data, 1):
            missing = [k for k in ("category", "file", "symbol", "snippet") if not str(f.get(k, "")).strip()]
            if missing:
                return None, f"finding {n} lacks {', '.join(missing)}"
            out.append({"category": f["category"], "path": f["file"].replace("\\", "/"), "symbol": f["symbol"],
                        "snippet": f["snippet"], "severity": f.get("severity", "low"), "claim": f.get("claim", "")})
        return out, None
    out = []
    for n, line in enumerate(raw.splitlines(), 1):
        line = ANSI.sub("", line).rstrip()
        if not line.strip():
            continue
        m = LINT.match(line)
        if not m:
            return None, f'line {n} is not "path:line[:col]: message" or findings JSON'
        p = m.group("path").replace("\\", "/")
        if not os.path.isfile(p):
            return None, f"line {n}: {p} does not exist"
        src = open(p, encoding="utf-8", errors="replace").read().splitlines()
        i = int(m.group("line")) - 1
        if not 0 <= i < len(src):
            return None, f"line {n}: {p} has no line {i + 1}"
        out.append({"category": "maintainability", "path": p, "symbol": enclosing_symbol(src, i),
                    "snippet": src[i], "severity": "low", "claim": m.group("msg")})
    return out, None


def cmd_fp():
    f = json.load(sys.stdin)
    print(fingerprint(f["category"], f["file"].replace("\\", "/"), f["symbol"], snippet_hash(f["snippet"])))


def cmd_fingerprint(state, input_path, event="baseline", source=None, label="fingerprint"):
    findings, err = parse_input(input_path)
    if err:
        print(f"{label}: {err}; nothing recorded")
        sys.exit(1)
    path = ledger_path(state)
    events = read_events(path)
    known = {e["fp"]: e["id"] for e in events}
    nums = [int(e["id"].split("-")[1]) for e in events if re.match(r"^REV-\d+$", e.get("id", ""))]
    nxt = max(nums, default=0) + 1
    sha = git("rev-parse", "--short", "HEAD").stdout.strip() or "no commit"
    when = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    new, seen = [], []
    for f in findings:
        h = snippet_hash(f["snippet"])
        fp = fingerprint(f["category"], f["path"], f["symbol"], h)
        if fp in known:
            seen.append(known[fp])
            continue
        rid = f"REV-{nxt:04d}"
        known[fp] = rid
        e = {"id": rid, "event": event, "fp": fp, "category": f["category"], "path": f["path"],
             "symbol": f["symbol"], "snippet_hash": h, "severity": f["severity"], "claim": f["claim"],
             "sha": sha, "at": when, "by": source or "onboard O5"}
        if source:
            e["source"] = source
        nxt += 1
        new.append(json.dumps({k: e[k] for k in FIELDS + ("source",) if k in e}, ensure_ascii=False))
    if new:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write("\n".join(new) + "\n")
    ids = f" ({', '.join(dict.fromkeys(seen))})" if seen and source else ""
    print(f"{label}: {len(new)} new {event} finding(s), {len(seen)} already recorded{ids} -> {path}")


def cmd_resolve(state, rid, source, sha=""):
    """Append a `fixed` event for a finding already in the ledger: same ID, same fingerprint.
    The fixing commit is required (review 2, R8): HEAD before the fix would name the wrong one."""
    if not sha:
        print("resolve: give the commit that fixes it: harness_findings.py resolve <state> <REV-id> <source> <sha>")
        sys.exit(1)
    r = git("rev-parse", "--verify", "-q", f"{sha}^{{commit}}")
    if r.returncode != 0:
        print(f"resolve: {sha} is not a commit here; nothing recorded")
        sys.exit(1)
    sha = r.stdout.strip()  # review 3, R4: the full SHA, never a name like HEAD
    path = ledger_path(state)
    prior = [e for e in read_events(path) if e.get("id") == rid]
    if not prior:
        print(f"resolve: {rid} is not in the findings ledger; nothing recorded")
        sys.exit(1)
    if prior[-1].get("event") == "fixed":
        print(f"resolve: {rid} is already fixed; nothing recorded")
        sys.exit(1)
    e = dict(prior[-1])
    e.update(event="fixed", sha=sha,
             at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), by=source, source=source)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({k: e[k] for k in FIELDS + ("source",) if k in e}, ensure_ascii=False) + "\n")
    print(f"resolve: {rid} marked fixed ({source}) -> {path}")


def cmd_check(state, base):
    path = ledger_path(state)
    if not os.path.isfile(path):
        return
    lines = open(path, encoding="utf-8").read().splitlines()
    problems, ids = [], {}
    for n, l in enumerate(lines, 1):
        if not l.strip():
            continue
        try:
            e = json.loads(l)
        except ValueError:
            problems.append(f"line {n} is not JSON")
            continue
        rid = e.get("id", "")
        if not re.match(r"^REV-\d{4,}$", rid):
            problems.append(f"line {n}: id {rid or '(none)'} is not REV-nnnn")
            continue
        try:
            want = fingerprint(e["category"], e["path"], e["symbol"], e["snippet_hash"])
        except KeyError as k:
            problems.append(f"{rid}: missing field {k}")
            continue
        if e.get("fp") != want:
            problems.append(f"{rid}: fp does not match its fields")
        if rid in ids and ids[rid] != e.get("fp"):
            problems.append(f"{rid} is used for two different fingerprints")
        ids.setdefault(rid, e.get("fp"))
    if base:
        shown = git("show", f"{base}:{path}")
        if shown.returncode == 0:
            old = shown.stdout.splitlines()
            for n, l in enumerate(old, 1):
                if n > len(lines) or lines[n - 1] != l:
                    problems.append(f"line {n} was removed or changed since base (the ledger is append-only)")
                    break
    if problems:
        print("FAIL findings ledger: " + "; ".join(problems))
    else:
        events = [l for l in lines if l.strip()]
        print(f"PASS findings ledger ({len(events)} events, {len(set(ids))} findings; append-only since base)")


def main(argv):
    if argv == ["fp"]:
        cmd_fp(); sys.exit(0)
    if len(argv) == 3 and argv[0] == "fingerprint":
        cmd_fingerprint(argv[1], argv[2]); sys.exit(0)
    if len(argv) == 4 and argv[0] == "record":
        cmd_fingerprint(argv[1], argv[3], event="open", source=argv[2], label="record"); sys.exit(0)
    if len(argv) in (4, 5) and argv[0] == "resolve":  # a missing sha gets its own message
        cmd_resolve(*argv[1:]); sys.exit(0)
    if len(argv) in (2, 3) and argv[0] == "check":
        cmd_check(argv[1], argv[2] if len(argv) == 3 else ""); sys.exit(0)
    print(__doc__, file=sys.stderr)
    sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
