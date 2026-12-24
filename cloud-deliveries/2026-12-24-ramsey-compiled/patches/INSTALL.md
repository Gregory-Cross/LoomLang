# What belongs in the repository

PROPOSED, two patches on main `8ba9ad83` + the eight of `last-lines-four/series`, in this order. Both apply there; the first also applies to bare main (applying only; its runs there are NOT RUN).

| Of A | Belongs? | Where |
|---|---|---|
| the two headers | **no**. The repository has its own two since edition 3 (`compiler/m2/editions/E3/tests/linux`), and they do all that is needed | – |
| the script, 388 lines | a small one with A's idea: `compiler/linux-compile.py`, 100 lines. Edition set, digests of 1,013 files, own staging and own build of the evaluator are left out: git and `linux-quickstart.py` do that | patch 1 |
| its tests | 11 made-up pairs and three real starts: `compiler/linux_compile_test.py` | patch 1 |
| the page | `docs/start/COMPILE.md`, one screen. **Its first paragraph is what a run on Linux doesn't show**; the script prints it too, as its first line | patch 1 |
| bindings, logs, frozen copies, the patches that would install them | no | – |

**[1-linux-compile.patch](1-linux-compile.patch)** also adds a link to `docs/start/RUN.md` and the page to `docs/start/check_pages.py`.
**[2-ramsey-shelf.patch](2-ramsey-shelf.patch)**: the page for B, `examples/17-ramsey-graph`, with two small inputs and the start for 42 points; its row on the shelf; the catalogue and its digest in `examples/run.py`. Number 16 is left for the prime program that another delivery proposes.

## Tests

| What | Result |
|---|---|
| `linux_compile_test.py EVALUATOR` | all 17 pass, 3 s |
| nine planted faults ([../tools/teeth.py](../tools/teeth.py)) | each makes it fail ([../results/teeth.txt](../results/teeth.txt)) |
| it caught one of mine: the first version waited for a slow child for ever, whatever `--seconds` said | mended |
| edition 4's whole set, 843 starts ([../tools/whole_set.py](../tools/whole_set.py), [../results/whole-set.jsonl](../results/whole-set.jsonl)) | 1,301 `SAME` (498 results, 740 stops, 63 reports before the run), 131 `BOTH REFUSED`, 6 `BROKEN OFF`, 4 without an offer, **0 `DIFFERENT`**, 122 starts `NOT COMPILED` |
| the difference to A's 1,309 | four starts, eight offers. They have so many operations that a function's frame passes 4,000 bytes, and the bundle refuses that because of Windows. A skips the measuring, so it compiles them. I left the rule as it is |
| `docs/start/check_pages.py` on the patched tree | 103 as printed, 0 not |
| the shelf | 32 lines `MATCH` |
| the page's own command for 42 points, in a fresh tree | `SAME`, 6,460,543,317 bytes, and with `--observer linked-exact` 6,471,014,111 ([../results/page42.txt](../results/page42.txt)) |
| `compiler/check_pins.py` | says INCOMPLETE here with and without the patches, as it wants the Windows tools. So the digest in `run.py` is checked by `run.py` alone |

**Not in the patches, for the owner:** README.md says of the compiler "It can't be built from a clone of this repository". With patch 1 this is true of the Windows build only.
