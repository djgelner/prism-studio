#!/bin/bash
set -euo pipefail
tar -cf - --mode='u+rwX,go+rX' extracts/profile.py profile.json | bash probe.sh python:3.12-slim-trixie bash -c '
set -eu
cd /tmp; tar -xf -
python -I extracts/profile.py profile.json > ok
python -I -c "import json; p=json.load(open(\"profile.json\"));p[\"camera\"][\"far\"]=0;p[\"regions\"].pop();json.dump(p,open(\"bad.json\",\"w\"))"
python -I extracts/profile.py bad.json > bad || test "$?" -eq 1
python -I -c "import json; a,b=[json.load(open(x)) for x in [\"ok\",\"bad\"]];assert a[\"passed\"] and len(b[\"errors\"])==2;print(json.dumps([a,b]))"
'
