mkrepo; printf '{"legend":{"status":["FAIL","PENDING_REVIEW","PASS"]},"features":[{"id":"FX-001","verify":"README has a concise section","status":"FAIL"}]}' > FEATURES.json; git checkout -q -b feat/x
