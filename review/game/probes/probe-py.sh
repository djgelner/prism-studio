#!/bin/bash
set -euo pipefail
tar -C extracts -cf - --mode='u+rwX,go+rX' asset.sh profile.py example.json | bash probe.sh python:3.12-slim-trixie bash -c '
set -euo pipefail
cd /tmp;tar -xf -;mkdir -p assets/data .claude
echo "{\"gates\":10}" >assets/data/test.json
input="{\"tool_input\":{\"file_path\":\"assets/data/test.json\"}}"
bash asset.sh <<< "$input"
echo "1 good=0"
echo "{" > assets/data/test.json
if bash asset.sh <<< "$input";then exit 1;else r=$?;test "$r" -eq 2;echo "1 bad=2";fi
python -I profile.py example.json
if python -I profile.py assets/data/test.json;then exit 1;else test "$?" -eq 1;fi
'
bash probe.sh prism-voicebox:1 python -I -B - <slices.txt
