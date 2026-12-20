#!/bin/sh
# review-pack.sh — the packet a fresh reviewer gets, and nothing more (KIT-WORKFLOW-003B).
#
#   scripts/review-pack.sh <contract> [--base <ref>] [--out <file>]
#
# Writes one Markdown file with the review instructions and template, the contract, the evidence
# file, AGENTS.md and the diff against base, and none of the builder's notes or conversation.
# Prints its path, the Base commit and the Reviewed tree the reviewer copies into the record
# (docs/harness/reviews/<ID>.md). Finish all bookkeeping first: any later change moves the tree,
# and gate check 26 then asks for a new review.
set -eu
[ $# -ge 1 ] || { sed -n '2,12p' "$0"; exit 2; }
contract=$1; shift
base=""; out=""
while [ $# -gt 0 ]; do
  case "$1" in
    --base) shift; base=${1:-} ;;
    --out) shift; out=${1:-} ;;
    *) echo "review-pack: unknown argument: $1" >&2; exit 2 ;;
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
[ -n "$base" ] || { echo "review-pack: no base: pass --base" >&2; exit 2; }
id=$(basename "$contract" .md)
[ -n "$out" ] || out="${TMPDIR:-/tmp}/review-packet-$id.md"
exec python3 "$(dirname "$0")/harness_review.py" pack "$contract" "$base" "$out"
