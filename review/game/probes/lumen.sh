#!/bin/bash
set -euo pipefail
tar -C node -cf - --mode='u+rwX,go+rX' node_modules lumen.mjs | bash probe.sh node:24-bookworm-slim bash -c 'cd /tmp; tar -xf -; node lumen.mjs' | sed -n 's/^DATA //p'
