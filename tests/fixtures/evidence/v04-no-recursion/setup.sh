# the feature's verify command runs the gate again, with --run-verify, on the same repo
ev_repo PENDING_REVIEW; ev_file "$(ev_row AC-1 Pass)" "$(ev_row AC-2 Pass)"
sed -i.b "s#bash tests/run.sh#sh $KIT/scripts/verify-harness.sh --run-verify --base origin/main#" FEATURES.json; rm -f FEATURES.json.b
ev_commit
rv_ok
