# The tests of edition 3

PROPOSED place: `compiler/m2/editions/E3/tests`. The edition's page `EDITION.md` and its `descriptor.json` stand one folder up. The set judges any evaluator of edition 3, and compiled programs. It has 310 *documents*. A document is one program start, written as JSON. Each is run under two *observers*, `ordinary` and `linked-exact`. An *ending* is how a run ends: a return, a failure, a cut, a stop, a report or a refusal. A *record* is what a run prints: one line of JSON for each event and one for the result, or a single line for a report.

~~~
python3 -I -B run.py digest PROGRAM                                 the SHA-256 of a program or a tree
python3 -I -B run.py evaluator PROGRAM DIGEST decided               the reference evaluator
python3 -I -B run.py evaluator PROGRAM DIGEST decided --own-words   another evaluator
python3 -I -B run.py compiled REPOSITORY DIGEST decided             compiled programs, built here with gcc on Linux
python3 -I -B run.py evaluator PROGRAM DIGEST decided renamed       the same with fresh batch and start names (also for compiled)
python3 -I -B run.py check                                          whether the set is whole; the SHA-256 of run.py
python3 -B cases.py                                                 the tests of the runner itself (two minutes)
python3 -B sentences.py ../EDITION.md                               which sentences of a page have no test
~~~

Names of documents at the end of `evaluator` or `compiled` run only those. Such a run ends with exit 3 at best.

`decided`: the k-th value formed in a run is written `["formed",k]`, also when an equal value is there already, and the labels are K0 and H0 only. Judge a new evaluator with this word. `today`: the names from before that decision.

**What belongs together.** The set belongs to one page and one descriptor. `set.json` has their digests. When one of them changes, nothing runs until the set is sealed again; when both are away, nothing passes. The SHA-256 of `run.py` binds the documents, the answers, `linux/`, the page and the descriptor, so the record of a freeze needs that one digest. It doesn't bind `cases.py`, `sentences.py` and `seal.py`, which say nothing about a program.

**What a PASS doesn't say.** Each question is asked once in each run, so a program that is wrong now and then, or after many questions, can pass. A program that wants to deceive can: it can read this folder, or swap its own file. Only reading its source helps. The runner has no limit for the memory that an endless output takes.

**Python.** Tried with 3.11, 3.12 and 3.13 on Linux; not on Windows. `-I` keeps a file such as `json.py` beside run.py, and the PYTHON... variables, from going before Python's own.

**A freeze needs two runs**, plain and `renamed`. In the second a table of the stored answers fails. A table that ignores the two names would still pass: no runner replaces reading the program.

## Judge your own evaluator

PROGRAM is one file that can be started, without arguments of its own. If your evaluator is called in another way, write a small wrapper. For each document and observer the runner starts

~~~
PROGRAM KEY OBSERVER program-stdin BYTES
~~~

in the root folder, and writes the document to its standard input: exactly BYTES bytes, then the end of the input. OBSERVER is `ordinary` or `linked-exact`. KEY is the document's `batch/start`, or `x/x` when the runner can't take the two names from it, and may be ignored. The form of a document is in `reference/ocaml/PROGRAM-INPUT.md`, and edition 3 is in `EDITION.md`.

| Your answer | Exit | Standard output | Standard error |
|---|---|---|---|
| a return, failure, cut, stop or report | 0 | the record, equal byte for byte to the stored one, each line ended by one LF | nothing; words there fail |
| a refusal | 2 | nothing | the reason, in any words |

An answer has 20 seconds. Several are asked for at once, one for each processor.

**The form of a record.** The page fixes the prices, the names and the order of the lines. It doesn't name every member of a line: about 50 member names and 20 fixed words stand only in the stored records. Read those before you write yours. Documents with short records: `cut-of-work-at-a-local`, `cut-of-construction-in-a-tuple`, `stop-hold-at-an-add`, `prices-of-length`.

**A first run, and an evaluator that isn't finished.** An evaluator that can do nothing gives about 1,700 lines, so send the output to a file. The documents come in the order of their names, not from easy to hard. Choose by the words in the names, or by what the documents contain:

~~~
python3 -I -B run.py evaluator PROGRAM - decided --own-words $(ls documents | grep '^cut-' | sed 's/.json$//')
python3 -I -B run.py evaluator PROGRAM - decided --own-words $(grep -L -e '"case_of"' -e '"rules"' documents/*.json | xargs -n1 basename -s .json)
~~~

The second leaves out analysis and rules. An order that works: `cut-of-`, `prices-of-`, `stop-`, `report-`, `reader-`, then the rest. One mistake can fail a hundred documents, and a document shows only its first difference. So correct one and run again.

**Words of a refusal.** The stored words are the reference evaluator's. Without `--own-words` any others fail. With it the runner prints each of your refusals under READ, beside the stored words and sentences it tests, and a person must judge whether they give the same reason. There are 135 such documents. Stored words begin with `program:`, and what follows the last ` at ` is the place in the document. A few name another reason than the page does: the words for `reading` and `statement` speak of older editions, where this one just doesn't admit the member, and those of `reserved-grounds-have-a-bound` speak of entries, where the bound is that of the grounds. It compares by itself only what the edition fixes in a message: the number of grounds, and the byte at which the reader refuses. Write these as digits. It sees only that the number stands somewhere in your words, so the reader must see that it stands for the right thing. Words of a crash (`Fatal error: exception`, `Traceback`, `panic:`) fail. Such a run never ends with PASS: exit 3 and no refusal left in doubt is the best an evaluator with its own words can reach.

**DIGEST** is the SHA-256 of the program that is meant to be judged, taken when it was built or published, so that no other one is judged in its place. For your own trials, take it from `run.py digest PROGRAM`, or write `-`. It covers that one file: with a script (`#!`, `.bat`, `.cmd`) the run can't pass for that reason, and you name the digests of the other files yourself. The runner can't see that a binary starts another program or loads a library of its own: such a PASS holds for the files of that moment only, so name their digests too. A digest that you take from the file just before the run binds nothing: it must come from the build record. The runner gives the program an empty environment, and it checks the digest again at the end.

## Read the result

| Exit | Last line begins | Meaning |
|---|---|---|
| 0 | PASS, names decided | every document ran under both observers, as expected, on the bound program, beside the page and descriptor of the seal |
| 1 | FAILED | an answer or a count of endings differs, or it is another program, or there is none |
| 2 | DAMAGED SET | a file is missing, too many or changed, the page or the descriptor too; nothing was run |
| 3 | NOT A PASS | nothing compared differs, but something was NOT RUN, is to be READ, or the program or the page isn't bound |

PASS is the exit and the last line together. The last line ends with `, renamed` for a run with fresh names. A freeze under the decided names needs both `PASS, names decided` and `PASS, names decided, renamed`, and `PASS, names today` is worth nothing for it. A line above it names the SHA-256 of the run.py that judged; compare it with the one of the freeze. A wrong command also ends with exit 1, and prints the usage.

A failure names the document, the observer and the first place that differs, and up to three sentences of the page that the document tests:

~~~
FAILED prices-of-compare, ordinary
    line 4 (compare at d.a): /attempted_debit/0: expected 24, found 25
~~~

So in the fourth line of the record, the event `compare` at site `a` of definition `d`, the work paid is 25 instead of 24. `attempted_debit` is a pair, work and construction. Members are compared in the order of their names, so the first difference is often a consequence: here the wrong price itself is in `fragments`, at the phase `Quote`. To see everything about one document:

~~~
python3 -m json.tool --no-ensure-ascii documents/NAME.json
python3 -I -B run.py show NAME decided ordinary | python3 -m json.tool --json-lines --no-ensure-ascii
python3 -I -B run.py evaluator PROGRAM - decided NAME
grep '"NAME"' sentences.jsonl
~~~

The first can't show seven documents that aren't JSON, such as `reader-no-control-byte`: look at the file itself. The second prints the stored record, or for a refusal its words (leave out the part after `|` then). The last prints sentences that the document tests. Most sentences name at most six documents and count the others in `and_more`, so the list can be incomplete.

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

Before you begin, keep this folder as it was sealed: OLD below.

1. `python3 -B sentences.py NEW-PAGE` prints the new, changed and untested sentences. It doesn't see the order of sentences, white space, the targets of links, a sentence that stands twice, or headings after the `·`. Write a document for each sentence that a run can break, plant a fault that breaks it, and see the document fail. For a changed sentence do this too: the tests in its row were seen to fail for the old one.
2. When `descriptor.json` changes, put its new digest into the page, `checks.json`, `SST-map.json` and `byte-cases.json`. With an old one in `checks.json` every compiled program refuses.
3. Correct the data. Never take an expected answer from the evaluator alone: work out by hand from the page what must change, and compare.
   - `expected.jsonl`: one row for a document, `name`, `source` (free words), `document` (the SHA-256 of the file with its LF), and for each rule of names and each observer either `ending`, `exit` 0 and the `sha256` of the record, or `ending`, `exit` 2 and `words`. `ending()` in `run.py` names the ending.
   - `records-*.jsonl.gz`: one line for each record, `[name, observer, record]`, the record as one string.
   - `sentences.jsonl`: take the rows of gone sentences out, and give each new one `tests` or a `why` that is a word of `WHY`.
   - `compiled.json`, when a listed document, its stored words or the number of its lines changes.
4. `python3 -B seal.py "why" OLD` writes the counts and digests, also of the page and the descriptor one folder up, and names the documents, answers and sentences that changed. It refuses while `sentences.jsonl` doesn't fit the page. It judges nothing else.
5. When the page states the decided names, take out `today` before you seal, since it would still pass against the page: its records, its half of `expected.jsonl`, the word in `RULES` of `run.py`, and the cases of `cases.py` that use it.

If only the wording of a refusal of the reference evaluator changes on purpose, correct it in `expected.jsonl` and seal again.

**The second person** did not make the change, and works from the repository:

1. Take OLD from the last reviewed commit. `python3 -I -B run.py check` there must print the SHA-256 of `run.py` that its review wrote down.
2. In the new folder run `python3 -B seal.py compare OLD`. It must name OLD's seal, and every document, answer, sentence and program that it names must belong to the change. A removed document or sentence and a new `why` need a reason. A document with another ending may no longer test what its name says.
3. Read the whole difference of the page, the descriptor and the programs of this folder, not only what `compare` names.
4. Work out from the new page, before looking, the ending and the changed numbers or names of each new document and of at least one changed answer of each kind. Compare with `run.py show`.
5. Run `python3 -B cases.py`; it notices a runner that lets errors pass. Then run an evaluator that the author of the change didn't build, plain and `renamed`, bound by its digest. When answers changed, run the evaluator of before the change too: it must fail in the documents that `compare` names and in no other.
6. Write into the review: the commit, the old and the new seal, the SHA-256 of `run.py`, of the page and of the descriptor, and the digests of both programs, each from a command.
