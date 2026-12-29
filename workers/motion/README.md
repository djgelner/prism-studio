# Remotion title motion

**Ready for noncommercial evaluation.** This worker uses Remotion 4.0.552 core to compute title motion and a timed transition. Prism draws each frame itself. The worker has no renderer, browser downloader, arbitrary composition runner or video encoder.

## Try it

From the Prism project root, run this against the built image.

```sh
printf '%s\n' '{"title":"LIGHT YEARS","fps":24,"frames":96}' | sh workers/motion/run.sh
```

The worker accepts a single UTF-8 JSON object up to 4,096 bytes. An empty object uses the example defaults. Use a one-line title of 1–80 characters, integer fps from 12 to 60 and 12–1,800 frames. Unsupported fields or out-of-range values yield a diagnostic on stderr and exit status 2. Treat the returned title as plain text.

The JSON response contains the title, fps, frame count and a `track` array. Each zero-based frame supplies `x` and `y` offsets from a title anchor in a 1920 × 1080 design, clockwise `rotation` in radians for a downward-positive Y axis, uniform `scale` and `opacity`. Remotion's spring slightly overshoots before settling. The eased `transition` rises from zero to one in the last quarter. Use it to reveal the next scene while the title exits. The opacity already accounts for that exit.

## Rebuild and verify

Use Python 3 and Docker with the managed Unix socket. Build access requires the official Node image and the npm registry. Runtime uses the local image only. Run tests without other simultaneous jobs of the same image.

```sh
python3 workers/motion/build.py
python3 workers/motion/test.py
```

The recipe fetches four pinned npm archives totaling 1,932,976 bytes and checks their SHA-512 integrity before Docker receives them. No package is unpacked on the host by the builder. The dependency stage runs offline with npm scripts disabled. The base image digest is pinned. The captured [npm audit](audit.json) found zero known issues in the locked npm tree. It does not cover the OS or prove safety.

[Recorded checks](checks.txt) identify the tested image and file hashes. Tests inspect a live job's Docker settings, validate motion at both limits and a custom duration, compare identical runs byte for byte and reject six malformed inputs. The launcher requests no network, no host mounts, no capabilities, no new privileges, UID and GID 1000, a read-only root, 8 MiB temporary scratch, 256 MiB memory, one CPU and a 32-process limit. It clears proxy values. The test verifies Docker configuration, not the host kernel's resource enforcement.

## License

The [Remotion license](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md) allows evaluation while the use remains noncommercial. Free eligibility also includes individuals, nonprofits and for-profit organizations with up to three employees. Other entities need a Company License outside that evaluation. Confirm eligibility before commercial use. Reselling or sublicensing a derivative of Remotion is restricted. The builder installs the dependency from npm and retains its license in the image. The packaged license text matched upstream Git blob `b0ad889f2b3eaee020de507ca6e98f1f1b664c9d`, SHA-256 `53e92b6560f26f9d913a8ac97e4861e013c99ee9164fa0b11c25d8a02672fc09`. Recheck terms when upgrading.
