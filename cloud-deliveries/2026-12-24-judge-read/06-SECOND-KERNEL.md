# A second kernel: a plan

INFERENCE throughout: from knowledge of the field, nothing was downloaded, built or looked up here. Before work starts, look at each project's present state.

**Is there one? Yes, two small ones that I know**, both public, no account needed:

| | written in | what it is | independent of Lean's kernel? |
|---|---|---|---|
| **nanoda** (`nanoda_lib`) | Rust, a few thousand lines | a whole type checker for Lean 4 terms; reads the text that the tool `lean4export` writes; is told which axioms are allowed, and can print statements | fully: other language, other author, other compiler |
| **lean4lean** | Lean 4 | the kernel written anew in Lean, with part of its theory proved | in its code; but it is compiled and run by the same Lean |

**Take nanoda first.** It shares nothing with what we trust now but the machine. A kernel of our own, in OCaml beside the evaluator, is the alternative: some 2000 lines, and the hard parts (recursors of nested sorts, equality with eta and proof
irrelevance, universes) are where errors would be ours. Not first.

## Could it read the same text?

Nearly. Our text is a table of names, levels and terms with one line each, and then the declarations; so is that of `lean4export`. The differences:

1. **Ours leaves Lean's library out.** The second kernel has no library, so the text must bring it: 10 344 constants for `E4-shelf`, beside 11 595 of ours (counted here). One condition in `Export.lean` fewer, and one table for all files instead of one for each.
2. **Recursors.** Such readers want them in the text and compare them with their own. We leave them out. Export has them in its hands.
3. **Quotient and axioms** must be in the text, the three axioms with their statements.
4. **Second proofs** of one theorem: leave out all but one, or rename as the judge does.
5. The wording of the lines. Either Export writes their form, or a small translator does.

## So that both speak of the same thing

The trap is again the one of the old check: two programs, each right about something else. So:

- **one file of text, read by both**; its SHA-256 is printed beside both answers. No translator between them: change the judge so that it reads the common form, library included;
- the judge then keeps its rule for Lean's names in a stronger form: a library constant of the text must be equal to the one in its own Lean;
- the statements are compared by the judge alone. The second kernel says "every declaration of this file holds, with these three axioms and no other";
- both get the hostile texts of `texts.py`, translated once. A case on which the two differ is a finding, for us or for Lean's makers.

## What it takes

| Step | Work | Ends when |
|---|---|---|
| 1 | pin a commit of nanoda, build it from source on a machine of its own | its own tests pass |
| 2 | Export in the common form, library and recursors included | `E3` passes there |
| 3 | the judge reads this form | all fingerprints as before, `texts.py` and `false.py` as before |
| 4 | the hostile texts for both | each refused by both, or explained |
| 5 | the four folders | time and memory measured |

**What may go wrong.** Speed: some of our proofs let the kernel compute long (`decide +kernel`, the graph on 42 points, program 12's one step of 3.6 GB). A second kernel needs fast arithmetic by the same names, which then must be compared there too, and may still be
much slower. Then judge those few apart, or only by Lean's kernel, and *say so on the page*. New versions: a second kernel follows Lean's changes late; our Lean is pinned, so this only matters when we move.

**What it would give.** An error in Lean's kernel would have to be there twice, in two texts by two authors. It gives nothing against a statement that says the wrong thing.

**Without waiting for it**: publish the text beside each release, with its SHA-256 (54 MB for `E4-shelf`). Whoever has a kernel can then judge it, without building anything of ours.
