# Sketch: is 21 the greatest common divisor of 1071 and 462?

PROPOSED, a sketch for a page. What stands here was run and proved; the page around it isn't written.

**The question.** 21 divides both: 1071 = 21 · 51 and 462 = 21 · 22. That is easy to check. But is there no larger number that divides both? You could try all numbers up to 462. Or somebody hands you two more numbers, 19 and 44, and says: 19 · 1071 = 21 + 44 · 462. Work it out: both sides are 20349.

**Why that is enough.** Let d divide 1071 and 462. Then d divides 19 · 1071 and 44 · 462, so it divides their difference, which is 21. So no such d is larger than 21.

**The program** gets a, b, g and the four numbers u, v, s, t, and checks three equations:

```text
a = g · u        b = g · v        s · a = g + t · b
```

It says yes, `truth.1(⟨⟩)`, if all three hold, else no. A no speaks of these seven numbers only: another certificate may do.

```text
[1071, 462, 21, 51, 22, 19, 44]    Result: truth.1(⟨⟩)    977 work and 71 construction
[1071, 462, 7, 153, 66, 19, 44]    Result: truth.0(⟨⟩)    965 work and 71 construction
```

7 divides both too, but the third equation fails.

**What is proved** ([GcdProof.lean](GcdProof.lean)), for all numbers, every allowance, and also if somebody breaks the run off:

> If a run returns yes, then g divides a and b, and every number that divides a and b divides g.

```lean
theorem yesRun (h : Runs program σ (input a b g u v s t) k o) (hy : o.result = .returned yes) :
    g ∣ a ∧ g ∣ b ∧ ∀ d, d ∣ a → d ∣ b → d ∣ g
```

**What the program is good for, and what the proof.** For seven numbers with hundreds of digits you no longer check by hand; the run does it, at a known price, and leaves a record. And "every d" is a sentence about more numbers than any run can try. The program doesn't try them, and doesn't say so either. That its yes means this is what the proof adds.

**Not in the sketch:** that every a and b > 0 have such a certificate (Euclid's algorithm finds one); a formula for the price; what the program does with other inputs than seven numbers. It reads the first seven fields and doesn't notice an eighth.

**To repeat it:** `gen.py FOLDER` writes `yes.json` and `no.json`, for `linux-quickstart.py … run`. Put the two Lean files into `reference/lean/E4-shelf` of the patched tree, then `lake env lean -o .lake/build/lib/lean/GcdGenerated.olean GcdGenerated.lean` and `lake env lean GcdProof.lean`. `GcdGenerated.lean` was made from `yes.json` by `docs/start/prove/generate.py`, with `mul` admitted and edition 4's names in place of edition 3's.
