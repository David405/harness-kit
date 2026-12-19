# macOS: the temp dir is reached through a link (/var -> /private/var), so the runner's
# JSON paths and the process's working directory spell the same folder differently.
link="$(dirname "$PWD")/link"
ln -s "$PWD" "$link"
printf '%s' "{\"testResults\":[{\"name\":\"$link/test/unit/f.spec.ts\",\"assertionResults\":[{\"fullName\":\"a\"}]}]}" > before.json
printf '%s' "{\"testResults\":[{\"name\":\"$link/test/unit/f.spec.ts\",\"assertionResults\":[{\"fullName\":\"a\"},{\"fullName\":\"b\"}]}]}" > after.json
