# The twelve, three ways

Mine ([MINE.md](MINE.md)) were committed before anything else on the branch was opened. The blind reader ([BLIND.md](BLIND.md)) saw only PAGE.md and [PROGRAMS.md](PROGRAMS.md). Then the evaluator with the author's two patches, and later the merge, ran them.

**All agree: 13 runs, every check, every `largest_alive`, every end** (13, 15, 9, 9, 15, 11, 12, 18, 13, 12 and 11, 21, 15). The blind reader also gave the lists of blocks of 2, 5, 6 and 11; they are the image's.

One difference came up in my own script (it read a failure's arguments from the wrong member). It wasn't one of the page.

## What the page left open

The numbers agreed because the blind reader guessed right. It noted 14 questions; I had four, all among them but the third (nested shared operands). SOURCE: its list. Sorted by me:

| Words | What was unclear | Verdict |
|---|---|---|
| "What wasn't formed counts 0: … written literals, the empty tuple inside a comparison" | does a written `⟨⟩` count? | **repair**: it is formed and counts 1 |
| "a case 2" | that a comparison forms a case, and a `get` nothing | **repair**, half a line |
| "n a JSON number,," | slip | **repair** |
| "the same at each run of a call, except …" | which call, which run; two such operations inside each other | **repair**, see CALL-RULE.md |
| "a self tail call as E3-c defines it" | let bodies, branches and the else are last places | **repair**: say it, the pointer stays |
| "its parameters, readable or not, its variables" | a rule's pattern `z` gives two places, parameter and variable | **repair**: say "both" |
| "`count` and `j`", "paid or not", `calls` after the entry returns, which of `result` and `arguments` is there, whose none | guessed right each time | small, in PAGE-FIXES.md |
| arguments "still owned" and "have moved" | reads like a contradiction | small: their values are in A, their places aren't in g |
| `requested` [w, c] | w isn't on this page | no fault: the prices stand elsewhere |
