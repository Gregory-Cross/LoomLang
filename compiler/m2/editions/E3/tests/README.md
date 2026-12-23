# The tests of edition 3

The set stands in `compiler/m2/editions/E3/tests`, with the page `EDITION.md` and `descriptor.json` one folder up. It judges any evaluator of edition 3, and compiled programs. A *document* is one program start, written as JSON. Each is run under two *observers*, `ordinary` and `linked-exact`. A *record* is what a run prints: one line of JSON for each event and one for the result, or a single line for a report. An *ending* is how a run ends: a return, a failure, a cut, a stop, a report or a refusal.

~~~
python3 -I -B run.py check                                     whether the set is whole, its seal, the SHA-256 of run.py
python3 -I -B run.py digest PROGRAM                            the SHA-256 of a program or a tree
python3 -I -B run.py evaluator PROGRAM DIGEST                  an evaluator
python3 -I -B run.py evaluator PROGRAM DIGEST --own-words      the same, and its refusals in other words beside the stored ones
python3 -I -B run.py evaluator PROGRAM DIGEST --probe          the probe image of the reference evaluator (also with renamed)
python3 -I -B run.py evaluator PROGRAM DIGEST renamed          the same with fresh batch and start names (also for compiled)
python3 -I -B run.py compiled REPOSITORY DIGEST                compiled programs, built here with gcc on Linux
python3 -I -B run.py show NAME ordinary                        a stored record, or the words of a refusal
python3 -I -B cases.py                                         the tests of the runner itself (about a minute)
python3 -I -B sentences.py ../EDITION.md                       which sentences of a page have no test
python3 -I -B seal.py                                          how to seal the set after a change
~~~

On Windows write `py -3` for `python3` (3.11 or later). Names of documents at the end of `evaluator` or `compiled` run only those; `*` and `?` may stand in them, in quotes: `"cut-*"`. Such a run ends with exit 3 at best, unless the names cover every document.

## Read the result

| Exit | Last line begins | Meaning |
|---|---|---|
| 0 | PASS | every document ran under both observers, as expected, on the bound program, beside the page and descriptor of a final seal |
| 1 | FAILED | an answer or a count of endings differs, or it is another program, or there is none |
| 2 | DAMAGED SET | a file is missing, too many or changed, the page or the descriptor too; nothing was run |
| 3 | NOT A PASS | nothing compared differs, but something was NOT RUN, isn't bound, or the seal is a trial |

PASS is the exit and the last line together. A freeze needs both runs, plain and `renamed`, with each of the two images; the second ends with `PASS, renamed`. In it a table of the stored answers fails. With `--probe` the lines are `PASS, probe` and `PASS, probe, renamed`.

A failure names the document, the observer, the first place that differs, and up to three sentences of the page that the document tests:

~~~
FAILED prices-of-compare, ordinary
    line 4 (compare at d.a): /attempted_debit/0: expected 24, found 25
~~~

So in the fourth line of the record the event `compare` at site `a` of definition `d` paid 25 for work instead of 24. Members are compared in the order of their names, so the first difference is often a consequence.

**What a PASS doesn't say.** It doesn't say that a refusal gives the right reason. Each question is asked once, so a program that is wrong now and then can pass. A program that wants to deceive can: it can read this folder or swap its own file. Only reading its source helps. The digest covers one file; the runner can't see that it starts another program or loads a library, so name their digests too. With a script (`#!`, `.bat`, `.cmd`) the run can't pass for that reason.

**What is bound.** The SHA-256 of `run.py` binds everything in this folder, the page and the descriptor. The record of a freeze needs that one digest. The packed records are bound by what is in them, since another zlib may pack the same text otherwise.

## Judge your own evaluator

PROGRAM is one file that can be started without arguments of its own. For each document and observer the runner starts

~~~
PROGRAM KEY OBSERVER program-stdin BYTES
~~~

in the root folder with an empty environment (on Windows with SYSTEMROOT alone, so a DLL must lie beside the program), and writes the document to its standard input: exactly BYTES bytes, then the end. KEY is the document's `batch/start`, or `x/x` when the runner can't take the two names from it; you may ignore it. The form of a document is in `reference/ocaml/PROGRAM-INPUT.md`, edition 3 is in `EDITION.md`, and its section E3-h names every member of a record.

| Your answer | Exit | Standard output | Standard error |
|---|---|---|---|
| a return, failure, cut, stop or report | 0 | the record, equal byte for byte, each line ended by one LF | nothing at all |
| a refusal | 2 | nothing | the reason, in any words |

An answer has 20 seconds, counted until the program and everything that it started have let go of its output, and may have 8,000,000 bytes. After ten answers that never came the rest isn't asked. A program that you start and leave without a pipe is stopped. Several are asked for at once, one for each processor.

**An evaluator that isn't finished.** Begin with `"cut-of-*"`, then `"prices-of-*"`, `"stop-*"`, `"report-*"`, `"reader-*"`, then the rest. One mistake can fail a hundred documents, so correct one and run again.

**Words of a refusal.** The edition fixes no words and no place in a message about a faulty document (E3-d), so refuse in your own. What counts is exit 2, nothing on standard output, some word on standard error, and the kind of ending. The kind shows in two numbers, which you must write as digits standing alone: how many grounds there are, if there are several, and the byte at which the reader refuses. A message that names several grounds where the document has an error is another kind. A crash is no refusal, even with exit 2. The run says how many refusals came in other words, and `--own-words` prints each beside the reference evaluator's. That is for you: a program can't tell whether your reason is the right one, and a PASS doesn't say so. Three stored reasons mislead: those for `reading` and `statement` speak of older editions, and those of `reserved-grounds-have-a-bound` of entries, where the bound is that of the grounds.

**DIGEST** must come from the build record. One that you take from the file just before the run binds nothing. `-` is allowed for trials.

## Files

- `documents/`: one start per file, with one LF at its end that isn't sent. The file name says what the document tests; the label inside says nothing.
- `expected.jsonl`: for each document who made it (`source`) and who checked its answer (`checked`), its digest, and for both observers the ending, the exit and the digest of the record, or the words of the refusal. Where main refuses in other words than those that were reviewed, both stand there: `words` and `words_on_main`. Neither is asked of another evaluator; sealing asks for the second.
- `records.jsonl.gz`: the whole records, `[name, observer, record]` in each line.
- `compiled.json`: `not_run` lists what compiled programs couldn't do when the set was sealed, `words` their own words for a refusal when they were stored. They are printed in part by Python, whose versions differ, so no run asks for them. A program that can do more by now is judged by the stored answers like every other.
- `sentences.jsonl`: every sentence of the page with documents that test it, or why none can.
- `open.json`: what is still open, in words. A final seal needs an empty list.
- `set.json`: the digests of all these files, of the programs, the page and the descriptor, the page's commit, the counts of endings, and whether the seal is a trial.
- `linux/`: two header stand-ins, for the compiled side only.

## When the page changes

Keep this folder as it was sealed: OLD below.

1. `python3 -I -B sentences.py NEW-PAGE` prints the sentences that are new, changed, moved, gone or untested. Give each a row in `sentences.jsonl`. Write a document for each that a run can break, plant a fault that breaks it, and see the document fail. The tool doesn't see order, white space, targets of links or headings after the `·`.
2. When `descriptor.json` changes, put its digest into its place on the page and into `descriptor_sha256` in `checks.json`, `byte-cases.json` and `SST-map.json`.
3. Correct the data. Never take an expected answer from the evaluator alone: work out from the page what must change, and compare. Say in `source` and `checked` who did what.
4. Commit the page. Then `python3 -I -B seal.py final COMMIT PROGRAM "why"`, PROGRAM being the reference evaluator built from that commit. It checks everything, in about two minutes, and writes nothing if something is open. `trial` in place of `final` lets the points of `open.json` stand.
5. A second person, who didn't make the change, runs `python3 -I -B seal.py compare OLD`, reads the whole difference, and works out from the page at least one changed answer of each kind before looking.
