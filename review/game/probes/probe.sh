#!/bin/bash
set -euo pipefail
docker run --pull=never --rm -i --network none --cap-drop ALL --read-only --security-opt=no-new-privileges --user 1000:1000 --pids-limit 70 --cpus=2 --memory 800m --memory-swap 800m --tmpfs=/tmp:rw,noexec,nosuid,nodev,size=420m,mode=1777 --log-driver=none --entrypoint=/usr/bin/env "$1" -i PATH=/usr/local/bin:/usr/bin:/bin HOME=/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 "${@:2}"
