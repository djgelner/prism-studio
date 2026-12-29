# Contributing

Start with the [setup guide](README.md). Keep changes focused and describe the visible or functional effect. Use a new job under `work/` for each test. Only contribute work you have permission to share, and preserve the component licenses in [THIRD_PARTY.md](THIRD_PARTY.md).

Run `python3 -m unittest discover -s tests` from the project root. For rendering changes, render a still and a short draft, run `python3 project.py check` on the result and include the scene name and test platform in the pull request. For worker changes, run the component's checks and the isolation audit on a supported host. Include the upstream revision, applicable license and reason for changing any lockfile.

Keep private briefs, client material, local caches, installed dependencies and generated movies out of commits.
