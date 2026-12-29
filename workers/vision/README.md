# Vision workers

These local images do two jobs. Rea Video finds likely shot boundaries. ManimGL produces a mathematical path and a transparent overlay for compositing. Neither accepts scripts, URLs, credentials or host paths as input. Both use standard input and output.

## Use in Prism

Run these commands from the studio root once the image IDs are pinned. Keep the output filenames new.

```sh
python3 bench.py rea < films/umbra.mp4 > cuts.json
printf '%s' '{"petals":7,"color":"#34DDB9","phase":0.8}' | python3 bench.py manim > rose.png
printf '%s' '{"petals":5,"format":"points"}' | python3 bench.py manim > curve.json
```

**Rea Video** uses the [pinned shot and transition modules](rea/sources.json). They measure thumbnail color and pixel changes, then classify boundaries. Prism supplies the OpenCV decoder and assumes a constant frame rate. Feed a single trusted MP4 with `ftyp` first, at most 64 MiB, 120 seconds, 3,600 frames, 60 fps and 8,294,400 pixels per frame. Keep both dimensions from 32 through 4,096 pixels and the aspect ratio between 1:4 and 4:1. Use a smaller constant-rate preview if needed. Variable-rate files may have inaccurate timing.

The return value has `fps`, `frames`, `duration`, `timebase` and `shots`. Shot times are in seconds. The first included frame is `start_frame` and the first excluded frame is `end_frame`. Check each suggestion against the actual footage. Camera motion, fades and repeated layouts can fool a detector. No transcription, OCR, model downloads, remote analysis, provenance classification or automatic editing is enabled. The OpenCV wheel uses its own video decoder, independent of the studio's host FFmpeg.

**ManimGL** uses the [pinned 3b1b modules](manim/sources.json). Its animation rate and math helpers are unchanged. The Bézier module retains the upstream evaluator and partial-path functions with unrelated imports and functions removed. Prism generates tangent-matched cubic segments for the polar rose `r = cos(nθ)` over `0 ≤ θ ≤ π`. ManimGL evaluates their points and applies the smooth playback curve. Prism's NumPy brush rasterizes the result, and Python's zlib compresses the PNG. The worker excludes Python scene loading, interactive graphics, arbitrary formulas and TeX.

| Optional key | Accepted values | Default |
| --- | --- | --- |
| petals | odd integer from 3 through 19 | 5 |
| phase | 0 through 1, before easing | 1 |
| color | six hex digits with a leading # | #FFB63D |
| format | png or points | png |

Empty input is valid. Keep JSON within 4,096 bytes. PNG output is transparent RGBA at 1280 × 720. Point output is JSON containing ordered `[x,y]` pairs in `points` with positive y up, origin at center and each coordinate between −1 and 1. The full path has 3,073 points including its closing point. A partial path has fewer points except near completion.

## Build and check

Use Linux x86-64, CPython 3.12 with pip, Docker BuildKit on the managed Unix socket and FFmpeg with libx264 for the synthetic test. From the studio root run the following commands.

```sh
python3 -I workers/vision/build.py both
python3 -I workers/vision/check.py
```

Replace `both` with `rea` or `manim` to rebuild one image. The build helper uses the pinned Docker base, checks vendor file hashes, obtains binary wheels by exact SHA-256 and stages only required files. Initial setup needs PyPI and the Docker base image. Docker build steps and worker runs have network access disabled. The default download cache is `workers/vision/work`. The two images can receive new IDs after a rebuild. Review the new receipts before updating Prism's local image pins.

[The recorded test](checks.json) compares the generated path to the analytic rose, checks a partial path and RGBA pixels, verifies the exact cuts of a three-color fixture and exercises rejected inputs. [A real master check](master-check.json) records the detector's guesses for Totality. [Wheel metadata](wheel-checks.json) records the selected releases. Each image is invoked by ID, with no bind mounts, under a non-root user, read-only filesystem, private scratch space, blank proxy settings, no added privileges, no capabilities and explicit resource limits.

Respect the upstream [Rea Video license](rea/vendor/LICENSE) and [notice](rea/vendor/NOTICE) and [ManimGL license](manim/vendor/LICENSE.md) when redistributing the included sources.
