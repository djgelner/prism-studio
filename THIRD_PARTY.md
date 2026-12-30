# Components and credits

The [MIT License](LICENSE) covers the original Prism Studio software, skill and documentation, except where an individual component gives different terms. Preserve the applicable license texts and notices when copying or distributing files. This inventory distinguishes the material in this repository from packages installed separately.

## Included material

| Component | Where to find it | Terms |
| --- | --- | --- |
| Rea Video | [Selected shot and transition code](workers/vision/rea/sources.json) | [Apache 2.0](workers/vision/rea/vendor/LICENSE) and [upstream NOTICE](workers/vision/rea/vendor/NOTICE) |
| ManimGL | [Curve and easing functions](workers/vision/manim/sources.json) | [MIT, 3Blue1Brown LLC](workers/vision/manim/vendor/LICENSE.md) |
| ComfyUI | [ImageQuantize excerpt](workers/models/comfy/sources.json) and [its adapter](workers/models/comfy/task.py) | [GNU GPL v3](workers/models/comfy/LICENSE). The source for this separate worker is included, with changes identified in the source. Distribute the worker under those terms. |
| Voicebox | [Audio utilities](workers/models/voicebox/sources.json) | [MIT, Voicebox Contributors](workers/models/voicebox/LICENSE) |
| ACE-Step | [Settings parser and duration calculations](workers/models/ace/sources.json) | [Apache 2.0](workers/models/ace/LICENSE). The source identifies the modifications. |
| Latin web fonts from Fontsource | [Anton](media/fonts/anton-LICENSE.txt), [DM Sans](media/fonts/dm-sans-LICENSE.txt), [Fraunces](media/fonts/fraunces-LICENSE.txt), [Space Grotesk](media/fonts/space-grotesk-LICENSE.txt) | SIL Open Font License 1.1, with individual copyright notices in the linked files |

Prism includes selected source as text and builds those workers as separate command-line programs. The [worker guide](WORKERS.md) documents their inputs and outputs. The [review](REVIEW.md) links to other projects for research. A reference does not include a license to use someone else's work.

The four starter WAV tracks were generated for Prism with OpenAI Sound. The preview stills come from the included starter scenes. They are supplied for use and remixing with the examples. Use your own cleared media for other projects and check any applicable service terms. In Bloom uses precomputed geometry sampled with ManimGL and a title timing track evaluated with Remotion.

## Installed separately

- [Three.js](https://github.com/mrdoob/three.js/blob/r188/LICENSE) uses MIT. The optional HTML builder embeds the installed package's license alongside the font notices.
- [Remotion](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md) has its own eligibility and commercial licensing rules. The optional [motion worker](workers/motion/README.md) installs it separately. Prism's license does not grant a Remotion license.
- [FFmpeg](https://ffmpeg.org/legal.html), Chromium, Playwright, Docker base images and Python and npm dependencies retain their own licenses. This Git repository does not distribute their executables, images or dependency caches. Check the terms of the exact builds you distribute.

## Game examples

Sunwake includes an instrumental track generated with OpenAI Sound, with a separate flight mix adding procedural effects. Lumen includes a short rendered noise effect. The original game geometry, animation data and music accompany the examples. Check rights for any replacement media.

The [game review](review/game/README.md) identifies upstream code licenses and the tested scopes. The npm lock files under game/bake and review/game/probes/node describe separately acquired build tools. The playable HTML embeds Three.js, font data and their license texts. The optional lab includes our own test fixtures and results. Upstream helper implementations, remote-control servers, editor plugins and model weights are excluded. The separately reviewed Blender helper is GPL-3.0. Preserve its own terms if copying it for private tests or redistribution.
