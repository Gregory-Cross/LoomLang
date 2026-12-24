# B. The comparer that takes a failure as an ending

Written 2026-12-24T12:49:58Z. SOURCE, run here on Linux, unless marked. Tree: main at 8ba9ad83, the eight patches of `series/`, A-FINAL.patch, AGREEMENT.patch.

**Verdict: PASS.** Nothing else became an agreement.

## By reading

- The new `finished` says the same as the old `result` but for one word: a failure may stand. It still asks for the last record, no stop and no report.
- `failed` can only become true at a search of rules that says "unmatched", right after its own paid call, and only if some head of that definition can fail to fit. After it only the projection may come, and it must have a failure and nothing else.
- Equal bytes, both exits 0, both streams read to their end and the live line stay demands of their own. The patch touches none of them.
- `result` keeps its meaning, so `long_rows.py` still refuses a long row that ends in a failure.

## By planting: [pairs.py](pairs.py)

**The evaluator's record against a changed one** ([pairs.txt](pairs.txt)): 17 starts (five failures, four results, six stops, two reports), 720 pairs with the exits 0, 2, 3 and a crash.

| Asked | Stream comparer |
|---|---|
| a failure on one side, a result on the other, also with the same payload | mismatch |
| equal payload, other names in the search | mismatch. The payload itself has contents and no names |
| another definition, another argument, a held value | mismatch |
| a stop at the failing call, then the failure | mismatch |
| a record that ends early, after any line or in its last line | mismatch with exit 0, incomplete with any other exit |
| the same whole record, but exit 2 or 3 or a crash | incomplete |
| **the same whole record, both exits 0** | **agreement: failures and results; stops and reports are incomplete** |

**The same changed record on both sides** ([twins.txt](twins.txt)), 180 pairs. Early ends, a stop before the failure, a failure without its search or with a result beside it: all incomplete. **Three changes give an agreement:** the projection names another definition, another argument, or a held value than the search one line above. The comparer looks at the order of the lines and not at what a result or a failure says; a wrong *result* that both show passes too, before the patch and after it. So this is no fault of the patch.

## Do the comparers say the same?

Yes, wherever both can be asked: on all pairs against the evaluator's own record. `a1_compare.py` was given a word for a frozen failure, which `a1_emit.py` still lacks. With "no such row" in the logs it can't be asked: a scheduled stop, or a start of edition 3 in this stand-in. For the two reports its word means nothing, since the stand-in's live line says "done".

On the same changed record on both sides they differ, and rightly: `a1_compare.py` trusts the frozen record, the stream comparer checks its order.

## Faults planted in the comparer: [plants.txt](plants.txt)

| Fault | The kept test | My pairs |
|---|---|---|
| a stop counts | fails | show it |
| a report counts | fails | show it |
| `finished` no longer asks for the end | passes | nothing changes: `compare_rows` asks too |
| `compare_rows` no longer asks | passes | nothing changes: `finished` asks too |
| both together | **passes** | show it: 36 early ends become agreements |

**Nit, PROPOSED:** the kept test has no whole comparison in which both sides end early at the same place. One line in `test_whole_comparisons` would hold that: `short = b"".join(case.lines[:-1]); self.assertEqual(verdict(case, short, short)["conclusion"], "incomplete")`.

NOT RUN: a real pair of runs, which needs Windows.
