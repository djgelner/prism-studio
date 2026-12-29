# Prism 02 · Local production

[Build the offline editor](docs/editor.md) · [Studio setup](README.md) · [Tool review](REVIEW.md) · [Runtime checks](proof/upgrade/isolation.json)

The screening room bundles four films, four 24-color prints, suggested cuts, rose curves and the title timing. It runs offline in a browser with no access to Docker. Prism's production commands run the six specific operations below in separate containers. The original production host had all six images and a private FFmpeg installation. A downloaded project contains the source, locks and build instructions. Machine-specific images and executables stay on the host.

## One command for a finished cut

From an already configured project, choose a new output folder. The example produces a short draft. Omit `--size 360` for full HD.

```sh
python3 project.py finish production/bloom.json work/first-bloom/exports/draft --size 360
```

Substitute a brief saved in the browser to render your own cut. The included `production/wild-light.json` is a nine-petal example. Use `--poster 10.6` to choose the print frame. To use a different authorized, matching-length PCM16 score, supply `--wav path/to/score.wav`. Voicebox inspects the score and levels a new input to a target of −20 dBFS RMS with peak protection. The four supplied mixes retain their original levels.

For In Bloom, the command regenerates the geometry and animation data, then compares it with the data used by the scene. Prism renders, encodes, fully decodes and checks the master and a smaller copy. Rea analyzes that copy. FFmpeg extracts a frame and ComfyUI posterizes it. The new folder contains `master.mp4`, `screening.mp4`, the editable brief, sound report, two decode reports, `art/print.png`, `art/cuts.json`, source hashes and checksums. A supplied WAV also produces `leveled.wav`. The folder only appears after success. Confirm the suggested transitions, check the frame on a phone, listen to the mix and verify rights before delivery.

## What runs

| Operation | Input | Output and constraints |
|---|---|---|
| [Rea Video](workers/vision/README.md) | Constant-rate MP4 up to 64 MiB | Suggested shots and transitions. Local OpenCV decoder, no transcription or external provider. |
| [ManimGL](workers/vision/README.md) | JSON with an odd petal count from 3 through 19 and optional progress | Transparent PNG or Bézier samples. The browser embeds 3, 5, 7 and 9 petals. No Python scenes or TeX. |
| [ComfyUI](workers/models/README.md) | Trusted still PNG up to 16 MiB in the project launcher | Real CPU ImageQuantize node, 2–256 colors. The component test launcher allows 32 MiB. No server, custom nodes or generation. |
| [Voicebox](workers/models/README.md) | PCM16 WAV up to 32 MiB | Inspect, level or trim mono edges. No speech synthesis, voice cloning, capture or dictation. |
| [ACE-Step](workers/models/README.md) | Settings JSON | Configuration check and latent frame count only. No music or model inference. This optional check is separate from finishing. The four films use OpenAI Sound. |
| [Remotion](workers/motion/README.md) | Title, frame count and frame rate as JSON | A timing track for evaluation. No automatic browser installation, composition execution or renderer. Confirm license eligibility before commercial use. |

### Individual operations

Use fresh filenames with shell redirection. The following examples run after setup. The first command creates a local job.

```sh
python3 project.py new samples --scene bloom
python3 studio.py nightpost --size 360 -o work/samples/draft.mp4
python3 bench.py rea < work/samples/draft.mp4 > work/samples/proof/edits.json
printf '%s' '{"petals":7,"phase":0.9}' | python3 bench.py manim > work/samples/proof/rose.png
python3 bench.py comfy 20 bayer-4 < work/samples/proof/rose.png > work/samples/proof/print.png
python3 bench.py voicebox inspect < media/bloom.wav
printf '%s' '{"audio_duration":16,"format":"wav"}' | python3 bench.py ace
printf '%s' '{"title":"New growth","frames":96,"fps":24}' | python3 bench.py remotion > work/samples/proof/motion.json
python3 bench.py extras work/samples/draft.mp4 10.5 work/samples/proof/post
python3 bench.py geometry > work/samples/proof/bloom-data.js
cmp src/bloom-data.js work/samples/proof/bloom-data.js
```

### Fresh machine

For the production commands follow [the renderer instructions](README.md) first. Run the following from the project root with the Python environment active. The tested platform is Debian 13 on x86-64, CPython 3.12, Docker with BuildKit and cgroup v2 on the local Unix socket, Chromium, npm, curl, sqv and the Debian archive keyring. Use a trusted Docker daemon. The build replaces the six local `prism-*:1` tags. Initial downloads need the Debian security repository, official Docker base images, npm, PyPI and PyTorch's CPU wheel index. No GPU or paid API is required.

```sh
python3 toolchain.py update
python3 toolchain.py
python3 bench.py build
python3 bench.py audit
```

The updater checks the Debian-signed security index, package digests, versions and library selection. It stores the two programs and eight libraries under `.runtime` and checks the hashes before each invocation. The command updates only Prism. Elsewhere install a supported patched OS build and skip the Debian update command. The security index may eventually retire these packages. If it does, use a supported platform package instead. FFmpeg is used on trusted local inputs. Rea's isolated OpenCV wheel contains its own decoder.

Each builder stages selected sources, checks pinned archives and installs inside Docker without network access during the install steps. Builds record local image IDs. Subsequent commands refuse missing or changed IDs. The `pin` command is for a reviewed manual rebuild only. Do not repin unknown or remote images. A new build can have new IDs. To inspect a production run, compare the local audit with the recorded [isolation report](proof/upgrade/isolation.json). On a fresh build, rerun the checks in the three linked worker guides.

### Safety limits

Prism passes media and JSON through standard input and output. Each job runs as UID 1000 with loopback only, a read-only root, no host directory mounts, no Docker socket, no capabilities, no new privileges, seccomp and private scratch space. A job is limited to 96 processes, two CPUs, 640–2,048 MiB memory and 100 seconds of execution. The individual component test scripts have their own, typically tighter, budgets. The production audit checks a live instance of each image. These controls reduce exposure. A container still shares the host kernel.

Use trusted production assets and reviewed code. [Pillow 13.0.0 has an unresolved ImageMath issue](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9). The ComfyUI adapter handles PNG conversion and quantization without that operation. See the [advisory snapshot](workers/models/advisories.json) before extending the workflow. The review excludes a complete audit of native or OS dependencies. The Chromium renderer runs outside these six workers with Playwright's sandbox defaults. Keep unknown sources, untrusted uploads and credentials out of it.

### Recheck the standalone editor

[Build the editor](docs/editor.md) before running this optional test.

```sh
python3 proof/test_studio.py work/browser-check
```

The test uses a new output folder, checks the four MP4 and PNG downloads against their source bytes, exercises shot jumps, edits four briefs and exports a nine-petal film. The [recorded result](proof/upgrade/browser.json) includes that export's full decode. WebCodecs H.264 availability depends on the browser.
