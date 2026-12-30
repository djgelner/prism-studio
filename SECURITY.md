# Security and scope

Run Prism on trusted source and assets. The local CLI launches Chromium via Playwright with its Chromium sandbox disabled and software WebGL enabled. The page router supplies local files from an allowlist. Run it in a clean environment without credentials, browser profiles or private files. The CLI and FFmpeg checks operate outside Docker.

The optional worker setup downloads packages and builds local images through a privileged Docker daemon. Review the [build steps and limits](WORKERS.md) before using it. Run `python3 bench.py audit` after setup. Rebuild an unexpected image from reviewed source instead of approving an unknown tag. Never mount your Docker socket into a worker.

The [tool review](REVIEW.md) and [advisory snapshot](workers/models/advisories.json) describe particular revisions. Check for current security fixes. Keep drafts and credentials outside version control.

Report security issues privately to the repository owner. If the GitHub Security tab offers private vulnerability reporting, use it. Include the revision, affected component and a minimal example with synthetic inputs. Leave private footage, access tokens and credentials out of reports.

## Game builds and repository reviews

Game HTML runs trusted bundled scripts and data URLs. The content policy denies external connections. Inspect the source before opening modified copies. The games can use browser storage or download data with a button. Saved flights accept bounded numeric runs in a strict JSON recipe. Only the Sunwake scene allows up to 32 KiB. Existing scenes retain the 8 KiB limit.

The [component harness](review/game/probes/README.md) includes project-specific experiments. Review new snapshots independently and never run untrusted code in the builder, a personal browser or an editor session. License inspection, lock checks and npm advisory reports do not certify an entire repository. Keep unpublished drafts and local snapshots outside distributed files.
