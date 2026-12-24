# 1 · Which places must change, listed before the patch was opened

Written and pushed before `stack-guard.patch` and `05-guard.md` were opened. **One reservation:** a search over the older branches had shown me about ten single lines of that folder (that the limit no longer sets `controlled`, that a twin of `a1_hand.py` changes). The list below comes from the code. SOURCE: edition 4's tree, main 8ba9ad83 with the eight patches of 86e5a53b.

| | Place | Must it change? |
|---|---|---|
| R1 | `runtime/a1_runtime.c`, `event_step`: `if (deep) { e.state=HOST; r->controlled=true; }` | **yes**, for a4-pair alone (`LOOM_A4`) |
| R2 | the same file, end of `m1_program_run`: a stop that isn't `controlled` becomes `M1_INCOMPLETE` with the fixed words `memory guard` | **yes**: it must say `stack guard` |
| R3 | `runtime/a1.h`: the comment beside `controlled` | yes, else it is false for edition 4 |
| R4 | `integration/child.c`, `finish` | no: `M1_INCOMPLETE` gives 3 and `m1 child: WHY` already |
| P1 | page, E4-e, "**Exit:** 0 for every run that has a projection" | **yes**. It is already untrue of the memory guard, which has a projection and exit 3 |
| P2 | page, E4-e, "whatever its exit" | see part 5 |
| P3 | page, E4-f, "Exit 0 claims a whole answer except for those two stops" | **yes** |
| P4 | page, E4-f, "neither 0 nor 2 …, except for the two compiled stops" | **yes** |
| P5 | `WORDS.md`, `tests/README.md` | read them for the same exception |
| J1 | `a1_compare.py`, `RESOURCE_ERRORS`: `m1 child: stack guard` isn't a known reason there | **likely**: with exit 3 the row gets "unknown diagnostic" |
| J2 | `a1_compare.py`, `broke_off`: its text says that an image does this with exit 0. The code must go on taking 0, for programs of others | text |
| J3 | `stream_compare.py`: judges by the stop line, not by the exit | no. INSTALL's row "the run above D" stays: incomplete |
| J4 | `tests/run.py`, `own_stop` | no: it takes any exit |
| T1 | tests that run a real a4 image to its limit: `a1_hand`, perhaps `e3_gaps`, `a1_jumps`, `a4_set`, `e3_stops` | those that name the exit |
| T2 | `broken_off_test.py` has both rows, exit 0 and exit 3 | no |
| T3 | `a1_sparse.py` reads the known texts of exit 3 out of `child.c` and adds `memory guard` | look |
| L | `reference/lean/E4/checks/pins.json`: the page's digest | **yes** |
| D | page digest in DAY.md; tree names `editions`, `machine`, `runtime` in INSTALL.md; a point of FREEZE.md; a row in DECISIONS.md | yes |
| V | pages for visitors: `examples/15`, playground, `contrib/evaluator-rust` | no: none names this exit |
| V2 | `linux-compile.py` of after-the-freeze: reads the ending only with exit 0 | look (part 7) |

## The three nasty cases

1. **The start orders a stop at `hold` at just the call that is also at the limit**, with the cause `stack guard`. Both programs write the same bytes, and only the order makes it right. It must keep exit 0. `prepare_stop` sees the order first, and then `deep` acts on top of it: a change that looks at `deep` or at the words alone gets it wrong.
2. **An order that never comes to act:** at `commit` of that call, or at a later visit. The limit wins, so exit 3, although the document has a schedule.
3. **Something fails after the stop's line:** no room for a cut or the projection, or the output closes. Then there is no whole stop, the exit must be 3 for that reason, and those words must not become `stack guard`. With standard error closed the words are lost and the exit must be 3 all the same.
