# THREAT MODEL — <system or change>

> Scope: <repo @ commit>, <what was modelled>. Written <date> from the code and the brief.
> Every threat ends in a mitigation (with the ID that proves it) or a finding (`F-n`).

## Assets

| Asset | Where it lives | Why it matters |
|---|---|---|
| <signing key> | <path / service> | <moves funds> |

## Actors

| Actor | Trust | Can reach |
|---|---|---|
| <API client> | untrusted | <POST /broadcast> |

## Trust boundaries

| # | From → to | What crosses |
|---|---|---|
| TB-1 | <internet → API> | <JSON request> |

## Entry points

| Entry point | Code | Boundary |
|---|---|---|
| <POST /broadcast> | `<src/routes/broadcast.ts>` | TB-1 |

## Threats

| # | Boundary | STRIDE | Threat | Mitigation or finding |
|---|---|---|---|---|
| T-1 | TB-1 | Tampering | <a sanctioned address is accepted> | <deny-list before broadcast (AC-2, P-1)> / <F-3> |

## Residual risk

- <what remains, likelihood, impact>

## Out of scope

> Controls deliberately not built here, still discussed: the risk, and what production would do.

- **<Authentication>:** <not in this exercise; any caller can broadcast. Production: …>
