# Part 4 · Sealing the set again

**Verdict.** The set can be sealed again, and both trial changes ended with PASS. The README alone isn't enough for that: a person gets stuck at five places. `seal.py` lets through 30 of 39 planted attempts, and for 27 of the 30 the right evaluator still passes afterwards (a few of these are harmless controls). It says that it judges nothing, which is true. But what it prints isn't enough for a second person either. Two things should be done before the page gets the decided names: apply `corrections.patch`, and take `today` out in the same change.

SOURCE means run or read here, INFERENCE and PROPOSED as named. `EXPECTED.md` was written from the README before `seal.py` was opened. It mostly holds. Point 3 is wrong: a wrong record without its digest is refused at once. In 8, the names of the changed files are printed, but not what changed in them.

## The two changes

| | 1 · the length of a tuple costs one work more | 2 · the decided names |
|---|---|---|
| Sentences, by `sentences.py` | 1 changed, 1 new, 1 gone | page alone: 2 changed, 11 new, 9 gone; with the descriptor 2, 12, 10 |
| Documents | 1 new | none; those there are enough |
| Answers | 17 documents changed, under both rules of names (34 answers each, and 2 new) | none |
| Descriptor | must change | needn't; better if it does (below) |
| Digest of the descriptor elsewhere | page 1, checks.json 1, SST-map.json 20, byte-cases.json 1 | the same, if it changes |
| Files changed | 12, with the new document | 4 without the descriptor, 8 with it |
| Result | PASS, plain and renamed; the evaluator of before: 18 of 289 fail | PASS, plain and renamed; nine planted faults: all fail (1, 2, 4, 5, 10, 11, 13, 57 and 57 documents) |

SOURCE. Machine time is seconds: building an evaluator 2 s, all records anew about 2 s, a run 2 s. The work is in reading the page and writing rows.

**Where the README leaves one stuck** (SOURCE):

1. Step 2 says "correct `expected.jsonl` and the records", and nothing says how. The form of a row is only hinted at, that of a line in the `.gz` isn't given, and no tool makes them. I wrote `regen.py`; from the old evaluators it gives back all 1152 answers and `expected.jsonl` byte for byte. Everybody will write such a script, and it copies the evaluator's mistakes into the set. The README must warn of this.
2. **The descriptor isn't mentioned.** Its digest stands in the page and in three more files. With the old one in `checks.json`, `seal.py` seals, the evaluator passes, and 217 of 288 documents fail as compiled programs (`a1_emit.edition` compares). Corrected, 262 run and 0 fail.
3. `compiled.json` isn't mentioned in step 2.
4. **Step 4 (take out `today`) can't be done as written.** `seal.py` names `records-today.jsonl.gz` itself and ends with FileNotFoundError. `cases.py` also has at least two cases that need `today` and then fail. With the patch `seal.py` works; `cases.py` is for its reader.
5. A changed sentence keeps its old tests. Nothing says that they must be seen to fail again.

**My own change 1 sealed a wrong set, and I didn't notice.** `cut-of-construction-in-length` now is a cut of work, so it no longer tests what its name says. In the old output this is `42 -> 46` and `14 -> 12` inside one line of about 900 signs. The patched tool names the document. I left the mistake in as the example; the correction is one more W in that document.

## The change to the names

PROPOSED words: `trial-2-names.patch`. `change2.py` has them too, and `rows2.py` the rows.

- Eight places of the page change: "K0 and H0 are labels", "even on a hit", "Fresh backing on formation hits too", "Reuse equal rooted constants first", four sentences in E3-c, "with the changes that E3-e names", and "ZeroSeed and ZeroNew …".
- The last but one is easy to miss. "What is not named here keeps the members that REF gives it, with the changes that E3-e names" brings `interned` back, unless the page says somewhere that it is gone and this sentence points there.
- `tuple.form` ("even when content is shared") can stay or go. I left it.
- "advances only at a Commit": no document can break this half, since a run ends at the first event that doesn't commit (INFERENCE).
- **Contract 42, 44, 50 and 121** state the old rule. The page says that the contract is word for word S3 R3, so I didn't edit it; the page says instead what of it doesn't hold.
- **The descriptor** also says the old rule in words of its own: `names.counter`, `hit`, `miss`, `zero`, and the text of `rows.case.form`. No evaluator reads or checks them (its source doesn't hold the digest of E3). Recommendation: change these five, since an edition whose own rule list contradicts its page will mislead a reader. It costs 23 digests. For the owner or Claude A.
- **After the change `today` still passes:** `run.py evaluator OLD DIGEST today` ends with PASS and exit 0 beside a page that says the opposite. So `today` must go in the same sealing, not "after the freeze".

## Can one seal a wrong set without noticing?

39 attempts, each run with the tool as it is and with the patched one (`attempts.jsonl`). The columns say what a careful person sees in the output.

| Attempt | As it is | Patched |
|---|---|---|
| wrong record or wrong words with corrected digest, `decided` | sealed; names only the files | sealed; names the documents |
| 11 answers from an evaluator that reuses names | sealed; the counts are the same; **the faulty evaluator passes, the right one fails** | names the 11 |
| `today` = `decided` | sealed; a hint in the counts; `decided` passes | names 59 |
| document dropped with its rows | sealed; 288 -> 287, no name | name, and the re-pointed sentences |
| document that no longer tests its name | sealed; **nothing to see** | "documents changed: 1 …" |
| sentence row pointed at a foreign document | sealed; only `sentences.jsonl` | old and new tests |
| new demand marked WORD | sealed; 157 -> 158 without the old number | shown as new, WORD |
| new demand with a reason that `WHY` doesn't have | sealed | **refused** |
| two rows for one sentence | sealed | **refused** |
| sentence turned into its opposite, tests kept | sealed; only the files | old and new words |
| sentence taken out with its row | sealed; only the files | shown as gone |
| page: order, doubled sentence, link, heading, block quote, head row, white space, CRLF (8) | sealed; only "changed: EDITION.md" | CAREFUL: the page changed and no sentence did |
| page: letter of a heading | sealed; prints a MOVED line for each sentence | the same, and CAREFUL |
| **descriptor changed, page names the old one; descriptor is `hello`** | sealed; only "changed: descriptor.json" | **refused** |
| **`checks.json` has the old digest** | sealed; nothing to see | **refused** |
| **`run.py`: `judge()` finds nothing wrong** | sealed; **nothing at all is printed, and every evaluator passes** | "files changed: run.py". `cases.py` also sees it: 18 of 23 cases wrong |
| `compiled.json` or `linux/io.h` changed | sealed; the file is named | the same |
| sealed twice | the second `why` replaces the first; no change shown | the old seal stands in `before`; OLD shows all |
| broken off between `set.json` and `run.py`, sealed again | `check` says DAMAGED; **the second sealing shows no change** | Ctrl-C: `set.json` is put back. Killed: CAREFUL at the next sealing |
| an answer row lacks `exit` | KeyError, and **`set.json` is overwritten** although the text promises that it stays | refused with a reason, `set.json` stays |
| from another folder | works | works |

Refused by both: a wrong record without its digest, a document missing or too many, a new sentence without a row, and changes in a table cell, in a code span or in a number.

The runs after a wrong seal matter most. Only wrong answers make the right evaluator fail. Everything about sentences, names of documents, page and descriptor passes for good, so only a person can find it.

## The second person

What `seal.py` prints is **not enough**: no document, answer or sentence is named, nor the old seal. It prints the digest of `set.json`, while the README wants that of `run.py` in the record. And `run.py` itself isn't in the list. PROPOSED check list, now in the README patch:

1. OLD from the last reviewed commit; its `run.py check` prints the SHA-256 that the last review wrote down.
2. `seal.py compare OLD` in the new folder (writes nothing). Everything it names belongs to the change; something removed, a new `why` and another ending need a reason.
3. The whole difference of the page, the descriptor and the programs, by eye.
4. From the page, before looking: ending and changed numbers of each new document and of one changed answer of each kind; then `run.py show`. `second.py` is an example without an evaluator: 40 lengths and 378 formed names of change 1 are right; with the wrong price 38 of 38 lengths fail.
5. `cases.py`; an evaluator that somebody else built, plain and renamed; when answers changed, also the evaluator of before: it fails exactly in the documents named in 2.
6. Into the review: commit, old and new seal, SHA-256 of `run.py`, page, descriptor and both programs, each from a command.

Steps 2 to 4 need a second person. The author can't replace them: one evaluator made the answers and passes them.

## The patch

`corrections.patch` (`patch -p1` in `tests/`): `seal.py` 52 -> 133 lines, `sentences.py` one line, `README.md` the last section. `run.py`, `cases.py` and the documents aren't touched. Each correction was seen to work on its planted fault above, and the 83 cases of `cases.py` still end as they must. After applying it, seal once; the first sealing can't show changed programs without OLD, since the old `set.json` has no `tools`.

If that is too much, these come first: page and `checks.json` must name the descriptor; `compare`; `set.json` put back after any failure; the records by `RULES`.

Not solved: MOVED sentences and the changes under CAREFUL are printed, not refused. The digests in `set.json` under `tools` bind nothing.

For the reader of `run.py`: `run.py digest TREE` doesn't cover `checks.json`, which the emitter reads. The tree with 217 failures and the tree with none had the same digest.

## What the first review knew

`6-sentences/FINDINGS.md`, read afterwards. Known there: links, order, doubled sentences, headings, MOVED, the free `why`, a doubled row, all old sentences on names, the members of REF, and contract 42, 44 and 50. Its proposals that `seal.py` refuse unknown reasons and that a link keep its target weren't taken up. New here: the descriptor against page and `checks.json`, `today` that passes beside the new page, step 4 that can't be done, `set.json` overwritten after an error, the lost list after an interruption, the silent change of `run.py`, contract 121 and the descriptor's own `names`, documents that lose their meaning through a changed price.

## Files

`EXPECTED.md`; `attempts.jsonl` (78 rows: 39 each for `as-it-is` and `patched`); `rerun.sh` does everything again with `build.py`, `regen.py`, `change1.py`, `rows1.py`, `change2.py`, `rows2.py`, `second.py`, `attacks.py`; `trial-1-price.patch`, `trial-2-names.patch` (the page alone); `corrections.patch`. The change of the descriptor is in the two `change` scripts, since the file is one line. The compiled runs and the kill between the two files were done by hand and aren't in `rerun.sh`.

NOT RUN: compiled programs with change 1 (the compiler has the old price) and with a `compiled.json` that lists too much; other prices of the edition's own files (`prices/`, `derived/`, the amounts in `checks.json`), which a real change of price would touch; Windows.

Lessons: a second person needs the names of what changed, not the digests.
New ideas: (PROPOSED) each sentence row keeps the fault that proved it, so that a changed sentence can be tested again by machine.
