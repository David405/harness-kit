ev_base; printf '## What changed\n\nx\n\n## Production differences\n\nx\n\n## Alerts\n\nx\n' > README.md; tm_file; manifest 'D-1 | file: THREAT_MODEL.md | sections: @threat-model' 'D-2 | file: README.md | sections: What changed, Production differences, Alerts' 'D-5 | human: add collaborator julien-uneven'; ev_commit
rv_ok
