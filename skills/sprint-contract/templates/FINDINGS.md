# FINDINGS — <FEATURE-ID>

> At `docs/harness/findings/<FEATURE-ID>.md`. Gate check 22 reads it when the contract's
> deliverables block lists it (`sections: @findings`) or the profile is an audit.
> Ranked by severity. **Status** is how sure you are; **Outcome** is what was done:
> - `confirmed`: reproduced; **Proof** is a `P-n` from the contract's proof block or a PoC file in the repo
> - `suspected`: reasoned, not reproduced. Never present it as confirmed
> - `rejected`: looked into, not real; **Reason** says why (Outcome `n/a`)
> - Outcome `fixed`, `not fixed` or `accepted risk`; the last two need a **Reason** with the residual risk
> A claim citing `F-n` (check 21) counts only when it is `confirmed` and `fixed`.

## Findings

| F | Severity | Location | Status | Outcome | Proof | Reason |
|---|---|---|---|---|---|---|
| F-1 | High | `<src/broadcast.ts:42>` | confirmed | fixed | P-1 | |

## Checked, nothing found

> Areas examined with no finding, so coverage can be judged as well as hits. May say "none".

- <area>: <what was checked>
