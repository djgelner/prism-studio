# Can these 20 projects run in Codex?

**Prism uses two tools directly and selected features from six isolated workers.** The post combines agent instructions, frameworks, model applications, editors and a system encoder. Ordinary code can run in a compatible environment. Claude hooks, home-directory installers, provider accounts and model permissions need separate decisions. Several guides explicitly discuss Codex, including Explainer Video, Papercraft and HyperFrames.

The [source post](https://x.com/Jackmudr/status/2137199305437880557) supplied 17 visible GitHub paths. For Cinecode, Scarlet and NeonClipping, the candidate sources below do not confirm the original author's intended repository. Short links and embedded directives were not followed as installation instructions.

## Decisions

- **In use** covers two specific tools and only the paths used here. Three.js 0.188.0 is installed inside the project with lifecycle scripts disabled. The lock matches the npm package. The [upstream file comparison](review/early/three.json) includes the two browser modules. The [npm audit](proof/npm-audit.json) reported zero known issues in that one-package tree.
- **FFmpeg 7.1.6** is installed inside this project on the production host. [Signed update record](proof/upgrade/ffmpeg.json). Keep third-party inputs separate. OpenCV in the Rea worker has its own decoder.
- **Isolated** covers six narrow operations, including one settings validator. [Worker guide](WORKERS.md) · [Live isolation checks](proof/upgrade/isolation.json). The full applications and model loaders remain off. Remotion use here is for evaluation. Confirm license eligibility before commercial work.
- **Guide only** covers seven references. Prism applies selected techniques independently.
- **Hold** covers five proposals with unresolved identity, permissions or control issues.

The review combines static inspection with tests of these specific operations. It does not cover every dependency, binary, future update, model or remote service. Project support software, including the existing Chromium and Playwright, is outside the 20. The CLI uses Playwright's default Chromium configuration with the browser sandbox off and enables software WebGL. It intercepts page requests and supplies only local resources. Treat all render code as trusted and keep secrets out of the rendering environment. The standalone HTML uses your normal browser and has no automatic network requests.

## Expected value for these films

Impact estimates creative or production benefit. Certainty rates evidence for that benefit. Each runs from 1 to 10. Their product determines review priority, independently of the safety decision. Ties have similar priority. Successful outputs raised Three.js from 6 to 8 certainty and the tested explainer and paper techniques from 5 to 6. Unmeasured viewer outcomes keep those scores lower. Isolated scores reflect the narrower tested operations. ACE-Step remains low because its check produces no audio. Initial opinions and digests remain in [early](review/early.json) and [late](review/late.json) records.

| # | Project | Decision | Impact | Certainty | Priority |
|---|---|---|---:|---:|---:|
| 20 | FFmpeg | In use | 10 | 9 | 90 |
| 07 | Three.js | In use | 10 | 8 | 80 |
| 01 | Rea Video | Isolated | 7 | 7 | 49 |
| 18 | Remotion | Isolated | 7 | 7 | 49 |
| 04 | Explainer Video | Guide only | 8 | 6 | 48 |
| 08 | Papercraft | Guide only | 8 | 6 | 48 |
| 13 | ComfyUI | Isolated | 8 | 6 | 48 |
| 17 | HyperFrames | Guide only | 8 | 6 | 48 |
| 09 | ManimGL | Isolated | 6 | 7 | 42 |
| 14 | Voicebox | Isolated | 7 | 6 | 42 |
| 11 | Line Art Animation | Guide only | 7 | 5 | 35 |
| 05 | C++ 3D Styles | Guide only | 7 | 4 | 28 |
| 06 | MCP for Blender | Hold | 7 | 4 | 28 |
| 12 | Shorts Studio Skills | Guide only | 7 | 4 | 28 |
| 16 | Scarlet | Hold | 6 | 4 | 24 |
| 19 | NeonClipping | Hold | 6 | 4 | 24 |
| 10 | Claude Animation Skills | Guide only | 5 | 4 | 20 |
| 02 | Popost | Hold | 5 | 3 | 15 |
| 15 | ACE-Step | Isolated | 5 | 3 | 15 |
| 03 | Cinecode | Hold | 6 | 2 | 12 |

## Findings in post order

### 01 · Rea Video

**Isolated** · Python CLI and agent skill · Apache-2.0.

The installer tries the current Python environment first and can uninstall OpenCV to resolve conflicts. Audio separation can download models on first use. Optional visual analysis can send material to a provider.

Prism runs local shot and transition analysis on trusted constant-rate MP4 files. Remote analysis, OCR and model loaders are off.

The detector found both edits in the test fixture. Click a suggested cut in the player to inspect it. Camera moves can create false positives.

[1 README.md](https://github.com/JuneYaooo/rea-video/blob/ce560917a7df95ecef8435d7da338b0afe8ad55c/README.md#L60-L69) · [2 install_skill.sh](https://github.com/JuneYaooo/rea-video/blob/ce560917a7df95ecef8435d7da338b0afe8ad55c/scripts/install_skill.sh#L63-L93) · [3 pyproject.toml](https://github.com/JuneYaooo/rea-video/blob/ce560917a7df95ecef8435d7da338b0afe8ad55c/pyproject.toml#L10-L29) · [4 SKILL.md](https://github.com/JuneYaooo/rea-video/blob/ce560917a7df95ecef8435d7da338b0afe8ad55c/skills/rea-video/SKILL.md#L23-L33) · [5 LICENSE](https://github.com/JuneYaooo/rea-video/blob/ce560917a7df95ecef8435d7da338b0afe8ad55c/LICENSE) · [6 NOTICE](https://github.com/JuneYaooo/rea-video/blob/ce560917a7df95ecef8435d7da338b0afe8ad55c/NOTICE) · [7 shots.py](https://github.com/JuneYaooo/rea-video/blob/ce560917a7df95ecef8435d7da338b0afe8ad55c/rea_video/shots.py) · [8 transitions.py](https://github.com/JuneYaooo/rea-video/blob/ce560917a7df95ecef8435d7da338b0afe8ad55c/rea_video/transitions.py)


### 02 · Popost

**Hold** · Agent skill, CLI and editor · Custom Popost terms based on Apache-2.0.

The installer discovers agent folders and can write to shared skills. The workflow promotes its own services and some actions use credits. The license permits internal and client work while restricting resale and hosted access for others.

Low effort to study hook, structure and payoff on authorized examples. Keep accounts and paid processing off. Review provider data terms and any distribution plan before installing.

The examples show several adaptation formats. A controlled comparison on original scripts could show whether this improves retention.

[1 README.md](https://github.com/PopostAI/popost/blob/8c04777fce18e90ffbf8f6dc8de2f8db41d2b0ef/README.md#L114-L120) · [2 SKILL.md](https://github.com/PopostAI/popost/blob/8c04777fce18e90ffbf8f6dc8de2f8db41d2b0ef/skills/popost/SKILL.md#L48-L69) · [3 package.json](https://github.com/PopostAI/popost/blob/8c04777fce18e90ffbf8f6dc8de2f8db41d2b0ef/skills/popost/package.json) · [4 LICENSE](https://github.com/PopostAI/popost/blob/8c04777fce18e90ffbf8f6dc8de2f8db41d2b0ef/LICENSE)


### 03 · Cinecode

**Hold** · Ambiguous project name · Unresolved. Both candidates list MIT.

The post omits an owner and link. Both sarpstar/cinecode and zakariaf/cinecode fit the description. One describes agent hooks and optional voice services. The other uses a native canvas package and can send speech text to Gemini.

First match the post to an owner and exact release, then inspect that build. Keep both candidates disabled in the meantime.

Both document film workflows. A source link from the author and one private storyboard-to-draft test would narrow the uncertainty.

[1 README.en.md](https://github.com/sarpstar/cinecode/blob/610a8504f8348475ba788082deb576d3ea28348b/README.en.md#L150-L181) · [2 LICENSE](https://github.com/sarpstar/cinecode/blob/610a8504f8348475ba788082deb576d3ea28348b/LICENSE) · [3 README.md](https://github.com/zakariaf/cinecode/blob/ccf34912f89242e3a77dcd7129217d9a048f0d49/README.md#L70-L86) · [4 package.json](https://github.com/zakariaf/cinecode/blob/ccf34912f89242e3a77dcd7129217d9a048f0d49/package.json) · [5 LICENSE](https://github.com/zakariaf/cinecode/blob/ccf34912f89242e3a77dcd7129217d9a048f0d49/LICENSE)


### 04 · Explainer Video

**Guide only** · Animation templates and agent skill · MIT.

Codex is listed. Rendering can start a local server, run scene code and call FFmpeg. Its default Edge TTS path streams script text to an online service even though it needs no key.

Low effort. Apply the timing, safe areas and single focal point per beat in original scenes. Leave bundled scripts and speech services off.

The README links to 133 distinct style guides. The eclipse film tests the timing and layout guidance at phone size. Audience comprehension is unmeasured.

[1 README.md](https://github.com/doorlessai/explainer-video/blob/342e7a0d4ec2924d45d6bac742a09133706b5198/README.md#L220-L230) · [2 SKILL.md](https://github.com/doorlessai/explainer-video/blob/342e7a0d4ec2924d45d6bac742a09133706b5198/skills/explainer-video/SKILL.md#L40-L73) · [3 tts_align.py](https://github.com/doorlessai/explainer-video/blob/342e7a0d4ec2924d45d6bac742a09133706b5198/core/audio/tts_align.py#L55-L63) · [4 render-video.mjs](https://github.com/doorlessai/explainer-video/blob/342e7a0d4ec2924d45d6bac742a09133706b5198/core/render/render-video.mjs#L30-L38) · [5 package.json](https://github.com/doorlessai/explainer-video/blob/342e7a0d4ec2924d45d6bac742a09133706b5198/package.json) · [6 LICENSE](https://github.com/doorlessai/explainer-video/blob/342e7a0d4ec2924d45d6bac742a09133706b5198/LICENSE)


### 05 · C++ 3D Styles

**Guide only** · Native rendering recipes and skill · MIT with third-party exclusions.

The kit can unpack C++ source for compilation and execution. The README excludes third-party footage and audio from the MIT grant. Downloading the full library also costs about 1.1 GB.

Low effort to borrow lighting and movement ideas. For native rendering, review the source and build commands first and use an isolated compiler with resource limits.

Verified two recipes, including number 630. The full count is the publisher’s claim. A moving reflection test on an original subject would check how well a technique transfers.

[1 README.md](https://github.com/petergpt/cpp-3d-styles/blob/21d98c164488e72c8a36d21b4824247d39ea9118/README.md#L51-L62) · [2 503.json](https://github.com/petergpt/cpp-3d-styles/blob/21d98c164488e72c8a36d21b4824247d39ea9118/skills/code-to-video-cpp/library/recipes/503.json) · [3 630.json](https://github.com/petergpt/cpp-3d-styles/blob/21d98c164488e72c8a36d21b4824247d39ea9118/skills/code-to-video-cpp/library/recipes/630.json) · [4 styles.py](https://github.com/petergpt/cpp-3d-styles/blob/21d98c164488e72c8a36d21b4824247d39ea9118/skills/code-to-video-cpp/scripts/styles.py#L734-L737) · [5 LICENSE](https://github.com/petergpt/cpp-3d-styles/blob/21d98c164488e72c8a36d21b4824247d39ea9118/LICENSE)


### 06 · MCP for Blender

**Hold** · Blender add-on and MCP server · GPL-3.0-or-later per package metadata.

The add-on listens locally by default. Its socket has no authentication or encryption, and the bridge can execute arbitrary Python in Blender. Optional safe mode checks scripts. The quick installer can edit client settings.

Skip this bridge. For a specific scene, use a reviewed Blender script in a disposable workspace with no secrets or network access. A separate interactive setup would require substantial review.

Scene control is documented. Measure time saved over direct rendering on repeated revisions before reconsidering the bridge.

[1 README.md](https://github.com/ahujasid/mcp-for-blender/blob/ed60f22a78d1a30e57178622092dcb6bda0fa9e6/README.md#L48-L68) · [2 README.md](https://github.com/ahujasid/mcp-for-blender/blob/ed60f22a78d1a30e57178622092dcb6bda0fa9e6/README.md#L418-L425) · [3 addon.py](https://github.com/ahujasid/mcp-for-blender/blob/ed60f22a78d1a30e57178622092dcb6bda0fa9e6/addon.py#L2672-L2687) · [4 pyproject.toml](https://github.com/ahujasid/mcp-for-blender/blob/ed60f22a78d1a30e57178622092dcb6bda0fa9e6/pyproject.toml#L1-L16) · [5 LICENSE](https://github.com/ahujasid/mcp-for-blender/blob/ed60f22a78d1a30e57178622092dcb6bda0fa9e6/LICENSE)


### 07 · Three.js

**In use** · JavaScript 3D library · MIT.

The pinned three package has no runtime dependencies or install hooks. Its manifest, license and three main build files match upstream r188 Git blobs. Loaders still accept network URLs and third-party scene scripts run as code.

Low setup effort. Keep three@0.188.0 project-local with its lockfile and install scripts disabled. Use authored geometry and local assets. Retain the MIT notice when distributing the library.

The paper scene uses perspective projection and the beverage spot uses WebGL. Both completed full HD exports. Test frame time and graphics support on each new device.

[1 package.json](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/package.json) · [2 README.md](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/README.md) · [3 three.module.js](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/build/three.module.js) · [4 three.core.js](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/build/three.core.js#L45796-L45817) · [5 LICENSE](https://github.com/mrdoob/three.js/blob/ef8cc6431ec0caea30aa9326dcf5d55d83f77391/LICENSE)


### 08 · Papercraft

**Guide only** · Pop-up scene skill and templates · MIT.

The guide explicitly supports Codex. The capture helper serves a project folder on loopback and accepts tokenized frame uploads. External generation is optional and could expose references.

Low effort for art direction. Build original layered shapes with hinged rises, lit edges and tinted contact shadows. Keep the capture server and external media integrations off.

The Night Post uses hinged cutouts, perspective, layer shadows and printed edge highlights. Audience preference and the full upstream runtime remain untested.

[1 README.md](https://github.com/xikhar/papercraft/blob/d47993ebd53cb26e9ea9ad8af4a145ef8bfe033b/README.md) · [2 SKILL.md](https://github.com/xikhar/papercraft/blob/d47993ebd53cb26e9ea9ad8af4a145ef8bfe033b/skills/papercraft/SKILL.md#L50-L77) · [3 SKILL.md](https://github.com/xikhar/papercraft/blob/d47993ebd53cb26e9ea9ad8af4a145ef8bfe033b/skills/papercraft/SKILL.md#L110-L118) · [4 capture.py](https://github.com/xikhar/papercraft/blob/d47993ebd53cb26e9ea9ad8af4a145ef8bfe033b/skills/papercraft/scripts/capture.py#L105-L161) · [5 media-generation.md](https://github.com/xikhar/papercraft/blob/d47993ebd53cb26e9ea9ad8af4a145ef8bfe033b/skills/papercraft/references/media-generation.md#L20-L42) · [6 LICENSE](https://github.com/xikhar/papercraft/blob/d47993ebd53cb26e9ea9ad8af4a145ef8bfe033b/LICENSE)


### 09 · ManimGL

**Isolated** · Python animation engine · MIT.

The linked 3b1b project installs as manimgl. The manim package is a separate community edition. The loader executes Python scene modules, and the environment has many graphics and numerical dependencies.

Use ManimGL curve evaluation and easing through the isolated rose generator. No scene imports, TeX or arbitrary code.

The worker returned 3,073 samples for In Bloom. The full curve matched its analytic reference within 0.000001.

[1 README.md](https://github.com/3b1b/manim/blob/fafa083a4fb274bba9cabde0b6e2f50ba6da0622/README.md#L15-L37) · [2 setup.cfg](https://github.com/3b1b/manim/blob/fafa083a4fb274bba9cabde0b6e2f50ba6da0622/setup.cfg#L25-L66) · [3 module_loader.py](https://github.com/3b1b/manim/blob/fafa083a4fb274bba9cabde0b6e2f50ba6da0622/manimlib/module_loader.py#L38-L53) · [4 LICENSE.md](https://github.com/3b1b/manim/blob/fafa083a4fb274bba9cabde0b6e2f50ba6da0622/LICENSE.md) · [5 rate_functions.py](https://github.com/3b1b/manim/blob/fafa083a4fb274bba9cabde0b6e2f50ba6da0622/manimlib/utils/rate_functions.py) · [6 simple_functions.py](https://github.com/3b1b/manim/blob/fafa083a4fb274bba9cabde0b6e2f50ba6da0622/manimlib/utils/simple_functions.py) · [7 bezier.py](https://github.com/3b1b/manim/blob/fafa083a4fb274bba9cabde0b6e2f50ba6da0622/manimlib/utils/bezier.py)


### 10 · Claude Animation Skills

**Guide only** · Claude command collection · MIT.

The installer links every skill into the Claude skills directory by default and can replace existing links. It then runs npm and downloads browser tooling. Some visual styles also rely on third-party properties.

Low effort to adapt the contact-sheet and safe-area checks for original characters. Skip the shell installer. Porting any individual kit needs a separate dependency review.

The README describes automated checks on vertical scenes. Compare review time and missed overlays on a sample short.

[1 README.md](https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/README.md#L43-L58) · [2 install.sh](https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/install.sh) · [3 setup.sh](https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/kit/setup.sh#L49-L80) · [4 LICENSE](https://github.com/artemnovitckii/claude-animation-skills/blob/e225238a715e5533c0c8f1579eb159a2b849760a/LICENSE)


### 11 · Line Art Animation

**Guide only** · SVG and TypeScript kit with optional MCP · MIT.

The drawing modules have no declared runtime dependencies. The plugin adds an MCP file reader restricted to a list of kit paths. Its capture script starts headless Chrome with a debugging port.

Low effort. Use planted-foot timing, controlled line weight and palette shifts as drawing guidance. Skip plugin registration, preview dependencies and browser automation from this kit.

The published examples and palette logic address day-to-night contrast. Check silhouettes through twilight and frame-step any walking cycle for sliding feet.

[1 SKILL.md](https://github.com/JDhruv14/line-art-animation/blob/f9be468823ce9efa763be038dca1a90077d2404e/skills/line-art-animation/SKILL.md#L62-L76) · [2 daynight.ts](https://github.com/JDhruv14/line-art-animation/blob/f9be468823ce9efa763be038dca1a90077d2404e/lib/daynight.ts) · [3 package.json](https://github.com/JDhruv14/line-art-animation/blob/f9be468823ce9efa763be038dca1a90077d2404e/package.json) · [4 server.mjs](https://github.com/JDhruv14/line-art-animation/blob/f9be468823ce9efa763be038dca1a90077d2404e/mcp/server.mjs#L77-L88) · [5 capture.ts](https://github.com/JDhruv14/line-art-animation/blob/f9be468823ce9efa763be038dca1a90077d2404e/scripts/capture.ts#L35-L49) · [6 LICENSE](https://github.com/JDhruv14/line-art-animation/blob/f9be468823ce9efa763be038dca1a90077d2404e/LICENSE)


### 12 · Shorts Studio Skills

**Guide only** · Vertical video skills and engine · MIT for the repository, separate asset and renderer terms.

The shared installer copies four skills under the user’s home directory. The full video workflow adds Remotion, other tooling and potentially external providers. The featured game textures are excluded.

Low effort to apply caption timing and mobile overlay checks to original work. Leave game assets and installers out. Review Remotion’s terms before adopting its engine.

The caption guide gives measurable safe areas. The 1.8M number is a showcase claim and says little about expected performance. Validate with an actual phone preview.

[1 README.md](https://github.com/fahniazz/shorts-studio-skills/blob/63b9d9f9f1d3b43b1cd6a882bb12efff76cc15ee/README.md#L17-L20) · [2 README.md](https://github.com/fahniazz/shorts-studio-skills/blob/63b9d9f9f1d3b43b1cd6a882bb12efff76cc15ee/README.md#L58-L87) · [3 install.mjs](https://github.com/fahniazz/shorts-studio-skills/blob/63b9d9f9f1d3b43b1cd6a882bb12efff76cc15ee/install.mjs#L14-L42) · [4 SKILL.md](https://github.com/fahniazz/shorts-studio-skills/blob/63b9d9f9f1d3b43b1cd6a882bb12efff76cc15ee/skills/captions/SKILL.md#L24-L33) · [5 LICENSE](https://github.com/fahniazz/shorts-studio-skills/blob/63b9d9f9f1d3b43b1cd6a882bb12efff76cc15ee/LICENSE)


### 13 · ComfyUI

**Isolated** · Generative workflow application · GPL-3.0 text. Check each model and node separately.

Installed custom nodes can run Python before the server starts. Several packages float. Offline mode limits the front end and partner nodes but does not sandbox Python.

Prism runs the CPU ImageQuantize node on trusted PNG stills. The server, model loader and custom nodes stay off.

Each film has a 24-color print. The installed Pillow release has an ImageMath advisory. This path does not invoke ImageMath. Recheck GHSA-rr9w-vmjp-9cg9 on refresh.

[1 README.md](https://github.com/Comfy-Org/ComfyUI/blob/f0c5e28f8d8e083bff003c144175964b94e40eaf/README.md#L30-L47) · [2 main.py](https://github.com/Comfy-Org/ComfyUI/blob/f0c5e28f8d8e083bff003c144175964b94e40eaf/main.py#L185-L230) · [3 cli_args.py](https://github.com/Comfy-Org/ComfyUI/blob/f0c5e28f8d8e083bff003c144175964b94e40eaf/comfy/cli_args.py#L220-L225) · [4 requirements.txt](https://github.com/Comfy-Org/ComfyUI/blob/f0c5e28f8d8e083bff003c144175964b94e40eaf/requirements.txt) · [5 LICENSE](https://github.com/Comfy-Org/ComfyUI/blob/f0c5e28f8d8e083bff003c144175964b94e40eaf/LICENSE) · [6 nodes_post_processing.py](https://github.com/Comfy-Org/ComfyUI/blob/f0c5e28f8d8e083bff003c144175964b94e40eaf/comfy_extras/nodes_post_processing.py)


### 14 · Voicebox

**Isolated** · Speech synthesis and capture application · MIT code. Optional OmniVoice weights are noncommercial.

The backend references two Git dependencies without commit pins. Desktop dictation may need input permissions. Its optional MCP tools expose captures and voice profiles.

Inspect, level or trim approved WAV files. There is no microphone access, speech generation or voice cloning.

The worker leveled the 16-second Sound score for In Bloom. Its RMS target is distinct from perceived loudness.

[1 README.md](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/README.md#L143-L157) · [2 requirements.txt](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/backend/requirements.txt#L19-L32) · [3 README.md](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/README.md#L230-L240) · [4 README.md](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/README.md#L387-L392) · [5 LICENSE](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/LICENSE) · [6 audio.py](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/backend/utils/audio.py)


### 15 · ACE-Step

**Isolated** · Music generation model and Gradio app · Apache-2.0 code. Check model terms independently.

Missing checkpoints trigger model downloads without a specific revision. Gradio starts on loopback by default. The sharing example would create a public link.

Validate duration and sampler settings only. Music synthesis, downloads, sharing and the server stay off.

Configuration checks included a 16-second preset and rejected out-of-range settings. This gives no evidence about audio quality.

[1 README.md](https://github.com/ACE-Music/ACE-Step/blob/2571b814cadfee592e10db0daa14a629148981e9/README.md#L278-L305) · [2 README.md](https://github.com/ACE-Music/ACE-Step/blob/2571b814cadfee592e10db0daa14a629148981e9/README.md#L317-L327) · [3 gui.py](https://github.com/ACE-Music/ACE-Step/blob/2571b814cadfee592e10db0daa14a629148981e9/acestep/gui.py#L13-L34) · [4 pipeline_ace_step.py](https://github.com/ACE-Music/ACE-Step/blob/2571b814cadfee592e10db0daa14a629148981e9/acestep/pipeline_ace_step.py#L157-L180) · [5 requirements.txt](https://github.com/ACE-Music/ACE-Step/blob/2571b814cadfee592e10db0daa14a629148981e9/requirements.txt) · [6 LICENSE](https://github.com/ACE-Music/ACE-Step/blob/2571b814cadfee592e10db0daa14a629148981e9/LICENSE) · [7 data_sampler.py](https://github.com/ACE-Music/ACE-Step/blob/2571b814cadfee592e10db0daa14a629148981e9/acestep/data_sampler.py) · [8 gui.py](https://github.com/ACE-Music/ACE-Step/blob/2571b814cadfee592e10db0daa14a629148981e9/acestep/gui.py) · [9 components.py](https://github.com/ACE-Music/ACE-Step/blob/2571b814cadfee592e10db0daa14a629148981e9/acestep/ui/components.py) · [10 pipeline_ace_step.py](https://github.com/ACE-Music/ACE-Step/blob/2571b814cadfee592e10db0daa14a629148981e9/acestep/pipeline_ace_step.py)


### 16 · Scarlet

**Hold** · Desktop video editor, possible match · MIT for the candidate repository.

The post omits a link. Forward-Future’s editor matches the description. Packaged releases report usage to PostHog by default. Remote AI choices may send transcripts or frames. Optional connectors can grant upload access.

Medium effort after publisher confirmation. Disable reporting, leave accounts disconnected and test local transcription on a disposable recording before considering an edit list.

The candidate shows retake and pause review. Confirm the intended repository and compare suggested cuts with a human edit on the same interview.

[1 README.md](https://github.com/Forward-Future/scarlet/blob/e7bbd3cb070ea2e5858653a25d7e27082ec6a0ce/README.md#L28-L36) · [2 README.md](https://github.com/Forward-Future/scarlet/blob/e7bbd3cb070ea2e5858653a25d7e27082ec6a0ce/README.md#L66-L71) · [3 privacy.md](https://github.com/Forward-Future/scarlet/blob/e7bbd3cb070ea2e5858653a25d7e27082ec6a0ce/docs/privacy.md#L5-L40) · [4 package.json](https://github.com/Forward-Future/scarlet/blob/e7bbd3cb070ea2e5858653a25d7e27082ec6a0ce/package.json) · [5 LICENSE](https://github.com/Forward-Future/scarlet/blob/e7bbd3cb070ea2e5858653a25d7e27082ec6a0ce/LICENSE)


### 17 · HyperFrames

**Guide only** · HTML video framework, CLI and agent skills · Apache-2.0.

Codex is supported. The standalone skill launcher can run the latest CLI. The skill requests a usage event. Opt-outs and consent checks exist, and sign-in can link events to an account.

Low effort for reference use. Borrow time-based frames, editable copy and title margins. Keep the plugin and launcher off. A future runtime trial needs a pinned CLI, telemetry disabled and an isolated browser.

The skill defines a concrete frame and layout contract. A repeat render after a copy change would test its editing value. No HyperFrames CLI was run.

[1 README.md](https://github.com/heygen-com/hyperframes/blob/15f14933108dae49dc7bb3985a9189cd938aee26/README.md#L89-L103) · [2 SKILL.md](https://github.com/heygen-com/hyperframes/blob/15f14933108dae49dc7bb3985a9189cd938aee26/skills/hyperframes/SKILL.md#L6-L43) · [3 plugin-cli.mjs](https://github.com/heygen-com/hyperframes/blob/15f14933108dae49dc7bb3985a9189cd938aee26/skills/hyperframes/scripts/plugin-cli.mjs#L1-L4) · [4 client.ts](https://github.com/heygen-com/hyperframes/blob/15f14933108dae49dc7bb3985a9189cd938aee26/packages/cli/src/telemetry/client.ts#L121-L153) · [5 policy.ts](https://github.com/heygen-com/hyperframes/blob/15f14933108dae49dc7bb3985a9189cd938aee26/packages/cli/src/telemetry/policy.ts#L28-L53) · [6 LICENSE](https://github.com/heygen-com/hyperframes/blob/15f14933108dae49dc7bb3985a9189cd938aee26/LICENSE)


### 18 · Remotion

**Isolated** · React video framework · Custom. Free for individuals, nonprofits, for-profits up to three employees and qualifying evaluations. Other use needs a company license.

The renderer can download a browser automatically. Its Chrome launch arguments disable the browser sandbox. Compositions execute JavaScript. License eligibility depends on the entity.

Remotion 4.0.552 calculates frame timing for evaluation. Confirm license eligibility before commercial work. The renderer, browser download and arbitrary compositions are excluded.

The core spring and interpolation functions produced a 96-frame title track used in In Bloom. Repeated runs returned identical timing.

[1 README.md](https://github.com/remotion-dev/remotion/blob/753fb049b988e44bca962368405091b98b039134/README.md#L23-L28) · [2 LICENSE.md](https://github.com/remotion-dev/remotion/blob/753fb049b988e44bca962368405091b98b039134/LICENSE.md#L16-L43) · [3 package.json](https://github.com/remotion-dev/remotion/blob/753fb049b988e44bca962368405091b98b039134/packages/renderer/package.json#L5-L34) · [4 ensure-browser.ts](https://github.com/remotion-dev/remotion/blob/753fb049b988e44bca962368405091b98b039134/packages/renderer/src/ensure-browser.ts#L64-L102) · [5 open-browser.ts](https://github.com/remotion-dev/remotion/blob/753fb049b988e44bca962368405091b98b039134/packages/renderer/src/open-browser.ts#L248-L267)


### 19 · NeonClipping

**Hold** · Automatic vertical clipper, possible match · AGPL-3.0 for the candidate. Review source-sharing duties before hosting modifications.

The post omits a link and several repositories match. This candidate’s installer downloads the changing main branch. Its helper can upgrade yt-dlp daily and use configured browser cookies.

Medium to high effort after publisher confirmation. Skip the installer, freeze dependencies, disable updates and test only owned local files in isolation with no browser profile or publishing credentials.

The candidate documents vertical crops and captions. Confirm the owner, then measure caption errors and subject framing on one rights-cleared interview.

[1 README.md](https://github.com/iamajmeena/neonclipping/blob/e9732583995c924378c3e64bcd3567e19e0bfdf2/README.md#L1-L11) · [2 install.sh](https://github.com/iamajmeena/neonclipping/blob/e9732583995c924378c3e64bcd3567e19e0bfdf2/install.sh#L6-L46) · [3 ytdl.py](https://github.com/iamajmeena/neonclipping/blob/e9732583995c924378c3e64bcd3567e19e0bfdf2/ytdl.py#L8-L37) · [4 requirements.txt](https://github.com/iamajmeena/neonclipping/blob/e9732583995c924378c3e64bcd3567e19e0bfdf2/requirements.txt) · [5 README.md](https://github.com/iamajmeena/neonclipping/blob/e9732583995c924378c3e64bcd3567e19e0bfdf2/README.md#L280-L282) · [6 LICENSE](https://github.com/iamajmeena/neonclipping/blob/e9732583995c924378c3e64bcd3567e19e0bfdf2/LICENSE)


### 20 · FFmpeg

**In use** · Encoder, mixer and media inspector · Debian build GPL-2.0-or-later. Upstream licensing varies with build options.

Prism uses its own Debian security build of FFmpeg, ffprobe and eight matching libraries. The original system installation is unchanged.

Use the project commands on trusted generated frames, scores and exports. Keep security updates current. Separate untrusted media ingestion requires its own isolation.

The update verified the signed Debian security index, package hashes, extracted files and library paths. All four screening copies passed full decode. See proof/upgrade/ffmpeg.json.

[1 RELEASE](https://github.com/FFmpeg/FFmpeg/blob/n7.1.5/RELEASE) · [2 LICENSE.md](https://github.com/FFmpeg/FFmpeg/blob/n7.1.5/LICENSE.md#L1-L11) · [3 protocols.texi](https://github.com/FFmpeg/FFmpeg/blob/n7.1.5/doc/protocols.texi#L16-L23) · [4 InRelease](https://deb.debian.org/debian/dists/trixie/InRelease) · [5 InRelease](https://deb.debian.org/debian-security/dists/trixie-security/InRelease) · [6 InRelease](https://deb.debian.org/debian-security/dists/trixie-security/InRelease)

## Evidence index

[Early file digests](review/early/sources.json) · [Late file digests](review/late/sources.json) · [Post claim checks](review/early/checks.md) · [All decisions as JSON](review/registry.json) · [Encoding fixtures](review/late/roundtrip.json)
