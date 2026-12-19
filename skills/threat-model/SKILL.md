---
name: threat-model
description: >-
  Writes THREAT_MODEL.md for a change or a system: assets, actors, trust boundaries, entry
  points, threats per boundary (STRIDE) each tied to a mitigation or a finding ID, residual
  risk, and what is deliberately out of scope. Use when a brief asks for a threat model,
  for security fixes, or when a change crosses a trust boundary. Gate check 18 enforces the
  sections when the contract's deliverables block lists `sections: @threat-model`.
---

# Threat model

> Kit-owned. Edit in the harness-kit repo, not in the consumer repo.

A threat model says what is worth protecting, from whom, where they can get in, and what was
done about each way in, including what was **not** done and why. It is written from the code
and the brief, not from memory: every entry point names a file or route.

## Steps

1. **Assets.** What an attacker wants: keys, funds, personal data, availability. One line each, with where it lives.
2. **Actors.** Who touches the system: users, operators, other services, an attacker with a stolen token.
3. **Trust boundaries.** Where data crosses from less trusted to more trusted (internet → API, API → signer, service → chain).
4. **Entry points.** Each route, queue, CLI or file input, with its path in the code.
5. **Threats.** For each boundary, walk STRIDE (spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege). Each threat row ends in a **mitigation** (with the AC or P-n that proves it) or a **finding** (`F-n` in the findings register).
6. **Residual risk.** What is still possible after the mitigations, and how likely.
7. **Out of scope.** Controls deliberately not built (authentication, rate limiting, key custody), and still discussed: what the risk is and what production would do.

## Rules

- A threat with neither a mitigation nor a finding ID is not finished.
- Mitigation claims ("blocked", "prevented") cite an ID with passing evidence: gate check 21 lints new lines.
- Unverified reasoning is a **suspected** finding, never a confirmed one (findings register, gate check 22).

## Template

`templates/THREAT_MODEL.md`
