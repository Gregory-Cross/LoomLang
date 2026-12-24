# The front page on the day after the freeze: a walk

Written before delivery A was opened. SOURCE unless marked. The tree is main at 8ba9ad83 with the eight patches of `last-lines-four`; the freeze itself adds only `compiler/m2/editions/E4/FREEZE.md` (row 16 of DAY.md). Lines are those of that tree. What the evaluator says was run on Linux, OCaml 4.14.1.

**In one sentence:** the freeze changes no page that a visitor reads, so the visitor gets edition 3, is told that it is the newest, and learns of edition 4 from one row of the shelf that doesn't say what an edition is, how to ask for it, or that the browser can't run it.

## Which edition do I get?

| Way | Edition | Told? |
|---|---|---|
| playground | 3 (`a3a-pair`, three examples `a3b-pair`) | yes, README.md:11 |
| the start documents of docs/start on Linux | 3 (`a3b-pair`) | MODEL.md:11 for its own; else SHEET.md:92 names the profiles |
| shelf, 01 to 14 | 3 | no: examples/README.md names edition 4 for 15 and nothing for the others |
| shelf, 15 | 4 | yes, examples/README.md:38 |

## False from the day of the freeze

| Where | It says | Why it is false |
|---|---|---|
| README.md:7 | "Edition 3 ... is frozen" as if it were the only one | two are |
| README.md:11 | "**edition 3**, the newest set of rules" | 4 is newer |
| README.md:50 | the evaluator "has" no multiplication; only edition 3 is named | the same evaluator runs edition 4 |
| README.md:54 | "The rest are drafts" | edition 4 isn't |
| README.md:37 | "14 of them" | the shelf has 15 after the series |
| docs/start/SHEET.md:5 | "Edition 3 is the newest" | |
| docs/start/WRITE.md:49 | "Loom can add, subtract and compare, but not multiply" | true for edition 3 only |
| docs/start/MESSAGES.md:39 | the profile "is `a3b-pair` or `a3a-pair`" | also `a4-pair` |
| docs/start/MESSAGES.md:64 | "`prim` takes only `add`, `sub` and `compare`. To multiply, use a loop" | the way out for a reader who took `mul` from the page of edition 4 is one word in `profile`; the row sends them to write a loop |
| docs/start/MESSAGES.md:79 | "`case_of` and rules need `a3b-pair`" | `a4-pair` has them too |

True but silent: MODEL.md:11 and 86 (edition 3 said, no word that another exists), SHEET.md:92 (two profiles of three), RECORD.md ("the k-th value formed is value k": still true, but one `divmod` line forms three).

## Where I have to choose without being told how

1. **Edition 3 or 4.** Nobody says that this is a choice, that it is made by one word (`profile`), or what each costs me. INFERENCE: a visitor who wants a product finds `times.json`, not `mul`.
2. **Browser or Linux.** RUN.md:5 tells how, but not that the browser refuses edition 4: `"a4-pair" is not an edition 3 profile (a3a-pair or a3b-pair)` (playground/loom.js:490). examples/README.md says "Open one in the browser with **Open a file**" of every program, 15 too. That is a dead end.
3. **Which page for "I have a solution, check it".** None by that name. RUN.md:62 has one such program, the shelf six under "certificate". Front page: one paragraph, for equations only.
4. **`run`, `stream-loop.py` or `examples/run.py`.** Three commands with limits of 60 s and 64 MB, 120 s without a record, 30 s and 64 MiB. LONG-LOOPS.md is on no list of the front page; WRITE.md is the first to name it.

## Messages that mislead, from the evaluator itself

| Start | Message |
|---|---|
| `mul` under `a3a-pair` or `a3b-pair` | `unknown E3 primitive at …` |
| `mull` or `div` under `a4-pair` | `unknown E3 primitive at …`: the same words, though the start asks for edition 4 |
| profile `a4` or `E4` with `mul` | `unknown B8 primitive at …; the profile "a4" is unknown, check its spelling` |

So one message has two cures. The page can say both; the word E3 in it is the evaluator's, whose sources are bound in the freeze. PROPOSED: leave it.

Corrected before A was opened: a first version of this page (its first commit) said that `first.json` has the profile `a3a-pair`. It has `a3b-pair`, so the choice between the two old profiles doesn't arise for a visitor on Linux.
