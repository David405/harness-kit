# Suite review — <repo> — <date>

> Periodic, with the code audit. Findings only: fixes go through their own contracts.
> Inputs: the runner's JSON output (timings, results) over the last <N> CI runs, and the skip ledger.

## Summary

| Measure | Value | Previous |
|---|---|---|
| Tests (unit / integration / e2e / live) | | |
| Suite time (p50 / p95) | | |
| Flaky (failed then passed on retry) | | |
| Skips (with ledger ID / past their date) | | |

## Findings

| # | Kind | Test (file: name) | Evidence | Proposed contract |
|---|---|---|---|---|
| 1 | slow / flaky / duplicate / never fails / stale skip / drifted stand-in | | <run IDs, timings> | |

- **Never fails:** mutate the code under test (or delete the assertion's subject); a test that still
  passes proves nothing.
- **Drifted stand-in:** a fake whose behaviour no longer matches the real dependency (compare against
  the provider's sandbox or the real data source).
- **Outside the roots / over budget:** list files the gate would now fail, for an ONBOARD migration.

## Not changed, and why
