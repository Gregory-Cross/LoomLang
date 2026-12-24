# Programs 11 and 13: reviewed and packaged

**Theorem 13: PASS.** Whenever a run of program 13 returns `code.0(⟨⟩)`, the submitted number is the least distance of the submitted code.
**Theorem 11: PASS WITH NITS.** Whenever a run of program 11 returns `planar.0(⟨⟩)`, the submitted rotations are a rotation system of the submitted graph, and points − edges + faces is 2 in every connected part with an edge. That such a graph can be drawn without crossings is **not in Lean**. The nit: the worker's last statement speaks of columns and lists of the certificate; that these are the connected parts and the faces stands in lemmas beside it, or follows.
Both hold for every input, allowance and schedule.
**The package: PASS WITH NITS**, by a fresh reader; the nits are mended but not read a second time.

**Open**
- Owner: five sentences on public pages, a patch each (`package/06` to `10`).
- The package stands on commits 07 to 12 of the three installs and on the ten patches of the prime proof. None of them is on main.
- **I wrote the packaged proofs anew** (section 7), so I am not their independent reviewer; the kernel and the reader are. The theorems are the worker's.
- NOT RUN: Windows; the reference evaluator and `examples/run.py`; `check_pins.py`; the twelve faults of section 6 against the package, which has its own.

Built on the package of 0554 (branch `claude/cloud-2026-12-24-prime-proof` at `aea07d35`, its REPORT.md was there) and its names; the review of the delivery itself on 0554 at `e5fc0436`.

## 1 and 2. The statements

SOURCE: `FROZEN.md` was pushed before I opened a proof or report of the worker; the task had told me the claim. `statement/Statement13.lean` and `Statement11.lean` write the frozen sentences out and derive them from the worker's `code13_exactPairDistance` and `ordinaryYesCertificate`. All definitions used, down to Lean's core: `logs/statement.txt`.

| 13 | |
|---|---|
| Distance | Hamming's, between two different *words* |
| Zero word | is in the code; left out only by "different" |
| Equal rows | allowed: words, not choices of rows, are compared |
| No rows, words of length zero | one word only, so never a yes |

| 11 | |
|---|---|
| Missing step | *a connected graph with a rotation system in which points − edges + faces is 2 can be drawn on the sphere without crossings*; then from the sphere to the plane, and the parts side by side |
| Named where? | the worker's NOTE, REPORT, HANDOFF and FINAL-STATEMENT say it, his Lean files only in short comments. In the package: README, list of theorems, both Lean files with the statement, page of program 11, front page; the shelf's page has a link |
| Several parts | 2 for each part, not for all together; parts by walks along edges |
| Single points | no condition; their count is 1 |
| Loops, double edges | allowed: darts belong to edge numbers |

## 3. Not empty

SOURCE, computed by the kernel, in the package's two files `Proved.lean`: yes for the shelf's inputs with the shelf's prices (13: 4115 and 256; 11: 11210 and 694); for a code with two equal rows; for a graph with a loop, a double edge and a single point. No yes for the shelf's second inputs, for the list of words with one digit changed, and for two loops that cross at one point, where only the count is wrong.

## 4. The programs

SOURCE: `statement/lean_program.py`, my reader, writes the Lean text from `program.json`. For all 38 and 36 definitions (1,200 and 1,424 sites) it is the worker's text, letter for letter, and in Lean `same_program` is `rfl`. The folder's check compares the packaged programs with the files once more, by another reader.

## 5. The build as delivered

SOURCE (`logs/as-delivered.txt`), Lean 4.34.0, one thread, from nothing: 3 min 36 s, no error; the worker had marked this build NOT RUN. `leanchecker` read the 54 modules of 11 and 13 and the 15 of `LoomE3` again: exit 0. Axioms: only `propext`, `Classical.choice`, `Quot.sound`. No `sorry`, `native_decide`, `unsafe`, `implemented_by` or kernel option; the only options are limits of depth and time. The delivery wouldn't pass the folder's own check, which refuses warnings: its modules give 29.

## 6. Six faults each

SOURCE: `faults/twelve.py`, `logs/twelve-faults.txt`. For each the kernel shows a yes for which the statement is false, the same file fails without the fault, and the worker's proof breaks.

| | 13 | 11 |
|---|---|---|
| program | a word may have at most d ones | asks for points − edges + faces = 0 |
| program | a row may hold a 2 | a face needn't follow the rotations |
| program | the witness needn't be a sum of rows | a dart may stand twice in a rotation |
| statement | the zero word must have d ones | a single point counts like a part with edges |
| statement | the answer `code.3` counts as the yes | the graph has no loop |
| definition | 1 + 1 = 1 | a face goes on at the dart itself |

My first run of the script failed through mistakes in the script, not in the faults.

## 7. The package

`package/INSTALL.md`, ten patches. In place of 57 patches with 54 modules there are nine Lean files with 198 KB, 116 of them the two programs.

| File | |
|---|---|
| `Shelf/Loops.lean` | for any program: comparisons, loops, sums, rows |
| `Shelf/Code/`, `Shelf/Planar/`: `Program` | the program, by script |
| `Distance`, `Rotation` | the definitions and the mathematics, without Loom |
| `Reads`, `Proved` | what the helpers accept; the statement, examples |

Kept from the worker: the theorems, the way through the program and the idea of the mathematics. Written anew: the proofs, on `P.value`. The statement on 11 is stronger than his last one: it names only the graph and the rotations. Left out: his five faulty programs for 13 and five wrong certificates for 11; the check plants its own.
SOURCE (`logs/package-check.txt`, `package-faults.txt`, on the final bytes): from nothing, out of the patches, the check passed: 1,708 theorems, 63 files read again by the kernel; about 5 minutes beside the other runs. 29 of 29 planted faults noticed; twelve are new.
`quotes.py` and `pins.py` of `../E3` pass. The patches give the tree that was checked; commits 1 to 3 build one by one; 06, 07, 08, 09 each go in alone after 05. Findings of the reader: `READER.md`.

## 8. In plain words

**Program 13.** What is proved: If this program says yes, any two different words of the code differ in at least as many places as you claimed, and some two in exactly that many. No wrong list handed in with the question can bring it to a false yes.
What isn't: That the machine on which you run it follows the rules without a mistake.

**Program 11.** What is proved: If this program says yes, the order handed in for the lines around each point fits the graph. And in every connected part that has a line, points minus lines plus areas is 2, as in a drawing without crossings.
What isn't: That such an order always gives a drawing without crossings; mathematicians have known this for long, but the computer hasn't checked it here.

## 9. Program 12

`NEXT-12.md`. In short: reading the program is known work; the mathematics (Gauss's lemma, Eisenstein, unique factors modulo a prime) isn't in Lean's core and is most of it. PROPOSED: two packages, `answer.1` first.

The credit to Heffter (1891) and Edmonds (1960) in the README is SOURCE by web search of papers that cite them, not of the originals.

Lessons: A planted fault that breaks a proof doesn't test the audit behind the build; to test a pinned statement, weaken it and mend all proofs. And large programs are read fast in Lean only from outside to inside (`reads`): the other order ran out of steps.
New ideas: pin the definitions, not only the statements, for 08, 09 and 10 too; put `lean_program.py` into the folder's checks, so that a changed `program.json` gives its Lean text at once; `leanchecker` and the faults of `check.py` in parallel shards, as I ran them here; the general form of the missing step of 11 as a small project of its own, if the owner wants the word "planar" proved.
