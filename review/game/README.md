# Prism Game · 20 repository tests

The article supplied names. Its installation and workflow suggestions were treated as reference material. Each repository received a source and license check plus a practical test of a specific component. The [source inventory](sources.json) links file identities to repository commits. The [reviews](reviews.json) bind decisions to local evidence. Package tests use the exact locked package versions, which can differ from the current upstream default branch.

**12 contributed to the playable builds or automated tests.** Three.js already rendered Prism scenes and Playwright already drove its browser. Ten additional tools produced offline data for the games. The remaining eight were exercised in narrower experiments. Their results do not qualify entire applications or services for installation.

## Results in article order

| ID | Repository and code license | Scope | Result | Boundary |
|---|---|---|---|---|
| [01](catalog/references/01.md) | [Donchitos/Claude-Code-Game-Studios](https://github.com/Donchitos/Claude-Code-Game-Studios/tree/abc0de79d6ceb0b5d7aa693945849b3937afbe6a) · MIT | probe | The asset hook returned 0 for a valid level and 2 for malformed JSON. | Only the standalone hook ran. No persistent Claude hooks, agent permissions or project writes. |
| [02](catalog/references/02.md) | [mrdoob/three.js](https://github.com/mrdoob/three.js/tree/7b4ee9e12a5589b0fac0c9be5f73f5c7acf4c8ef) · MIT | runtime | Three.js 0.188.0 rendered both games and 576 frames of Sunwake. | Existing Prism dependency. WebGL 2 required. Software-rendered checks give no device frame-rate guarantee. |
| [03](catalog/references/03.md) | [pmndrs/react-three-fiber](https://github.com/pmndrs/react-three-fiber/tree/d23a8b4b6415ba8df3516a37d379c076c5343e28) · MIT | build | Fiber 9.8.2 moved a mesh from x 0 to 7. Its test renderer created the Lumen robot head. | Headless React updates only. The game consumes vertex arrays and runs without React. |
| [04](catalog/references/04.md) | [pmndrs/drei](https://github.com/pmndrs/drei/tree/cde4f6aedb2a8a2cc22ea6b6b5209ce4dca3d823) · MIT | build | Drei 10.7.9 produced a 3 by 2 by 1 box with 3,012 positions. The smaller shell is in the game. | Only the RoundedBox helper ran. Avoid remote asset presets and check mesh cost. |
| [05](catalog/references/05.md) | [takram-design-engineering/three-geospatial](https://github.com/takram-design-engineering/three-geospatial/tree/b012ad06d858fc035d88aacfd73f092f93c994e4) · MIT | build | Geospatial 0.9.1 round-tripped 120 m altitude within a micrometre. Lumen uses its local frame. | Atmosphere 0.19.1 stayed off. Its postprocessing 6.39.6 peer requires Three below 0.188. Sunwake uses an original shader. |
| [06](catalog/references/06.md) | [dimforge/rapier](https://github.com/dimforge/rapier/tree/475caa3ff4646fd9a796b67d14116256f4962bc7) · Apache-2.0 | build | Rapier 3D compat 0.21.0 simulated 20 pieces against a plane for 61 samples. First near-surface sample at 0.30 s, then rebound. | Static surface approximates water. No fluid simulation or general-purpose physics in the player. |
| [07](catalog/references/07.md) | [pmndrs/ecctrl](https://github.com/pmndrs/ecctrl/tree/e2cab804f9f15661a642e76f52d09f0b2db63f35) · MIT | build | Ecctrl 2.0.2 matched six fixture states. Lumen uses a 64-entry lookup for idle, running and landing. | Resolver only. Lumen has its own path follower. A full third-person physics controller remains untested. |
| [08](catalog/references/08.md) | [isaac-mason/recast-navigation-js](https://github.com/isaac-mason/recast-navigation-js/tree/8a2ece9f8b4947fcb328e17c7ac76c41744021b3) · MIT | build | Recast Navigation 0.44.0 detoured around a wall. All 42 directed routes passed sampled obstacle checks. Three of 720 visiting orders win. | Static map. Rebuild the navigation data when moving walls or stations. No live enemy pursuit. |
| [09](catalog/references/09.md) | [gkjohnson/three-bvh-csg](https://github.com/gkjohnson/three-bvh-csg/tree/7d33b1885fce105694196af65ed9e9ba814b882a) · MIT | build | three-bvh-csg 0.0.19 left the centre open, intersected the rim and missed outside. Both engines read 540 triangles. | This geometry passed. Test each new cut for broken edges. No runtime demolition. |
| [10](catalog/references/10.md) | [img2threejs/img2threejs](https://github.com/img2threejs/img2threejs/tree/16a211aee2b0466888be6700e42deb4794ce770b) · Apache-2.0 | probe | The v2 validator accepted the Sunwake camera profile and rejected a missing gate region and an invalid far plane. | Schema validation only. No photo reconstruction, model calls or production of the six passes. |
| [11](catalog/references/11.md) | [microsoft/TRELLIS.2](https://github.com/microsoft/TRELLIS.2/tree/75fbf0183001ed9876c8dbb35de6b68552ee08bd) · MIT | probe | TRELLIS.2 mesh utilities round-tripped 589 vertices and 540 faces. Independently unpacked and compared every coordinate and index. | No image-to-3D inference. Upstream requires an NVIDIA GPU with at least 24 GB, unavailable here. Recheck model terms. |
| [12](catalog/references/12.md) | [VAST-AI-Research/UniRig](https://github.com/VAST-AI-Research/UniRig/tree/6793c6640ff01c8fb389f3993434124bb43d2933) · MIT | probe | UniRig Order sorted a synthetic hierarchy into root, engine and prop. The missing part received a fallback name. | No automatic rigging, skinning or checkpoint loading. Generation calls for a CUDA GPU with at least 8 GB. |
| [13](catalog/references/13.md) | [donmccurdy/glTF-Transform](https://github.com/donmccurdy/glTF-Transform/tree/18cd42c548ffce8b7697fada34bd334816a86c33) · MIT | build | glTF Transform core 4.5.1 wrote a gate of 18,348 bytes versus 39,696 unindexed. Positions and normals matched exactly after expansion. | The 53.78 percent saving came from explicit indexing in this asset. No general compression ratio is implied. |
| [14](catalog/references/14.md) | [Alchemist0823/three.quarks](https://github.com/Alchemist0823/three.quarks/tree/9d0445c5949c7da570f412ad7007efecd0357886) · MIT | build | three.quarks 0.18.0 peaked at 29 particles then expired. Lumen plays a separate baked 26-particle burst on arrival. | Fixed effect. No runtime emitter, external presets or textures. |
| [15](catalog/references/15.md) | [Tonejs/Tone.js](https://github.com/Tonejs/Tone.js/tree/1c08fdaf778c36cdacca45cbabd145a36750bc72) · MIT | build | Tone.js 15.1.22 rendered 11,025 samples with silent margins. Lumen uses a 4,410-sample effect. | Nonmusical sound only. Sunwake music came from Sound. Fresh noise samples may differ. |
| [16](catalog/references/16.md) | [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender/tree/b4b723bbe1f26c3c24ac14802c31eabddc50b0d9) · GPL-3.0 | probe | The extracted Blender MCP bounds helper on Blender 4.3.2 measured 7.12 by 0.46 by 7.12 with 540 faces. | No add-on installation, socket or remote Python. The GPL helper stays outside the distributed source. |
| [17](catalog/references/17.md) | [CoplayDev/unity-mcp](https://github.com/CoplayDev/unity-mcp/tree/bfc882ade43efd64261a285a0e9fd0ba9f5fcf8f) · MIT | probe | Unity MCP normalized MeshRenderer and a BoxCollider with trigger properties. It rejected two malformed requests. | Only request normalization ran. Unity Editor was unavailable. No bridge, scene write or Unity build. |
| [18](catalog/references/18.md) | [hi-godot/godot-ai](https://github.com/hi-godot/godot-ai/tree/584e646cd614df0a50e2e69e4bae757d0951438f) · MIT | probe | Godot AI emitted the expected command to a stub. Native Godot 4.6.3 separately loaded 540 triangles at 7.12 by 7.12 by 0.46. | The importer is real. The plugin transport was simulated. No editor connection or plugin execution. |
| [19](catalog/references/19.md) | [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp/tree/c8b74b6ef217e6471ead2cb8eeb490b365ad89ae) · BSD-3-Clause | probe | The Chrome DevTools MCP parser matched all 2,824 events at 13 per batch and rejected a truncated document. | Parser only. No MCP server, personal profile or live remote debugging session. No performance benchmark. |
| [20](catalog/references/20.md) | [microsoft/playwright](https://github.com/microsoft/playwright/tree/610a3862786b886678c938ecef6cd3ede3372b97) · Apache-2.0 | test | Playwright 1.62.0 drove a 2,625 point flight and its replay, two puzzle wins and a loss. No external page requests or JS exceptions. | Existing Prism dependency. Chromium used an intercepted local page. No actual mobile device or human playtest. |

## What to reuse first

Impact estimates the value to future game and film projects. Certainty rates the strength of this evidence for that value. Both run from 1 to 10. The product orders suggestions and has no statistical meaning. Tied entries are comparable. A high score for an editor check covers only the demonstrated operation.

| Priority | Impact × certainty | Capability | Input or dependency |
|---|---|---|---|
| 90 | 10 × 9 | 02 · WebGL scenes | Share geometry and cameras across browser play and CLI rendering. |
| 90 | 10 × 9 | 20 · Playable acceptance tests | Drive the standalone HTML with a controlled clock and inspect downloads and results. |
| 81 | 9 × 9 | 13 · Compact GLB export | Share identical vertex attributes, write an indexed GLB and read it back. |
| 72 | 9 × 8 | 06 · Rigid body animation | Bake reusable shard positions and rotations at 30 Hz. |
| 72 | 9 × 8 | 08 · Navigation around walls | Bake every path between a set of reachable points. |
| 64 | 8 × 8 | 09 · Boolean mesh cuts | Subtract a cylinder from a solid gate blank. |
| 56 | 8 × 7 | 14 · Particle bursts | Sample a deterministic particle effect into playback frames. |
| 56 | 8 × 7 | 16 · Blender geometry audit | Read the gate in a clean Blender process and measure its bounds. |
| 49 | 7 × 7 | 05 · Local map coordinates | Convert seven synthetic WGS84 points into a local playfield in metres. |
| 49 | 7 × 7 | 19 · Trace analysis | Parse a sanitized browser trace in small batches and compare every field. |
| 48 | 8 × 6 | 18 · Godot scene handoff | Form a cylinder subtraction request and independently check GLB import. |
| 42 | 6 × 7 | 03 · React scene authoring | Create a scene tree offline and extract reusable geometry. |
| 42 | 6 × 7 | 04 · Rounded geometry | Generate the Lumen robot shell with a rounded box. |
| 42 | 6 × 7 | 15 · Offline sound effects | Render pink noise and shape a short mechanical switch effect. |
| 36 | 6 × 6 | 01 · Asset validation | Validate a local JSON asset in a disposable project before browser testing. |
| 36 | 6 × 6 | 07 · Character animation states | Resolve ground, movement and jump flags into animation labels. |
| 30 | 6 × 5 | 10 · Render profile checks | Validate a planned browser render profile and its required regions. |
| 28 | 7 × 4 | 11 · Mesh interchange | Export and read the baked gate geometry as binary PLY. |
| 21 | 7 × 3 | 12 · Bone ordering | Group named bones and recover a fallback name for an unknown part. |
| 15 | 5 × 3 | 17 · Unity component requests | Check the component list before an editor request. |

## Evidence and scope

- **Runtime** means shipped code. **Build** means a dependency produced geometry, motion, a lookup table, paths or sound before packaging. **Test** covers automated checks on the finished files. **Probe** identifies a component test with no ongoing dependency in the games.
- [Sunwake](../../game/README.md) uses Three.js with precomputed Rapier, three-bvh-csg and glTF Transform data. [Lumen](../../game/lumen/play.js) uses Three.js with seven additional build tools. [Browser tests](../../game/proof/check.json) and [puzzle results](../../game/proof/lumen.json) cover the packaged files. The game and film use distinct cameras and a shared flight simulation.
- [Observations](observations.json) include component outputs, the blocked atmosphere dependency and two npm audit snapshots. No known advisories were reported for the two optional lockfiles at review time. A clean audit does not cover malicious behavior, future advisories, hardware drivers, model weights or license compatibility.
- [The harness](probes/README.md) documents the execution boundaries. Reviewed Node, Python and shell fixtures used temporary networkless Docker containers. The gate build used restricted Node access. Native Blender, Godot and Chromium checks ran separately with clean environments. No game toolkit installed global hooks, started MCP servers, connected to personal editor sessions, or downloaded model weights.
- [The packaging tool](../../docs/skillpack.md) keeps scope, limits, file digests and result evidence out of the initial skill index until needed. Updating a lock or fixture can require re-review. The original Prism video registry is separate.
