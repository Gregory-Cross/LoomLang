# Trial: program 10 with the general tool

Not part of the package. SOURCE: written by a subagent, compiled and read by the kernel again here (exit 0; Lean's three axioms). To try: put `Trial.lean` and `TrialWhole.lean` into `reference/lean/E3-shelf/Shelf/` after the package, `lake build Shelf.TrialWhole`; `Same.lean` shows that the old statements `PellWhole511.smallest` and `PellWhole516.acceptsLeast` follow word for word.

| | Lines | Bytes |
|---|---:|---:|
| the 16 files of `Shelf/Pell` that prove these facts about runs (SOURCE: the subagent's count) | 4,935 | 981,420 |
| the two new files | 302 | 15,895 |

The mathematics (`Period.lean`), the program and most of `LoopBridge.lean` stay. The tool, 560 lines, is shared by all programs. The three lemmas `cmp_le`, `cmp_eq`, `cmp_lt` and `ev_cas` would belong into `Reading.lean`, and `halve` into a file of its own.
