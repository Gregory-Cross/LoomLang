# From the bytes of a file to its program, read by another

**It holds, with named changes, which are in the patches.** What the reader of edition 4's Lean text hands over is what the bytes say. I found no document that the page admits and that means something else by the rules.

| Part | Verdict |
|---|---|
| 1. My rules, first | [Pushed](01-rules.md) before `Written.lean` was opened, with a program made from them |
| 2. The rules | **Hold, with one change.** 81,562 documents beside my program, 18,997 with a meaning: 0 with two meanings. The rules also give a start to documents that the page **forbids**; [14 are written out](02-written.md), for 12 it is proved in Lean. The width of a number was bound to nothing: mended |
| 3. The statements | **Hold, with one change.** `prime_any`, `pell_any`, `code_any` were silent about a condition: they left out every document with edition 4's own profile. Mended. `prime_file`, `pell_file` and `code_file` are true but **idle**: they would hold for any bytes ([03](03-statements.md)) |
| 4. The mended comparison | **The reader is the same function**, partly proved now, the rest tested: 9 million pairs of trees and 21,562 documents, 0 differ. No old statement moved. **Eleven old fingerprints of `E4` did**, six of them only because Lean renumbered a helper ([04](04-reader.md)) |
| 5. From nothing, on today's main | **Passes**, with the check of `proof-check` and with `judge-read` on top. 16.4 minutes; 5 GB for the largest check alone ([05](05-build.md)) |
| 6. Six faults of mine | **6 of 6 noticed.** The same mistake in rules *and* reader passes every proof; only the fingerprints and the evaluator's frozen records see it ([06](06-faults.md)) |
| 7. Behind the whole list | **One command**, `add.py`; tried with none, some and all of the owner's yes ([07](07-patches.md)) |
| 8. The sentence | The report's was too wide in four places ([08](08-sentence.md)) |
| 9. Two more programs | **03 and 06 done**, 1.6 s together. 11 and 12 next, if wanted ([09](09-more.md)) |

## The patches, in order

Behind step 32 of `whole-list` (`e2562bc2`): `33-file-to-program`, `34-shelf-from-files` (both the first author's, fitted), `35-file-read` (my changes), `36-two-small-programs`. **All four or none.** They touch only `reference/lean/E4` and `E4-shelf`; no frozen byte.

    python3 -B add.py WHOLE_LIST SOURCE NEW_FOLDER [--yes …]

## The sentence for the front page of `examples/`, PROPOSED

> For 03, 06, 08, 10 and 13 this is proved from the bytes of the file that is run, which `--records` keeps: a yes, by the written rules, is true of the numbers in that file.

The file that is run isn't the `input-1.json` that a user edits: `run.py` makes it of that and the program. **Still to be believed:** that `run.py` wrote the user's question into it, that the evaluator follows the written rules, that our Lean text says what the page says, and Lean itself. The longer form for users: [08](08-sentence.md).

## Open

1. **For the owner: may the four patches go in behind the whole list?** They change the reader of the Lean text in one comparison and three words, and no answer of it. My lean: yes.
2. **For the owner: the sentence above** on the public page. It is in no patch.
3. **The Lean reader takes a document of more than 8,000,000 bytes**; page and evaluator refuse it. No theorem becomes false. The cure is one line in the reader and a premise in two theorems. PROPOSED, not done.
4. That every document which the page allows is taken is still not proved. Tested: no refusal that shouldn't be, but for the page's own bounds on walks.
5. The theorems for any file want the program's parts in the order of `program.json`. A document that a tool has sorted says the same and falls outside.
6. `22-text-from-file` waits for the folder `E4-text`, which the whole list doesn't have. NOT RUN.
7. **Windows and macOS: NOT RUN.** Some 270 older planted faults weren't run again on this tree; the 16 that my proofs could have made idle were, and two had been. They are mended.
8. **No person has read this**, neither the rules nor the proofs. Both readers are language models, of one family. My own patches 35 and 36 were read by nobody else.

No subagent was used: the parts hung on one another, and one build filled the machine.

Written 2026-12-25T03:04:37Z. SOURCE, run or read here, unless marked.

Lessons: a statement of the form "if this file says yes, then 7 is prime" is as true without the file; ask of every theorem whether it would still hold with its premise taken away ([checks/idle.lean](checks/idle.lean)). And when a check gets a new step, run its planted faults once on a copy *without* a fault: a copy that always fails notices everything.
New ideas: PROPOSED (1) `check.py --faults` first tries an unchanged copy, in all four proof folders (reference/lean) · (2) keep `page.py`, `dump.lean` and `fuzz.py` as a test: a second reader made from the page alone finds in ten seconds what 895 fixed documents may miss (reference/lean/E4/checks, trusted checker) · (3) a fuzzed document in each run of the evaluator's own suites (reference/ocaml) · (4) `run.py --records` prints the numbers that it wrote into the document, so that a user can compare them with the question (examples)
