# 1. MEND.patch, change by change

I read the patch before the reviewer's reasons. The build log came with a glance at the first lines of the REPORT, which name the branch and the commit. "Tried" means `tools/borrows.py` ([logs/borrows.txt](logs/borrows.txt)), 16 cases with the command before and after the patch, unless another file is named.

| Change | What it repairs | Right? | What it loses |
|---|---|---|---|
| `library`: `\` counts as `/` | the name `LoomE4` is cut from a path that the system gives | **Yes.** `tools/paths.lean`: the old function fails on all six Windows paths of a normal clone (drive, blank, letters outside ASCII, network share, mixed), the new one on none. SOURCE: `lean_io_realpath` in Lean 4.34.0 (`src/runtime/io.cpp`) gives the answer of `GetFinalPathNameByHandle` with `\\?\` cut off and `\` left as it is, so such paths do come | nothing. On Linux a folder with `\` in its name would be cut wrongly; none has one |
| `declared`: looks behind `… in` | `open X in theorem t` had no name, so `without t` failed and `definitions` dropped a `def` behind `set_option … in` silently | yes, tried, also behind two of them | nothing |
| `silent`, and the stop in `pieces` | `definitions` left out nameless instances and attribute lines without a word | yes, tried | an instance *with* a name stops too, "without a name": its name stands one level deeper than `declared` looks. Too strict, never silent. E3 has none |
| `\r\n` read as `\n` | `whole` cut pieces at wrong places | yes; the elaboration was right before | nothing |
| a name that stands twice stops | `until w` took the first `w` | yes, tried; it stops only if the name is asked for | nothing |
| words of `reading` must stand in what is taken | they counted anywhere in the file | yes, tried | chained changes: if the second word appears only through the first change, it now stops. No borrow does this. Each `reading` reads its file twice |
| `Real.lean` looks at five more definitions | sentences about edition 3 speak of `newRule`, `oldRule`, `table`, `keys`, `inB` of today's text | yes. `tools/spoken.lean` lists every constant of today's text in those sentences that still isn't compared: all are today's side of an equation, **but `Names.Key.cost`** in `Edition3.kth_forming_event`. Today it is the same, and the proofs in `Paid.lean` tie it to the prices | nothing |
| check 7, `Statements.lean` and `statements.txt` | a statement weakened together with its proof went unseen | **nearly.** It leaves out every name that begins with `eq_`, meaning Lean's `eq_1`, `eq_def`. So it doesn't see `eq_of_digits`, on which `digits_enough` rests, nor `Edges.eq_computes`. Fault 11: `eq_of_digits` with one more condition passes every check; the same under another name (fault 12) is seen | nothing |
| README, two sentences | the check, and what is lost with another version of Lean | yes. But `faults.py`, whose control "must pass all five checks", doesn't run check 7, and no fault is planted for it | nothing |

**One gap that the patch leaves.** `silent` says of `namespace`, `open`, `variable` and `set_option` that they "declare nothing". True, but they change what the next line means. Under `definitions` an inner `namespace In` is dropped and `In.v` arrives as `v`; a dropped `open` can make a name mean something else. Both build silently (two cases). In E4 only the six lines of `Edition3/Text.lean` use `definitions`, and `Real.lean` compares what they bring. PROPOSED for an edition 5: stop at these too, unless they are the file's own outer `namespace` and `end`.

A clone at the root of a drive (`C:\E4`) is still cut wrongly, as is `/E4` on Linux, since one sign too many is dropped. Nobody has the folder there.

**Verdict: PASS WITH NITS.** Nothing in it is wrong, and nothing that worked in E4 is lost. `patch/nits.patch` mends the `eq_` hole, adds `Key.cost`, and puts check 7 into `faults.py` with a fault.

NOT RUN: Windows itself.
