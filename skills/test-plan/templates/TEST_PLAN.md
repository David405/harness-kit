## Test plan

> Approved with the contract. A test not listed here fails gate check 12; changing the list is an amendment.
> Behaviour = the test's name as the runner prints it. Kind: `behaviour` (budgeted) or `proof` (counted separately).
> Budget: <behaviour N, e2e N, integration N — from the AGENTS.md Tests block, or the kit defaults 12 / 5 / 4>.

| ID | Level | Behaviour | Traces to | Kind | Stand-ins | Why this level |
|---|---|---|---|---|---|---|
| T1 | unit | <refuses a key without the scope> | AC-1 | behaviour | <in-memory key store (fake)> | <pure decision, no I/O> |
| T2 | integration | <…> | AC-2 | behaviour | <real Postgres (test DB)> | <the constraint lives in the DB> |
| T3 | e2e | <…> | AC-1, AC-2 | proof | <local Paystack fake server> | <shows the criterion end to end for review> |

<!-- Over budget? Add one line and an Amendments row naming who approved it:
Exception: <what, and why it can't be cut> -->

<!-- No product tests (docs, gate fixtures)? Replace the table with:
Test plan: N/A — <reason> -->
