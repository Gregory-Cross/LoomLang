# Review of 0384, "Changes that keep the answer and lower the price"

Time: 2026-12-23T12:46:52Z. Prices are work/construction; Δ = old − new. SOURCE: seen in a run of mine. INFERENCE: my reasoning.

## Verdict: RETURN

**No row changes an answer under its condition.** I proved the thirty value claims and found no counterexample in 36,000 instances. But the savings are wrong in four rows, and one kind of suggestion of the tool leads to a refused program.

1. **Row 30 has a false formula for the usual loop**, the one whose last turn only returns: `loop(n,a,s) = if n = 0 then s else loop(n−1, a, s + e(a))`. There the run makes n jumps, not n − 1, and each jump passes the carried value on. The row says (n−1)q(e) − (2n−1)r. True is (n−1)q(e) − 2n·r. Smallest: one turn, old 118/8, new 120/8, Δ = **−2/0**, the row says −1/0. With two turns and an e of price 4/0 the row and BORDERS.md promise 1 work; both programs cost 199/10. The error is larger when e is computed on some turns only, or when an argument must be bound first (add(x,0), two turns: Δ = 3/2, the row says 5/2).
2. **Row 23 needs "natural"**. Three tests of compare(x,0) with x = ⟨⟩: 23/4 → 16/4, saves 7/0; the row says 49/4. The value stays right.
3. **Row 7: "reads parameter exactly once" must mean on the run.** f(p) = add(s,s) with one written read s of p, f(add(0,0)): 54/2 → 77/3. The row promises 2/0, the change costs **23/1**. When the read lies on a branch that is not taken, the row says 2/0 and the saving is 27/2.
4. **Row 29: the same.** Access on a branch not taken: saves 3/2, the row says 7/2. Used as both operands: 11/2.
5. **suggest.py proposes rule 1 where the result is refused.** `add(let o = (case_of x …) in o, 1)` is admitted (the let hides the analysis from B14) and gives 3 for 33/2. The tool says "rule 1, W 1". Without the let the evaluator refuses: "analysis as a live primitive operand". 568 of 6,044 rule-1 suggestions on 4,000 random programs were of this kind; none came up in the programs of the other results. `--emit` never applies rule 1.

`patches/catalogue.patch` corrects CATALOGUE.md and BORDERS.md, `patches/suggest.patch` the tool. TABLE.md has all thirty rows with verdict, proof, smallest example and correction.

## What can be relied on

- The **values** of all thirty rows, under the row and the preamble, if *total* means "gives a value" and the change is admitted.
- The **formulas** of the 26 other rows, exactly, on both axes.
- The **savings table** of the five programs. The old starts are not in the delivery. I rebuilt them from the changed ones and the log; all five files have the recorded digests, byte for byte. Old and new prices, 194 + 4 work and 0 construction are right in both evaluators.
- What `--emit` applies (rule 8): in 4,000 random programs and 107 starts and templates of seven other results no wrong value and no wrong saving. Edges: finding 7.
- The ten counterexamples: all real, all numbers given there are right (examples.log). In BORDERS.md everything but the sentence on row 30.
- **Grants** (theorem, INFERENCE, proof in TABLE.md): if Δ is not negative on both axes, the new program returns under every grant under which the old one returns. If one axis is negative, it stops under the smallest grant of the old one. So "saves work" is not enough: **rows 8 and 18 can save work and cost construction.** `sub(sub(8,2),6)` 81/4 → `sub(8,add(2,6))` 79/5, which stops under 81/4.

## More findings, by weight

6. **"Terminate" is too weak in the preamble** (nit, since several rows say "total"). A run in which no rule fits also ends. `let o = f(0) in 0` with the only rule f(option.1(v)) = v: failure at 3/0, new 0 at 2/0. The patch defines *total*.
7. **`--emit` can write a document that is refused**, in three rare cases, each seen in the reference: (a) a parameter of the caller is named like a fresh site, `dot384_s0_1`; (b) the helper holds a literal with many paths: one copy of a literal with 65,535 paths passes the bound of 100,000; (c) `selection` names a removed read and the report is `linked-exact`: `unknown-occurrence`. With the ordinary report (c) runs. The patch cures (a). For (b) and (c): admit the new start again.
8. **B14 is only in the preamble for rows 1, 4, 6.** Rows 1, 4, 6, 7, 8, 26 can each move a case_of into an operand. Of 100 random instances 2 to 3 were refused for that reason in rows 1, 4, 6 and 26, 7 in row 7 and 12 in row 8.
9. **Row 24: the hidden path.** A subject of another choice runs no arm and gives none. Then the old text compares nothing: 2/0, new 28/2. "Every complete path" covers it, but a writer who counts arms will miss it.
10. **Row 14** "identical expressions as sufficient premise" is true for *equal*, not for *natural*: x = ⟨⟩ gives none, not 0.
11. The tool prints `W` without "at each reach". In random programs 63 of 100 rule-8 suggestions stood at a site that the run never reached; they save nothing.
12. Row 29 should say that f stays for its other callers. If f itself is changed, a second caller is refused (argument count).

## Coverage

| What | Counts | Seen to fail |
|---|---|---|
| `rules.py`: 30 rows and 6 variants, 1,000 instances each inside the condition (random e, f, inputs of all kinds, random surroundings) | 36,000: value same in all; saving as the row in all of 30 × 1,000, where rows 7, 23, 29 and 30 were kept to the corrected condition. Variants: 7 as written 22 wrong, 23 as written 972 wrong, 29 as written 679 wrong, 30 (usual loop, some turns, argument not a name) 3,000 wrong and 3,000 right with my formula | wrong formula in row 13 for x = 0: 58 of 500 reported; wrong rewrite in row 17: 262 of 500 values differ |
| the same in the reference evaluator | 1,440 runs, 720 runs with the old price as grant: all agree | – |
| grant theorem | 36,000: the new program returns under the old price exactly when Δ ≥ 0/0; the old one stops with one less on either axis | – |
| outside the condition (500 instances for each line, e of any kind, may fail or never end; work bound 20,000, counted as capped) | value changes in rows 2, 5, 7, 8, 11–17, 20–22, 24–27; each for a reason that the row or preamble excludes | – |
| `examples.py`: hand-made programs | 94 runs in both evaluators, all as expected | wrong expectation: 2 reported |
| `tool_check.py`, real programs | 5 rebuilt starts; 97 starts (with ample grants) and 10 templates (on the empty tuple) of seven other results: 332 suggestions, all rule 8, all right; 51 emitted documents right, 47 agree in the reference, 4 are starts that the reference refuses before and after | – |
| `tool_check.py`, random programs with rules, self calls, lets, shared operand sites, helpers with several callers | 4,000 programs, 19,479 suggestions each applied alone: 568 refused (finding 5), all others right in value and saving × reaches; 3,248 emitted documents right; 57 programs capped | a literal in place of a copied body: 56 of 300 reported |
| the tool after the patch | 1,500 programs, no refusal, no mismatch | – |
| widths for rows 18, 19 | all x + y + z ≤ 299; row 19 all widths to 60 | – |

A helper that is used no more after the change stays in the document; that is admitted. Copied site names did not collide in any random program.

## What belongs in the tests

- Row 30 with a loop whose last turn only returns, n = 1 and 2, and with an argument that is not a name.
- Rows 7 and 29 with the read on a branch not taken, and with one site as both operands of a prim.
- Row 23 with x = ⟨⟩. Row 24 with a subject of another choice.
- The tool: a let around a case_of as an operand; a parameter named `dot384_s0_1`; a literal with 65,535 paths; `linked-exact` with a removed site.

## How to run

`LOOM_TOOLS` is the folder of the reviewer's evaluator `e3.py`, `LOOM_EVAL` the reference evaluator. `python3 rules.py 1000 7 20 --rows=1-3` (up to 1.5 minutes for a group of rows, two processes, 2 GB bound), `python3 examples.py AUTHOR_FOLDER`, `python3 restore_old.py AUTHOR_FOLDER OUT`, `python3 tool_check.py AUTHOR_FOLDER random 4000 11 300`. The patches apply with `git apply` in a tree that has `dot-deliveries/`.

## NOT RUN

The author's `native.py`, `supplement.py`, `historical.py`. The 36 programs that the result itself marks as not bound. Compiled programs. A proof for row 19 at widths over 60 that less work never comes with more construction. Where a stop comes, and equality of records, are not claimed by the result and not checked.

## Addendum by the lead reviewer

SOURCE. I wrote a loop of my own for row 30 (`lead_check_30.py`, reference evaluator; run it beside tools/e3.py). The carried value is `length(k)`, 4 work and 2 construction. For 0 to 5 turns the saving in work is 2n − 8, as the corrected formula gives with J = n (the caller forms its argument a second time, 4 work). The row's J = n − 1 is one too high at every n. Both patches apply together. While the reader was at work, and before seeing any finding, I read the formulas of all thirty rows on paper and doubted only row 30 of the formulas. That reading missed rows 7, 23 and 29.
