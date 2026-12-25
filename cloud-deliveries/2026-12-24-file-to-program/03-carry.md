# 3. Carried over to part C's reader

SOURCE, tried here. Part C's functions have other names and the same shape: a function is n rounds of its text. I exchanged the names (`exprIn` for `exprFuel`, `exprRound` for `exprStep`, and so on: [checks/port.sh](checks/port.sh)) and nothing else.

| | |
|---|---|
| **pass with the names alone** | the whole chain for expressions, patterns, rules and definitions: Lookup, Step, Tree, Pattern, PatternComplete, Rule, Rename (0652); TreePad, PatternBounds (0656); TreeComplete, Patterns, Plain, Rules (0661); Definition661, Analysis, FullTree, FullComplete, FullDefinitions, FullPad (0666) |
| **break** | ParserStable, ParserBounds, ParserExact, ParserAdequate, ReadWrapper, ReadExact; GroundInvariant, RootBudget, RootRecovery |

**What gets shorter:** everything that breaks isn't needed any more. Those nine files (about 700 lines) prove that the bounds are enough; part C has that already, as `…_text` and `…_unique`, and for the four functions that were still open there (`build`, `reservedGrounds`, `expr`, `closure`). No bound occurs in anything that I prove.

**And I didn't take the certificates in.** Once the rules are written without the reader's state, the proof doesn't go through them. "If no ground stands at the end, none stood before" (`Clean`, `Grows` in `WrittenRight.lean`) replaces the threaded states: 285 lines for all expressions, where the certificates take about 1,600 for both directions, patterns, rules and definitions included; mine for these too are about 450, for one direction. What is lost: their converse, "whatever has a certificate is read". It would be the way to "no false refusal" ([04-join.md](04-join.md)).
