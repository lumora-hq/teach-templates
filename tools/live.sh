#!/bin/sh
# Fetches the catalogue that Teach is given now into the folder live/, from its release on GitHub.
# Makes no folder if none has ever been put online. Any other answer stops, so that a bad moment on
# the network is never taken for "there is none".
set -eu
address="https://lumorahq.xyz/teach-templates/index.json"
answer="$(curl -sL --retry 3 -o live.json -w '%{http_code}' "$address?at=$(date +%s)")"
case "$answer" in
  200) number="$(python3 -c 'import json; print(int(json.load(open("live.json"))["catalogue"]))')" ;;
  404)
    if [ "$(gh release list --exclude-drafts --json tagName --jq '[.[]|select(.tagName|startswith("catalogue-"))]|length')" != 0 ]; then
      echo "Catalogues have been released, and yet none is online at $address. If one was just being put live, run its failed job again." >&2; exit 1
    fi
    echo "No catalogue is live yet."; rm -f live.json; exit 0 ;;
  *) echo "$address answered $answer." >&2; exit 1 ;;
esac
rm -f live.json
gh release download "catalogue-$number" --dir live
python3 tools/release.py verify live --number "$number" --published
echo "Catalogue $number is live."
