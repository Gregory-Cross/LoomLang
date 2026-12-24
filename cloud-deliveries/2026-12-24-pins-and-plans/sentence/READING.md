# The theorem called "A run has exactly one end"

SOURCE, read and run here with Lean 4.34.0, unless marked. Written 2026-12-24T13:01:18Z.

**Yes, dot/0598 is right, and the theorem is right too.** `run_exactly_one` says: for every program, schedule, input and allowance there is one outcome and no other. It says nothing about *which* outcome, and one of the five is `malformed`: the run is stuck, since the pages have no rule for what comes next. The README of edition 4, to which the list sends its reader for the words, names only four: "So a run ends in one of these ways". So a stranger reads that every run returns, fails, is refused or is interrupted. That is another theorem, `admitted_never_malformed`, and it asks that program and input are admitted.

Run on the text of edition 3 (dot/0598 ran the first one on edition 4):

| Program | Admitted? | End, allowance (10, 10) |
|---|---|---|
| no definition at all | no | `malformed` |
| a read of a variable that isn't bound | no | `malformed` |
| the same with a variable that is bound | yes | returns |

In one respect the theorem says more than its name: the balances and the list of events are the same too, not only the end.

## The sentence

| Edition | Old | New | Patch |
|---|---|---|---|
| 4 | **A run has exactly one end** (…). For every program, input and allowance the run ends, and in one way only. (137 signs) | **Every run ends, in one way only** (…). Getting stuck counts too; it needs a program or input that isn't admitted. (144) | [E4.patch](E4.patch), on series/7-lean.patch |
| 3 | **1. A run has exactly one result** (…). For every program, schedule, input and allowance there is one and only one outcome in which the run ends. (183) | **1. Every run ends, in one way only** (…). For every program, schedule, input and allowance there is exactly one outcome; getting stuck is one too. (185) | [E3.patch](E3.patch), on main and on way A |

- Edition 4's list already says at its top that all statements hold for all programs, inputs and allowances, so nothing is lost there.
- Edition 3's heading said "result", a word that the same list uses for finished runs only; a refused run has none.
- The other places are right or say enough: `E3/README.md` 29 and 33 have both theorems, and `E4/README.md` 72 speaks after the four ways. PROPOSED: a fifth line there isn't needed.
- `quotes.py` passes for both editions with the patches (152 and 69 quotations). No list of pins has these two files.
- Editions 1 and 2 have no such list.
