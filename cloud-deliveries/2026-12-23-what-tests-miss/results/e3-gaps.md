# What the frozen set of edition 3 left untested, and 117 documents for it

Main is commit 875e89ad. Edition 3's folder is not touched. Everything ran on Linux; **on Windows: NOT RUN**.

**What there is.** [docs3/e3.py](../docs3/e3.py) has the documents, with a reason each. [patches/e3-gaps.patch](../patches/e3-gaps.patch) adds two files to `compiler/m2/development`: the kept test `e3_gaps.py` and its table `e3_gaps.json`. [e3-gaps.tsv](e3-gaps.tsv) says which planted fault each document sees. The programs that made all this are in `docs3/make/`.

| Part | Documents | Closes |
|---|---|---|
| rows with endings | 25, and 9 of them again under a3a-pair | every pair of a priced row and an ending that can occur. What stays zero is "lacks construction" in the eleven rows that cost no construction |
| order of the questions at one event | 33 | stop before the quote, then work, then construction, then the stop under the hold, for seven forms, reads, call and get |
| who paid | 8 | an argument through a let, the none that a let binds, a call as second argument |
| depth and jumps | 10 | levels 64 and 65, a jump at level 64, 64 jumps with calls between them, a self-call that is a jump and one that is not |
| cause `stack guard` | 5 | the schedule may order a stop with this text |
| equal values, zeros, empty tuples, rules that nobody calls | 17 | names of formed values, the pool's zero beside a computed one |
| asked for by drawn faults and by the runtime's fault list | 10 | texts at the borders of UTF-8, carry and borrow over 32 digits, a jump into rules, the sample of a second visit |

**Second sources (SOURCE).** Each record is compared under both observers, 234 in all.
- Two programs written from edition 4's page alone (`writer`, `ev4` of 2026-12-23-division-price) give all 234 byte for byte. They know only `a4-pair`, so a document is read under that name and the lines are turned back where edition 3 writes something else: `digit_reads` and `accesses` for `digit_ranges`, and no `meaning_manifest` under a3a-pair. I wrote this turning back from E3-h. Checked on the frozen set, every record of a run agrees too.
- `contrib/evaluator-rust`, written from edition 3's page, prints **no record lines**. So "byte for byte" is impossible with it. It agrees on the end, the result, the paid sums and the sample in 234 of 234. It builds without a network.
- `hand.py` agrees on every price, end and answer in 232. The other two are one document whose answer is a report, which has no price.
- No document has only one source.

**Seen to fail (SOURCE).** Each of the 117 fails with a planted fault, and 36 of them with one that no frozen document sees. For the rows that fault is artificial: a wrong visit in a line of one shape. The kept test plants 22 faults in the runtime and spoils every answer of the evaluator in six ways; all are seen. Six of the runtime's listed faults are seen neither by the frozen set nor by a new document: the generation, the places not emptied, a set left open after a stop, the source of the last move, and two in the texts of the program (K21). RUNTIME.md says of all six that no run shows them.

**A run that stops itself.** `levels-65` needs a 65th activation. The compiled program stops there, and its record is, byte for byte, the evaluator's record of a stop ordered at that call with the cause `stack guard`. The test demands just these bytes, lists the document as incomplete and never counts it as a match.

**Drawn faults.** Of the 660 rows of the bank at the time, 31 are seen by edition 4's set and not by edition 3's. INFERENCE, by reading the places: all 31 stand in the code of the seven new operations or of the ranges of digits, so none concerns a3b-pair, and no new document sees one. 35 more are reached and seen by neither set; one of them, the first byte of a character of four bytes, is seen by `utf8-edges`. The other 34 stay unseen, and I did not check each for whether a record could show it.

**Repeat.** `S`, `D` and the `LOOM_` variables as in the setup, main's clone in `$S/e3/main`, its evaluator in `$S/e3/ev`, the Rust folder built in `$S/e3/rust`:

~~~
python3 $D/docs3/make/gen.py ; python3 $D/docs3/make/table.py                  the documents, the sources, the table
python3 -B compiler/m2/development/e3_gaps.py --evaluator PATH                 an evaluator, 3 s
LOOM_TREE=CLONE LOOM_EVALUATOR=PATH python3 -B on_linux2.py CLONE/compiler/m2/development/e3_gaps.py NEW_FOLDER --evaluator PATH      compiled programs too, 15 s
python3 -B compiler/m2/development/e3_gaps.py NEW_FOLDER --evaluator PATH      the same on Windows: NOT RUN
~~~
