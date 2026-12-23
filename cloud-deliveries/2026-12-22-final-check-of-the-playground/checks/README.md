# How to run these checks again

Set up FOLDER as in `cloud-deliveries/2026-12-22-review-of-pull-request-1/checks/README.md` (branch claude/cloud-2026-12-22-review-of-pull-request-1). Put the exports of 701ca3dd and dd5f3a48 in `old/` and `final/`, and these files beside the review's scripts. Always run through the review's `box.sh`.

- `node names.cjs PAGE_FOLDER`: hidden characters, right-to-left letters and long names on the page. `node names.cjs --starts > names.jsonl` gives the same documents to the review's `compare.cjs`, with nine starts for sentences that are new in EDITION.md at feefe95.
- `node width.cjs PAGE_FOLDER`: the length of a name from which the page is wider than 320 px.
- `node ink.cjs APP_JS`: characters that draw nothing and are not written out. The answer depends on the fonts of the machine.
- `node claims.cjs LOOM_JS REPOSITORY`: the count "56 of 122" in the playground's README.
- `bash plant.sh N`: runs the contributor's `compare.mjs` in `out/plN`, a copy of the repository with one fault put into `loom.js` by hand: (1) the last fitting rule is taken, (2) `get` reads the field before, (3) `add` costs one more.
- `bash quick.sh TREE`: the repository's small Python checks. Run it on main and on the trial merge, and compare the outputs.
