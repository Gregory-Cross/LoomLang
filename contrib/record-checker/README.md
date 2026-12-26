# A checker for the records of edition 3

It gets a start document and the record of a run, and answers `accepted`, or `rejected` with the first wrong line and the rule that it breaks. Python 3.11 or later, nothing else to install.

```
python3 -I check.py START RECORD                 the new names of formed values
python3 -I check.py START RECORD --names today   today's names, as the reference prints them now
```

`RECORD` may be `-` for standard input. Exit 0 is accepted, 1 rejected. Exit 2 means that there is no answer: the files could not be used, or something went wrong in the checker.

```
$ evaluator E3/MixB ordinary program-stdin 944 < MixB.json > record.jsonl
$ python3 -I check.py MixB.json record.jsonl --names today
accepted
$ sed '9s/"settled":\[33,4\]/"settled":[34,4]/' record.jsonl | python3 -I check.py MixB.json - --names today
rejected at line 9, rule balance: settled[0] is 34, but must be 33
  see EDITION.md, E3-b, "For a known request (w,c) ...", and E3-e, "committed_pair sums their debits"; GAPS.md, A4
```

The rule names and their pages are in `rules.py`.

## How it works

A start and an observer leave no choice: at every point of a run exactly one next line is right. So the checker follows the run from the start document, forms the line that the rules ask for, and compares it with the given one byte for byte. Only if they differ does it take the given line apart, to name the first wrong member and its rule. A member that no rule knows is an error of its own (`unknown-member`), and so is a missing one. Nothing is skipped.

So the checker is a second evaluator. It shares no code with the reference, doesn't call it, and was written without a look at its source. But most of the form of a line stands in no page, and that part was taken from what the reference prints (`GAPS.md`).

## What "accepted" proves

**It proves**, if this program is right: every byte of the record is what edition 3 asks for, for this start document and the observer that the record names. This covers every event with its operands, price and reads, both allowances before and after, what is held and released, every name, the order and number of the lines, and the ending.

**It does not prove:**

- **That the pages are read rightly.** The checker is one reading of them. Where the pages say nothing, it asks for what the reference printed at commit `feefe95b`. `GAPS.md` lists each of these places. There "accepted" only means "as the reference does it", and an error of the reference would be accepted.
- **That a run took place, or who made the record.** A start fixes its record, so anyone can write it down without running anything.
- **Anything about a machine.** The record says what was read, held and released. Whether a program really did so, and whether it left its memory clean, needs other evidence.
- **That the document is the intended one.** The checker doesn't compare digests or receipts, and it doesn't look at the program from which the start was made. The labels in `context` are only copied.
- **Anything about the exit status or a message on standard error.**
- **For an empty record: which observer was meant, and why nothing was printed.** The evaluator prints nothing for a document error, for several grounds of refusal, and for an analysis below an operand. The checker then accepts an empty record if it is right for one of the two observers, and says for which.

A start whose profile is not `a3a-pair` or `a3b-pair` is answered with exit 2.

## What "rejected" means

The record is not the complete record of this start: the named line is wrong, or missing. That alone doesn't show a fault in the evaluator. A run whose output failed, or a compiled program that reached a limit of its machine, may rightly leave a record that ends early (EDITION.md, E3-e, "Only proven output failure permits a strict prefix, always incomplete"). The checker rejects it with `too-short`, or at the line where it goes another way.

The first wrong line is certain. The rule is that of the first wrong member on it, where causes are judged before what follows from them.

## The new names

Decided by the owner on 2026-12-22 and not in the pages yet. In short:

One counter for tuples, cases and numbers together. The k-th committed formation of a run makes the value `["formed",k]`, also when an equal value was formed before, is still held, or stands in the start document's catalogue. Values of the start document and the reserved constants keep the names they have. `interned` is gone from every line. Only names change: events, prices, balances and endings stay as they are.

`names.py` holds everything about names. No other module asks which naming is in force. When the change is in main, the class `TodaysNames` and the switch can go.

**No evaluator prints the new names yet.** They were tested on records of the reference that `test/rename.py` converts. That is weaker evidence than a real record, so two checks stand behind the converter. `test/run.py` converts each record back by a table of contents and gets the original again, byte for byte. And once, outside this folder, the names of 45,769 operands in 2,914 runs were compared with those of a third evaluator (the one of pull request 1, changed for this in a copy): no difference.

## Time and memory

One pass, front to back. No line and no event is kept, and a wrong line is not read much further than a right one could go, so a line without an end gets an answer too. What stays in memory:

- one frame for each call, operand list, initializer and subject that still waits (a call in tail position leaves none)
- the bindings that such a frame or the current step still needs, and the values in them
- one number for each site that was reached
- **with today's names also the content of every different value formed.** That can't be avoided: an equal value gets its old name back even if nothing has held it for a long time. With the new names a value is dropped as soon as nothing in the run refers to it.

That each argument of a call has its own payment, used once in the whole run, needs no list either. It follows from the way values are handed on, and `machine.py` gives the argument.

**About 20 µs per line** (Ryzen 7 9800X3D, Python 3.15). A line is around 2 KB, and lines get longer when many calls wait, because each one repeats them.

| Run | Lines | Time | Memory |
|---|---|---|---|
| a loop that forms nothing | 200,002 | 3.5 s | 15.6 MB |
| a loop that forms two values in turn | 600,003 | 10.3 s | 15.6 MB |
| a countdown with 10,000 different numbers, today's names | 90,010 | 2.0 s | 15.6 MB |
| a countdown with 40,000 different numbers, today's names | 360,010 | 7.6 s | 19.0 MB |

Python alone needs about 15 MB. With the new names the countdown stays at 16 MB, also with 80,000 numbers and 720,010 lines (today's names: 25 MB). This was measured once, with records that the checker formed itself, because no evaluator prints them.

## Tests

`test/` holds the tests, and `test/results.txt` what was run and its output. `EVALUATOR` is the built reference, see `reference/ocaml/README.md`.

| | |
|---|---|
| `test/run.py EVALUATOR 5000` | accepts all true records, notices changed ones. Its four parts can run side by side |
| `test/faults.py` | whole records of an evaluator with one fault: is the right rule named? |
| `test/damaged.py EVALUATOR 20000` | damaged start documents, most of which have no record |
| `test/measure.py EVALUATOR` | time and memory on long runs |

A start fixes its record, so every record that differs from the true one is wrong. There are three families of wrong records in `test/run.py`: one member changed (every member of every kind of line, up to nine ways each, among them the name of a value that is gone), whole lines or bytes changed, and the true record of a neighbouring start, in which one literal, operation, rule order, allowance or the like is different. The tests also ask that the checker names the first wrong line, and no other.

The true records are the evidence that the checker knows the rules. The wrong ones say less than their number suggests: the checker compares bytes, so it can't miss a difference, and they mainly test that it names the right line.

| | |
|---|---|
| True records of all 246 start files of edition 3 | 984, all accepted |
| True records at and just beyond a limit of the reader or the walks | 44, all accepted |
| True records of 5,000 random programs, with stops, refusals and failures | 20,000, all accepted |
| Wrong records: one member changed, about 15,000 kinds of change | 88,560, all rejected at the first wrong line |
| Wrong records: lines or bytes changed, 22 kinds | 20,806, all rejected at the first wrong line |
| Wrong records: the true record of a neighbouring start, 21 kinds | 53,910, all rejected at the first wrong line |
| Whole records of an evaluator with one fault, 13 faults | 26, all rejected with the expected rule |
| Damaged start documents | 20,000, no wrong answer |

Each start counts for both observers and under both namings. Changes that the checker does not notice: none. What was not run stands at the end of `test/results.txt`.

## How it was made

Two readers wrote down all rules from the pages, separately, and what the pages leave open. The merged list of gaps was committed before the checker was compared with any record (commit `84b21f10`). A third wrote the checker from the pages and both lists, and looked at the reference's output only where a gap was written down. A fourth tried to make it give wrong answers, and a fifth reviewed it. Neither found a wrong answer. What they did find is corrected. None of them saw the source of the reference. All five are Claude agents (Opus 5.6), and so is the author of the tests.
