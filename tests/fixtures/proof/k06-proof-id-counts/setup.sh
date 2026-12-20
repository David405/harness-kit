vs_repo fixed real; echo 'Blocked sanctioned addresses (P-1).' > README.md; { echo; echo '## Proof'; echo; echo '| P | Proves | Base exit | Base verdict | Head exit | Head verdict | SHA | UTC |'; echo '|---|---|---|---|---|---|---|---|'; echo '| P-1 | AC-1 | 1 | assertion | 0 | pass | 0bba478 | 2026-12-19T10:00:00Z |'; } >> docs/harness/evidence/FX-001.md; git add -A; git commit -qm readme
rv_ok
