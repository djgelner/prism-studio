# Prism Game

Two self-contained games share Three.js and a way to test input against the finished file. Sunwake also shares its simulation with a new Prism film scene. The [review](../review/game/README.md) identifies exactly which tools contributed.

## Sunwake

![Sunwake title screen](proof/Sunwake.jpg)

Choose a course and start the plane. Use A and D, the arrow keys, or drag left and right. Steer the yellow line toward green. Clear seven of ten gates. Perfect hits and streaks score more. P pauses, R restarts. A personal best stays in the browser when storage is available.

Choose **Save replay** after a flight. The JSON includes a course, seed and run-length-encoded commands at 60 ticks per second. The 24-second timeline pads the finish with neutral input. The bundled movie uses autopilot. The [recorded browser run](proof/run.json) came from Playwright dragging the plane. Its [rendered result](proof/replay.jpg) independently shows 2,625 points. The film adds different cameras and a fixed mix timed for the first course. The later courses finish earlier and their gate sound timings will differ. Play mode produces its own gate sounds.

## Lumen

![The Lumen board](proof/lumen.jpg)

Light six beacons with 48 units of energy. Each price is the rounded length of the shortest route the navigation query found from your current position. Choose a price to move. A station becomes unavailable once visited. Restart at any time. The small robot uses the baked navigation paths, a rounded head, animation labels, particle bursts and a short mechanical sound. Routes and animation states are precomputed. There is no live map service.

## Build, play and render

Use the [Prism setup](../README.md#render-your-first-film) in a clean environment. Python 3.12 and the root Three.js install are sufficient to build both HTML files from committed assets. Tests add Node 24, Chromium and the Python packages. Choose fresh output names. Download the HTML and open it in a current browser with WebGL 2. Some preview panes restrict scripts or downloads.

```sh
python3 game/build.py work/Sunwake.html
python3 game/lumen/build.py work/Lumen.html
node --test game/sim.test.mjs
python3 -m unittest discover -s tests
python3 game/check.py work/Sunwake.html work/flight-qa
python3 game/lumen/check.py work/Lumen.html work/lumen-qa
python3 studio.py work/flight-qa/run.json --still 22.5 --size 540 -o work/replay.jpg
python3 studio.py work/flight-qa/run.json --size 720 -o work/replay.mp4
python3 project.py check work/replay.mp4
```

Substitute a saved game JSON in the two render commands for your own flight. Use `python3 project.py new airshow --scene sunwake` to make a film brief from the automated run. Check the shot, course and title first. The legacy four-film editor is unchanged.

## Modify the games

- Edit the gate offsets, ticks and thresholds in [flight-sim.js](../src/flight-sim.js). The plane, ocean, islands and cameras are in [flight-world.js](../src/flight-world.js). Change the film typography in [sunwake.js](../src/sunwake.js). Ship matching simulation and film versions for old replays.
- [Gate.glb](Gate.glb) is the indexed gate mesh. [Gate.ply](Gate.ply) is a second mesh export from rounded game coordinates. Rebuild the GLB, baked JS and bake report in a working copy with `npm ci --ignore-scripts --prefix game/bake` and `bash game/bake/run.sh`. This overwrites those three files. The Node permission model restricts file access. It is insufficient isolation for untrusted code.
- For Lumen, change the synthetic survey or obstacles in [lumen.mjs](../review/game/probes/node/lumen.mjs) and rebuild the map in the [test workspace](../review/game/probes/README.md). Check every station pair and solve the level again. The game ships [plain data](lumen/map.json).
- Keep a separate proof directory for each test run. The browser tests intercept the page at a synthetic local origin and advance the animation clock manually. They do not measure frame rate, interact with personal browser profiles, or establish compatibility with every file viewer. See [security](../SECURITY.md).

## Production record

The [gate measurements](proof/bake.json), [flight](proof/check.json), [puzzle](proof/lumen.json), [trace parser comparison](proof/trace.json), [master](proof/movie.json) and [screening copy](proof/screening.json) record the tested build. Both games carry embedded licenses. See [third-party terms](../THIRD_PARTY.md) before distributing variants.
