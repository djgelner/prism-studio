# Three offline workers for Prism

Each image contains a small, reviewed section of one upstream project. These are CPU tools for post-production and settings checks. No model, server, plugin loader, voice capture, music generation or publishing service ships here.

## Use

Run these commands from the Prism directory. Inputs should be trusted local files that you have rights to process. Shell redirection overwrites the destination, so keep it separate from the original.

| Worker | Standard input | Result |
| --- | --- | --- |
| `comfy` | Static PNG, at most 32 MiB, 8,294,400 pixels and 8,192 pixels along either edge | PNG with reduced RGB palette and preserved alpha. Metadata is discarded. |
| `voicebox` | Mono or stereo 16-bit PCM WAV at 8–96 kHz, up to 32 MiB and 120 seconds | WAV at the same rate, or JSON when using `inspect` |
| `ace` | One JSON object up to 8,192 bytes | JSON with checked settings and a latent frame count. No audio is produced. |

### ComfyUI

```sh
python3 workers/models/run.py comfy 16 bayer-4 < still.png > indexed-look.png
```

The ComfyUI ImageQuantize algorithm runs on a real PyTorch CPU tensor. The first argument is a palette budget from 2 to 256 colors. The second can be `none`, `floyd-steinberg`, `bayer-2`, `bayer-4`, `bayer-8` or `bayer-16`. Defaults are 16 and `bayer-4`. The output is an RGB or RGBA image. Use this on stills and storyboards. Each frame would choose its own palette on a sequence.

### Voicebox

```sh
python3 workers/models/run.py voicebox inspect < take.wav
python3 workers/models/run.py voicebox -20 < take.wav > leveled.wav
python3 workers/models/run.py voicebox trim < mono.wav > trimmed.wav
```

`inspect` measures peaks and RMS on a linear scale, flags internal silence of two seconds or more and suggests quiet cut points near twelve-second intervals. It does not infer what anyone said. The default normalizer targets −20 dBFS RMS. Acceptable targets range from −48 to −6. Gain is constrained by a peak ceiling of 0.85 to preserve transients. This does not measure LUFS. Mono-only `trim` shortens quiet edges and fades the tail. It leaves internal pauses intact. Listen to the result before using it in an edit.

### ACE-Step

```sh
printf '%s\n' '{"audio_duration":12,"format":"wav"}' | python3 workers/models/run.py ace
```

The adapter validates numeric and enum settings against a subset of the pinned interface. It checks the actual Click defaults and round-trips the result through ACE-Step's DataSampler using a single private temporary file. Latent frame counts come from the upstream duration formula. This checks settings only. It cannot predict audio quality, model availability or exact rendered duration.

| Setting | Values | Default |
| --- | --- | --- |
| audio_duration | 0.1 to 240 seconds | Required |
| format | wav, mp3, ogg, flac | wav |
| infer_step | Integer from 1 to 200 | 60 |
| guidance_scale | 0 to 30 | 15 |
| scheduler_type | euler, heun, pingpong | euler |
| cfg_type | cfg, apg, cfg_star | apg |

The worker rejects unknown fields, duplicate keys and random duration. The 0.1-second minimum ensures at least one latent frame. The trimmed launcher refuses to start any service.

## Build and verify

Use Python 3.11 or later and Docker with BuildKit on Linux amd64. The launcher targets the managed local socket at `/var/run/docker.sock`. Python's Pillow package is needed only to check the PNG output in the host-side verification suite.

```sh
python3 workers/models/build.py all
python3 workers/models/verify.py
```

For an individual rebuild use `comfy`, `voicebox` or `ace` instead of `all`. The first build requires access to the digest-pinned Python base image and about 220 MiB of SHA-256-pinned wheels from PyPI and the PyTorch CPU index. Supply `--cache /path/to/writable/cache` to reuse verified wheels. The Docker build context contains only that worker's sources, dependencies and notices. BuildKit installs wheels with hash checks and networking disabled. No third-party source is imported by the host builder.

The launcher checks the local source fingerprint, then runs the inspected image ID without pulling. This detects a stale local build, and assumes a trusted local Docker daemon and image store. Each job runs as UID 65532 with a read-only root, a 32 MiB temporary filesystem, no network, no host mounts or ports, no capabilities and no privilege escalation. Docker receives limits of one CPU, 1.5 GiB RAM and 64 processes. The runner stops work after 75 seconds. The entrypoint clears inherited environment variables before Python starts. A nonzero exit with a rejection message means no usable output. Check format and limits, then retry from the original file.

## What would be needed for inference

- **ComfyUI** would need a separately reviewed runtime, locked model and frontend packages, sufficient memory and a licensed checkpoint. No arbitrary workflow or third-party node is accepted by this entry point.
- **Voicebox** would need a specific approved TTS engine with applicable commercial rights and locked dependencies. Consent and suitable handling of voice material are prerequisites for using an identifiable voice. Desktop input and capture permissions are unnecessary here.
- **ACE-Step** would need an explicitly requested model, suitable hardware, reviewed checkpoints, applicable rights and a separate implementation. This preflight cannot create a score.

Each subdirectory includes upstream source excerpts as inert text, source links at immutable commits, Git blob identifiers, the original license and a wheel manifest. The ComfyUI adapter and its included code use the accompanying GPL v3. Voicebox code uses MIT. ACE-Step code uses Apache 2.0. Transitive packages retain their own licenses. Inspect distribution obligations before distributing built images.

`evidence.json` records the tested image IDs, source fingerprints, inspected container settings, sample outcomes and rejection checks. Rebuilds can produce new image IDs. Run the verification command again after changing code or rebuilding.

## Dependency review on 28 December 2026

`advisories.json` records active PyPI advisories for the 13 distinct dependency versions, checking the PyTorch CPU wheel by its base release. This check excludes the base image, embedded libraries and host software. One known advisory surfaced.

**Pillow 13.0.0 is affected by [GHSA-rr9w-vmjp-9cg9](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) (CVE-2026-137940).** GitHub listed no patched version. [PyPI](https://pypi.org/project/pillow/) listed 13.0.0 as the latest release. The issue can crash applications that use particular ImageMath integer operations. The reviewed worker accepts only still PNG files and converts them to RGB or RGBA before quantization. Neither [the adapter](comfy/task.py) nor [the filter](comfy/vendor.py.txt) invokes ImageMath. That specific path is absent in this build. Continue using trusted assets. Recheck the advisory before extending format support or adding image operations. When a patched wheel is available, refresh the pinned wheel metadata and rerun the build and verification.

`isolation.json` records a second set of checks inside the workers. Run `python3 workers/models/probe.py` on Linux with cgroup v2 to compare the effective kernel controls with the tested settings. This read-only check uses each image with the same Docker limits and substitutes a fixed environment probe for the media command.
