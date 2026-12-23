# The tests of edition 3

PROPOSED place: `compiler/m2/editions/E3/tests`. The edition's page `EDITION.md` and its `descriptor.json` stand one folder up. The set judges any evaluator of edition 3, and compiled programs. It has 288 *documents*. A document is one program start, written as JSON. Each is run under two *observers*, `ordinary` and `linked-exact`. An *ending* is how a run ends: a return, a failure, a cut, a stop, a report or a refusal. A *record* is what a run prints: one line of JSON for each event and one for the result, or a single line for a report.

~~~
python3 -B run.py digest PROGRAM                             the SHA-256 of a program or a tree
python3 -B run.py evaluator PROGRAM DIGEST decided           the reference evaluator
python3 -B run.py evaluator PROGRAM DIGEST decided --own-words      another evaluator
python3 -B run.py compiled REPOSITORY DIGEST decided         compiled programs, built here with gcc on Linux
python3 -B run.py evaluator PROGRAM DIGEST decided renamed   the same with fresh batch and start names (also for compiled)
python3 -B run.py check                                      whether the set is whole; the SHA-256 of run.py
python3 -B cases.py                                          the tests of the runner itself
python3 -B sentences.py EDITION.md                           which sentences of a page have no test
~~~

Names of documents at the end of `evaluator` or `compiled` run only those. Such a run ends with exit 3 at best.

`decided`: the k-th value formed in a run is written `["formed",k]`, also when an equal value is there already, and the labels are K0 and H0 only. Judge a new evaluator with this word. `today`: the names from before that decision.

**What belongs together.** The set belongs to one page and one descriptor. `set.json` has their digests. When one of them changes, nothing runs until the set is sealed again; when both are away, nothing passes. The SHA-256 of `run.py` binds the documents, the answers, `linux/`, the page and the descriptor, so the record of a freeze needs that one digest. It doesn't bind `cases.py`, `sentences.py` and `seal.py`, which say nothing about a program.

**A freeze needs two runs**, plain and `renamed`. In the second a table of the stored answers fails. A table that ignores the two names would still pass: no runner replaces reading the program.

## Judge your own evaluator

PROGRAM is one file that can be started, without arguments of its own. If your evaluator is called in another way, write a small wrapper. For each document and observer the runner starts

~~~
PROGRAM KEY OBSERVER program-stdin BYTES
~~~

and writes the document to its standard input: exactly BYTES bytes, then the end of the input. OBSERVER is `ordinary` or `linked-exact`. KEY is the document's `batch/start`, or `x/x` when the document can't be read, and may be ignored. The form of a document is in `reference/ocaml/PROGRAM-INPUT.md`, and edition 3 is in `EDITION.md`.

| Your answer | Exit | Standard output | Standard error |
|---|---|---|---|
| a return, failure, cut, stop or report | 0 | the record, equal byte for byte to the stored one | ignored |
| a refusal | 2 | nothing | the reason, in any words |

An answer has 20 seconds. Several are asked for at once, one for each processor.

**Words of a refusal.** The stored words are the reference evaluator's. Without `--own-words` any others fail. With it the runner prints each of your refusals under READ, beside the stored words and sentences it tests, and a person must judge whether they give the same reason. It compares by itself only what the edition fixes in a message: the number of grounds, and the byte at which the reader refuses. Write these as digits. Such a run never ends with PASS: exit 3 and no refusal left in doubt is the best an evaluator with its own words can reach.

**DIGEST** is the SHA-256 of the program that is meant to be judged, taken when it was built or published, so that no other one is judged in its place. For your own trials, take it from `run.py digest PROGRAM`, or write `-`. It covers that one file: with a script (`#!`) the run can't pass for that reason, and you name the digests of the other files yourself. The runner gives the program an empty environment, and it checks the digest again at the end.

## Read the result

| Exit | Last line begins | Meaning |
|---|---|---|
| 0 | PASS | every document ran under both observers, as expected, on the bound program, beside the page and descriptor of the seal |
| 1 | FAILED | an answer or a count of endings differs, or it is another program, or there is none |
| 2 | DAMAGED SET | a file is missing, too many or changed, the page or the descriptor too; nothing was run |
| 3 | NOT A PASS | nothing compared differs, but something was NOT RUN, is to be READ, or the program or the page isn't bound |

PASS is the exit and the last line together. A wrong command also ends with exit 1, and prints the usage.

A failure names the document, the observer and the first place that differs, and up to three sentences of the page that the document tests:

~~~
FAILED prices-of-compare, ordinary
    line 4 (compare at d.a): /fragments/0/requested/0: expected 24, found 25
~~~

So in the fourth line of the record, the event `compare` at site `a` of definition `d`, the work asked for is 25 instead of 24. `requested` is a pair, work and construction. To see everything about one document:

~~~
python3 -m json.tool --no-ensure-ascii documents/NAME.json
python3 -B run.py show NAME decided ordinary | python3 -m json.tool --json-lines --no-ensure-ascii
python3 -B run.py evaluator PROGRAM - decided NAME
grep '"NAME"' sentences.jsonl
~~~

The second prints the stored record, or for a refusal its words (leave out the part after `|` then). The last prints sentences that the document tests. A sentence names at most six documents and counts the others in `and_more`, so the list can be incomplete.

Compiled programs end with exit 3 as long as `compiled.json` lists documents they can't run. When one of them runs after all, the run fails until the list is corrected.

## Files

- `documents/`: one start per file, with one LF at its end. That LF isn't part of what is sent. The file name says what the document tests. The label inside, `batch` and `start`, is another one in some of them and says nothing.
- `expected.jsonl`: for the runner. For each document its digest and, for both rules of names and both observers, the ending, the exit and the digest of the record, or the words of the refusal.
- `records-decided.jsonl.gz`, `records-today.jsonl.gz`: the whole records.
- `compiled.json`: `not_run` lists what compiled programs can't do yet, with the reason, and after how many lines a run ends for its stack. `words` has their own words for a refusal.
- `sentences.jsonl`: every sentence of the page by section and words, with documents that test it or the reason why none can (`WHY` in `sentences.py` explains the words).
- `set.json`: the counts of endings and the digests of the files of data above, of `linux/`, of the page and of the descriptor; `expected.jsonl` has those of the documents. `run.py` holds the digest of `set.json`.
- `linux/`: two header stand-ins, for the compiled side only.

## When the page or the names change

1. `python3 -B sentences.py NEW-PAGE` prints the new, changed and untested sentences. Write a document for each that a run can break, plant a fault that breaks it, and see the document fail.
2. Correct `sentences.jsonl`, `expected.jsonl` and the records.
3. `python3 -B seal.py "why"` writes the counts and digests, also of the page and the descriptor one folder up. It refuses while `sentences.jsonl` doesn't fit the page. It judges nothing else, so a reviewer reads the difference.
4. After the freeze, take out `today`: its records, its half of `expected.jsonl` and the word in `RULES` of `run.py`.

If only the wording of a refusal of the reference evaluator changes on purpose, correct it in `expected.jsonl` and seal again.
