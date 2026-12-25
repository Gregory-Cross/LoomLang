# 5. The checking program refuses more

Written 2026-12-25T04:00Z. **Done**: patch 03. SOURCE, RAN here, unless marked.

| | |
|---|---|
| New in `Check.lean` | `objection` and two helpers, some 45 lines. No theorem and no definition under one is touched |
| It asks | edition 4's own reader (`LoomE4.Decode.documentOfBytes`): does it take the document, and give it a run and no report? Then `admitted` and `screened` of the program with the start's literals, the premise of `start_right`. Then: is the program of that reader the one of the accepted text, with the definitions put in the text's order and the calls renumbered? |
| New answers | `refused: the language refuses the document: ..`, `refused: the language gives no run, but a report: ..`, `refused: ANOTHER PROGRAM THAN EDITION 4'S READER FINDS` and three rarer ones |
| Exit | 1 unless all pairs are accepted. Before, it was 0 whatever was said |
| Why the reader too, and not `admitted` alone | `admitted` doesn't look at places (its comment says so), so a place of a called definition named `entry` would pass it. The reader refuses it |

**What it isn't.** Edition 4's reader is the text that the Lean evaluator uses, a *second* reader, not one that is proved to follow the page of the edition. The proof of file-to-program about it isn't in the whole list. So the two agree; that both are right is still believed. No theorem speaks of `objection`.

**Tests**, `checks/tool.py` (new, also a step of `check.py --texts`): 22 pairs. The eighteen texts, two more documents, one of them with its definitions in another order than its text: accepted. The author's document with the place `entry`: refused; the delivered program accepts it. A text of another program: refused.

| Planted (`tool.py --faults`) | |
|---|---|
| the language isn't asked | noticed: the place `entry` is accepted |
| the calls keep their old numbers | **not noticed at first.** All eighteen documents have their definitions in the order of the text. I added the turned one; noticed since |
| both unproved readers read a sum as a difference | noticed: the comparison says ANOTHER PROGRAM |
| the same, and nothing compares | noticed: a text that subtracts is accepted for a document that adds |

The last row is the reason for the comparison: such a fault was invisible before.
