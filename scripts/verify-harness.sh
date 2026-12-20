#!/bin/sh
# verify-harness.sh — deterministic checks on harness discipline.
#
# Rules and skills are instructions to a model that can misread them under load.
# This is a fact. Run it from a repo root; it exits non-zero on any violation.
#
#   ./verify-harness.sh                 # skip contract checks when no contract is reachable
#   ./verify-harness.sh --strict        # a skip becomes a failure
#   ./verify-harness.sh --contract <id> # check a specific contract
#   ./verify-harness.sh --base <ref>    # diff base (default: origin/HEAD, else origin/main or origin/master)
#   ./verify-harness.sh --run-verify    # also run the active feature's FEATURES.json verify command
#   ./verify-harness.sh --prove         # also run the contract's proof tests and api-surface at base and head
#
# Harness state (contracts, STATE.md) is read from the first of:
#   $HARNESS_DIR · docs/harness (committed, v2.7 default) · skills/.harness · .harness (legacy)
#
# CI and any editor hook invoke THIS script. Never reimplement a check elsewhere.
set -u

STRICT=0; CONTRACT=""; BASE=""; RUN_VERIFY=0; PROVE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --strict) STRICT=1 ;;
    --contract) shift; CONTRACT="${1:-}" ;;
    --base) shift; BASE="${1:-}" ;;
    --run-verify) RUN_VERIFY=1 ;;
    --prove) PROVE=1 ;;
    -h|--help) sed -n '2,16p' "$0"; exit 0 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
  shift
done

fails=0; skips=0; blocks=0
pass() { printf '  PASS  %s\n' "$1"; }
fail() { printf '  FAIL  %s\n' "$1"; fails=$((fails + 1)); }
# warn: a report, not a violation; --strict makes it one (checks 16, 17).
warn() {
  if [ "$STRICT" -eq 1 ]; then fail "$1"
  else printf '  WARN  %s\n' "$1"; fi
}
skip() {
  if [ "$STRICT" -eq 1 ]; then fail "$1 (skipped, and --strict is on)"
  else printf '  SKIP  %s\n' "$1"; skips=$((skips + 1)); fi
}

# v2.7 traceability and containment live in harness_trace.py (Markdown table parsing).
HERE=$(cd "$(dirname "$0")" && pwd)
TRACE="$HERE/harness_trace.py"
# run_trace <args>: run the helper and report its one-line result as pass/fail/skip.
run_trace() {
  out=$(python3 "$TRACE" "$@" 2>&1) && rc=0 || rc=$?
  msg=${out#* }
  case "$rc" in
    0) pass "$msg" ;;
    1) fail "$msg" ;;
    3) skip "$msg" ;;
    *) fail "harness_trace.py $1 errored: $out" ;;
  esac
}
# run_tests <args>: the same, for the test checks (11-13) in harness_tests.py.
TESTS_PY="$HERE/harness_tests.py"
run_tests() {
  out=$(python3 "$TESTS_PY" "$@" 2>&1) && rc=0 || rc=$?
  msg=${out#* }
  case "$rc" in
    0) pass "$msg" ;;
    1) fail "$msg" ;;
    3) skip "$msg" ;;
    *) fail "harness_tests.py $1 errored: $out" ;;
  esac
}

# Evidence, PASS records, stale reviews and size budgets live in harness_evidence.py.
EVIDENCE_PY="$HERE/harness_evidence.py"
PROOF_PY="$HERE/harness_proof.py"
# run_py <helper.py> <args>: report every "KIND msg" line the helper prints (it may print several).
run_ev() { run_py "$EVIDENCE_PY" "$@"; }
run_py() {
  ev_py=$1; shift
  ev_out=$(python3 "$ev_py" "$@" 2>&1); ev_rc=$?
  if [ "$ev_rc" -ne 0 ]; then fail "$(basename "$ev_py") $1 errored: $ev_out"; return; fi
  while IFS= read -r ev_line; do
    case "$ev_line" in
      "PASS "*) pass "${ev_line#PASS }" ;;
      "FAIL "*) fail "${ev_line#FAIL }" ;;
      "SKIP "*) skip "${ev_line#SKIP }" ;;
      "WARN "*) warn "${ev_line#WARN }" ;;
      "HUMAN "*) printf '  HUMAN %s\n' "${ev_line#HUMAN }" ;;
      "BLOCK "*) fail "${ev_line#BLOCK }"; blocks=$((blocks + 1)) ;;
      "INFO "*) printf '        %s\n' "${ev_line#INFO }" ;;
      "") ;;
      *) fail "harness_evidence.py $1: unexpected output: $ev_line" ;;
    esac
  done <<EOF
$ev_out
EOF
}
# default_ref: the remote default branch as one ref (origin/master), or nothing.
# Not `git rev-parse --abbrev-ref origin/HEAD || echo …`: with no origin/HEAD that prints
# "origin/HEAD" AND fails, giving a two-line base (F4) and a default branch "HEAD" (F6).
default_ref() {
  r=$(git symbolic-ref -q --short refs/remotes/origin/HEAD 2>/dev/null) || r=""
  if [ -n "$r" ] && git rev-parse --verify -q "$r" >/dev/null 2>&1; then echo "$r"; return; fi
  for r in origin/main origin/master; do
    if git rev-parse --verify -q "$r" >/dev/null 2>&1; then echo "$r"; return; fi
  done
}
# gate_base: the diff base: --base, else the default branch, else nothing.
gate_base() {
  if [ -n "$BASE" ]; then echo "$BASE"; else default_ref; fi
}

# State resolution. Committed state (docs/harness) lets CI run the contract checks
# instead of skipping them; the legacy local paths keep v2.6 consumers working.
legacy_note=""
if [ -n "${HARNESS_DIR:-}" ]; then
  HDIR=$HARNESS_DIR
elif [ -d docs/harness ]; then
  HDIR=docs/harness
  [ -d skills/.harness ] && legacy_note="legacy state in skills/.harness is ignored (docs/harness wins)"
else
  HDIR=""
fi
if [ -n "$HDIR" ]; then
  CONTRACTS_DIR=$HDIR/contracts
  STATE=$HDIR/STATE.md
else
  CONTRACTS_DIR=skills/.harness/contracts
  [ -d "$CONTRACTS_DIR" ] || CONTRACTS_DIR=.harness/contracts
  STATE=skills/.harness/STATE.md
  [ -f "$STATE" ] || STATE=.harness/STATE.md
fi

echo "harness verify"
if [ -n "$HDIR" ]; then echo "  state: $HDIR"
elif [ -d skills/.harness ]; then echo "  state: skills/.harness (legacy, local)"
elif [ -d .harness ]; then echo "  state: .harness (legacy, local)"
else echo "  state: none (looked in docs/harness, skills/.harness, .harness)"; fi
[ -n "$legacy_note" ] && echo "  note: $legacy_note"

# --- 1. ledger integrity ------------------------------------------------------
if [ -f FEATURES.json ]; then
  if python3 -m json.tool FEATURES.json >/dev/null 2>&1; then
    # Python runs from a function: a here-document inside $( ) breaks bash 3.2 (macOS sh) when it holds backticks.
    _py1() { python3 - <<'PY'
import json
d = json.load(open("FEATURES.json"))
legend = set(d.get("legend", {}).get("status") or ["FAIL", "PENDING_REVIEW", "PASS"])
out = []
for f in d.get("features", []):
    fid = f.get("id", "<no id>")
    if f.get("status") not in legend:
        out.append("%s: status %r not in legend" % (fid, f.get("status")))
    v = (f.get("verify") or "").strip()
    if not v:
        out.append("%s: empty verify" % fid)
    elif not any(c in v for c in "&|;$/") and " " not in v:
        out.append("%s: verify does not look like a command" % fid)
print("\n".join(out))
PY
    }
    bad=$(_py1)
    if [ -z "$bad" ]; then pass "FEATURES.json: parses, statuses legal, verify fields runnable"
    else printf '%s\n' "$bad" | while IFS= read -r l; do [ -n "$l" ] && printf '        %s\n' "$l"; done
         fail "FEATURES.json: invalid entries (above)"; fi
  else
    fail "FEATURES.json: does not parse"
  fi
else
  skip "FEATURES.json: not present"
fi

# --- 1b. PASS entries carry their proof (v2.7 ledger: FEATURES.archive.json) -------
if [ -f FEATURES.json ] || [ -f FEATURES.archive.json ]; then
  run_ev records "$(gate_base)"
fi

# --- 2. every PENDING_REVIEW has a contract ----------------------------------
if [ -f FEATURES.json ] && [ -d "$CONTRACTS_DIR" ]; then
  # Python runs from a function: a here-document inside $( ) breaks bash 3.2 (macOS sh) when it holds backticks.
  _py2() { python3 - "$@" <<'PY'
import json, os, sys
d = json.load(open("FEATURES.json"))
out = [f["id"] for f in d.get("features", [])
       if f.get("status") == "PENDING_REVIEW"
       and not os.path.exists(os.path.join(sys.argv[1], f["id"] + ".md"))]
print(" ".join(out))
PY
  }
  missing=$(_py2 "$CONTRACTS_DIR")
  if [ -z "$missing" ]; then pass "every PENDING_REVIEW feature has a contract file"
  else fail "PENDING_REVIEW without a contract: $missing"; fi
else
  skip "PENDING_REVIEW/contract cross-check"
fi

# --- 3. STATE points at a real contract --------------------------------------
if [ -f "$STATE" ]; then
  ref=$(grep -o '[A-Za-z0-9._/-]*contracts/[A-Za-z0-9._-]*\.md' "$STATE" | head -1)
  if [ -z "$ref" ]; then skip "STATE.md names no contract"
  elif [ -f "$ref" ]; then pass "STATE.md current contract exists ($ref)"
  else fail "STATE.md points at a missing contract: $ref"; fi
else
  skip "STATE.md not present"
fi

# --- 4/5. skills and rules load ----------------------------------------------
if [ -d skills ]; then
  bad=""
  for s in skills/*/SKILL.md; do
    [ -f "$s" ] || continue
    head -1 "$s" | grep -q '^---$' && grep -q '^name:' "$s" && grep -q '^description:' "$s" || bad="$bad $s"
  done
  if [ -z "$bad" ]; then pass "skills: frontmatter valid (retrievable)"
  else fail "skills with bad frontmatter:$bad"; fi
else
  skip "no skills directory"
fi

# Rules live at the root in the kit, but behind a symlink merge in a consumer.
RULES_DIR=""
for d in rules .cursor/rules .agents/rules; do
  if [ -d "$d" ] && [ -n "$(ls "$d"/*.mdc 2>/dev/null)" ]; then RULES_DIR="$d"; break; fi
done
if [ -n "$RULES_DIR" ]; then
  bad=""
  for r in "$RULES_DIR"/*.mdc; do
    [ -f "$r" ] || continue
    head -1 "$r" | grep -q '^---$' && grep -q '^description:' "$r" && grep -q '^alwaysApply:' "$r" || bad="$bad $r"
  done
  if [ -z "$bad" ]; then pass "rules: frontmatter valid, will load (from $RULES_DIR)"
  else fail "rules with bad frontmatter:$bad"; fi
else
  skip "no rules found (looked in rules/, .cursor/rules/, .agents/rules/)"
fi

# --- resolve the active contract ---------------------------------------------
contract_file=""
if [ -n "$CONTRACT" ]; then
  contract_file="$CONTRACTS_DIR/$CONTRACT.md"
  [ -f "$contract_file" ] || contract_file="$CONTRACT"
elif [ -f "$STATE" ]; then
  ref=$(grep -o '[A-Za-z0-9._/-]*contracts/[A-Za-z0-9._-]*\.md' "$STATE" | head -1)
  [ -n "$ref" ] && [ -f "$ref" ] && contract_file="$ref"
fi

# --- 6. grounded paths exist (catches invented files) ------------------------
# Reads STRUCTURE, not prose: the Impact map section only, table rows only, first
# cell only. Scanning for [GROUNDED] anywhere also picks up Context and Decisions
# tables, and guessing which backticked token is a path misfires both ways.
if [ -n "$contract_file" ] && [ -f "$contract_file" ]; then
  # Python runs from a function: a here-document inside $( ) breaks bash 3.2 (macOS sh) when it holds backticks.
  _py3() { python3 - "$@" <<'PYEOF'
import re, sys, glob, os

text = open(sys.argv[1], encoding="utf-8").read().splitlines()

# isolate the Impact map section
start = None
for n, line in enumerate(text):
    if re.match(r"^##+\s+Impact map", line, re.I):
        start = n + 1
        break
if start is None:
    print("SKIP no Impact map section")
    raise SystemExit

section = []
for line in text[start:]:
    if re.match(r"^##+\s+", line):
        break
    section.append(line)

rows = [l for l in section if l.lstrip().startswith("|") and "[GROUNDED]" in l]
if not rows:
    if any(l.lstrip().startswith("-") for l in section):
        print("SKIP impact map not tabular")
    else:
        print("SKIP no [GROUNDED] rows")
    raise SystemExit

missing, malformed = [], []
for row in rows:
    cells = [c.strip() for c in row.strip().strip("|").split("|")]
    if not cells:
        malformed.append(row.strip()[:60]); continue
    m = re.search(r"`([^`]+)`", cells[0])
    if not m:
        malformed.append(cells[0][:60]); continue
    path = m.group(1).strip()
    if "*" in path:
        if not glob.glob(path):
            missing.append(path)
    elif not os.path.exists(path):
        missing.append(path)

if malformed:
    print("FAIL unparseable [GROUNDED] rows: " + "; ".join(malformed))
elif missing:
    print("FAIL paths do not exist: " + " ".join(missing))
else:
    print("OK %d [GROUNDED] path(s) verified" % len(rows))
PYEOF
  }
  result=$(_py3 "$contract_file")
  case "$result" in
    OK*)   pass "contract impact map: ${result#OK }" ;;
    SKIP*) skip "contract impact map (${result#SKIP })" ;;
    *)     fail "contract impact map: ${result#FAIL }" ;;
  esac
else
  skip "contract impact map (no active contract: name it in STATE.md or pass --contract)"
fi

# --- 7. diff is contained by the impact map ----------------------------------
if [ -n "$contract_file" ] && [ -f "$contract_file" ] && git rev-parse --git-dir >/dev/null 2>&1; then
  base=$(gate_base)
  if [ -z "$base" ]; then
    skip "diff containment (no base: pass --base, or run \`git remote set-head origin -a\`)"
  elif git rev-parse --verify -q "$base" >/dev/null && python3 "$TRACE" is-v27 "$contract_file"; then
    # v2.7 contract: only Impact map and Amendments rows declare files, and the impact
    # map may not grow since base without an amendment (D1-R safeguard b).
    state_dir=${HDIR:-$(dirname "$CONTRACTS_DIR")}
    run_trace contain "$contract_file" "$base" "$state_dir"
  elif git rev-parse --verify -q "$base" >/dev/null; then
    undeclared=""
    # Glob rows in the impact map (e.g. `tests/fixtures/**`) declare every file they match,
    # the same way check 6 already reads them.
    # Plain single-quoted python (no here-document inside $( ): bash 3.2, which is
    # macOS's sh, misparses that and runs the wrong branch).
    # shellcheck disable=SC2016  # the backticks are a Python regex, not expansion
    globs=$(python3 -c 'import re, sys
inside = False
for line in open(sys.argv[1], encoding="utf-8").read().splitlines():
    if re.match(r"^##+\s+Impact map", line, re.I):
        inside = True
        continue
    if inside and re.match(r"^##+\s+", line):
        break
    if inside and line.lstrip().startswith("|"):
        cell = line.strip().strip("|").split("|")[0]
        m = re.search(r"`([^`]+)`", cell)
        if m and "*" in m.group(1):
            print(m.group(1).strip())' "$contract_file")
    for f in $(git diff --name-only "$base"...HEAD 2>/dev/null); do
      grep -qF "$f" "$contract_file" && continue
      if [ -n "$globs" ] && printf '%s\n' "$globs" | python3 -c '
import sys, fnmatch
f = sys.argv[1]
sys.exit(0 if any(fnmatch.fnmatchcase(f, g.strip()) for g in sys.stdin if g.strip()) else 1)' "$f"; then
        continue
      fi
      undeclared="$undeclared $f"
    done
    if [ -z "$undeclared" ]; then pass "diff is contained by the contract impact map"
    else fail "changed but not declared in the contract:$undeclared"; fi
  else
    skip "scope containment (base $base unresolvable)"
  fi
else
  skip "scope containment (no active contract: name it in STATE.md or pass --contract)"
fi

# --- 8. RED was recorded, and failed for the right reason --------------------
if [ -n "$contract_file" ] && [ -f "$contract_file" ] && python3 "$TRACE" is-v27 "$contract_file"; then
  # v2.7: a recorded run, not a prediction or an unfilled template (F1).
  run_ev red "$contract_file"
elif [ -n "$contract_file" ] && [ -f "$contract_file" ]; then
  if grep -q 'RED (recorded before EXECUTE)' "$contract_file"; then
    if grep -qi 'N/A' "$(printf %s "$contract_file")" && grep -A4 'RED (recorded before EXECUTE)' "$contract_file" | grep -qi 'N/A'; then
      pass "RED: declared N/A (no behaviour change)"
    elif grep -A6 'RED (recorded before EXECUTE)' "$contract_file" | grep -qiE 'assert|expect|to (be|equal)|assertion'; then
      pass "RED: recorded and failed on an assertion"
    else
      fail "RED: recorded but no assertion-shaped failure — a test that never failed proves nothing"
    fi
  else
    skip "RED artifact (contract predates the recording format)"
  fi
else
  skip "RED artifact (no active contract: name it in STATE.md or pass --contract)"
fi

# --- 14. requirements trace to slices and contracts (v2.7) -------------------
if [ -n "$contract_file" ] && [ -f "$contract_file" ]; then
  erd_dir=${HDIR:-$(dirname "$CONTRACTS_DIR")}/erd
  run_trace trace "$contract_file" "$erd_dir"
else
  skip "traceability (no active contract: name it in STATE.md or pass --contract)"
fi

# --- 15. every criterion has a passing evidence row (v2.7) -------------------
if [ -n "$contract_file" ] && [ -f "$contract_file" ]; then
  run_ev evidence "$contract_file" "${HDIR:-$(dirname "$CONTRACTS_DIR")}"
else
  skip "evidence (no active contract: name it in STATE.md or pass --contract)"
fi

# --- 26. an independent review covers exactly this tree (v2.7, PENDING_REVIEW) ---
if [ -n "$contract_file" ] && [ -f "$contract_file" ]; then
  run_py "$HERE/harness_review.py" check "$contract_file" "${HDIR:-$(dirname "$CONTRACTS_DIR")}" "$(gate_base)"
fi

# --- 19, 21. changed tests are explained; claims cite passing evidence (v2.7) ---
if [ -n "$contract_file" ] && [ -f "$contract_file" ]; then
  pb=$(gate_base)
  if [ -n "$pb" ] && git rev-parse --verify -q "$pb" >/dev/null 2>&1; then
    run_py "$PROOF_PY" changed "$contract_file" "$pb" "${HDIR:-$(dirname "$CONTRACTS_DIR")}"
    run_py "$PROOF_PY" claims "$contract_file" "$pb" "${HDIR:-$(dirname "$CONTRACTS_DIR")}"
  else
    skip "changed tests and claims (no base: pass --base, or run \`git remote set-head origin -a\`)"
  fi
fi

# --- 18. deliverables; 22. findings register (v2.7, when the contract asks) ----
if [ -n "$contract_file" ] && [ -f "$contract_file" ]; then
  run_py "$HERE/harness_deliverables.py" deliverables "$contract_file" "${HDIR:-$(dirname "$CONTRACTS_DIR")}"
  run_py "$HERE/harness_deliverables.py" findings "$contract_file" "${HDIR:-$(dirname "$CONTRACTS_DIR")}"
fi

# --- 23. as-is ERD rules quote their sources; 24. divergences recorded (ONBOARD) ---
run_py "$HERE/harness_onboard.py" asis "${HDIR:-$(dirname "$CONTRACTS_DIR")}/erd"
run_py "$HERE/harness_onboard.py" diverge "${HDIR:-$(dirname "$CONTRACTS_DIR")}/erd"

# --- 25. the findings ledger is well-formed and append-only -----------------------
run_py "$HERE/harness_findings.py" check "${HDIR:-docs/harness}" "$(gate_base)"

# --- 11-13. tests: layout, plan and budget, focused/skipped, mocking (v2.7) ---
# Repo conventions in the AGENTS.md ```tests block override the kit defaults (CON-12),
# except the controls CON-13 makes non-overridable (focused tests, unexplained skips).
if [ -n "$contract_file" ] && [ -f "$contract_file" ] && [ -n "${base:-}" ]; then
  python3 "$TESTS_PY" notes "$contract_file" | sed 's/^/  /'
  run_tests layout "$contract_file" "$base"
  run_tests plan "$contract_file" "$base"
  run_tests focus "$contract_file" "$base"
  run_tests mocks "$contract_file" "$base"
else
  for c in "test layout" "test plan" "focused/skipped tests" "module-path mocking"; do
    skip "$c (no active contract and base: name it in STATE.md or pass --contract, and --base)"
  done
fi

# --- 16. merged work left in PENDING_REVIEW; 17. size budgets ------------------
if [ -f FEATURES.json ] && git rev-parse --git-dir >/dev/null 2>&1; then
  run_ev stale "$CONTRACTS_DIR" "$(gate_base)"
fi
run_ev size

# --- --run-verify: the active feature's own verify command ----------------------
if [ "$RUN_VERIFY" -eq 1 ]; then
  if [ -n "$contract_file" ] && [ -f "$contract_file" ]; then run_ev verify "$contract_file"
  else fail "--run-verify: no active contract"; fi
fi

# --- --prove: proof tests at base and head; 20. the API surface only grows -------
if [ -n "$contract_file" ] && [ -f "$contract_file" ]; then
  if [ "$PROVE" -eq 1 ]; then
    pb=$(gate_base)
    if [ -n "$pb" ] && git rev-parse --verify -q "$pb" >/dev/null 2>&1; then
      run_py "$PROOF_PY" prove "$contract_file" "$pb"
      run_py "$PROOF_PY" api "$contract_file" "$pb"
    else
      fail "--prove: no base (pass --base, or run \`git remote set-head origin -a\`)"
    fi
  else
    run_py "$PROOF_PY" pending "$contract_file"
  fi
fi

# --- 10. STATE inbox does not reference finished work ------------------------
# FEATURES.json rot is checked above; STATE.md rots the same way and nothing saw it.
if [ -f "$STATE" ] && [ -f FEATURES.json ]; then
  # Python runs from a function: a here-document inside $( ) breaks bash 3.2 (macOS sh) when it holds backticks.
  _py4() { python3 - "$@" <<'PYEOF'
import json, re, sys

text = open(sys.argv[1], encoding="utf-8").read().splitlines()
start = None
for n, line in enumerate(text):
    if re.match(r"^##+\s+Human-attention inbox", line, re.I):
        start = n + 1
        break
if start is None:
    print("SKIP no inbox section"); raise SystemExit

section = []
for line in text[start:]:
    if re.match(r"^##+\s+", line):
        break
    section.append(line)

feats = {f["id"]: f.get("status") for f in json.load(open("FEATURES.json")).get("features", [])}
try:  # v2.7: PASS entries live in the archive
    feats.update({f["id"]: f.get("status") for f in json.load(open("FEATURES.archive.json")).get("features", [])})
except (OSError, ValueError):
    pass

# Only ids that exist in this ledger can be stale. An id absent from the ledger is
# either planned work not yet created, or an id belonging to another repo, or part
# of a filename — none of which is rot. Flagging them was noise, not signal.
ids = set()
for line in section:
    stripped = re.sub(r"`[^`]*`", " ", line)          # drop backticked paths/filenames
    stripped = re.sub(r"\S*/\S*", " ", stripped)      # drop anything path-shaped
    for m in re.findall(r"\b[A-Z][A-Z0-9]+(?:-[A-Z0-9]+)*-\d{3}\b", stripped):
        ids.add(m)

done = sorted(i for i in ids if feats.get(i) == "PASS")
if done:
    print("FAIL inbox references work already PASS: " + " ".join(done))
else:
    print("OK inbox references only open work")
PYEOF
  }
  result=$(_py4 "$STATE")
  case "$result" in
    OK*)   pass "STATE inbox: ${result#OK }" ;;
    SKIP*) skip "STATE inbox (${result#SKIP })" ;;
    *)     fail "STATE ${result#FAIL }" ;;
  esac
else
  skip "STATE inbox (no STATE.md or FEATURES.json)"
fi

# --- 9. branch discipline -----------------------------------------------------
if git rev-parse --git-dir >/dev/null 2>&1; then
  cur=$(git branch --show-current 2>/dev/null || echo "")
  def=$(default_ref); def=${def#origin/}; guessed=""
  if [ -z "$def" ]; then
    # Unknown default: treat main and master as default, so dirty work there still fails (F6, D2).
    case "$cur" in main|master) def=$cur; guessed="; guessed: no origin/HEAD, origin/main or origin/master" ;; esac
  fi
  if [ -z "$cur" ]; then skip "branch discipline (detached HEAD)"
  elif [ "$cur" != "$def" ]; then pass "on a feature branch ($cur)"
  else
    if [ -z "$(git status --porcelain 2>/dev/null)" ]; then pass "on $def and clean$guessed"
    else fail "uncommitted implementation on the default branch ($def$guessed)"; fi
  fi
else
  skip "branch discipline (not a git repo)"
fi

# --- gate mode (ONBOARD O6): report-only until a human makes it blocking ------
state_file="${HDIR:-$(dirname "$CONTRACTS_DIR")}/STATE.md"
gate_mode=blocking
if [ -f "$state_file" ]; then
  gate_mode=$(python3 "$HERE/harness_onboard.py" mode "$state_file")
  mb=$(gate_base)
  if [ -n "$mb" ] && git rev-parse --verify -q "$mb" >/dev/null 2>&1; then
    run_py "$HERE/harness_onboard.py" modecheck "$state_file" "$mb"
  fi
fi

echo
if [ "$fails" -gt 0 ] && [ "$gate_mode" = report-only ] && [ "$blocks" -eq 0 ]; then
  echo "harness verify: REPORT-ONLY: $fails failure(s), $skips skipped"
  echo "(not blocking: Gate mode is report-only; a human sets it to blocking in $state_file)"
  exit 0
fi
if [ "$fails" -gt 0 ]; then
  echo "harness verify: $fails failure(s), $skips skipped"
  exit 1
fi
if [ "$gate_mode" = report-only ]; then
  echo "harness verify: green ($skips skipped; Gate mode is report-only)"
  exit 0
fi
echo "harness verify: green ($skips skipped)"
exit 0
