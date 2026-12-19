#!/bin/sh
# prove-fix.sh — show that each proof test fails on the original code and passes on the fix.
#
#   scripts/prove-fix.sh <contract> [--base <ref>]
#
# For each line of the contract's ```proof block (P-n | proves: AC-n | files: … | cmd: …):
#   base: a clean git worktree at <ref>, with only the proof test files copied in. The command
#         must exit non-zero AND fail on an assertion, not a setup error (missing module, syntax
#         error, no tests found).
#   head: the same command in this working tree must exit 0.
# Prints a verdict per proof and a "## Proof" table to paste into EVIDENCE.md. Exit 1 on any
# failure. The worktree is always removed. Default base: origin/HEAD, else origin/main or
# origin/master.
set -eu
[ $# -ge 1 ] || { sed -n '2,13p' "$0"; exit 2; }
contract=$1; shift
base=""
while [ $# -gt 0 ]; do
  case "$1" in
    --base) shift; base=${1:-} ;;
    *) echo "prove-fix: unknown argument: $1" >&2; exit 2 ;;
  esac
  shift
done
if [ -z "$base" ]; then
  base=$(git symbolic-ref -q --short refs/remotes/origin/HEAD 2>/dev/null) || base=""
  if [ -z "$base" ] || ! git rev-parse --verify -q "$base" >/dev/null 2>&1; then
    base=""
    for r in origin/main origin/master; do
      if git rev-parse --verify -q "$r" >/dev/null 2>&1; then base=$r; break; fi
    done
  fi
fi
[ -n "$base" ] || { echo "prove-fix: no base: pass --base, or run \`git remote set-head origin -a\`" >&2; exit 2; }
exec python3 "$(dirname "$0")/harness_proof.py" prove "$contract" "$base" --report
