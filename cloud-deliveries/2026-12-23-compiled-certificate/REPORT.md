# Is this compiled program the right one? Review of a small checker

## Verdicts

| Delivery | Verdict | Why |
|---|---|---|
| dot/0438, the checker | **PASS WITH NITS**, as evidence. Not for the repository in this shape | It accepts nothing wrong that I could find, and it says honestly what it assumes. It is a second writer: it prints its own text and compares. It takes none of the repository's own programs. Nits N1 to N4 |
| dot/0449, trying to fool it | **PASS WITH NITS** | All 165 texts are really wrong. But all 165 meddle with the runtime's state; none is a mistake that the writer could make. Nits N5, N6 |
| dot/0453, running the wrong programs | **RETURN** | It ran nothing, and says so. The later dot/0455 did run them, and my own runs agree with it on every total I compared. Use that one in its place |

**The shape.** One check for each compiled program is right. Comparing whole texts is not. I built the smallest version of what I would have instead: `certify.py`, 638 lines, which reads the text as rows and steps and follows the program through it. It is a patch with its tests ([certify.patch](certify.patch), three new files). PROPOSED; nobody but me has reviewed it.

**Still open**
1. `certify.py` needs a review by somebody who did not write it. While testing I found and repaired three faults in it myself: it skipped functions that nothing calls, let a value move into its own cell, and left two table entries unread.
2. An accept holds only with the facts about the runtime. Those are tested, not proved ([CERTIFY.md](certify/CERTIFY.md)).
3. Everything ran on Linux with stand-ins for the Windows calls. Windows: NOT RUN. The repository's own development tests: read, NOT RUN.
4. E1, E2 and images that only report are not covered.
5. Decision for the owner: should such a check stand in the build, or beside it as a test? My advice: beside it first.

Labels: a measured or read statement is SOURCE; a conclusion is INFERENCE; a proposal is PROPOSED. Unmarked statements are SOURCE.

## 1. What must hold

[01-relation.md](01-relation.md) was written from the writer and the runtime and pushed before I opened the checker. In short: the image's rows say what the sites say; each path of each body calls the helpers in the program's order, with each value in its cell; each "no" leads to the full sweep; the tables suffice for 64 frames.

The contributor's relation agrees with it for one plain definition without calls. It has no call, let, arm, rule, jump, shared operand, second visit or depth, so the places where faults hide longest are outside it. Its fact 2 speaks of table sizes only for "N+1".

## 2. Is what it accepts right?

**Accepted texts** ([accepted.txt](results/accepted.txt)). I drew 900 new programs of its language with other grants, numbers up to 130 bits, stops and selections. All 900 texts were accepted, and each ran with both observers: 900 equal (301 results, 225 cuts, 166 scheduled stops, 208 reports before entry), and no value was still held.

**A wrong text that it accepts: none found.** INFERENCE: there can hardly be one, because it demands its own text up to the length of blanks. A second visit cannot occur in its language at all. What it does accept wrongly is a document: with one site written twice in the JSON it says ACCEPT, where the evaluator refuses the start (N1).

**The changed texts, compiled and run** ([bank.txt](results/bank.txt))

| Texts | At their own start | At the example's stored start |
|---|---|---|
| 165 of dot/0449 | all wrong: 115 give another record under both observers, 35 only under linked-exact, 10 lack the last line, 5 end in a fault | 56 are equal |
| 30 of dot/0438 | all wrong: 20 give another record, 10 are refused by the runtime | |
| 65 harmless | all equal; 10 accepted, 55 refused | |

For the 10 with exchanged operands dot/0438 predicts another record. In fact the runtime refuses these images, so no record appears (N2).

**My own wrong texts** ([wrong.txt](results/wrong.txt)): 30 faults in programs with loops, recursion, rules and sharing, each run at 54 or 84 starts. 27 are really wrong:

- right for small numbers only: a tail call that takes a frame (equal until 70 turns), a ticket table for 20
- wrong in the second visit or turn: copies counted as two sites, a jump that keeps a variable
- wrong at a stop: no last line, a stop that goes on
- wrong under one observer: a forgotten sample
- wrong in cleanup, seen only by the count of held values: a sweep of one cell, a formal never released

The other 3 are harmless, and `certify.py` refuses them all the same. The contributor's checker refuses all 30, but it refuses the right texts of these programs too.

## 3. The facts about the runtime

The list of seven is **not complete**. Full table, with where each fact is tested and how it could be proved: [03-facts.md](03-facts.md).

- **Missing even for its own small language:** the checks before `a1_root`; how the pool is made; status to exit code; the count in `live.c`; one run for each process; the rule that takes the sample.
- **Missing as soon as there are calls:** ten helpers, the depth limit, and that the text itself reads `activation`, `prefix` and `visits` after a paid call.
- **Most doubtful:** depth with table sizes (a fault shows at one depth only); what a return keeps; the sample, which has no planted fault of its own in the development tests; work before construction; the live count.
- **C facts that nobody wrote down:** all units need one prefix of `#define`s. A runtime compiled without `LOOM_A3` links with the program without a word, even under `-Werror` (I repeated this one; not run). A row with one value too few is found only by `-Werror`. `A1_DEPTH` 8 in the runtime is seen only by a deep run. A text that defines `strcmp` would replace the C library's. The project's own build binds units and flags; an accept does not.

The 505 documents are weak evidence for these facts: each gives a result with a grant of 1,000,000, one activation, no second visit, and the last event selected. Of 21 logical faults planted in the runtime, 40 of the 505 documents saw 6; 60 drawn programs with calls saw 16. Four were seen by neither, only by starts made by hand.

## 4. Does each change of the writer break it?

Each change of the printed form does; changes elsewhere do not ([04-history.md](04-history.md)).

| Texts of the writer at | Accepted of 505 | Were the texts right, with their own runtime and evaluator? |
|---|---:|---|
| 1b02327 to cb15f11 (four different forms) | 0 | yes, in all runs made |
| 49c09dd to the base 93fdc26 | 505 | yes |

- The refused texts differ only by columns that are 0 or NULL for these programs. Five harmless changes of today's writer (a larger table, two declarations exchanged, a comment, another order of functions, one unused cell) were each refused 20 of 20 times.
- Of the repository's 1,232 compiled E3 starts the checker takes **none**.
- The same text gives another record under an older runtime. So an accept must name the runtime's version.

## 5. Is this the right shape?

**No, but the aim is right.** INFERENCE, except the numbers.

| Way | What is trusted | For Loom |
|---|---|---|
| **Translation validation**: a separate checker compares each output with its source | the checker, the facts about the target | Fits. The text is regular, the writer changes often, and one small checker outlives many writers |
| **Verified compiler** (as CompCert): the writer itself is proved once | the proof system, the two semantics | Every change of the writer costs proof. Better later, for the checker than for the writer |
| The contributor's way: **a second writer and a comparison** (N-version programming) | that the two do not share a mistake | Each new form is written twice, and every harmless change is an alarm |

**What I would build.** Translation validation by walking the program's tree with the text's steps in hand. Because a jump must restore the state at the head of the body, one check covers every number of turns.

| | Contributor's | `certify.py` |
|---|---:|---:|
| Lines | 165 | 638, and 376 of tests |
| Repository's E3 texts with a body, accepted | 0 | 1,173 of 1,173 |
| Drawn programs with calls, rules and lets, accepted | 0 (profile) | 909 of 909 |
| My 7 harmless changes, accepted | 0 | 7 |
| My 30 faults, refused | 30 | 30 |
| Time for one text | not measured | about 1 ms, longest 30 ms |

**How I tried to break it.** The last run changed 4,405 texts in one place each. It accepted 355; each was compiled and run at 14 starts with both observers, and all were equal ([mutants.txt](results/mutants.txt)). An earlier run found the let fault, and reading the accepted changes found the skipped functions, which no run could have shown. The accepted right texts of 300 drawn seeds gave 2,472 equal runs.

**What to build next** (PROPOSED, sizes estimated)
1. An independent review of `certify.py`, by its own wrong texts first.
2. Tests of the facts T1 to T12 for each helper, beginning with the five doubtful ones: a few hundred lines.
3. The rows of E2: about 50 lines.
4. The relation as a theorem over the Lean text of edition 3, with the helpers as assumptions; then the checker's core in Lean. Large: weeks, not days.

**What it would let us stop doing.** Once 1 and 2 are done: comparing each new program on many starts in order to test the *writer*. The starts would test the runtime, which is the same for all programs. The writer's own checks of its plan and its text could later shrink too. Keep one: the order in which a stop empties cells, which `certify.py` does not check. What it does not replace: tests of the runtime, of the build and of the evaluator.

## 6. The patch

`git apply cloud-deliveries/2026-12-23-compiled-certificate/certify.patch` adds `certify.py`, `test_certify.py` and `CERTIFY.md` to `compiler/m2/development`. It applies to the base and changes no existing file.

`python -B compiler/m2/development/test_certify.py`: 9 tests, about 4 seconds, no compiler. It refuses the 30 faults, every line left out or doubled, and every table entry and number changed, apart from a short written list of free ones.

**Do the tests notice a weaker checker?** I switched off each of its 93 conditions in turn: the tests noticed 55 ([weaken.txt](results/weaken.txt)). INFERENCE: most of the other 38 are second lines, where a later condition refuses the same text. I did not show that for each, so the reviewer should start there.

## Nits

- **N1** (0438, 0449) Load the document so that a repeated member is refused.
- **N2** (0438) Ten predicted wrong records are refusals of the image.
- **N3** (0438) "For every start" means every start with the same subject. The admissions and the values of the literals are part of the digest, so another admission needs another text.
- **N4** (0438) Fact 3 cites lines 1510 to 1717 of `a1_runtime.c`; prices, commit and sample stand elsewhere.
- **N5** (0449) No fault in rows, cells, order, releases or tables, which is where a writer errs.
- **N6** (0449) 56 of the 165 are invisible at the stored starts. The starts matter as much as the texts and belong in the panel.

## To repeat it

`checks/build_evaluator.py OUT` builds the evaluator (OCaml 4.14 from the system). Set `LOOM_REPO` (a copy of the repository), `LOOM_WORK`, `LOOM_EVALUATOR`; then run `bank.py`, `accepted.py`, `right.py`, `wrong.py`, `mutants.py`, `same.py`, `older.py`, `weaken.py` in `checks/`; each head says how. Compiler: gcc 13.3 at -O1; the project builds with -O0. The parts 03 and 04 were made by subagents. I repeated two commits of 04 and one row of 03; the rest of their numbers are theirs. No memory checker was used and no memory fault planted.

Lessons: read what a checker accepts, not only whether it runs equal: of three faults in mine, runs could show one. Evidence: `checks/mutants.py` and section 5.

New ideas: (1) switch off each condition of any checker in turn and see whether its tests notice (`checks/weaken.py`; for `check_image.py`, `p2_receive_e3.py` and the playground's reader); (2) give each stored program the starts around one event: grant just enough and one less, the three stops, an earlier selection; (3) let the build write the runtime's digest beside each accept.
