#!/bin/bash
set -euo pipefail
tar -C node -cf - --mode='u+rwX,go+rX' node_modules exercises.mjs | bash probe.sh node:24-bookworm-slim bash -c 'cd /tmp; tar -xf -; node exercises.mjs'
