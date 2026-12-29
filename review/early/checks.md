# Source check for entries 01–12

**PASS for scoped static triage.** I reviewed selected upstream text as data using the GitHub connector. No upstream installer, agent prompt, media sample or model ran during this review. The 11 visible GitHub owner paths match accessible repositories. For 03 a search for `cinecode in:name` returned at least two projects matching the description. Both appear in the evidence log, with the identity unresolved.

The [file index](sources.json) identifies 68 files by repository, revision, Git object and SHA-256. All 68 reproduced the indicated Git blob IDs. For Three.js I compared the [six listed local files](three.json) to upstream r188. This confirms source correspondence for those files. It does not certify the software or cover all inputs, helper processes or dependency trees. Version changes require a fresh comparison.

## Checks on the post

- **04** yielded 145 links matching `href="styles/([^"]+)/STYLE\.md"` in the pinned README. Deduplicating by the captured directory yielded 133 style links. I did not test all templates.
- **05** includes numbered JSON recipes 503 and 630. The publisher describes a library of 630. This sample establishes that the two recipes exist. The content of the full archive remains unverified.
- **12** labels one linked demo as having 1.8M views. There is no independent viewer count, causal attribution or performance forecast here.
- **09** uses the package name `manimgl`. The other Python package named `manim` belongs to a separate project.
- **04, 08, 11 and 12** describe Codex support. The transferable techniques include beat timing, creased geometry, palette control and overlay checks. Claude-specific activation hooks and shared agent installers remain outside the reviewed scope.

## Initial benefit ranking

These are estimates of potential creative benefit before the studio renders. A high score never grants installation permission. The evidence, effort and next checks are in [the entries](../early.json). Differences among ties are immaterial.

| Entry | Impact | Certainty | Product |
|---|---:|---:|---:|
| 07 Three.js | 10 | 6 | 60 |
| 04 Explainer Video | 8 | 5 | 40 |
| 08 Papercraft | 8 | 5 | 40 |
| 11 Line Art Animation | 7 | 5 | 35 |
| 09 ManimGL | 6 | 5 | 30 |
| 01 Rea Video | 7 | 4 | 28 |
| 05 C++ 3D Styles | 7 | 4 | 28 |
| 06 MCP for Blender | 7 | 4 | 28 |
| 12 Shorts Studio Skills | 7 | 4 | 28 |
| 10 Claude Animation Skills | 5 | 4 | 20 |
| 02 Popost | 5 | 3 | 15 |
| 03 Cinecode | 6 | 2 | 12 |

Render the hardest shot using authored geometry and the pinned library first. This tests the common graphics dependency before extending the workflow. Compare requested visuals and frame times against the delivered scenes to update the ranking.
