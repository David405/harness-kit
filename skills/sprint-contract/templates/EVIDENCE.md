# EVIDENCE — <FEATURE-ID>

> Written by the **executor** at VERIFY, committed at `docs/harness/evidence/<FEATURE-ID>.md`.
> Gate check 15 reads the Criteria table: a feature may be PENDING_REVIEW only when every AC in the
> contract's `criteria` block has exactly one row here and none says Fail.
> This file **is** the work log: no separate log is kept.

Branch `<feature-branch>` from `<default-branch>` at `<base-sha>`.

## Criteria

> One row per AC. **SHA** = the commit the run was made against (the base, for uncommitted work).
> **UTC** = ISO date or date-time. **Result** = Pass, Fail or Waived; Waived needs a reason in Note.
> Command cells must be rerunnable as written: the reviewer reruns at least one (REVIEW §0 step 9).

| AC | Command / check | Exit | Key result | SHA | UTC | Result | Note |
|---|---|---|---|---|---|---|---|
| AC-1 | `<command>` | 0 | <counts or the line that proves it> | <sha> | <2026-01-01T00:00:00Z> | Pass | |

## BASELINE / RED / GREEN

- **BASELINE** <utc> at `<sha>`: <command> → <counts>.
- **RED** <utc>: <command>, exit <n>, <counts>; each new test failed on its expectation, not in setup.
- **GREEN** <utc>: <command> → <counts>; baseline counts unchanged.

## Proof

> Paste `scripts/prove-fix.sh <contract>` output here. A claim citing `P-n` (gate check 21) needs
> Base verdict `assertion` and Head verdict `pass`.

| P | Proves | Base exit | Base verdict | Head exit | Head verdict | SHA | UTC |
|---|---|---|---|---|---|---|---|

## Changed tests

> Every existing test this change deletes, renames, moves or skips (gate check 19), with why.
> "Encoded insecure behaviour" is a reason; "was failing" is not.

| Test | Change | Why |
|---|---|---|

## Log

> What changed and how it was verified, in order. Enough for someone in a later session to pick
> the work up without this conversation.

- <change> — verified by <command / observation>

## Findings

| F | Severity | Finding | Status |
|---|---|---|---|

## Decisions taken in EXECUTE

<Amendments in the contract, by number, or "none".>
