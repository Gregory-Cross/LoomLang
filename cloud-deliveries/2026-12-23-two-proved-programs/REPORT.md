# Two proved programs: may they go in?

**Yes, in a folder of their own (PROPOSED: `reference/lean/E3-shelf`), as the six patches in `patches/`.** I found no false theorem, no hidden assumption and no gap in the proofs. What I corrected are omissions around them.

| Question | Verdict |
|---|---|
| 1. Statements | Right as mathematics. The programs in them are those of `examples/`, node for node. |
| 2. Definitions | None is empty. Each has a true and a false example that Lean checks. |
| 3. Build | Passes from nothing. Only Lean's three axioms; the kernel read it all again. |
| 4. (a) with (b) | They fit. The six files of (b) build unchanged on the shorter text. |
| 5. Changes | 14 wrong programs, all 14 break the proof. For 4 of them the final statement stays true all the same. |
| 6. Inputs | 40 of 40 agree with the statements, in both evaluators. |
| 7. Place | A folder of its own, not built by the ordinary checks. |

**Open**
- Windows: every step of INSTALL.md is NOT RUN there. Steps 1 to 7 ran on Linux in a form without PowerShell; the checks of steps 8 to 10 ran there.
- The owner decides on the new folder and on the front page's sentence (patch 0006 alone; it can be left out).
- `main` has moved to 875e89a (wording of two pages). The patches are made for that commit. Without 0006 they also fit fb5279f.

SOURCE marks what I ran or read, INFERENCE what I conclude, PROPOSED what is to be decided. "(a)" and "(b)" are the two branches of the task.

## 1. The statements

SOURCE, read in Lean. *Accepts* means: there is a price from which on the program gives this answer.

| Theorem | Says | Says nothing about |
|---|---|---|
| `shelfShortestRun` (a) | A run of program 09, under any allowance and schedule, on ⟨n,s,t,edges,⟨0,S,T,P,path⟩⟩ that returns `shortest.0(⟨a,b⟩)`: `path` is a walk from s to t of cost a − b, and none is cheaper. | other answers; inputs of another shape; how long `path` is |
| `shelfNoPathRun`, `shelfNegativeRun` (b) | The same for `no-path.0` (there is no walk) and `unbounded.0` (below every whole number there is a cheaper walk). | as above |
| `graphTrichotomy` (b) | For 1 ≤ s,t ≤ n and right edges exactly one of the three kinds has an accepted certificate. | how to find it; what it costs |
| `smallest` (a) | If program 10 returns `pell.0` on ⟨d,x,y,0,a0,rows⟩, then x, y > 0, x² = d·y² + 1, and x and y are each least. | modes 1 and 2; other answers |
| `acceptsLeast` (a) | With a0² < d < (a0+1)², the right first period and the least solution, it does return `pell.0`. | whether right rows exist for every d |

Nothing is assumed in a definition that ought to be a premise. In `smallest` neither the right a0 nor right rows are assumed: a wrong one leads to a refusal, and that is proved.

What was missing, and is now in `Shelf/Proved.lean` (patch 0004):
- No theorem said that the edition lets the two programs *in* with these inputs. It does, for all of them.
- `smallest` was stated for the exact price only. `smallestRun` says it of any single run, as for program 09.

Two remarks that the new README makes:
- The theorem on program 09 doesn't say that `path` has at most n − 1 edges, nor that its numbers are right. Its `path` reads 0 as edge 1 and leaves out numbers that are too large. The program refuses all three.
- The front of the author's text says little of this; the README in patch 0004 replaces it.

**The same programs.** SOURCE: `program-equality/resolve.py`, written from the JSON format and not from the author's reader, makes a Lean text of each file. Lean's kernel proves both equal to the theorems' programs by `rfl`, without any axiom: 25 definitions with 823 sites, and 9 with 1,397. With a changed site name in each, the proof fails.

## 2. The definitions

SOURCE: `PROOF-NOTES.md` has the table. The hypotheses can be met: Lean computes the shelf's four runs at the prices in `answers.json`, for example 3678 work and 222 construction.

## 3. The build

SOURCE: Lean 4.34.0 (commit 293d5d0c) from its GitHub release, one thread, Linux. The release's own digest couldn't be compared, since its page was out of reach.

| Check from nothing | Theorems counted | Time | Memory |
|---|---|---|---|
| E3 on main today | 1,367 | 149 s | 1.2 GB |
| E3 with (a) inside, the author's layout | 1,628 | 265 s | 1.3 GB |
| E3 after my patches | 1,374 | 139 s | 1.2 GB |
| the new folder, building E3 as well | 636 of its own | 204 s | 1.6 GB seen at one moment, not measured as a peak |

- Other jobs ran beside these on the same machine, so small differences mean nothing.
- Axioms: `propext`, `Classical.choice`, `Quot.sound`, for every theorem, private ones too. No `sorry`, no `native_decide`, no `unsafe`, no option that skips the kernel. `leanchecker` passed on all 46 files.
- E3's other checks pass after the patches: 152 quotations, the pins, the stored answers, and the built reference evaluator. All 43 of its planted faults are noticed, and its control passes.
- The new folder has eight planted faults of its own, among them a false theorem slipped past the kernel. All eight are noticed (two minutes).

**How much the ordinary checks grow.** In the author's layout: 116 s more for everybody, each time. In mine: nothing.

## 4. (a) and (b) together

SOURCE: no line of the six files had to change; they build in 7 s. In the new folder only their `import` lines are different.

## 5. Wrong programs

SOURCE: `faults/`. Each change was made in the JSON file and in the Lean text alike. The unchanged controls pass. "False" means that I have an input on which the changed program says yes wrongly while the shelf's own refuses it.

| Change | Breaks in | Final statement of the changed program |
|---|---|---|
| 09: inequality along an edge turned round | Helpers | false |
| 09: left out: T is closed backward | LocalEdge | false |
| 09: left out: next edge begins where the walk stands | WalkLoop | false |
| 09: left out: first half of P(s) is 0 | FiniteGuards | false |
| 09: sign of the closed walk turned round | Negative (b) | false |
| 09: left out: t is unmarked | NoPath (b) | false |
| 09: left out: at most n − 1 edges | WalkInvariant | **still true** |
| 10: left out: y is the computed y | Ladder | false |
| 10: even and odd period exchanged | Finish | false |
| 10: left out: z > 1 before the last row | SiteSearch, then Turn and Reject0–2 | false |
| 10: left out: d = m² + z′z | the same | false |
| 10: left out: d < (a0+1)² | Entry | **still true** |
| 10: left out: last row has a = 2·a0 | the same as z > 1 | **still true** |
| 10: mode 1 asks for an even period | Finish | **still true** |

What the last four teach:
- The limit n − 1 isn't needed for a right answer, and no theorem mentions it.
- Two checks of program 10 follow from its others. INFERENCE for d < (a0+1)²: the last row gives d = a0² + z′, and the row before it gives z′ ≤ 2·a0. For a = 2·a0: z = 1 and m = a0 leave no other a. Runs found no counterexample either.
- With mode 1 broken, program 10 accepts the false claim 2² − 3·1² = −1 (it is +1). The theorems say nothing about mode 1.
- In these four the proof breaks because it follows the program's text. So a broken proof doesn't show that a program is wrong.

The two changes in (b)'s files leave `shelfShortestRun` intact: with (a) alone every proof would pass.

## 6. Forty runs

SOURCE: `runs/`. A subagent made and ran them; I read its table and results. Twenty inputs for each program, 19 accepted, 18 rejected, 3 only recorded (modes 1 and 2). Expected answers were computed beforehand, without an evaluator.
- The Rust evaluator and the reference evaluator agree in every answer and price.
- At the exact price the answer is the same. With one unit less of either kind the run is refused and names that kind.
- One expectation was changed after the first run. A rejection isn't always `truth.0(⟨⟩)`: a path that is too long, or that names edge 0 or m + 1, ends in `option.0(⟨⟩)`. The README of patch 0004 says so.
- Not run: malformed inputs, and allowances above 10,000,000.

## 7. Is it worth the bytes?

PROPOSED: yes, in a folder of its own. It takes 1.25 MB; the five files that no final theorem needs (27 kB) stay out. Program 10 is 84 % of it.

| Way | For | Against |
|---|---|---|
| all in `reference/lean/E3` | one place, never out of date | every check of E3 takes 1.8 times as long; the proofs bury the small text that people should read |
| **a folder of its own** | a stranger can check it; E3 stays small and quick | it can fall behind if nobody runs it: run it when program 09 or 10 or E3 changes |
| statements and a link to the branch | almost no bytes | a branch can vanish, and nobody checks it |
| not at all | nothing to look after | the first proofs about whole programs can't be seen |

**What a stranger must read** (lines without comments):

| Part | Lines |
|---|---|
| what a run is: `Value`, `Program`, `Price`, `Run` | 344 |
| `shelfShortestRun` with its definitions | 44 |
| `smallestRun` with its definitions | 7 |
| **both main theorems** | **395** |
| the rest of (b) and `acceptsLeast` | about 70 more |

The proofs are some 8,900 lines and needn't be read. The stranger also trusts Lean's kernel, and either the program that compares the JSON files (`checks/Audit.lean` with E3's reader) or `resolve.py` (99 lines).

## 8. What to install

`INSTALL.md`, then these patches. After patches 0002, 0003 and the last one the new folder builds.

| Patch | Does |
|---|---|
| 0001 | makes seven lemmas of E3's `Pell.lean` usable elsewhere; no statement changes |
| 0002 | the proofs on program 09, (a) and (b) |
| 0003 | the proofs on program 10 |
| 0004 | what was missing, the check with eight planted faults, the README |
| 0005 | pointers in the shelf's page and in E3's two pages |
| 0006 | the sentence on the front page |

Small things left as they are: comments in `Walk/Join.lean` and `Walk/ConverseGuards.lean` still call something unproved that a later file proves, and names such as `PellWhole511` tell a reader nothing.

## 9. The front page

PROPOSED, as in patch 0006:

> For two example programs, a checker of shortest routes and a checker of least solutions of x² − d·y² = 1, it is proved that whenever a run on an input of the documented form ends in yes, the claim is true, by the rules as that Lean text states them.

Lessons: a proof that follows the program's text breaks at every change, so only a counterexample run shows whether the statement itself notices the fault.
New ideas: put `faults/mutate.py` and `counter.py` to use on every later proof about a program (where: proof reviews; changes: "it breaks" becomes "it is false, here is the input"); drop the two checks of program 10 that follow from the others (where: the shelf; changes: a cheaper run, but the proof must follow).
