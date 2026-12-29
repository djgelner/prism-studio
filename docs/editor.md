# Build the offline editor

The [command-line renderer](../README.md) works without these steps. The browser editor embeds four 720p copies, stills, audio packets and a tool review into a local HTML file. You need the renderer dependencies, trusted media and the [optional workers](../WORKERS.md) for the prints and edit suggestions. Use a fresh checkout for this build. The proxy script and workers require unused output paths.

From the repository root, with the Python environment active and the workers already built and audited, run the following commands.

```sh
set -e
mkdir -p films
for scene in bloom umbra nightpost zest; do
  python3 studio.py "$scene" --size 720 -o "films/$scene.mp4"
done
bash console/proxies.sh
python3 bench.py extras console/bloom.mp4 10.6 console/cards/bloom
python3 bench.py extras console/umbra.mp4 8.63 console/cards/umbra
python3 bench.py extras console/nightpost.mp4 10.35 console/cards/nightpost
python3 bench.py extras console/zest.mp4 9.6 console/cards/zest
python3 assemble.py
```

The assembler regenerates `review/registry.json` and `REVIEW.md` from the included records. Keep edits to those files backed up. Open `Prism.html` in desktop Chrome or Edge, or run `python3 serve.py` and open the loopback address it prints. Stop the server with Ctrl+C.

Select a scene, choose **Remix film**, adjust text, color or seed and scrub the frame slider. Use **Save brief** to keep your settings. The editor needs WebCodecs H.264 for video export and WebGL 2 for Zest. Keep the tab visible while encoding. Test the resulting build with `python3 proof/test_studio.py work/browser-check`.
