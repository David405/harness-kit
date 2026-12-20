ev_base; ev_commit; rv_change; rv_ok
printf '%s' '[{"category":"maintainability","file":"src/a.ts","symbol":"<file>","snippet":"export const a = 1;","claim":"x"}]' > f.json
python3 "$KIT/scripts/harness_findings.py" record docs/harness review:FX-001 f.json >/dev/null
rm f.json; git add -A; git commit -qm "record review findings"
