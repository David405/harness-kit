#!/bin/sh
# onboard.sh — ONBOARD stages that a script can do; the agent does the rest (O3) and the
# human approves each stage (skills/harness-onboard/SKILL.md).
#
#   scripts/onboard.sh detect                 O1: stack, package manager, commands with their
#                                             sources, test layout, convention sources
#                                             -> <state>/onboard/DETECTED.md
#   scripts/onboard.sh baseline "<command>"   O2: run the repo's tests once, with the command the
#                                             human confirmed at O1 -> <state>/onboard/BASELINE.md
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
  *)        sed -n '2,12p' "$0"; exit 2 ;;
esac
