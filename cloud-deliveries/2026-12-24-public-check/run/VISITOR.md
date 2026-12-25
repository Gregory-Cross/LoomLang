# Where the instructions fail a visitor

SOURCE: file, line and what happens, at commit `e2c7b8b8788e181c22b5c64bac4867cfd2c03094`, Ubuntu 24.04.5, OCaml 4.14.1. PROPOSED: each remedy. Runs: `RUNS.md`.

**None of these is a fault of the evaluator.** Whoever follows `docs/start/RUN.md` line by line gets a working evaluator in under a minute of commands, and every printed output is as stated. The faults are in what stands around that.

## Commands that fail

1. **`playground/README.md:37`** says that `build_reference.py` "compiles the same locked sources with any OCaml". With Ubuntu's OCaml, which RUN.md tells the visitor to install, it ends with exit 1: `program.ml", line 1369 ... Error: Unbound value List.find_index`. `linux-quickstart.py` has a small module for that, `compat.ml`; this script hasn't. `compare.mjs` with the evaluator of the quickstart works, 0 differ. PROPOSED: name that evaluator there, or give the script the same module.
2. **`compiler/m2/development/profile_names.py:2`**, `--reference EVALUATOR`, "Nothing is built": on Linux exit 1, `No module named '_winapi'`. It only takes one number, a limit, from the Windows launcher. With stand-ins for the Windows modules it passes: 27 rows, 0 failed. `test_a1_import.py` is alike. PROPOSED: keep that number in a file without Windows imports.
3. **`compiler/m2/development/a1_e3_rows.py:1`** and **`a1_e2_rows.py:1`** say "No build and no image" and nothing of Windows. Both end with `_winapi`. The first can't run anywhere from a clone: there is no frozen table of E3 in the tree, as it says itself once the import is passed.
4. **`compiler/check_pins.py`**: exit 2, `unexpected scanner tool entry for gcc.exe`. It cuts `C:\...` paths by the rules of the system on which it runs. Neither the script nor its message says Windows. AGENTS.md asks for it before each seal, so nobody on Linux can do that.
5. **`reference/ocaml/tools/source-gate/selftest.py`**: on Linux a traceback with a `C:\LoomBuild` path. Its README asks for a folder with `ocaml/bin` but not that the programs must end in `.exe`, or that OCaml must know `-bin-annot-occurrences`, which 4.14.1 doesn't.

## What a visitor to edition 4 isn't told

6. **`compiler/m2/editions/E4/tests/README.md:38`** gives `./evaluator {key} ...` as the reference evaluator, but neither says nor links how to get it. From that folder it is `../../../../../../loom-linux/evaluator`, after the steps of RUN.md. **`reference/ocaml/README.md`** doesn't have the word `a4-pair` or edition 4 at all: neither the operations nor the set of 895 documents. PROPOSED: one line with the link in each.
7. **`docs/start/RECORD.md:25` and `:35`** call the names in its table "members of the line itself". `publication` isn't one: in line 4 it stands in `fragments`, in the seventh entry, `Commit`. Who looks for `"publication"` at the top finds nothing. All other rows are right.
8. **`compiler/m2/editions/E4/EDITION.md:233`**: "FREEZE.md beside this page names the frozen starts." There is no such file yet. It must come with the freeze, else the frozen page has a dead reference.
9. **No page of the front door says that edition 4 exists.** True today, wrong from the freeze on:
   - `README.md:7` and `:11` ("edition 3, the newest set of rules"), and the table row "Edition 3 has no multiplication";
   - `docs/start/SHEET.md:5`: "Edition 3 is the newest";
   - `docs/start/WRITE.md:49`: "Loom can add, subtract and compare, but not multiply";
   - `docs/start/MESSAGES.md:64` (`prim` takes only three operations), `docs/start/MODEL.md:86` ("no multiplication and no division").
   `examples/README.md:38` already sends the reader to edition 4, for which `docs/start` has no sheet.

## Stale or doubtful numbers and claims

10. **`README.md:37`**: the shelf has "14 of them". `examples/README.md` and the folder have 15.
11. **`README.md:51`**: the compiler "can't be built from a clone of this repository". But `python3 -I -B run.py compiled REPOSITORY DIGEST` in `compiler/m2/editions/E3/tests` builds compiled programs from a clone with Ubuntu's GCC: of 434 documents 421 agree, none differs, 13 aren't run. INFERENCE: the sentence means the Windows build that counts.
12. **`compiler/m2/editions/E4/tests/run_test.py:2`**: "about ten seconds". Here 39.6 and 49.0 s, beside another job.
13. **`docs/start/RUN.md:21`**: "OCaml 4.14 or later". On Ubuntu only 4.14.1 can be had by the given command. I couldn't get a 5.x, so that half is NOT RUN.
14. **`docs/start/LONG-LOOPS.md:92-97`** doesn't say which list of 200 numbers. It is the beginning of the list in `loops/sum-2000.json`; another list gives other numbers (0 to 199: 39639 work).

## Easy to trip over

15. **`compiler/m2/editions/E4/tests/README.md:40`**, "take a line of `starts.jsonl` as it is": one document has a carriage return inside. A program that opens the file as text with universal line ends, as Python does by itself, cuts it in two. I did just that. PROPOSED: say "split at line feeds only, read bytes".
16. **The probe image** has no way of building on Linux in any page, although `E3/tests/README.md` wants two runs with each of two images for a freeze. It is possible: `probe.py` here does it with the quickstart's steps. `PASS, probe`, `PASS, probe, renamed`, and 1790 of 1790 in edition 4's set.
17. **`compiler/m2/development`** has no list of which of its 84 files run on Linux, need the pinned GCC, or are only modules. `RUNS.md`, section 5, is such a list. `a1_shapes.py` wants a start with an `add` as its argument and says so only by an `IndexError`.
18. **`compiler/README.md:11-15`** gives only commands with the authors' own `C:\` paths.

## Links

The relative links and anchors of README.md, `docs/start`, `docs/about`, `examples`, `contrib`, the playground and the pages of editions 3 and 4 all resolve. `ARCHIVE.md` and the other folders: NOT RUN. The link to the public copy of the previous version (README.md, "A note on paths") gave 403 through this machine's network filter, which allows few places; NOT VERIFIED.
