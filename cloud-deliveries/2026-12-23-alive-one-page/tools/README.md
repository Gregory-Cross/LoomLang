# Tools

Python 3 without packages, OCaml 4.14. All output of my runs is in results.txt.

| File | What |
|---|---|
| lang.py | short notation to start documents; the ten programs; the draw |
| one.py | evaluator from PAGE.md, also with the other rules. It adds up what is alive by a walk from all owners at every check |
| image.py | runs an image and reads its record |
| ten.py, differ.py | the ten programs, and the smallest programs on which the branches differ |
| compare.py | drawn programs: one.py against an image, all checks, ends, the pair paid, planned stops |
| plant.py | 11 planted faults in the evaluator, each built and compared |
| older.py | edition 3's profiles before and after |
| blocks.py, printing.py, memory.py | the list of blocks, the cost of printing, memory |
| compiled/ | a subagent's measurements of compiled programs, with RESULT.md. They need the shim and lab.py of the branch how-deep |

An image: apply the patches to d2a6cc4 and build with `checks/build.py REPO OUT` of the branch live-memory-both-rules, since the pins of `run.py` don't fit the patched files.
The suites: `python3 reference/ocaml/linux-quickstart.py OUT suites` from an unpatched tree, with OUT the folder of the patched image.
