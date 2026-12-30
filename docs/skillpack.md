# Make a small skill from a large collection

The [compiler](../tools/skillpack.py) is a standalone Python 3 standard-library CLI. It records source metadata, compares manifests and generates a compact index with a page per capability. A reviewer supplies conclusions and test evidence. The compiler does no network access, package installation, source execution or AI summarization.

## Use the included example

From the repository root, run the following commands.

```sh
python3 tools/skillpack.py verify review/game/sources.json review/game/reviews.json review/game/catalog --name prism-game-catalog
python3 tools/skillpack.py build review/game/sources.json review/game/reviews.json work/prism-game-catalog --name prism-game-catalog
```

The [index](../review/game/catalog/SKILL.md) is 1,470 characters. The 20 README files in this source inventory total 364,047 characters. This compares initial text sizes. Test fixtures, references, code and lock files remain on disk. No information recall or model token savings were measured.

## Add a collection

1. Record the full commit independently from the hosting provider. Choose only files needed for a specific decision. From an immutable checkout, run `python3 tools/skillpack.py scan PATH 1 OWNER/REPO FULL_COMMIT README.md LICENSE package.json` using actual paths and identifiers. The command returns a JSON array. Merge arrays with distinct numeric IDs into a manifest like [sources.json](../review/game/sources.json). File digests are Git blob identifiers. The scan does not prove that the supplied revision contains those files.
2. Test a well-defined operation. Author one row per ID matching [reviews.json](../review/game/reviews.json). Include a plain-text capability name, interface, license, test, limits, scope and a list of local project-relative evidence paths. Keep a hold for unclear terms or blocked operations. Record impact and certainty if ranking. No scripts or Markdown from a donor are copied into generated instructions.
3. Run `python3 tools/skillpack.py fingerprints SOURCES REVIEWS`. Inspect the work and enter each accepted digest in its row as `approved`. These SHA-256 values detect accidental changes to the evidence, review, or source metadata. Anyone who can change the project can also replace the values. They convey no identity, permissions or safety guarantees.
4. Build into a new directory with `python3 tools/skillpack.py build SOURCES REVIEWS OUTPUT --name my-catalog`. Run the same command with `verify` in place of `build` to check bytes, bindings and stray output files. Pass `--root PATH` when proof paths use another root. Distribute the directory with its references and retain the project for tests.
5. When revisions change, run `python3 tools/skillpack.py diff OLD_SOURCES NEW_SOURCES`. Inspect changes, rerun affected tests and replace only reviewed fingerprints. Keep independent observations in separate files, as in [the game review](../review/game/observations/). A change to the Tone.js noise measurement now flags only its own card. The shared gate build still flags all three tools involved. A revision can change outside the sampled paths. Review dependency locks and the full upstream change list before trusting an update.

Input files are explicitly selected and bounded. The scanner rejects symlinks within a snapshot, unsafe relative paths and selected secret filenames. Use a trusted, immutable snapshot root, approved local proof paths and reviewed text. The tool cannot detect all secrets or misleading prose. It never follows instructions in candidate files.
