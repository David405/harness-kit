# AGENT LOG — <deliverable>

> Which agent did each step, what it produced, how it was verified, and what was corrected.
> Gate check 18 (with `sections: @agent-log`) needs at least one step and a "Verified by" in each.

## Steps

| Step | Agent / model | Produced | Verified by | Corrected or rejected (why) |
|---|---|---|---|---|
| 1 | <agent (model)> | <what it produced> | <evidence row, e.g. AC-2; or "reviewed by <human>"> | <what was wrong and changed, or "none"> |

## Session export

> Path to the exported session, kept beside this file **after a redaction pass** (secrets, tokens,
> personal data). Gate check 18 scans the file named by the manifest's `export:` and fails on a
> token or private key, naming the line, never the secret.

- `<docs/session-export.md>`
