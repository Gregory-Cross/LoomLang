# Review of 0232: from a run to a theorem

**Verdict: PASS WITH NITS**, as a desk study with four toy results. Its numbers, digests and quotations are right, and it claims no more than it did. It is **not** a complete list of what a reader must trust: use section "Special question" below for that.

Open: the 0227 packet (not in this clone); a compiled run of my starts; a second evaluator. D = docs/design/DESIGN.md. Unless marked, a statement about a file or a run is SOURCE.

## Findings

1. **The toy record does not state its own theorem (medium).** Packages C, M, U, T carry the same `domain`, `bound: 3`, `order` and `scope`, but C ranges over graphs on exactly 3 vertices and the others over 1, 2 and 3. No field says which. That choice lives only in the checker (`SPECS`, checker.py lines 7-11). A reader of record C alone may read "one-edge graphs, bound 3" as 1, 2 or 3 vertices: that count is 4, not 3 (PACKAGE.log). MODEL_SCHEMA.md says the exact formal statement is held by `kind, question, scope` with "fixed finite meanings"; the fixing is outside the record. This is the statement link, the one the report itself calls essential. *Repair (PROPOSED):* a field `sizes: [3]` or `[1,2,3]`, and the formula from CITATION.md inside record C.
2. **"Machine" is one obligation for five different things (medium).** REPORT section 3 puts in one row: the evaluator obeys its rules; the compiled image agrees with the reference; compiler, loader and hardware work; the record belongs to this program and build; the output is whole. They have different discharges, different owners and different rows in D 1620-1630. Replay settles the last two for whoever replays and does nothing for the first three. *Repair:* split the row as in items 9 to 16 below.
3. **Links not named at all (medium).** Not in any file of the packet: that the evaluator is itself trusted, in two compared builds (D 1620); hash collision (D 1622, trusted by name when only a hash is in hand); the rule pages as trusted declarations (D 1613, 1627); hardware (D 1629); that two programs whose answers are combined use one definition of the object; that a returned value can be an error in disguise. The packet has a neighbour of the fifth ("agreeing independent algorithms may share a mistaken object convention"); the opposite case, two correct programs about different objects, is missing.
4. **Coverage and "no repeats" are lumped, not matched to the kind of claim (low).** The row "Search coverage" asks for both. A universal needs only that nothing is missed. A count needs also no repeats and no foreign entries. An existence claim needs only a good witness. A minimum needs a witness and coverage below it. *Repair:* the table under item 5 below.
5. **The universal in the checker cannot fail (low).** `sum(ds)==2*e` compares two numbers built in one loop, where each edge adds 1 to two degrees and 1 to `e` (checker.py lines 73-84). Replacing the test by `True` changes nothing in 4 examples and 20 controls. The generator has the same shape. So package U is no evidence for the identity; the hand proof is. My own versions count incidences separately, and a wrong degree gives 4 failures of 11 (LOOM-RUNS.log, U-bad-degree).
6. **The 20 controls are thinner than "each category" suggests (low).** No control has a wrong answer for C or for U: with that comparison switched off for either, all 20 still pass. The minimum is never tested as a minimum: only one graph has a triangle, and `max` in place of `min` passes too. Two of 21 refusal lines (53, 61) can be deleted unnoticed. The checker itself is right on all of them; only the evidence is thin.
7. **The published command rewrites the evidence before it checks it (low, but a pattern to stop).** CITATION.md runs `generate.py` first, and that overwrites EXAMPLES.json. I damaged a copy (count 4): `checker.py` alone refuses it; the published three steps all exit 0 and silently restore the file. *Repair:* check the delivered file first, generate to another name, compare.
8. **Nits.** The CITATION table omits OBLIGATIONS.md, MODEL_SCHEMA.md and REPORT.md, though the 20 controls are defined in the first. "41 records" are 41 rows in 4 records. The checker's manifest field `coverage: finite-mask-proof` is a constant string it demands and does not examine; harmless here, since the checker rebuilds the domain.

No finding against: every quotation, the four answers, the hand proofs, the bijection in CITATION.md, the statement that U does not extend by the run alone.

## The checker

It is independent in **code** (other loop, no import of the generator), not in **author** or in convention (same bit order, same definition of the object). It recomputes everything from masks. Its acceptance set is, for each of the four ids, one fixed content up to the order of rows and keys: of counts 0 to 20 it accepts only 3. I could not make a wrong mathematical package pass: 15 wrong ones refused, among them a repeat hiding a gap, `3.0`, `true` for 1, a minimum with lower sizes left out. Two right ones passed that may surprise: rows reversed although `order` is stated (the report says so), and a record typed by hand with no run behind it. `end: complete-model` is a word, not evidence. The report says that too.

A checker that knows its four answers is a regression test. It shows nothing about a checker for results nobody knows yet (INFERENCE).

## Recounts

| Number | Result |
|---|---|
| C = 3; M = 3 with mask 7; U = 11, holds; T = (1), (1,1), (1,3,3,1) | equal, by adjacency matrices (check_package.py), again by sets of pairs and by five Loom starts (loom_starts.py) |
| rows 8+11+11+11 = 41 | equal; every row right, each domain element once |
| one isomorphism class with exactly one edge | right, by hand |
| 4/4 and 20/20 | reproduced on a copy; as author evidence only |
| 14 top-level fields | equal |
| 360+360+360+120+90+6 = 1296 | sum right. INFERENCE: 1296 = 6^4, the number of labelled trees on 6 vertices, so it is also a check against a known theorem |
| 0227 itself, its lines and table | NOT CHECKED: commit and file are on no branch here |
| CITATION SHA-256 table, 7 rows; OUTPUT_BINDINGS, 13; CHECK.log, 6 | all equal |
| INPUT_BINDINGS, 10 | 9 equal (digest and size); 0227 NOT CHECKED |

Planted faults seen to fail: a wrong degree row and `cases: 12` in my recount; a quotation that is not in the page.

## Quotations

All 24 checks of a quotation at its cited lines succeed at the pin (QUOTES.log): DESIGN, FRONT-PAGE, five evaluator pages, PROGRAM-INPUT, EDITION. Standings read right, with one looseness: FREEZE marks D 799-811 "Decided"; only the distinction of rows 1 and 4 is, the table is a proposed working rule. From 1ed6404 to 9485e68 only PROGRAM-INPUT.md changed among the nine: its certificate section moved from line 205 to 214. No effect on the result.

## Runs on the reference evaluator

The result contains no start document. I wrote eleven for `a3b-pair` (folder starts/, builder loom_starts.py). Exit 0, both observers, each with exact grant; one unit of work less gives `stop: work`, one unit of construction less gives `stop: construction`.

| Start | What it does | Returns | [W, C] |
|---|---|---|---|
| C1 | eight graphs written out by three nested definitions, edge sum compared with 1 | 3 | 841, 47 |
| C2 | recursion by rules over a list of 3 pairs | 3 | 624, 36 |
| T | C2's recursion for all rows | ⟨⟨1⟩,⟨1,1⟩,⟨1,3,3,1⟩⟩ | 2804, 168 |
| M | number of graphs with three edges for n = 1, 2, 3 | ⟨0,0,1⟩ | 786, 46 |
| U | ⟨cases, failures⟩ of the degree identity | ⟨11,0⟩ | 3483, 254 |
| U-bad-degree | planted: vertex 2 misses edge 12 | ⟨11,4⟩ | 3273, 247 |
| L-all | the eight graphs given as an input list | 3 | 1088, 49 |
| L-gap / L-repeat | one graph missing / one twice | 2 / 4 | |
| L-gap-and-repeat | both | **3** | 1092, 50 |
| L-malformed | a ninth entry with two fields only | `option.0(⟨⟩)`, a normal return | 1159, 50 |

What this shows:
- **Right number, wrong list.** L-gap-and-repeat returns 3 with a clean ending. Its ordinary projection is equal to that of C1. No ending, price or replay can see it. Only an argument about the list can.
- **The record does not name its program.** Two different documents (one more unreached definition, one more pool entry) give the same stream byte for byte. `build` and `program` are echoed as the caller wrote them ("any-build-name"). The stream has no digest. So D 2750 is open in practice too.
- **A wrong evaluator gives a clean, repeatable, wrong theorem.** I planted one fault: `compare` calls a wider left operand equal. C1 then returns 7, exit 0, both observers.
- **And the suites do not notice.** That faulty evaluator passes all 13 bound suites, 904 runs, byte for byte. Among the 296 program starts of its suite files, 24 compares are reached: 12 of equal width, 12 with the wider operand on the right, none with it on the left (COMPARE-REACH.log). The E3 files do reach it: 5 of 200 records differ, `compare21-F` in the result, but those files are in no suite of `reference/ocaml/run.py`. This is outside 0232; see "New idea".

### The theorem the record of C1 supports

*Record:* gives(C1, v0, 3) for grant (841, 47), for this Linux build of the reference evaluator, manifest {that build} (D 1655, 1664). Nothing more.

*Theorem wanted:* of the 8 simple graphs on the vertex set {0,1,2}, exactly 3 have one edge.

*Still needed, on paper:*
(a) for a, b, c in {0,1}, `one(a,b,c)` returns 1 if a+b+c = 1 and else 0;
(b) `d` returns the sum of `one` over all eight triples, each once;
(c) (a,b,c) ↦ {01 if a, 02 if b, 12 if c} is a bijection from triples to graphs, and a+b+c is the number of edges.
Then *value of C1 = the count*, and the run gives the value 3.
*Still trusted:* items 9 to 15 below. INFERENCE: with (a) to (c) written out, a hand proof is one line longer, so at this size the run is a test of the format, not a needed step.

For C2, (b) becomes a lemma by induction on the list: cnt(l,m,e) = number of subsets S of l with m+|S| = e. That lemma holds for every length, so only the literal list of 3 pairs changes for a larger n. This is the better form for the first real page.

## Special question: what must a reader trust before the run counts as a proof?

T = the sentence, P = the start document, R = the record. "0232" says how the report treats it.

**Mathematics (the reader can check all of it)**
1. T is a formula with its domain, conventions and scope (D 729, 4.4). *Discharge:* reading. *Today:* no form for it in Loom. *0232:* named, yet its record fails it (finding 1).
2. If P returns w, then T: values stand for objects, and P computes T's property. *Discharge:* paper proof; a derivation from slice 4. *Today:* nothing. *0232:* named ("Semantic").
3. Nothing missed (D 754, one of three covering facts). *Today:* E3 checks that the branches of one `case_of` cover a declared choice, not that a list covers a set. *0232:* named.
4. Nothing foreign. *Today:* nothing. *0232:* only as a control (row-domain).
5. Nothing twice, or a known weight for each. D 754 asks only "misses nothing"; for a count that is too little (INFERENCE: a gap of the page). *0232:* named, lumped with 3.

| Claim | 3 nothing missed | 4 nothing foreign | 5 nothing twice |
|---|---|---|---|
| for all | yes | no | no |
| there is | no | the witness only | no |
| count, table | yes | yes | yes |
| minimum | below the witness | the witness | no |
| upper bound / lower bound of a count | yes / no | no / yes | no / yes |

6. One object. If one run counts and another bounds or gives witnesses, both use one definition, or a bridge is proved. *Discharge:* the same node, or a lemma. *Today:* free labels only. *0232:* missed.
7. Every theorem or law used outside the run (D 4.11). *0232:* named ("assumptions").

**Reading the record**
8. The ending is a return. A cut, a stop, an incomplete stream, a pre-entry report or exit 2 gives no truth value (D 1623; EDITION 128). An unmatched failure is a fact about P, not a "no" for T. And the value is the one meant: a wrong-kind operation returns `none` as a normal result, and sub stops at 0. *Today:* separate fields for the endings; nothing warns of the second. *0232:* first half named, second missed.
9. R is whole, and belongs to P, its input, its grant and this build (D 2750 open). *Discharge:* replay, for whoever replays. *Today:* R carries no digest. *0232:* named, inside "Machine".
10. Where only hashes are in hand: no collision among the items cited (D 1622). Falls away with the contents in hand. *0232:* missed (it says only that a hash does not prove origin).

**The machine**
11. The text P is the graph that ran (D 1628). A start document is already the resolved graph, so no elaborator stands between; the JSON reader does. *0232:* named, inside "Machine".
12. The rule pages mean the mathematics: add adds, compare orders (D 1613, 1627). *Discharge:* reading. *0232:* missed.
13. The evaluator obeys the pages, interning included (D 1620, 1621). *Discharge:* a proof; until then a second independent evaluator. *Today:* one reference evaluator for edition 3; the proposed second (Maude, D 1611) isn't in the repository, and the older evaluator of milestone B covers only a small part of the language (D 41). Compiled images are a second implementation, for the starts compared. The bound suites pass a build with a wrong compare. *0232:* missed as an item of its own.
14. If the image ran and not the reference: lowering, runtime and the nine obligations of D 4.14, all trusted by name; comparisons on listed starts only. *0232:* named in half a clause ("reviewed tracking proof").
15. OCaml or C compiler, loader, operating system, processor (D 1629). *Not dischargeable;* lowered by variety: the Linux and Windows builds agree on 904 runs. *0232:* loader and "machine bug" only.

**Only if the run is a run of a checker**
16. The checker's soundness for this form, theory and scope (D 1664-1669), and that the compiled checker accepts only what its definition accepts (D 1648). *Today:* no such claim is proved for any checker. *0232:* named, well.

**Reading in context**
17. No assumption reads no or conflict, and support is not circular (D 757-766). *0232:* named.
18. Earlier runs that cut or disagreed are told. For an exact finite theorem silence does no harm to truth; for a pattern or an estimate it does. *0232:* missed.

For a reader who replays C1 by hand-read document on the reference evaluator, what is left as trust is 12, 13 and 15; 1 to 5 are a proof to read. INFERENCE: the honest sentence is "T, by the lemma above and one evaluation, replayed on build β; trusted: the evaluator, its toolchain and the machine."

In 0232: 1, 2, 3, 5, 7, 9, 11, 16, 17 are named; 9, 11, 14, 15 are blurred into "Machine"; 6, 10, 12, 13, 18 and half of 8 are missed.

## Usable now

- The four-way split (semantic, coverage, machine, prose), as a heading list for a first result page, after splitting "Machine" (findings 2, 3). By whoever writes that page.
- The two default lines "what was computed" and "what is not established", and no stored `proved` field.
- CITATION.md as a model for tone. Not as a model for its command (finding 7) or its record (finding 1).
- The checker: only as a toy. Not as a Loom checker; the report says so.

## NOT RUN

Any compiled image; the probe image; a second evaluator; the 0227 packet; the literature section (the report marks it as memory). EDITION's prices were not recomputed by hand for my starts; the exact-grant and one-less runs only show the evaluator's own totals.

## Lesson and new idea

Lesson: rerun instructions must check the delivered bytes before anything regenerates them.

New idea (PROPOSED): bind the E3 files (or at least `compare21-F`) as a suite in reference/ocaml/run.py, and score each suite by semantic plants, not only price plants: one wrong answer for each primitive. One such plant survives all 13 suites today.
