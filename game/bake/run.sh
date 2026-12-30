#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
env -i PATH="$PATH" node --permission --allow-fs-read="$PWD" --allow-fs-write="$PWD/../Gate.glb" --allow-fs-write="$PWD/../proof/bake.json" --allow-fs-write="$PWD/../../src/flight-data.js" bake.mjs
