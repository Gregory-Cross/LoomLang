# The tests of edition 3

PROPOSED place: `compiler/m2/editions/E3/tests`. One set for the reference evaluator and for compiled programs. A *document* is one program start. An *ending* is how its run ends: a return, a failure, a cut, a stop, a report or a refusal.

~~~
python3 -B run.py digest PROGRAM                             the SHA-256 of a program or a tree
python3 -B run.py evaluator PROGRAM DIGEST decided           the reference evaluator
python3 -B run.py compiled REPOSITORY DIGEST decided         compiled programs, built here with gcc on Linux
python3 -B run.py evaluator PROGRAM DIGEST decided renamed   the same with fresh batch and start names (also for compiled)
python3 -B run.py check                                      is the set whole; SHA-256 of run.py
python3 -B cases.py                                          the tests of the runner itself, about 30 s
python3 -B sentences.py EDITION.md                           which sentences of a page have no test
~~~

`today` in place of `decided` expects the names from before the decision: formed values share names, and records have the member `interned`. Take DIGEST from the build record. With `-` nothing binds the program, and the run can't pass. A script can't pass either, since its digest doesn't bind what it calls.

The set belongs to one page and one descriptor: `EDITION.md` and `descriptor.json` one folder up. `set.json` has their digests. When one of them changes, nothing runs until the set is sealed again; when both are away, nothing passes. The SHA-256 of `run.py` binds the documents, the answers, `linux/`, the page and the descriptor, so the record of the freeze needs that one digest. It doesn't bind `cases.py`, `sentences.py` and `seal.py`, which say nothing about a program.

A freeze needs two runs, plain and `renamed`. In the second a table of the stored answers fails, but a table under the rest of the document would still pass: no runner replaces reading the program.

| Exit | Last line | Meaning |
|---|---|---|
| 0 | PASS | every document ran under both observers, as expected, on the bound program, beside the page and descriptor of the seal. Both the exit and the last line count |
| 1 | FAILED | an answer or a count of endings differs, or it is another program |
| 2 | DAMAGED SET | a file is missing, too many or changed, the page or the descriptor too; nothing was run |
| 3 | NOT A PASS | nothing differs, but something was NOT RUN, or the program or the page isn't bound |

Compiled programs end with exit 3 as long as `compiled.json` lists documents they can't run. When one of them runs after all, the run fails until the list is corrected.

## Files

- `documents/`: one start per file, with one LF at its end. The LF isn't part of what is sent. A few keep the label of the list they come from inside; the file name says what they test.
- `expected.jsonl`: for each document its digest and, for both rules of names and both observers, the ending, the exit and the digest of the record, or the words of the refusal.
- `records-decided.jsonl.gz`, `records-today.jsonl.gz`: the whole records. `python3 -B run.py show NAME decided ordinary` prints one.
- `compiled.json`: `not_run` lists what compiled programs can't do yet, with the reason, and after how many lines a run ends for its stack. `words` has their own words for a refusal.
- `sentences.jsonl`: every sentence of the page by section and words, with the documents that test it or the reason why none can.
- `set.json`: the counts of endings and the digests of the files above, of `linux/`, of the page and of the descriptor. `run.py` holds the digest of `set.json`.
- `linux/`: two header stand-ins, for the compiled side only.

## When the page or the names change

1. `python3 -B sentences.py NEW-PAGE` prints the new, changed and untested sentences. Write a document for each that a run can break, plant a fault that breaks it, and see the document fail.
2. Correct `sentences.jsonl`, `expected.jsonl` and the records.
3. `python3 -B seal.py "why"` writes the counts and digests, also of the page and the descriptor one folder up. It refuses while the page has a sentence that `sentences.jsonl` lacks, or the other way round. It judges nothing else, so a reviewer reads the difference.
4. After the freeze, take out `today`: its records, its half of `expected.jsonl` and the word in `RULES` of `run.py`.

The words of a refusal are the evaluator's own and not part of the edition. They are compared because a refusal for the wrong reason would otherwise pass. If only a wording changes on purpose, correct it here.
