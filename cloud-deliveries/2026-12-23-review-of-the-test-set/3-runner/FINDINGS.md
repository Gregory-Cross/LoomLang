# Part 3: the runner

54 rows (attacks and controls) ran against the author's runner and against the patched one (`attacks.py`, `attacks-old.jsonl`, `attacks-new.jsonl`). 23 attacks passed the author's runner without a word and are noticed now, or the foreign code no longer runs. 7 remain that this runner doesn't stop (last part). The guesses in `attacks-frozen.md` were written before `cases.py` was opened. "Passes" means exit 0 with PASS, or for compiled programs their normal exit 3 with nothing named. All SOURCE (run) unless marked.

## Findings, gravest first

1. **Page, descriptor and set aren't held together.** One sentence more in EDITION.md or one byte more in descriptor.json: `run.py evaluator` says PASS. `sentences.py` sees a new sentence, but only if somebody runs it. It ends with exit 0 for a deleted sentence, an empty page and a changed head row, and never looks at the descriptor. For compiled programs the descriptor is noticed (it is in the tree's digest, and `a1_emit.edition()` compares it with checks.json and the page); a sentence more in the tree's page isn't.
   Mended: `set.json` has `edition`, the digests of both files, written by `seal.py`. `load()` checks them one folder up: changed or one missing, exit 2; both missing, exit 3 with "NOT BOUND". A compiled tree with another page or descriptor fails. `sentences.py` gives exit 1 for a sentence that is gone and for an empty page.
2. **`digest` of a tree leaves out `integration/child.c`, which is compiled into every program.** Changed, the tree keeps its digest and passes. Mended: `integration/` is in the digest, so trees get other digests than in the author's report.
3. **Code outside the digest runs.** (a) a stale `.pyc` in `__pycache__`, (b) `compiler/m2/tracemalloc.py`, which goes before the library's, (c) a linked folder `development/a1_emit`, which goes before `a1_emit.py`. Each ran with digest and result unchanged. Mended: leftovers aren't used, `compiler/m2` itself is no longer searched, linked folders are refused.
4. **Exit 0 without PASS:** if the tree's code calls `sys.exit(0)`, on import or in `prepare()`, the runner ends with exit 0 and prints nothing. Mended: exit 1. The README says that exit and last line count together.
5. **Words on standard error with exit 0 are dropped**, for both sides. Mended: FAILED.
6. **The document for the depth of calls checks too little.** A compiler with room for 40 calls instead of 64 passes unnamed (planted `DEPTH = 40`). So does a run with exit 1, or with no answer at all (planted in the played answers, `cases.py`). Mended: `compiled.json` says after how many lines the run stops (128, measured under both observers); exit 0 and no words are required.
7. **`linux/*.h` is bound by nothing.** A changed `io.h`, or a new `float.h` that gcc takes before its own, passes. Mended: both in `set.json`; a header too many is damage.
8. **The program can change or be steered.** Replaced after its digest was taken: PASS. Right only with a variable of the caller: PASS. A script whose digest is bound but which calls another program: PASS. Mended: digest again after the run; empty environment for the evaluator; a script gives exit 3.
9. **`seal.py` seals wrong sets.** It writes the seal before it checks, so a refused set stays sealed on disk. It accepts words that don't belong to their ending, and a page with an untested sentence. With `python -O` it says "sealed" although run.py kept the old seal. "It prints what changed" isn't so: it prints counts only. Mended: check first, restore set.json, name the changed files, refuse while `sentences.py PAGE` isn't clean.
10. **A PASS doesn't say of what.** The last lines name neither seal nor program. Nor did a compiled run say that 65 documents are refused in the compiler's own words. Mended: both are printed.

## Answer tables: `renamed`

`run.py evaluator PROGRAM DIGEST decided renamed` (also `compiled`) exchanges the letters of `batch` and `start` in all documents and, alike, in the records, with a new exchange each run.
- Sound here: both names stand once in each line of all 396 records and nowhere else in it (checked at each run); the length stays, since `reader-65-open-containers` and `reader-no-surrogate` name a byte in their refusal. All 163 documents change and stay different.
- Both evaluators pass, the compiled trees too (exit 3, 143 and 20), several times.
- A program that looks up the document's digest and reads the set's own records from disk passes the plain run and fails this one.
- A table under the document without its two names still passes. So it stops caches and simple tables, not intent. Worth it: about 20 lines and 1 s. PROPOSED: the freeze asks for both runs.

## What no runner prevents, or this one leaves

- A table that ignores the names; a bound binary that calls another program (both PASS). Only reading the source helps.
- A changed `judge()` in run.py, and somebody who seals again. PROPOSED: the record of the freeze names the SHA-256 of run.py. Through SEAL that one digest binds set, headers, page and descriptor; `run.py check` prints it.
- The compiler's Python runs inside the runner's process and can replace `judge()` (planted, exit 3 unnamed). It is bound code, so its review must see it. PROPOSED for later: a process of its own.
- A program that is right only at the first question, or that ignores what follows 7 million bytes: PASS; no document asks for it.
- The gcc on PATH and its variables aren't bound. The run claims nothing about the pinned build.
- Harmless: python -O, a document as a link to equal bytes, line ends around a refusal's words.

Noticed by the author's runner already: every change of list, order, counts, records, documents or `not_run` without a new seal; bytes after the gz; U+2028; a folder in `documents/`; names given twice; one LF more; the right words with a wrong exit; a missing document when sealing.

## The patch: `patched-set/`

run.py, seal.py, sentences.py, cases.py, README.md, compiled.json (one line) and set.json; the other files are unchanged. It is sealed for the page 877eca8b… and the descriptor e72c0d21… of the bound commit and must stand in `tests/` beside them.
- Evaluator, decided and today, plain and renamed: PASS. Compiled, both, plain and renamed: exit 3, 143 ran, 20 not run, 0 failed.
- `cases.py`: 75 cases, 0 wrong. 26 are new. With the author's run.py, seal.py and sentences.py 25 of them come out wrong (`new-cases-on-the-old-runner.txt`); the 26th is the control "sealing the set as it is". Four of the 25 are digest cases with a tree of dummy files: the old runner went past the digest check and stumbled later over the dummies. For three of them the real tree in `attacks.py` shows the same fault; the bare `.pyc` in `development/` was tried with the dummies only.
- The page changes once more: tried with one new sentence. The run stops (exit 2), `seal.py` refuses, one row in `sentences.jsonl`, `seal.py "why"`, PASS.
- If other parts change documents or records, put them in and run `seal.py "why"` once.

## NOT RUN

Windows; the pinned build; a program that never closes its ready pipe (INFERENCE from `child()`: the runner hangs, it doesn't pass); a foreign gcc or `C_INCLUDE_PATH`; `json.py` beside run.py (INFERENCE: Python would take it; the commit's review sees it).

Which files a compiled run opens: `trace.py run.py compiled TREE - decided`. It opened compiler/m2/{development,machine,runtime,integration} and the editions' EDITION.md, checks.json and descriptor.json. Of these the patched digest leaves out only EDITION.md and checks.json: the first is compared with the seal, the second is only read for the descriptor's digest.
