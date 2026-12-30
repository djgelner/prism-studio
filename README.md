# Prism Studio

Make short films, build playable 3D games and turn a recorded flight into a finished movie. Prism runs locally with Python, Three.js, Chromium and FFmpeg. You can play the examples in a browser without installing anything. The local renderer works without an AI account.

**[Play Sunwake](https://djgelner.github.io/prism-studio/sunwake/)** · **[Play Lumen](https://djgelner.github.io/prism-studio/lumen/)** · **[Watch the 24-second film](https://djgelner.github.io/prism-studio/#film)** · [Download source](https://github.com/djgelner/prism-studio/archive/refs/heads/main.zip)

<p align="center">
  <a href="https://djgelner.github.io/prism-studio/sunwake/"><img src="game/proof/Sunwake.jpg" width="48%" alt="Play Sunwake, a seaplane race through a tropical strait"></a>
  <a href="https://djgelner.github.io/prism-studio/lumen/"><img src="game/proof/lumen.jpg" width="48%" alt="Play Lumen, a route puzzle with six glowing beacons"></a>
</p>

| Game | How to play |
| --- | --- |
| [Sunwake](https://djgelner.github.io/prism-studio/sunwake/) | Choose one of three courses. Drag or steer with A/D or the arrow keys. Clear seven of ten gates. P pauses, R restarts. Choose **Save replay** at the finish. |
| [Lumen](https://djgelner.github.io/prism-studio/lumen/) | Tap a price to move your robot. Light six beacons with 48 energy. Only three of the 720 visiting orders succeed. |

Both games require WebGL 2. Visit the [arcade](https://djgelner.github.io/prism-studio/) to download either as a single HTML file for offline play. The [game guide](game/README.md) explains how to rebuild the games, change a course and test a level.

## Render your flight

A Sunwake replay records steering at 60 ticks per second. The film renderer runs those commands through the same simulation and changes the camera for chase, overhead and reverse shots. It renders a new 24-second H.264 video with an instrumental score, engine noise and gate effects timed to your course.

After [setup](#render-your-first-film), try the included ten-gate recording. Substitute your own downloaded JSON in both render commands to film your flight. Choose fresh output names for each run.

```sh
mkdir -p work
python3 studio.py game/proof/run.json --still 22.5 --size 540 -o work/finish.jpg
python3 studio.py game/proof/run.json --size 720 -o work/flight.mp4
python3 project.py check work/flight.mp4
```

[See the 2,625-point result](game/proof/replay.jpg) · [Read the automated flight test](game/proof/check.json) · [Inspect the three soundtrack timing checks](game/proof/course-audio.json)

The course uses a gate cut with three-bvh-csg, an indexed glTF mesh exported through glTF Transform, and debris animated from Rapier physics. The [gate test](game/proof/bake.json) measured a drop from 39,696 to 18,348 bytes for that asset, preserving the original positions and normals. These additions power Sunwake. The four existing film scenes retain their original designs.

## Three skills for Codex

| Skill | What it helps you do |
| --- | --- |
| [Prism Studio](.agents/skills/prism-studio/SKILL.md) | Plan an original film, author a scene, arrange sound and verify the exported MP4. |
| [Prism Game](.agents/skills/prism-game/SKILL.md) | Design and test a 3D game, bundle it for offline use or film a replay. |
| [Repo to Skill](.agents/skills/repo-to-skill/SKILL.md) | Review dependencies, test individual capabilities and [compile](docs/skillpack.md) a small skill with evidence linked to source revisions. |

Open the extracted project in Codex with its hidden `.agents` directory intact. If another session lacks the project, attach the source ZIP. The skills describe the workflow, and this repository supplies the code, fonts and audio. Try this prompt.

> Use Prism Studio and Prism Game. Render the saved Sunwake flight in game/proof/run.json. Show me a frame from the overhead shot, then render a 720p MP4 and check the final score and audio. Keep the export local.

## Render your first film

The tested setup uses Linux, Python 3.12, Node.js 24 with npm, Chromium or Google Chrome on PATH, and patched FFmpeg and ffprobe 7.1.6 or newer with libx264 and AAC. Docker is optional. The renderer runs trusted local scene code in Playwright with Chromium sandboxing disabled and software WebGL enabled. Use a clean environment without credentials. See [security notes](SECURITY.md).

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

## Five film scenes

<p align="center">
  <img src="docs/nightpost.jpg" width="48%" alt="Paper train carrying a letter through a snowy village at night">
  <img src="docs/umbra.jpg" width="48%" alt="The last point of sunlight at a solar eclipse">
</p>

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
- [Video review](REVIEW.md) and [game review](review/game/README.md) cover two lists of 20 projects. In the game review, 12 projects contributed to the builds or acceptance tests. Eight received narrower component tests. A [compact index](review/game/catalog/SKILL.md) links to the test scope and limits of each one.
- Run `python3 -m unittest discover -s tests` and `node --test game/sim.test.mjs` to check the templates, replay validation, game rules and review evidence. The [browser checks](game/README.md#build-play-and-render) exercise the built games.
- [Build the offline editor](docs/editor.md) if you want a single local HTML file for Bloom, Umbra, The Night Post and Zest. Use the CLI for Sunwake. The source ZIP omits rendered masters, generated HTML, Docker images and machine-specific runtimes. Get playable files and the movie from the [arcade release](https://github.com/djgelner/prism-studio/releases/tag/arcade-v1).

## License and contributions

Prism’s original code, project skills and documentation are available under the [MIT License](LICENSE). Third-party code, font files and other components have separate terms. The optional ComfyUI worker includes GPLv3 code. See [component licenses and credits](THIRD_PARTY.md) before redistribution.

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)
