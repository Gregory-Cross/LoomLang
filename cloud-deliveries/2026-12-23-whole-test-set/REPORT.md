# The test set of edition 3, put together once and whole

**READY FOR THE FINAL READER, not for the freeze.** `set/` is one folder with 320 documents, their records under the rule of main, and repaired tools. It is sealed as a trial for the page of dcb7e11 (`SEAL.txt`), and no run of a trial can end with PASS. In a clone with an empty `open.json` the final seal went through, and the evaluator of main then ended with `PASS` and `PASS, renamed` (SOURCE, run).

**Still open**
1. **Owner:** the last sentences of the page. After them one command seals again (`README.md`, step 6).
2. **Owner or final reader:** for the labels K0 and H0 main refuses in other words than the set had stored (part 2). Which words count?
3. **Final reader:** nobody but their author has read the new `run.py`, `seal.py` and `cases.py` whole, the 205 new sentence rows, and my reading of G21 (part 4).
4. **Windows: NOT RUN.** Read for it only (part 5).

## 1. Put together

SOURCE: the folder of 6f4992a with `set.patch` and `second.patch` gives the seal of the second review, 00a005ae…, at the first try. Commit 35ac6dc of this branch holds that state unchanged, so every later difference can be seen in Git. `work/moved.py` does it again from the three public commits: 310 of 310 documents and 352 of 352 records are only moved.

## 2. One rule for names

`today` is gone: its records, its half of `expected.jsonl`, the word in every command, and the cases that used it. Every record was made again with the evaluator of main and compared.
- **352 of 352 records are equal byte for byte.** So are the words of 264 of 268 refusals.
- **Finding, the other four:** `canonical-is-K0` and `hash-is-H0`, both observers. The set had `the labels are K0 and H0 at /context/descriptors`, main says `this edition defines the label K0 only at /context/descriptors/canonical` (H0 alike). INFERENCE: the stored words come from the trial evaluator of before dcb7e11. Exit, ending and reason are the same, and main names the place more exactly. I didn't overwrite them: both stand in the row, and the runner asks for main's.
- **Compiled programs** of main run 15 documents that they couldn't before, since they have rules now. 307 run, 0 fail, 13 are NOT RUN (12 for rules that may end without a match, 1 for its stack).

**The page has grown much more than by the names:** 205 of its 689 sentences are new or changed, most in E3-h, which names every member of a record. All are bound now, 170 with tests that notice a planted fault, 35 with a reason. The records contradict no sentence (`work/sentences/truth.py`). Six sentences had no test, so five documents came in beyond your three starts.

## 3. The tools

The four faults of the third reader, each with a case that fails without the repair:

| Fault | Repair | `third.patch` |
|---|---|---|
| The runner waits forever | One clock for all pipes of a program, and it is stopped with what it started | **Wrong:** it wants two bytes. A compiled program sends one, `R`, and then ends the pipe, so the patch would refuse every right one |
| OLD isn't checked | `compare` loads both folders whole first | Same idea |
| Descriptor anywhere on the page | Its one place on the page, and its member in `checks.json`, `byte-cases.json`, `SST-map.json` | Same for the page; the lists were left open |
| The word `interned` | Refused as a member anywhere, allowed as a name | Looks in two places only |

**More of the same kind.** I found these, with a case for each:
- Output without end, a program that goes on after its answer, one that leaves another holding its output, and a program that never answers (now the rest isn't asked after ten).
- An empty line on standard error beside a record; a refusal of white space only.
- Sealed damage that passed: the two observers' records exchanged, a record that breaks off, a member twice in a row, a file too many, changed tools, names that Windows takes for one.
- A damaged row that ended in a traceback instead of DAMAGED SET; a sentence that moved to another section without a row.

A subagent that hadn't seen my work made 43 further attempts (`work/attack.md`). None got PASS for a wrong answer. It found 11 faults, among them: `cases.py` committed into the caller's repository when run inside a Git hook, a failed sealing left the set damaged and denied it, and a caller that ignores the ends of its children makes every exit code read 0. All are repaired. NOT RUN: the repair for a folder that can only be read.

| Check | Outcome |
|---|---|
| `cases.py` | 144 cases, 0 wrong |
| Faults planted in the tools, one for each repair that can be shown here | 39 of 39 noticed |
| Evaluator of main, plain and renamed | 320 ran, 0 failed |
| Two programs written from the page by the second review | both agree on all 320; `desk.py`: 370 records byte for byte, 270 refusals |

**Limits that stay:** a program that reads the set and cheats, a changed library, and a program that is wrong now and then.

## 4. The new starts

M20, M30 and G21 were worked out twice before any run: a table by me, and complete records by a subagent that saw only the page. Its records equal the evaluator's byte for byte, and they are the ones stored.
- **G21 has two readings.** Edition 3 calls B11's start G21, and its form for a3a-pair stood nowhere as a file, so I made it by the steps of E3-f. `gaps/Gap21.json` is another program. Both are in.
- **My table was wrong for Gap21:** I took index 2 for outside a tuple of three. The error stands in `work/hand/EXPECTED.md` with its correction.
- **Two places where the page leaves a guess** (`work/hand/BY-PAGE.md`): that `public_actions` and `later_readable_state` stand inside `projection`, and that `choice` in the source of a case is the name alone. PROPOSED: a word on each among the last sentences.

## 5. Windows and Python 3.12

SOURCE: the set runs under 3.12 on Linux, and the packed records come out the same byte for byte under 3.11, 3.12 and 3.13. The gzip header is written by hand, because Python's names the system. The seal binds what is packed, so another zlib does no harm.

By reading only, NOT RUN: `taskkill` for a hanging program, the console's letters, starting the players, and no window at a crash. Known gaps there: a child that outlives its parent isn't stopped, and a DLL must lie beside the evaluator, since it gets no PATH. Compiled programs need Linux; without them seal with `--without-compiled "reason"`, which the set then records. I tried that without gcc.

## 6. Sealing

`python3 -I -B seal.py final|trial COMMIT PROGRAM "why"` takes the page from the commit, checks everything on a copy in about a minute, and writes nothing if anything is open. On a page with one sentence changed (`work/try_changed_page.txt`) it named the sentence and refused, refused again as final while points were open, and sealed the trial once the sentence had its row.

**A mishap of mine:** one planted fault let the cases start themselves over and over, and about 200 processes ran for twelve minutes before I stopped them. The planting and `seal.py` now stop all that they started.

## Files

`README.md` has six steps for the final reader, what to read line by line, and who made and who checked each part of the answers. `set/` is the delivery. `work/` holds the scripts and their outputs.

Lessons: a repair proposed without a run can be worse than the fault: `third.patch` would have refused every right compiled program, and one look at what the program sends shows it.
New ideas: (PROPOSED) keep `desk.py`, the stranger's program and `truth.py` in the repository and let every new document pass all three before a seal; let the edition name the byte `R` and the end of the pipe where it speaks of the image, since the runner and its last reader took it for two bytes.
