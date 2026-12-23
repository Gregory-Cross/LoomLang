# Final reader of the test set of edition 3

**Verdict: PASS WITH NITS for the set with `final.patch`. As delivered (c9f530b5): RETURN.**

- **Answers.** All 320 stored answers are what the page demands. I found no wrong one.
- **Tools.** As delivered, the runner failed a right evaluator that refuses in better words. `seal.py` could seal a set whose own checks had run nothing. Both are repaired.
- **Holes.** Ten mistakes that somebody could make from the page went unnoticed. The patch adds 110 documents, and each of the ten now fails.

The patched set is sealed **as a trial** for the page of f2d9b048. In a throwaway copy with an empty `open.json` the final seal went through. There the evaluator of main ended with `PASS` and `PASS, renamed`, and so did my own, with 464 refusals in other words (SOURCE, run).

**Still open**
1. **Owner:** two to four short additions to the page (`PAGE.md`). If the page changes, seal again.
2. **Another reader, briefly:** my changes to the tools (part 8). Yes, it needs one: my check in `seal.py` was wrong twice, and only a planted fault showed it.
3. **Windows:** NOT RUN.

To use it: copy the delivered `set/` into an empty Git folder, run `git apply final.patch` there, and put the result at `compiler/m2/editions/E3/tests` beside the page of f2d9b048. `run.py check` must then print what stands in `SEAL.txt`.

## 1. README, step by step

SOURCE: steps 1, 2, 4 and 5 gave what the README says. Step 6 was run with the patched set. What a stranger lacks:
- **Step 2** ends in a traceback unless the three older `claude/*` branches are fetched.
- **Step 5** doesn't say how to get OCaml. On Ubuntu: `apt-get update`, then `apt-get install ocaml-nox`.
- **Step 6** needs the page of COMMIT one folder up, so check that commit out first.
- Sealing the same content twice gives two digests, since the seal before is part of it. A second person compares and doesn't seal again.

## 2. The answers

I wrote an evaluator from the page, the contract and PROGRAM-INPUT.md (`own/page_eval.py`). Its 640 answers were bound by digest before I opened a stored one (`own/FROZEN.txt`).

| Compared | Result |
|---|---|
| Records | 370 of 370 equal byte for byte |
| Refusals | 270 of 270 equal in exit, kind, number of grounds and byte |

So all documents were worked out, not only 40. `own/FORTY.md` lists forty, the ten hardest first, with M20 (`a-site-twice-in-one-wrong-kind-add`), M30 (`a-definition-called-interned`), G21 and Gap21.

**G21 wasn't made quite rightly.** E3-f says "Change no other field", but `declarations` had been changed from `{}` to `[]`. The patch puts `{}` back; the record stays the same byte for byte. The rest follows the steps: the profile a3a-pair fits the population A-3a, and the labels `empty` and `none` are free, since no candidate gives any. The total of 23/7 also stands in the page of edition 2.

## 3. The tools

A subagent and I read all four programs whole. It made 26 attempts to get a wrong PASS or seal and 17 to have something right refused (`tools/ATTACK.md`). `run.py` never passed a wrong answer to a question that the set asks.

| Fault | Repair |
|---|---|
| `seal.py` took exit 0 of a check for good, also when `cases.py` or `sentences.py` had lost its end and ran nothing | It wants the last line of a whole run |
| A changed heading, link or order of the page went unsaid whenever a sentence changed too, as it does now | It compares with the page of the last seal and names them |
| `check` hid why the set was sealed, and so that compiled programs weren't run | It prints the reason |
| A set sealed by hand as final passed with open points | `load` refuses it |

**Limits that stay:** a sentence row that names an unfitting document is seen only by a reader, and `seal.py` can't tell whether PROGRAM was built from COMMIT.

## 4. The words of a refusal

The runner didn't do what was decided. Without `--own-words` other words failed; with it the run ended at exit 3 at best. Now these count: exit 2, empty output, some word, and the kind of ending. The kind shows in the number of grounds or the reader's byte, which the message must name. A crash is no refusal. `--own-words` only prints the pairs.

- Each part of the repair was taken out once, and a case failed each time (`own/plantmine.txt`).
- Sealing still asks main for its very words. A changed stored word was refused.
- **The price:** a refusal for a wrong reason passes if the kind is right. `set/README.md` says so.

The open question of the two rows with `words_on_main` is settled by this: neither wording is asked of another evaluator.

## 5. The sentences

A subagent read the 205 new rows and 50 others and planted 79 faults in main's evaluator (`sentences/SENTENCES.md`). I checked its two wrong rows against the records myself.
- **Two rows named documents that don't show their cause:** `undeclared-choice` and `pattern-alternative-out-of-range`. Other documents of the set do.
- **One reason was wrong** (the limit of 64 frames can be tested), and five rows named too few documents.
- The page of main has 15 new sentences and lost one. All 703 are bound: 515 with tests, 188 with a reason.
- I broke 20 sentences in my own evaluator; the delivered set noticed all 20 (`own/plants.txt`, s01 to s20).

## 6. What no document tested

I made 1,430 small changes to my evaluator, one at a time. The delivered set missed 184; the new documents catch 80 of these. What is left (`own/mutants.txt`) changes nothing in the program, repeats a wrong kind at a further place, or concerns the bound of 100,000 reserved labels, which needs a document of more than a megabyte.

The five likeliest mistakes, INFERENCE as to likeliest:

| Mistake | Delivered set | With the patch |
|---|---|---|
| Equal contents share a name, as in editions 1 and 2 | caught | caught |
| A visit is counted before the operands and not at the quote | caught | caught |
| Members are sorted by UTF-16, as Java, C# and JavaScript do | **missed** | caught |
| A none or empty tuple of the pool is used although no root reaches it | **missed** | caught |
| A value of the wrong kind is taken, as `"xy"` for a list of two names | **missed** | caught |

Also missed before: two binders written `f.r0.b0`; any `option.0` taken for the none; an analysis in an operation inside a field or payload; two widths of Sub; literals of uncalled definitions as roots; two Unicode spellings of one letter.

The answers to the 110 new documents are my evaluator's. Main's evaluator, compiled programs and the stranger's Go program of the second review all agree (records byte for byte, refusals by exit and empty output).

For the compiler, not for the set: it refuses `a-context-is-no-string`, `form-a-batch-is-not-null` and `form-descriptors-are-no-string` only because Python stumbles over them (TypeError).

## 7. Guesses that the page leaves

`PAGE.md` has the words. In short:
- **`public_actions` and `later_readable_state`:** no real guess, since E3-h excludes every other place, but it takes two sections to see it.
- **`choice` in the source of a case:** a guess, as the author says.
- Two of my own: where `scheduled_stage` stands, and that `choice` in a report is the name alone.

## 8. What nobody else has read

- `run.py`: `CRASH`, `other_words`, `judge`, and the lines about `read` in `compare` and `main`. `seal.py`: `other_words` and its one use. `cases.py`: the cases about words. `git diff` after the patch shows 38 changed lines in `run.py`, 26 new in `seal.py` and 71 new in `cases.py`. The four repairs of part 3 were written by the subagent and read by me.
- 36 new or changed rows of `sentences.jsonl`, and 15 of the page's new sentences among them.
- The 110 documents. A sample is enough, since three evaluators written apart from each other agree on them.

| Last check, on the patched set | Outcome |
|---|---|
| `cases.py` | 151 cases, 0 wrong |
| Evaluator of main, plain and renamed | 430 ran, 0 failed |
| Compiled programs on Linux, plain and renamed | 417 ran, 0 failed, 13 not run, as listed |

**NOT RUN:** Windows; the patched set under Python 3.11 and 3.12 (the delivered one was); `desk.py` on the new documents.

Paths `/tmp/w` in the scripts stand for my scratch folder; set them before a run.

SHA-256 of this run.py, which binds all of it: f4d8023b7efd5b88d17e12df32c382906d09fb34fc49ec0e6b1854ebe85a9254

Seal: 68b1f57a0084438fc95bc96f53fd404af6e7935942a8ac74795bed4740fb14df. Patch: SHA-256 c45507edee10ce05c93b3df005ba6c8d75b9ec2ce92c626bcea408fd29351b26.
Written 2026-12-23T15:23Z.

Lessons: a check that can only refuse must be seen refusing. My guard for main's words looked right twice and did nothing twice (once overwritten, once looking for a line break before the first line).
New ideas: (PROPOSED) keep `own/page_eval.py` and `own/mutate.py` beside the set: systematic small changes to an evaluator found in half an hour what three readers and hand-picked faults had missed, and they can be run for every later edition; keep the evaluator's digest in `set.json`.
