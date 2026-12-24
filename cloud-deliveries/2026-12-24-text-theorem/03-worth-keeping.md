# 3. What is worth keeping of 0619

Line numbers are those of the files in `proof/`. "Keep" means the idea or the lemma; the lines themselves are dense and would be written anew.

| Lines | What | Verdict |
|---|---|---|
| Whole619 7–30 | leaves, `Source`, `Text`, `Related`, `text_unique` | **Drop.** `Text` is `Source` under another name |
| Whole619 32–56 | `Ledger`, `Tx`, `charge`: one event as a function of balances and events only, without what comes next | **Keep the idea.** It is the right form for what one call of `a1_step` does. In part 5 I take edition 3's `pay` itself for it, so that nothing has to be compared |
| Whole619 57–62 | `Text.run` | **Drop.** Four calls written out by hand; a nested sum needs a recursion |
| Whole619 64–81 | `local_contract`: `charge` is `pay` | **Keep** if `charge` is kept. It is the only place where two definitions of the same rule really meet |
| Whole619 83–106 | `move_end`, `free_end`, `paid_end`, `finish_end`: put one step before the rest of a run | **Keep.** They hold for every program and schedule. This is the part that grows |
| Whole619 107–131 | `leaf_plan`, `whole_source` | **Drop.** Eleven steps by hand; induction over the expression does it in fewer lines and for every size |
| Whole619 132–137 | `whole_text`: this outcome and no other | **Keep the second half**: one line from `runs_iff` |
| TextContract619 3–18 | macros and `decode` | **Drop**, see 02 |
| TextContract619 20–45 | `Runtime`, `LocalLaws` | **Keep the rule** "assumptions about single calls, never about a run". Drop the six laws: each says of a function which one it is, so no other text or runtime is left to speak about |
| TextContract619 46–51 | `emitted_macro_theorem` | **Drop**, see 02 |
| Controls619 | six pairs of runs that differ (order, literal, price, which allowance, hold or commit) | **Keep as a list of what a record must tell apart.** They are tests of definitions, not of the emitter |
| Panel6190–6192 | 42 single runs, computed and equal | **Drop.** The theorem has them all |
| Audit619 | the statement written a second time, and the axioms of all declarations | **Keep the form** |
| measurement: starts and FORECAST | 42 inputs with prices computed by hand from the page | **Keep**: the cheapest good test set for one addition |
| measurement: `compare-r1.py` | the reader by regular expressions | **Drop**, replaced by a reader that overlooks nothing (part 5) |
| ASSUMPTIONS.md | what is taken for granted, with its evidence and its gap | **Keep the form.** It is honest, and it is why the gap is easy to find |

So of 239 lines (`Whole619`, `TextContract619`, `Controls619`) about 65 are worth taking along, all on the side of the evaluator.
