# Prism Studio

Turn a short brief into an animated MP4 on your own machine. Prism pairs a [Codex skill](.agents/skills/prism-studio/SKILL.md) with a local renderer, editable scenes, original instrumental scores and video checks. You can run the renderer directly without an AI account.

[Download the project](https://github.com/djgelner/prism-studio/archive/refs/heads/main.zip) · [Read the skill](.agents/skills/prism-studio/SKILL.md) · [Production guide](PROJECT.md) · [Optional workers](WORKERS.md) · [Licenses](THIRD_PARTY.md)

<p align="center">
  <img src="docs/nightpost.jpg" width="48%" alt="Paper train carrying a letter through a snowy village at night">
  <img src="docs/umbra.jpg" width="48%" alt="The last point of sunlight at a solar eclipse">
</p>

## Play a game and render the replay

This working branch includes [Prism Game](game/README.md), a [game design skill](.agents/skills/prism-game/SKILL.md), a [review of 20 game repositories](review/game/README.md) and a [repository-to-skill compiler](docs/skillpack.md). The main branch download above may differ. Keep this working copy for the games.

<p align="center">
  <img src="game/proof/Sunwake.jpg" width="48%" alt="Seaplane navigating a tropical strait">
  <img src="game/proof/lumen.jpg" width="48%" alt="A robot planning a route to six beacons">
</p>

After setup, run `python3 game/build.py work/Sunwake.html` and `python3 game/lumen/build.py work/Lumen.html`. Open either HTML file in a WebGL 2 browser. Sunwake can save a flight as a Prism brief for a 24-second film.

## Use it in another Codex session

Clone the repository or extract the project ZIP, then open the folder containing `studio.py` in Codex. Keep the hidden `.agents` directory. It contains the project skill. Paste this prompt into the session.

> Use the Prism Studio skill at `.agents/skills/prism-studio/SKILL.md`. Check the local dependencies, then make a 16-second variation of The Night Post with the title “Last Train Home.” Show me a frame first, render the movie and check the export. Keep everything local.

If your session has no direct access to this repository, attach the ZIP. A copy of the skill alone describes the workflow. Rendering uses the code, fonts and audio in this repository.

## Render your first film

The tested setup uses Linux, Python 3.12, Node.js with npm, Chromium or Google Chrome on PATH, and patched FFmpeg and ffprobe 7.1.6 or newer with libx264 and AAC. Docker is optional. The renderer runs trusted local scene code in Playwright with Chromium sandboxing disabled and software WebGL enabled. Use a clean environment without credentials. See [security notes](SECURITY.md).

```sh
git clone https://github.com/djgelner/prism-studio.git
cd prism-studio
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install --only-binary=:all: -r requirements.txt
npm ci --ignore-scripts
python3 toolchain.py
```

If the media tools are missing or too old, use current OS packages. On Debian 13 amd64, `python3 toolchain.py update` can also fetch an authenticated project-local build when the matching packages are available. This requires curl, sqv and the Debian archive keyring.

```sh
python3 project.py new first-cut --scene nightpost
python3 studio.py work/first-cut/brief.json --still 1 --size 540 -o work/first-cut/proof.jpg
python3 studio.py work/first-cut/brief.json --size 360 -o work/first-cut/master.mp4
python3 project.py check work/first-cut/master.mp4
```

Open `work/first-cut/master.mp4`. The check decodes both tracks and reports format, duration and SHA-256. Change the title or accent in the job’s `brief.json` and render again with `--size 1080` and a fresh filename for a full-HD version. The size is the short edge in pixels. Each scene runs at 24 fps.

## Choose a starting point

| Brief | Format | Length | What to try |
| --- | --- | --- | --- |
| [sunwake](production/sunwake.json) | Landscape | 24 s | Render an automated seaplane run or [save a flight](game/README.md). |
| [nightpost](production/nightpost.json) | Landscape | 16 s | Follow an envelope through layered paper scenery. Change the seed to vary the snowfall. |
| [umbra](production/umbra.json) | Landscape | 16 s | Edit the text around a time-compressed eclipse. |
| [bloom](production/bloom.json) | Landscape | 16 s | Try 3, 5, 7 or 9 petals. See the [nine-petal brief](production/wild-light.json). |
| [zest](production/zest.json) | Portrait | 12 s | Change the fictional beverage label and accent in a five-shot WebGL spot. |

<p align="center">
  <img src="docs/bloom.jpg" width="64%" alt="An illuminated flower traced with fine curves">
  <img src="docs/zest.jpg" width="20.25%" alt="A bright orange fictional drink advertisement">
</p>

For a new story, run `python3 project.py new my-story --scene original`. This creates a plan and an asset ledger under `work/my-story`. Author the scene and its timing before rendering. The [skill](.agents/skills/prism-studio/SKILL.md) explains how to register it. Job folders are ignored by Git, so back them up separately.

## Optional tools

- [Worker setup](WORKERS.md) describes six isolated operations, including shot detection, curve sampling, audio leveling and palette reduction. Check the Remotion terms before building the optional timing worker or using it commercially.
- [Tool review](REVIEW.md) records the decisions for 20 candidates at the reviewed revisions. The registry is reference data. Only explicit setup commands install dependencies.
- [Build the offline editor](docs/editor.md) if you want a single local HTML file for the four scenes. The source distribution omits rendered masters, generated HTML, Docker images and machine-specific runtimes.

## License and contributions

Prism’s original code, project skill and documentation are available under the [MIT License](LICENSE). Third-party code, font files and other components have separate terms. The optional ComfyUI worker includes GPLv3 code. See [component licenses and credits](THIRD_PARTY.md) before redistribution.

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)
