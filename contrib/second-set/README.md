# A second set of tests for evaluators of edition 3

**The [frozen set](../../compiler/m2/editions/E3/tests/README.md) decides whether an evaluator follows edition 3. This set only helps.** It has 70 programs for places where the frozen set is thin: tuples of more than 7 fields, numbers of more than 66 binary digits, loops of more than 500 turns, long names. Run the frozen set first; its README has the commands. If your evaluator writes no records, it can't pass either set: go to [the section for that](#if-your-evaluator-writes-no-records). If only this set fails, look the place up on the [page of the edition](../../compiler/m2/editions/E3/EDITION.md): your evaluator may have a fault that the frozen set doesn't reach, or an answer here may be wrong.

## Run it

You need Python 3.8 or later. In this folder:

```sh
python3 -B run.py -- PROGRAM
```

PROGRAM is your evaluator, with arguments of its own if it needs some. Put a path with blanks in quotes. With the [reference evaluator for Linux](../../docs/start/RUN.md#the-reference-evaluator-on-linux) it is `../../../loom-linux/evaluator`, and takes about 3 seconds. Each program runs under both observers, `ordinary` and `linked-exact`, so there are 140 runs. For each the runner starts

```text
PROGRAM BATCH/START OBSERVER program-stdin BYTES
```

and writes the document, exactly BYTES bytes, to its standard input. The same call serves the frozen set.

| Exit | Last line begins | Meaning |
|---|---|---|
| 0 | `PASS` | All 140 runs gave the stored record byte for byte, ended with exit 0 and wrote nothing to standard error. |
| 1 | `FAILED` | A run says `DIFFERENT`, or `NOT RUN` (it took too long or wrote too much), or `EXEC ERROR` (it couldn't be started). |
| 2 | *(none)* | `SET ERROR`: a file of this folder is missing or changed. Or the command is wrong. Nothing was run. |
| 3 | `NOT THE WHOLE SET` | What you asked for matches, but you asked for a part. |

**What a pass means.** Your evaluator wrote the same 140 records as the reference evaluator. **What it doesn't mean.** It isn't a proof, and it doesn't replace the frozen set. This set has no program with rules, none that is refused, and none that ends in a failure. The answers come from the reference evaluator, so a mistake of the reference would be in them too. All results and prices, but not the records, were also worked out from the page by a second program that knows nothing of the reference. A program that wants to deceive can read the answers.

## If a run differs

`python3 -B run.py --case let-11 -- PROGRAM` runs the case `let-11` alone. This set stores no whole records. To see where yours differs, run the same document on the reference evaluator and compare the two outputs. `answers.jsonl` has a line for each, with what it tests, and for each observer the length and SHA-256 of the record and the `answer`: result or stop, and the `[work, construction]` paid in all. The documents are in `documents/`.

More options: `--observer ordinary`, `--timeout SECONDS` (else 20 for a run, 60 for the two loops), `--max-bytes N`, `--jsonl`. The runner doesn't limit memory. `python3 -B test_runner.py` tests the runner itself. The runner has been used on Linux and Windows.

## If your evaluator writes no records

Then `public.py` compares only what it says in public: how the run ended, the result and the amounts paid. **That is never a pass.** The frozen set and `run.py` compare every line of the record; `public.py` can't see whether the steps in between are right. So it never says `PASS` and never ends with exit 0.

```sh
python3 -B public.py -- PROGRAM
```

It starts `PROGRAM START.json`, and `PROGRAM --linked-exact START.json` for the second observer. PROGRAM prints one line of JSON, without a byte order mark, writes nothing to standard error and ends with exit 0. It has 20 seconds for each run; `--timeout SECONDS` gives it more:

```text
{"end":"returned","result":116,"paid":{"work":10,"construction":0}}
```

`end` is `returned`, `cut` or `interrupted`. The last two have `"stop":{"axis":"work"}` (or `"construction"`) or `"stop":{"cause":"…"}` in place of `result`. A number is a JSON number, a tuple or a case is text, as in `"⟨3,2⟩"`. With `--linked-exact` two pairs are added, first work, then construction: `selected_debit`, what the selected step paid, and `available`, what was left after it. If your evaluator prints something else, write a small program that starts it with the same arguments, rewrites its line and keeps its exit code; that program is then PROGRAM.

| Exit | Last line begins | Meaning |
|---|---|---|
| 4 | `ANSWERS ONLY` | All 140 public answers are the same. The records were not compared. |
| 1 | `FAILED` | An answer differs, can't be read or didn't come. The line of the run names the members that differ; the right values are under `answer` in `answers.jsonl`, where `paid` is `[work, construction]`. |
| 2 | *(none)* | `SET ERROR`, as above, or the command is wrong. |
| 3 | `NOT THE WHOLE SET` | The same for the part that you asked for with `--case`. |

[The evaluator in Rust](../evaluator-rust/REPORT.md) writes the records too, and all 140 are the same: `python3 -B run.py -- PATH/loom-e3`. The [playground](../../playground/README.md) writes none; it gave all 140 answers, with Node: `python3 -B public.py -- node playground.js`.

## What it catches

Each fault was planted in the reference evaluator, and both sets were run.

| Fault | Frozen set | This set | Seen by |
|---|---|---|---|
| `get` takes the field before the right one, in tuples of more than 6 | passes | fails | `get-9-8` and others |
| position cut to 8 bits | passes | fails | `get-257-256` |
| position cut to 16 bits | passes | fails | `get-65537-65536` |
| tuples cut to 16 fields | passes | fails | `get-33-16` |
| wrong field in the later half of tuples of more than 32 | passes | fails | `get-33-16` |
| numbers of formed values start again at 1000 | passes | fails | `loop-500` |
| numbers of activations start again after 1000 | passes | fails | `loop-1001` |
| numbers of formed values start again at 100,000 | passes | **passes** | nothing here: a record that long has 500 million bytes |
| comparison skips the lowest digit | fails | fails | `compare-129-low` |
| a stop from outside is ignored | fails | fails | `get-15-14-hold` |
| wrong name read under more than 11 names | passes | fails | `let-11` |
| last carry lost in sums of more than 66 digits | passes | fails | `carry-67` |
| case around more than 66 digits costs 1 more | passes | fails | `wide-case` |
| `length` of a number of more than 66 digits costs 1 more | passes | fails | `wide-length` |
| 0 minus a number of more than 66 digits isn't 0 | passes | fails | `wide-sub` |
| comparison of lengths turned round above 66 digits | passes | fails | `wide-compare` |
| size of a sum above 66 digits thought to be known too early | passes | fails | `wide-add-work` |
| more than 16 arguments in the wrong order | passes | fails | `parameters-17` |
| names of sites cut to 16 letters | passes | fails | `site-18` |
| tuple costs 1 more inside more than 8 others | passes | fails | `nested-12` |
| last of three or more rules never tried | fails | **passes** | nothing here: no program has rules |
| carry lost at digit 128 | passes | fails | `carry-chain-130` |

One document isn't stored, because it has 262,000 bytes: `run.py` makes `get-65537-65536` from `get-257-256` and checks its SHA-256.
