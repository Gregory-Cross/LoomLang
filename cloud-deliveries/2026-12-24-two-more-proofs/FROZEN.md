# Frozen before any proof was opened

Written 2026-12-24T08:17:18Z, at commit c6ef29ca759246421c4fe2946d47aae9620f1528.
SHA-256 of `examples/11-planar-triangle/program.json`: 468b39531f802fae1ab26cf12bf0e3960bf02aacbc49eacade285959e3f093bf.
SHA-256 of `examples/13-code-distance/program.json`: 239d4474990a1c6f1a7ae1bf42a051deead64f00053a3be404195f21d862c0b6.

Read until now: programs 11 and 13 and their READMEs, `examples/run.py`, `Value`, `Program` and `Run` of `reference/lean/E3`, my task, and the report and frozen page of the review of program 08. Of the outside worker's branches: the list of file names only. The task told me in one sentence what the worker claims; so this page isn't blind to that.

## For both

| Question | Frozen answer |
|---|---|
| Which runs | `Runs P σ v k o` of `LoomE3/Run.lean`, from the entry `check` |
| Which inputs, allowances, schedules | every `Value`, every `Pair`, every `Schedule`; no premise about form, size, price or `run.py` |
| What is a yes | `o.result = returned (code.0(⟨⟩))` with the choice `code` of **four** cases; `returned (planar.0(⟨⟩))` with the choice `planar` of **three** cases |
| About what | the question in the **input itself**: the statement must take v apart, v = ⟨n, G, d, 0, w, l⟩ and v = ⟨n, edges, 0, ⟨R, D, F, A⟩⟩, and speak of these n, G, d, edges |
| Which program | equal, site by site, to the document in the repository |
| Allowed axioms | `propext`, `Classical.choice`, `Quot.sound` |

Not asked: that every right certificate gets a yes, that a run ends within a price, that `run.py` or the evaluator is right.

## Program 13 (PROPOSED)

The sentence: *any two different words of the code differ in at least d places, and some two differ in exactly d.*

> If a run says `code.0(⟨⟩)`, then v = ⟨n, G, d, 0, w, l⟩ with n and d naturals and G a tuple of rows, each of exactly n entries, each entry 0 or 1; and with
> C = { for a choice S of rows: the word of length n whose place i is (sum of G[r][i] over r in S) mod 2 }
> (a) for all x, y in C with x ≠ y: d ≤ the number of places in which x and y differ;
> (b) there are x, y in C with x ≠ y that differ in exactly d places.

| Corner | Frozen answer |
|---|---|
| Which distance | Hamming's, between two different words of the code. "Least weight of a word other than zero" is the same only through a theorem; if the final statement has the weight, that step must be in Lean or be named |
| The zero word | is in C (the empty choice) and must be left out by "different", not by leaving out the empty choice: a choice that isn't empty can give zero |
| Equal rows | allowed. Two choices may give one word; (a) speaks of different **words**, not different choices. A statement on choices would be false, or would say too little |
| No rows | C has only the empty sum; no two words differ; no d; there must be **no yes**, and (b) says so |
| Words of length zero | same: no yes |
| d = 0 | no yes, follows from (b) and x ≠ y |

Weaker, to be named as such: only (a) or only (b); C given by the certificate's list `lower`; the distance as "least of the list" without the proof that the list is the code.

## Program 11 (PROPOSED)

The sentence: *the graph of the question can be drawn in the plane without crossings.* Word for word that is a statement on points and arcs in the plane. Nobody would expect it in Lean's core, without a library. What I accept, **if the missing step is named wherever the result is named**:

> If a run says `planar.0(⟨⟩)`, then v = ⟨n, edges, 0, ⟨R, …⟩⟩, n natural, each edge a pair ⟨a, b⟩ with a, b < n; darts are the numbers below 2m, dart 2e leaves a and 2e + 1 leaves b, the opposite of d is the other one of its edge; and
> 1. R has one row for each point u, and row u holds each dart that leaves u exactly once and nothing else;
> 2. with next(d) = the dart after the opposite of d in the row, cyclically, in which that opposite stands: next is a permutation of the darts; its orbits are the *faces*;
> 3. for each connected part K of the graph (parts by **walks along edges**, not by the certificate's column `root`) that has an edge: points of K − edges of K + faces of K = 2, where faces of K is the number of **real orbits** of next on the darts of K, not the length of a list from the certificate.

Then what is missing is just: *an order of the darts that satisfies 1 to 3 comes from a drawing without crossings.* That is classical: glue a disk into each face; each part becomes a closed surface, by 3 with Euler's number 2, so a sphere (classification of surfaces); leave out a point of a face, so each part lies in the plane; put the parts next to each other, single points too.

| Corner | Frozen answer |
|---|---|
| Several parts | 3 for each part. One sum over the whole graph (n − m + f = 1 + parts, or worse = 2) would be another statement; with 2 for all together it would be wrong |
| Single points | empty row, no face, no condition; the count for them would be 1, so 2 must not be claimed of them |
| Loops | both darts stand in one row; allowed. 1 must not presume a ≠ b |
| Double edges | darts belong to edge **numbers**, not to pairs of points; allowed |
| No points, no edges | a yes is right |

Weaker, to be named as such: parts by the column `root`, without the proof that these are the connected parts (both directions: an edge never leaves a class; a class is connected); faces as the length of the submitted list, without the proof that its rows are the orbits; next only "consistent with the table" D.

## Why the programs should have this property (INFERENCE, my own reading, before the proof)

- A comparison with something that isn't a natural, or a `get` outside, gives a none; no branch of `order` or `truth` takes it, so it can't become the yes.
- 13: `matrix` forces 0 and 1. `wordScan` recomputes the witness and counts its ones; the count must be d and more than 0: that is (b), with the zero word as partner. `plain` forces the list to have 2^m rows, the first zero, and row p + k = row k + G[j] for p = 2^j, k < p; so the list is all sums, by the number of the choice in binary. Each is zero or has at least d ones. (a) follows since the difference of two words is a word.
- 11: `edgeDarts` ties the row of each dart in D to its real point and opposite, and to one place in R and one in F. `rotationPositions` and `facePositions` tie each place back to D. So 1 holds and the rows of F are full cycles of next. `forestLink` gives each point that is no root a real edge to a point with the same root and one step fewer: classes are connected; `edgeDarts` demands the same root at both ends of an edge. So classes are the connected parts, and `euler` counts for each.
- The modes 1 and 2 of program 11 and 1, 2, 3 of program 13 end in other cases of the choice; they give no `.0`.
