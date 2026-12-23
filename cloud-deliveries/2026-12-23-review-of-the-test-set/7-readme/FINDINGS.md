# Part 7 · The README, read by a stranger

**With the README alone the stranger can't judge their evaluator. With `run.py` open they can, but a right evaluator with its own words of refusal ends FAILED: 66 of 163 documents, 130 of 326 runs.** The corrected `README.md` and `run-words.patch` close both. SOURCE (run), `walk.txt`.

## Findings

**1. A right refusal in other words fails (serious for any second evaluator).** SOURCE: `mine.py` answers rightly everywhere and differs only in the words of refusal. The delivered runner gives exit 1, 66 documents FAILED, "refused for another reason". Reading "the evaluator's own" in the last paragraph, a stranger can take it for their own evaluator's.
Correction (PROPOSED): `run-words.patch`, option `--own-words`, described below.

**2. The README never says how PROGRAM is called (blocks the walk).** Missing: the arguments `KEY OBSERVER program-stdin BYTES`, the document on standard input, exit 0 with the record on standard output, exit 2 with the words on standard error, the limit of 20 s, several starts at once. The first try, a program that takes a file name, failed all 163 with "exit 64 instead of a record: usage". `run.py`'s own text points only to "the command line of reference/ocaml"; it stands in `reference/ocaml/PROGRAM-INPUT.md`, not in the README there. KEY `x/x` for a document that can't be read stands only in the code.
Correction: section "Judge your own evaluator" of the new README.

**3. False or misleading statements of the README.** SOURCE unless marked.
- "The words of a refusal are ... not part of the edition": partly false. The edition fixes the exact count of several grounds (E3-d, twice) and, through PROGRAM-INPUT.md, the byte at which the reader refuses.
- "Take DIGEST from the build record": no file of the set or the page says what that is. A stranger has none and can only take the digest from `run.py digest`. Then a PASS shows no more than that the file didn't change. The digest covers one file, so a wrapper or a Python program with modules is bound only in part.
- "A few keep the label of the list they come from": 52 of 163 do, and 32 of these carry the same label `B/S`.
- "the file name says what they test": false for two. `two-grounds-a-repeated-branch-of-no-choice` has 3 grounds, `report-an-empty-rule-list` gives no report but 2 grounds under both observers. PROPOSED names: `three-grounds-a-repeated-branch-of-no-choice`, `two-grounds-an-empty-rule-list`.
- "`set.json`: ... the digests of the files above": not of the documents; theirs are in `expected.jsonl`.
- The exit table is incomplete: a wrong command and an unknown document also give exit 1, without the last line FAILED.
- `decided` is explained only through what `today` does. Not mentioned at all: names of documents after the rule run only those, and `run.py check`.
- "about 20 s" for `cases.py`: 127 s here, on a machine shared with other readers.

**4. Two documents claim to test sentences they can't.** SOURCE: `canonical-is-K0` and `hash-is-H0` are refused under the decided names, yet `sentences.jsonl` names each at 20 sentences. 19 of them are about runs, such as "The entry event comes before every activation". INFERENCE: the links come from today's names, where both documents return. On failure they print three wrong sentences. No sentence depends on them alone.
Correction: leave them only at "K0 and H0 are labels."

**5. Compiled refusals of the reader don't name the byte the edition fixes, and the set accepts it.** SOURCE: `compiled.json`, `words`: `reader-65-open-containers`, `reader-no-escapes` and `the-reader-refuses-a-repeated-member` name no byte; `reader-no-surrogate` names position 126 where the reference names byte 127. All four are listed as tests of "PROGRAM-INPUT.md fixes which byte the message names".
Correction: list these four openly as a known difference, or let the owner limit the sentence to the evaluator.

**6. There is no index from a document to its sentences.** `sentences.jsonl` goes the other way and is cut: 98 sentences name six documents and only count the others, 2,239 in all. A failure shows the first three in the order of the page, often general ones. `grep '"NAME"' sentences.jsonl` is in the new README, with this limit.

## Can it be read?

SOURCE (`measure.txt`), decided names:

| | Number | Middle | Largest | Sum |
|---|--:|--:|--:|--:|
| documents, bytes | 163 | 621 | 3,290 | 115 KB |
| ordinary records, lines | 99 | 5 | 202 | 1,224 |
| ordinary records, bytes | 99 | 8,225 | 370,601 | 2.4 MB |
| linked-exact records, lines | 97 | 5 | 202 | 1,212 |

- **The documents, yes. The records, not whole.** A line of a record has about 2,000 characters; the record of `prices-of-compare` fills 5,602 lines when it is laid out.
- INFERENCE, time for a careful reader: about 5 h for the documents against their names and sentences (2 min each); about 14 h for the 820 ordinary lines without the two longest records (1 min each); about 3 h for the 91 lines in which linked-exact differs by more than the observer's name; 1 h for the two longest. **About 23 h.** The minutes are assumed, not measured.
- **What could shrink.** Five documents hold 46 % of the record bytes: the two with 202 lines and `wide-numbers-through-branches-and-calls-1` to `-3`. The two make 100 calls although more than 64 are enough, so a third could go. `start_context` is repeated in each event, 20 % of all bytes; it belongs to the format, so only a display can leave it out. When `today` goes, 205 KB of 409 KB packed records go; 132 of its 196 records are equal to the decided ones already.
- **Names:** apart from the two above and `canonical-is-K0`, `hash-is-H0` (they don't say that they are refusals), I found none whose purpose stays hidden, though `wide-numbers-...-1` to `-3` don't say how they differ. The digit in `compare-33-digits-that-differ-at-digit-31` counts from 0; checked for all four.
- `expected.jsonl` is for the runner: 736 characters a row, mostly digests. The words of refusals can be read there.

## The patch

`--own-words` works for `evaluator` only. A refusal still needs exit 2 and an empty standard output. In place of equal words it demands a message that isn't empty, that names the number of grounds or the reader's byte where the stored words have one, and that names no other number of grounds in the reference's phrase. Then it prints stored and found words and sentences under READ.

**Why no wrong refusal passes silently:** each message that differs from the stored one is either FAILED or printed under READ, and with the option the run has no way to exit 0, even for the reference evaluator. One message that answers for several different refusals is named apart. Without the option nothing changes: the reference passes, and `cases.py` gives 49 cases, 0 wrong.
**Limit:** a wrong reason without a fixed number ends with exit 3, not 1. Only the reader of READ can see it.

| Fault planted in what `mine.py` answers | Exit | FAILED | READ |
|---|--:|--:|--:|
| none | 3 | 0 | 66 |
| compare costs 1 too much | 1 | 15 | 66 |
| "unsupported" for every refusal | 1 | 19 | 47, and named as the same words |
| refuses without a word | 1 | 66 | 0 |
| one ground too many | 1 | 15 | 51 |
| the byte after | 1 | 4 | 62 |
| wrong reason for two documents | 3 | 0 | 66, and named as the same words |
| accepts three documents | 1 | 3 | 63 |
| refuses six right documents | 1 | 6 | 66 |
| records printed before a refusal | 1 | 66 | 0 |

A failure is easy to read once the parts are explained: "line 4 (compare at d.a): /fragments/0/requested/0: expected 24, found 25".

## Repeat

`sh walk.sh REFERENCE_EVALUATOR SET SET_WITH_PATCH` (some minutes), `python3 measure.py SET`. The set's own patch: `patch -p1 < run-words.patch` inside a copy of `set/`; no new seal is needed, since `run.py` isn't in `set.json`. The new README describes the patched runner; without the patch its three passages on `--own-words` must go.

**NOT RUN:** `run.py compiled`; an evaluator really written from the page (`mine.py` asks the reference inside); Windows; new cases for the option in `cases.py` (they should be added with the patch); a timed human reading. The price fault first also changed lines that merely mention compare; after the repair only that run was repeated.
