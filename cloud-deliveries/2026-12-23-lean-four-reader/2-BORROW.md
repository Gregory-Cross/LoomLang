# 2. `Borrow.lean`, read and tried

SOURCE unless marked. The cases are in `tools/cases.py`, their answers for the delivered command in [cases.txt](cases.txt) and for the mended one in [cases-mended.txt](cases-mended.txt). 37 small pairs of texts, each built by lake; 25 went as I wanted, 12 didn't.

## Where it stops, as it should

A name that isn't there in `from`, `until`, `without`; words that `reading` never finds; `without` outside the range; a missing import; a text borrowed twice or overlapping; a parse error or an open comment in the old text; an error, too little depth or time in an old proof; a left-out declaration that something needs.
An axiom comes along by itself, and check 3 stops it, also if nothing uses it (fault 16). `sorry` gives a warning, on which check 3 stops. A changed old text rebuilds the new one if the lakefile has `needs`.
Attributes, private names, `mutual` and `where` come along.

## Where it says nothing

| Lines | What happens | In E4 today? | Mend |
|---|---|---|---|
| 42, 109 | **Windows.** `own` comes from `realPath`. If that has `\`, `library` gives `LoomE4\LoomE4\Price.lean` for `LoomE4`, and the first borrowed file doesn't parse. I put `\` into the path on Linux: the build stops at `Value.lean` line 8. That `realPath` gives `\` on Windows is INFERENCE; Windows NOT RUN | yes | done |
| 72 | `reading` counts its words in the whole old file: in a comment, or in a declaration that isn't borrowed, they count too. Then nothing is changed, silently | no: all five hit what is meant ([ledger.txt](ledger.txt)) | done, but for a comment inside a borrowed piece |
| 73 | `reading` changes every place, and doesn't say how many | `(R : Rule S)` stands in 8 declarations, 3 of them borrowed, all meant | not done |
| 94, 103 | a short name that two namespaces of one file have: `from` and `until` take the first, `without` drops both | no file of E3 has one | done |
| 45–49, 103 | `definitions` also leaves out everything without a name: `instance : …`, and `open … in def x`, whose name line 47 doesn't see. The comment says "leaves out all theorems" | only `namespace` and `end` lines | done |
| – | what lies between two borrows and is forgotten isn't reported | two helpers of `Count.lean` (`Act.isFormed`, `Effect.isForm`) have no counterpart; no sentence is lost | `tools/ledger.py` lists it |
| 70, 92 | with CRLF in the old text the elaboration is right, but `whole` prints pieces cut at wrong places | no, the files have LF | done |
| Whole, 14 | `whole` on a file that has only imports ends with "nothing stands between these two" | `LoomE4.lean` | not done |

## Limits of the idea, not of the command

- **A name or notation that means something else in the new place** is taken without a word if it still typechecks. No command that reads text anew can see this. What sees it here is `Real.lean`, for the definitions it reaches, and a comparison of terms ([3](3-WHOLE.md)).
- **A notation declared in the old file** can't be used further down in it: line 83 parses with the environment from before the borrow. It stops. E3 has none.
- **Without `needs` in the lakefile** a changed old text leaves the old result standing, and the build passes. A lakefile for E5 needs one entry for each older edition; nothing checks that.
- **A changed old text that still builds** is followed. Only check 6 stops it.
- After `until X` the namespace, `open` and `variable` lines of the old file stay in force for what is written below. A reader must know them.

`MEND.patch` changes some 20 lines of `Borrow.lean`. The mended command makes the very same terms of E4: 5,122 constants, 0 differences.
