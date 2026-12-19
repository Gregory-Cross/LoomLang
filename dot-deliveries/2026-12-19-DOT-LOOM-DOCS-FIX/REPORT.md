# Card 0081 | Loom documentation outside patch

**Verdict — author package ready for independent review.** Proposed fixes: F2 (native M2 entry points and the historical PARTIAL exception), F3 (the remaining suite/profile navigation gap), and F5 (the five facets). Skipped: F1 and F4, which the assigned commit already corrected, and the already-corrected historical wording in F3. No implementation or status decision changed.

**SOURCE — scope.** All line references below are to public LoomLang commit `59ef6266349dd11985c4d234f4d8b16f2762df45`. The earlier 0051 report used a different pin. I checked the M1, M2 and reference open-item ledgers, the nearby input contracts and the decision register at the assigned pin; the underlying non-claims already recorded there are not new findings. No separate open item recording the residual reader-facing defects was found in those ledgers. `FORWARD.patch` touches only four Markdown files. `PATCH_BINDINGS.json` gives the exact preimages and postimages; `REVERSE.patch` restores the preimages.

## F1 — skip: M1 continuation assignment already corrected

- **SOURCE — premise check.** `docs/about/WHERE-TO-PICK-UP.md:14–19` now links the PARTIAL ledger, says the independent comparison and decoding cover 98 captures (97 agree, one unresolved), and marks the ten recorded reader checks met. It distinguishes development ownership/cleanup evidence from unresolved production 076 and says physical decoding, live OS checks and full independent qualification remain separate. `compiler/m1/OPEN-ITEM.md:26–38,41–58` confirms those narrow dispositions and the owner's specific development credit.
- **INFERENCE — falsifier.** The heading asks what remains, but the body no longer tells anyone to repeat the met checks. Making the link point directly to non-claims is not needed to fix the finding at this pin. The Explainer's older M1 table wording is clarified separately while adding the M2 route under F2; the continuation guide's M1 passage remains byte-identical.

## F2 — patch: native M2 route and historical PARTIAL exception

- **SOURCE — premise check.** `README.md:11–20,72` and `docs/about/DESIGN-EXPLAINED.md:61–72,1127–1139,1602–1606` route readers to M1 but not the later compiled pieces, and say an independent review found no open fault without noting the exception. `compiler/m2/OPEN-ITEM.md:7–29,91–115` records PARTIAL exits for metered Add/Sub and reads (A-1a) and ordinary calls and let (A-1b). `AGENTS.md:68–69` states the intermediate bar and the separate qualification requirement. `compiler/m2/OPEN-ITEM.md:44,47,128` records the owner's exception for open F5 at A-1a and its repair in A-1b; `:49–54,157–168` preserves inherited nonpasses, production 076 and the compiled A-1c exclusion.
- **INFERENCE — falsifier.** The M1 row is correctly restricted to the first native piece and should stay. `compiler/README.md:55–63` already names an M2 source scan, but does not tell the reader the evidence standing of the compiled pieces. The later F5 repair rules out calling F5 open now, not describing the recorded A-1a exception. The existing M1 evidence summary in the Explainer (`docs/about/DESIGN-EXPLAINED.md:1272–1276`) also rules out reading its older table cell as a direction to repeat the met M1 gate.
- **PROPOSED — correction.** Add the M2 ledger and measured piece scope to both status summaries. Keep the M1 entry and qualify PARTIAL without weakening the bar. Put the F5 history, inherited nonpasses and compiled A-1c limit in the long guide; keep its M1 table and qualify the standing cell. Add the M2 ledger to the reading order. No fresh-clone runnable path, full qualification or new phase advance is implied.

## F3 — partial prior fix; patch only current navigation

- **SOURCE — premise check.** `docs/about/WHERE-TO-PICK-UP.md:21–25` no longer says batches outside I1–I4 are absent: it names I5's partial B13 scope and its 16 separate author controls. `reference/ocaml/README.md:24–43,55–73` records the fixed suites, standing of the older bound edition and later author-only evidence. `reference/ocaml/run.py:1129–1143` registers `b13` and `b13-author`; it does not list `a2-pair` as a suite. `reference/ocaml/PROGRAM-INPUT.md:86–94` and `reference/ocaml/src/program.ml:389` describe `a2-pair` as a reader profile with operation rows.
- **INFERENCE — falsifier.** The I5 paragraph disproves the original broad omission at this pin. Its one I5 link, however, is not a direct route to the current suite table, reader profiles or standing. The recorded canonical replays for all twelve suites (`reference/ocaml/README.md:77–81`) do not turn the current source into the older independently reviewed edition.
- **PROPOSED — correction.** Leave the pilot inventory in place. Add one short paragraph linking the current suite table, reader profile contract and receipt, saying that a supported profile is not a suite and neither list establishes independent review or whole-batch conformance.

## F4 — skip: the B8 row is already present

- **SOURCE — premise check.** `reference/ocaml/README.md:24–41,65–67` lists B8 centrally: 51 starts, 102 scheduled runs, program mode, ordinary and linked-exact. Static JSON length is 51 in `reference/ocaml/b8-program-starts.json`; the runner registers 102 at `reference/ocaml/run.py:1129–1131`.
- **INFERENCE — falsifier.** Those are the named suite and counts the earlier patch requested, not just a mention in prose. No repeat edit and no new run or replay count.

## F5 — patch: separately described does not mean independent

- **SOURCE — premise check.** `docs/about/IDEAS.md:21` says each facet can change without the others, but `:116–126` says the views are not independent dials. `docs/design/DESIGN.md:34,380,385,393` retains five views and presents the account as proposed. `:288–289` separates a fixed meaning manifest from the artefact's added tracker and tracking-claim dependencies. `docs/design/DECISIONS.md:858` preserves other proposals' standing.
- **INFERENCE — falsifier.** Reading the slogan as representation change with unchanged meaning and meaning manifest agrees with the stated account, but the unqualified “each … without the others” is broader. For example, at the same integer sort and carrier, choosing a checked machine representation can add a tracker to the artefact dependencies without changing the integer meaning.
- **PROPOSED — correction.** State the weaker and supported distinction in the lead. Keep five facets and explicitly attribute the account to the proposal; no design adoption or redesign.

## Verification and limits

**SOURCE — author checks.** `CHECKS.log` records git/Python versions and UTC times. `verify_documents.py` reads the pinned blobs, demonstrates the three surviving text gaps on the preimages, checks the two already-corrected cases, applies the forward patch in a fresh scratch copy, matches all four postimages by bytes and SHA-256, checks six new relative links and their headings and the targeted scope text, and then applies the reverse patch and compares all four preimages byte for byte. `git diff --check` is clean; all preimages and postimages preserve LF and UTF-8 without BOM. Reproduce with `python -B verify_documents.py /path/to/pinned/clone` from this delivery directory.

**SOURCE — NOT RUN.** No native build, evaluator or compiler suite, full-site link sweep, or independent qualification: this is a bounded text-only outside patch. It is not an installation, release, phase decision or change to the underlying evidence. A separate reviewer and repository writer are still required.
