# Reproduce optional component tests

The games already include generated data. This harness is for maintainers reviewing pinned code in a disposable environment. Keep the snapshots, packages, logs, staged files, generated Python and browser traces outside the repository. The first two directories below must be new. Start at the project root.

```sh
mkdir -p work/lab/probes
cp -R review/game/probes/. work/lab/probes/
cd work/lab/probes
npm ci --prefix node --ignore-scripts --no-fund --no-audit
bash probenode.sh
bash lumen.sh > new-map.json
cmp new-map.json ../../../game/lumen/map.json
```

The last two scripts require a reviewed local Docker image tagged node:24-bookworm-slim. The fixture runs in a temporary read-only, non-root container with no network, host mounts or capabilities. Input is sent over a pipe. See [probe.sh](probe.sh). Review the local image IDs before use. Mutable tags alone do not verify an image. `tone.py` and `sound.py` use locally installed Chromium and Playwright for Tone. Run those only in a clean account without credentials. The noise source is stochastic.

## Source tests

Acquire the specific files selected by [stage.py](stage.py) at the revisions in [the inventory](../sources.json), preserving paths below a snapshot folder numbered 1, 10, 11, 12, 16, 17, 18 and 19. The original tests used GitHub file reads. Keep license and notice files with your private snapshots. From `work/lab/probes`, run `python3 ../../../review/game/probes/stage.py SNAPSHOT_FOLDER`. It checks file IDs before writing a new extracts folder. Inspect each excerpt before continuing.

- Run `python3 pyslice.py` to construct the Python fixtures. Inspect the generated text. Run `bash probe-py.sh` for the asset hook, profile validator, mesh utilities, bone ordering, Unity request validation and Godot handler. The two local image tags used were python:3.12-slim-trixie and prism-voicebox:1 (Python with NumPy). The MESH line contains the PLY file as base64. Run `bash check-profile.sh` for the Sunwake camera and two semantic failures.
- In a disposable environment with Blender and Godot, review the staged bounds helper first. `mkdir -p home` and `bash checkmesh.sh` run headless imports of the included GLB. Blender explicitly executes the reviewed helper and disables file auto-execution. No editor plugin is installed. The local browser and native engines operate outside the containers.
- Copy the sanitized events.json from the game test into this working folder. Use the reviewed parser with `tar -cf - --mode='u+rwX,go+rX' extracts/trace.ts test-trace.mjs events.json | bash probe.sh node:24-bookworm-slim bash -c 'cd /tmp && tar -xf - && node --experimental-strip-types test-trace.mjs'`. Event counts vary across runs. The assertion compares all retained fields with a whole-document parse from that run.

The observations summarize particular runs. The live add-ons, model weights and servers were outside these checks.
