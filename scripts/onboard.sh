#!/bin/sh
# onboard.sh — ONBOARD stages that a script can do; the agent does the rest (O3) and the
# human approves each stage (skills/harness-onboard/SKILL.md).
#
#   scripts/onboard.sh detect                 O1: stack, package manager, commands with their
#                                             sources, test layout, convention sources
#                                             -> <state>/onboard/DETECTED.md
#   scripts/onboard.sh baseline "<command>"   O2: run the repo's tests once, with the command the
#                                             human confirmed at O1 -> <state>/onboard/BASELINE.md
#   scripts/onboard.sh triage                 O4: facts and a proposal per open ledger entry
#                                             -> <state>/onboard/LEDGER_TRIAGE.md (changes nothing)
#   scripts/onboard.sh fingerprint <input>    O5: pre-existing findings (lint output or findings
#                                             JSON) -> baseline events in <state>/reviews/findings.events.jsonl
#
# <state> is $HARNESS_DIR, else docs/harness. Nothing here changes the repo's code.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
state=${HARNESS_DIR:-docs/harness}
case "${1:-}" in
  detect)   [ $# -eq 1 ] || { echo "usage: onboard.sh detect" >&2; exit 2; }
            exec python3 "$here/harness_onboard.py" detect "$state" ;;
  baseline) [ $# -eq 2 ] || { echo 'usage: onboard.sh baseline "<test command>"' >&2; exit 2; }
            exec python3 "$here/harness_onboard.py" baseline "$state" "$2" ;;
  triage)   [ $# -eq 1 ] || { echo "usage: onboard.sh triage" >&2; exit 2; }
            exec python3 "$here/harness_onboard.py" triage "$state" ;;
  fingerprint) [ $# -eq 2 ] || { echo "usage: onboard.sh fingerprint <lint output or findings.json>" >&2; exit 2; }
            exec python3 "$here/harness_findings.py" fingerprint "$state" "$2" ;;
  *)        sed -n '2,16p' "$0"; exit 2 ;;
esac
