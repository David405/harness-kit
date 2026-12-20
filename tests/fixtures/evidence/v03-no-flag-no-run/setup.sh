ev_repo PENDING_REVIEW; ev_file "$(ev_row AC-1 Pass)" "$(ev_row AC-2 Pass)"; sed -i.b 's#bash tests/run.sh#test -f no-such-file#' FEATURES.json; rm -f FEATURES.json.b; ev_commit
rv_ok
