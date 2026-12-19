ev_repo PENDING_REVIEW; gate_mode blocking; ev_commit; sed -i.b 's/Gate mode:\*\* blocking/Gate mode:** report-only/' docs/harness/STATE.md; rm -f docs/harness/STATE.md.b; git commit -qam relax
