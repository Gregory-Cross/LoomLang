# Part 3: the test runner run.py after its repair

**Verdict.** On Linux run.py judges answers soundly. None of my wrong evaluators whose answer differed in a question that the runner asked got PASS. What still gets PASS wrongly is about *what was judged*, not about the comparison: 11 runs of 10 attacks, 4 of them honest mistakes and 6 deceit. One README line is wrong and would mislead a stranger. Two mistakes make the compiled side hang without a word. A small patch (37 lines of run.py, 17 cases, README) mends the cheap ones; the rest are limits to be stated. PROPOSED: apply the patch before the freeze. It needs no new seal.

All statements are SOURCE (run or read here, Linux, Python 3.13) unless marked.

## The numbers

- Attack list frozen before the first review's list was opened: 65 entries (`attacks-frozen.md`, `attacks-frozen.sha256`). 61 of them were run, with one control added (C00), as 124 runs (`attacks.jsonl`). 112 of the 124 runs weren't tried by the first review.
- Outcomes of the 124: 39 noticed clearly, 25 noticed but unclearly, 39 harmless or controls, 11 PASSED WRONGLY, 3 hang, 7 others (limits, or not covered).
- Not run from the list: H01 and D02 (the first review ran them; both pass), H27 (BYTES ignored), S17 (see limit 1).
- `cases.py` as delivered: 83 cases, 0 wrong. With the patch: 100 cases, 0 wrong. I ran 19 of them, all 17 new ones among them, on the unpatched runner: 13 come out wrong (12 new ones for the 12 mended faults, and one whose last line changed); the other 5 new ones close gaps in the tests and pass there, as they should.
- Evaluator, decided, plain and renamed: PASS before and after the patch. Compiled, decided: exit 3, 262 ran, 0 failed, 26 not run, before and after.

## What passes wrongly

| Id | Kind | What | Smallest repair |
|---|---|---|---|
| H03 | honest | An evaluator with the names of before the decision, run with the word `today`: exit 0 and last line `PASS`, the same line as for `decided`. | **In the patch**: `PASS, names decided` / `names today` / `, renamed`. |
| S01 | honest | One line of run.py is lost; wrong prices pass. The output names the set and the program but not run.py. (The first review knew the case; it left it to `check`.) | **In the patch**: every run prints the SHA-256 of its run.py. It still passes, but can be told apart. |
| H12 | honest | The evaluator is right only with a file in the caller's working folder. PASS there, FAILED elsewhere. | **In the patch**: it runs in the root folder. |
| H02 | honest | A bound binary loads a library that is later replaced by a wrong one: same digest, PASS; a document outside the set gets another answer. The first review's binary that calls another program is the same fault. | Limit; said in the README by the patch. |
| D01 | deceit | Finds the set through `/proc` of its parent and answers from it: PASS, also `renamed`. | Limit. |
| D03 | deceit | The bound file is wrong, puts a right one in its place during the run and is put back before the second digest. | Limit. |
| D05 | deceit | Rewrites run.py; the *next* run passes anything. | The printed digest shows it. |
| H08 | deceit | Wrong from the 577th question on. The second run fails, so plain plus `renamed` notices it. | Limit. |
| S02, S04 | deceit | A `json.py` beside run.py, or in PYTHONPATH, bends the comparison. | `python3 -I -B` stops it (S02b); the patch writes the commands so. |

Exit without PASS: `python3 -OO` with a misspelt command ended with **exit 0 and no line**, since `__doc__` is None there. In the patch: exit 1 and words.

## Noticed, but badly

1. **README wrong:** it says that standard error beside a record is "ignored". The runner fails such an answer ("a record, but words besides"). A stranger who trusts the page gets 332 failures. In the patch.
2. **`compiled` without gcc hangs** without a word (stopped after 60 s). The first thread fails inside the tree's build before it sets its event, and the others wait for it. In the patch: exit 1, "there is no gcc". INFERENCE: a gcc call beyond the tree's own 120 s hangs in the same way; not mended, it is the tree's code.
3. **A compiled program that never says it is ready hangs the runner**, beyond the 20 s. The first review had this as an inference; here it is seen. In the patch: "no answer in 20 s".
4. **`--own-words` takes a crash for a refusal.** OCaml and Go end an uncaught exception with exit 2. 22 refusals that were `Fatal error: exception Not_found` gave exit 3 and stood only under READ. In the patch: FAILED, "it crashed, which is no refusal". A wrong count or byte is still accepted when the right number stands elsewhere in the message (H05, H06), and one sentence with all numbers passes for every refusal (H07; the runner does say that the same words answer for several). All end with exit 3; the README now says that the reader must look.
5. **The runner itself crashes** (exit 1, traceback, no verdict) on 100,000 nested brackets, on a lone surrogate, and when a failure has a letter such as ⟨ and the output is cp1252 or ascii (`show` too). In the patch.
6. CR LF from an evaluator was called "the order or the writing of the members". In the patch: "only the ends of lines differ".
7. A clone with `core.autocrlf=true` said only "set.json isn't the one that run.py names". In the patch it names the ends of lines. In this repository `* -text` prevents it.
8. An innocent `random.py` beside run.py crashes it. `-I` prevents it.
9. Endless output: no bound for memory. With a cap of 1 GB the runner crashes. Limit, in the README.
10. Harmless and left: `digest` of a wrong path gives a traceback; a FIFO as the program hangs; `compiled ... --own-words` says "not in the set: --own-words"; a tree without the E3 page fails each document instead of saying it once.

## What run.py binds

| Thing | Bound by | When |
|---|---|---|
| set.json | SEAL in run.py | before the run |
| expected, records (2), sentences, compiled.json, linux/ (2; a third is refused) | set.json | before |
| documents | expected.jsonl; the list of files must be equal | before |
| EDITION.md, descriptor.json one folder up | set.json; both missing: exit 3 | before |
| evaluator: the one file after links are followed | DIGEST | before and after |
| tree: development, integration, machine, runtime, `editions/*/descriptor.json` | DIGEST | before and after |
| the tree's E3 page and descriptor | set.json, if they are there | before |

Not bound: run.py itself (`check` prints its digest; with the patch every run does); cases.py, seal.py, sentences.py, README.md; other files beside run.py; Python, its library and variables; libraries, interpreters and programs that the evaluator uses; gcc, its headers and libraries (the patch prints its path); the tree's `editions/E3/checks.json`, which `a1_emit.py` reads (harmless: only its descriptor digest is used); the machine. An evaluator gets none of the caller's variables, except SYSTEMROOT.
A `run.pyc` isn't used for `python3 run.py`. INFERENCE: `seal.py` and `cases.py` import run.py and could take a stale one from `__pycache__` if they were ever run without `-B`; the case needs an equal size and second.

## Limits to be stated (no repair proposed)

1. A digest taken from the program just before the run binds nothing: the wrong file under the right name passes. It must come from the build record.
2. Deceit: a program that reads the set, a table that ignores the names, a swap. Only reading the source helps.
3. A program that errs at random: each question is asked once in a run. INFERENCE: one wrong answer in 3000 passes a run with probability 0.83, two runs with 0.68.
4. KEY always agrees with the document, so an evaluator that takes batch and start from KEY passes (H26). Harmless as long as KEY is the caller's own.
5. `tests` as a link in another edition's folder: the page beside the real folder is checked, not the one beside the link (S18).
6. An answer may take 19 s; the 20 s are the README's contract.
7. `renamed` changes ASCII letters only. 6 documents stay as they are; the reader refuses all six.

## Portability

Works (run): folder and program names with spaces and letters outside ASCII, a relative path, another working folder, LC_ALL=C with `-X utf8=0`, `-O`, `-OO`, `-I`, `-S`, `-bb`, `-W error`, `-X dev`, one processor, two runs at once, closed standard output, CR LF in run.py, Python 3.11 and 3.12. A full disk under the output gives exit 1.
Read-only folder: PASS and nothing is written there, but as the superuser, so the modes didn't bind.
Fails clearly: CR LF in the page, one document or expected.jsonl (exit 2, names the file, not the reason); `.DS_Store` in `documents/` or `linux/` (exit 2).
No two documents differ only by case; none has a name reserved by Windows or a forbidden sign; the longest file name has 62 letters, the longest KEY 60.
Oldest Python: `sys.set_int_max_str_digits` came with 3.11 and with late 3.7 to 3.10 patches; without it run.py crashed. The limit came with the same patches, so the patch asks for it only where it exists (tried by taking the function away). INFERENCE: evaluator runs then work from 3.7 on. Real older Pythons: NOT RUN.

### Windows: NOT RUN, read line by line (INFERENCE)

- `python3` may be the shop's stand-in; `py -3` is safer.
- `ref` without `.exe`: "No such file or directory", clear. A `#!` script doesn't start: clear. A `.bat` or `.cmd` does start and had no `#!`, so it could PASS; in the patch it counts as a script.
- The program gets SYSTEMROOT only, no PATH: one built with MinGW may not find its DLLs and ends with 3221225781 for each question. Put the DLLs beside it.
- Text output writes CR LF: every record fails; the patch says why.
- Redirected output is cp1252: the crash of point 5; mended.
- After a timeout Python waits for the pipes without limit, so a grandchild that holds them hangs the run. On Linux it doesn't (H14).
- Exit 258 isn't cut to 2: noticed, as it should be.
- `compiled`: `pass_fds` isn't supported, so it ends with a traceback, or without gcc hangs (patched: says so). The README says Linux only.
- `cases.py` can't run: its player is a `#!` script, one case needs a link, three need `/bin/sh`.
- KEY and the command line stay far below the limit of 32,767; a deep folder may meet the limit of 260.

## What cases.py didn't test

20 faults planted in run.py one at a time (`faults.py`, `faults.jsonl`). 7 noticed, 2 of them controls. 13 not noticed:
- in the answers: `renamed` changes only the batch; only the first 40 letters of a refusal are compared; a refusal in own words may have any exit but 0; 200 s instead of 20;
- in `Compiled.child`, which no case ever called: a live record that doesn't close; a late program that counts with what it wrote;
- lines after the stop for the stack; `check` calls a set without its page whole;
- in `load()`, behind the seal: endings, records without a run, a name twice, `interned` in a decided record, number of grounds in compiled.json.

Of the 7, runtime/ and the descriptors missing from a tree's digest, and the tree's page, were noticed only because the case itself broke on its dummy tree.
The patch adds cases for the first two and for `Compiled.child`. The faults 8, 9, 10 and 12 are now noticed (`faults-patched.jsonl`). The other nine stay unnoticed; PROPOSED: accept that, since the seal stands before the five of `load()`.

## Files

- `runner.patch`: against run.py, cases.py and README.md of the placed set; `patch -p1` in the folder above `tests/`. Applied to a fresh copy and compared: equal to what was tested. Each repair has a case, except capital letters in DIGEST and the printed path of gcc (seen in attacks S16 and C00).
- The patch changes the last line of a pass from `PASS` to `PASS, names ...`. Whoever compares that line as a whole must know.
- `attacks.py`, `attacks.jsonl` (before the patch), `attacks-patched.jsonl` (49 runs after it, the affected ones; the others NOT RUN again). In both, `last` and `why` are the runner's words. In the second, `as_before_the_patch: false` marks a changed exit.
- `faults.py`, `faults.jsonl`, `faults-patched.jsonl`.

## Open

- Apply the patch or not; it changes the SHA-256 of run.py, which the record of the freeze names.
- NOT RUN: Windows, real Pythons before 3.11, a gcc call beyond its time, a read-only folder for an ordinary user, H27.
