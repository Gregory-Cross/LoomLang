# The tests for the freeze of edition 3

**The set has 132 documents, together 85 KB.** SOURCE (run):
- Each of the 284 sentences of `EDITION.md` that a document can test is tested by at least one of them.
- Together they notice all 355 planted faults: 256 in the evaluator and 99 in compiled programs. None was left that no document can notice.
- 132 is the exact minimum for these faults, these sentences and the 1,092 documents to choose from, as far as measured: the older documents were run against all evaluator faults, but against the compiled ones only if they were chosen.
- One command runs the set, in 1 second on an evaluator and 3 seconds on compiled programs.
- The evaluator of today and the compiled programs of today give no wrong answer. 12 documents wait for rules in the compiler.

~~~
sh tools/build_evaluator.sh REPOSITORY NEW_FOLDER                   (OCaml 4.14 on Linux; gives NEW_FOLDER/ref)
python3 -B run_set.py evaluator NEW_FOLDER/ref                      today's names
python3 -B run_set.py evaluator PROGRAM frozen                      the decided rule for names, and K0 and H0 only
python3 -B run_set.py compiled REPOSITORY                           builds and runs compiled programs with gcc
~~~

The word `all` at the end adds the 193 documents of `more/`.

## Still open

1. **For the owner, names.** Does a formed value get a number of its own if it equals a value *of the document*, or zero, none or the empty tuple? The decision says "whether or not an equal one was formed before". I took that without exception (PROPOSED), as the Lean branch does. Another answer changes the expected `frozen` records of 3 or 4 documents (`results/decided-rule.out`, E-N1 and E-N2).
2. **For the owner, words of the page.** Three places need a sentence before the freeze:
   - Line 104, "Count each built-in redeclaration and each declaration repeating an earlier name separately": is a second `option` one ground or two? The evaluator counts two. `PROGRAM-INPUT.md` line 62 can be read as one. PROPOSED: "A declaration that does both gives two grounds."
   - Line 106, repeated branch numbers: is a repeated number that is out of range counted out of range each time? The evaluator does so. PROPOSED: "A repeated number is checked against the count again."
   - Line 104, "A04's three walk bounds": the numbers stand only in `PROGRAM-INPUT.md` line 68. PROPOSED: write them into the edition.
3. **The decision isn't in the page yet.** Lines 59 (`interned`, the counter) and 11 (labels) need the new text, and so does `names` in `descriptor.json`. The evaluator of today accepts other labels than K0 and H0; the compiled programs refuse them already.
4. **Not tested by any document:**
   - The 141 sentences marked in `rules/RULES.md`, each with its reason.
   - One of the walk bounds, 100,000 fresh labels among the reserved roots. It takes a document of over a megabyte.
   - The second half of line 110, sentence 4: quotes and backslashes in names. The reader refuses both, so the case can't occur.
5. **NOT RUN:** the pinned Windows build, the probe image, storage and transport faults, compiled programs with rules, compiled programs under the decided rule for names. The compiled runs here are a trial, no conformance claim.
6. This work has had no independent review.

## 1. The sentences

SOURCE: `rules/RULES.md` has all 425 sentences with their line, the documents that test each, and the number of faults planted against it. L69.3 is the third sentence of line 69. 141 can't be tested by a document:

| Reason | Sentences |
|---|--:|
| tells how to read or judge evidence, or speaks of files of the edition | 60 |
| explains a word, names a source, or is historical | 35 |
| orders steps inside an event that no record shows, or asks a program to check itself | 24 |
| image frame, transport, storage, descriptor file | 17 |
| other editions | 5 |

"Tested" means that the document notices a planted fault that breaks the sentence. For 8 sentences no such fault could be planted; there the document was written for the sentence (marked `*`). Two sentences on calls (L71.2, L71.4) are tested only by compiled programs, because the evaluator has no jump and records no depth.
The sentences about named files (line 134) all hold: `results/facts.out`.

## 2. The faults

Three subagents wrote them. They saw the pages and the program, not the documents. The first 322 were committed before any of them met a document (`faults/FROZEN.txt`).

| List | Faults | Where |
|---|--:|---|
| `evaluator-admission.jsonl` | 105 | reading, grounds, reports |
| `evaluator-running.jsonl` | 130 | prices, names, rules, records, stops |
| `compiled.jsonl`, `compiled-more.jsonl` | 87 | 62 in the C text, 25 in the Python that reads the document and prints the program |
| `added-later.jsonl` | 24 | written by me after the first choice, for gaps you named that the frozen lists missed: the operands of `compare` and `get`, and values of the pool that differ in one point |
| `decided-rule.jsonl` | 9 | mistakes in the new rule for names; also by me, later |

So 33 faults are not blind: I knew the documents when I wrote them. Four of the 24 first stood in text that edition 3 never reaches; I moved them once.

Before this work, the edition's own files and the a3b starts noticed 138 of the 235 frozen evaluator faults. All earlier documents together noticed 206. 39 earlier documents with very long records were left out of that count.

## 3. The set

`set/LIST.md` lists each document with its sentences, ending, result, W, C, events, sample and digests; `set/EXPECTED.jsonl` has the whole digests. 95 documents are new and 37 are taken unchanged from the source branches and the edition; their `source` is noted.
A typical document has about 590 bytes. Because old documents are unchanged, the label `start` inside them is their old one; the file name says what they test.

The gaps you named are each in the set: rules in reversed order, a self call that starts again at the first rule, the wrong `compare`, an analysis as an operand of each operation, NEST (a site reached again inside itself) and EMPTY (a formed empty tuple).

**`more/`** holds the 193 new documents that the minimum doesn't need. Many sentences list several demands, such as six forbidden marks in a choice name. The set tests such a sentence at the item that a planted fault touched; `more/` tests most of the others. PROPOSED: freeze the 132 and run `all` as well, since it costs two seconds more at most.

## 4. Predictions

I predicted every new document from the pages before I ran it: refusals by hand, runs with a small model written from the pages (`tools/model.py`). Of the first 231, 230 were right. The one miss was a fault of my document: two rules shared a body, which the page forbids. The 57 later ones were all right.

## 5. The records under the decided rule

SOURCE (run). `tools/names.py` turns a record of today into the new one. It stops if a name in the record isn't the one it expects. Three ways were compared:

| Compared on | Result |
|---|---|
| my translation with the Lean branch, 325 documents of this set, both observers | equal, except one document that the Lean reader refuses |
| the same on the 286 starts of the Lean branch and 802 other documents | equal |
| my translation with a trial evaluator that has the decided rule built in | equal, byte for byte |

- 24 documents of the set get other records. Results, prices and events stay as they are.
- The one exception is a finding about the Lean text, not about names: it refuses the document with exactly 100,000 walk entries, which `PROGRAM-INPUT.md` allows. INFERENCE: it counts the reserved roots in the same walk.
- The trial evaluator is `tools/frozen-evaluator.jsonl`, five small edits (PROPOSED as a pattern for the real change, not as the change).

## 6. Compiled programs today

SOURCE (run), `COMPILED.md` has the names.

| Outcome | Set | With `more` |
|---|--:|--:|
| same records or the same refusal | 118 | 298 |
| refused already, as decided (labels) | 2 | 2 |
| wait for rules | 12 | 25 |
| different | 0 | 0 |

## 7. Two readers

Two subagents got 20 documents each, with neutral labels, and only the pages. All 40 predictions are right, with work, construction, events and sample (`results/readers.out`). So no fault of a page or document showed up this way. Their notes name the doubts; the two serious ones are in open point 2. One of the 40 documents later left the set.

## 8. The command

For each failure `run_set.py` prints the document, the first place where the record differs and the sentence that is broken. At the end it names the likeliest sentence for all failures together.

How far to trust that name: for a fault like one of ours it is right for 331 of 346. For a fault it doesn't know (each left out once) the first sentence named is right for 167 of 346, and one of at most three for 220. The other cases still tell you the document and the place.

## Files

`run_set.py`; `set/`, `more/`; `rules/`; `faults/`; `predictions/`; `results/`; `tools/` (each script says in its head what it does and how to call it). `results/candidates.jsonl.gz`, `matrix.jsonl.gz` and `chosen.json` let anyone repeat the choice with `tools/choose.py` (needs scipy).

Sources, at commit 724fd4f12a90571677c37e7b324894c4d02a4260 and these heads:
- review-of-stops-and-refusals 64f2f3fb949137669696d160c54941b1ba59e4c9
- review-of-pull-request-1 8c81a1153f619745074b8028bbc299fca6ddbc17
- review-of-rules-and-records e62785a8c2652165bbf8b319f0a8576616da0fe3
- names-theorem-in-lean 0f7128e436c365ba79a9dbfce9ac3ef25f25842e

Lessons: a frozen list of faults has gaps too, so hold it against the gaps already known before calling a set complete; and a planted fault that nothing notices may stand in text that never runs.
New ideas: (PROPOSED) run this set after every change of the evaluator or the compiler, in both name rules until the freeze; let the writer of the real change for names compare with `frozen` before touching the records; plant each new repair's old mistake into `faults/` so that the list grows with use.
