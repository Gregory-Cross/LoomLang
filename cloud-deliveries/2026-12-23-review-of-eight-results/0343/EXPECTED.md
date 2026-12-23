# 0343 EXPECTED (written before opening the author's folder)

Method: read `README.md` at 3240bc18 as a stranger and opened its links: IDEAS, DESIGN-EXPLAINED (headings), WHERE-TO-PICK-UP, HOW-IT-WAS-BUILT, the playground, reference, spec, design, compiler and M1 pages.

## Where I stumble
1. **Nothing to do in the first minute.** The one thing any visitor can run, `playground/index.html`, stands in a status row and is not under "Try it". "Try it" is Windows only, with an exact toolchain whose source is not given.
2. **"Start here if you're new"** (IDEAS.md) comes near the end, after status, taste, build and history.
3. **The Status table uses words not yet explained**: admission, guards, "edition and starts", "ledger", A-1a / A-1b, "inherited nonpasses", "milestone B driver", F5. PARTIAL is explained only after the table has used it.
4. **"Edition 3" is never explained**, though the playground row uses it and it is the current semantic authority. No link to `compiler/m2/editions/E3/EDITION.md`.
5. **First paragraph**: "entries in one store" and "representation" come without an example. "claim" is explained only loosely.
6. **"A taste" shows invented syntax before the real program.** A stranger sees fiction first. The JSON has no start document, so "input 2" and "work grant" cannot be tied to it.
7. The links in "Try it" and "A taste" miss `reference/ocaml/README.md`, `PROGRAM-INPUT.md` and the starts file (code text, no link).
8. `docs/spec/README.md`, `docs/design/README.md` and `compiler/README.md` are provenance and builder pages, not entrances. A README link leads a stranger into a wall.
9. "SkeinLab" is named; "SRE" and "gauge/loss" appear without a gloss in the reading guide.
10. Titles such as "OCaml reference evaluator · increment 1" may be out of date.

## What I would change (in order of worth)
A. Playground first under "Try it": open `playground/index.html`, any system, nothing to install.
B. A "new here?" line near the top pointing to IDEAS.md and the playground.
C. One line on what an edition is, with the link to edition 3.
D. Split Windows from non-Windows in "Try it"; say plainly that `run.py` is for the recorded Windows toolchain only.
E. Make the starts file a link. Gloss or drop A-1a / F5 in the table.

## What I expect of the author's ten changes
- Right: playground up front, glossary link, definitions of PARTIAL / edition / claim.
- Risk: made from cb15f11, so counts (suites, runs, files, examples), line numbers and the edition may be out of date or the hunks may not apply.
- Risk: definitions that conflict with DESIGN.md (claim, sort, facet), or that use "type".
- Risk: longer without being clearer; anchors into IDEAS headings mistyped.
- Risk: claims that something "runs" on Linux with no page in the repository.
- Missing, probably: the count of words, checks of anchors, a control that fails.
