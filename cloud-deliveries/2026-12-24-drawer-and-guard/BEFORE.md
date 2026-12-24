# Written before looking

SOURCE of its order: this file is committed before I opened `Fingerprint.lean`, `check.py`, `Drawer.lean`, `Meaning.lean`, `drawer.py` or the page of A. I had read the README of `E3-shelf`, B's three pages, and A's `math/REPORT.md`, which states the theorems for the bit and the mask; so those two aren't among my three.

## Ways to bring an axiom past the guard

Each: a listed theorem keeps its statement, and its proof rests on an axiom of its own.

1. **A file with the word `module`.** Lean then writes three compiled files; the proof stands only in `.olean.private`. Who reads `.olean` alone sees no proof, so no axiom.
2. **An opaque constant.** `opaque hidden : Holds := theAxiom`. Who follows definitions and theorems only stops there.
3. **The type of a constructor.** An inductive whose constructor's type mentions the axiom; the proof uses only the recursor or the type.
4. **A name that prints like an allowed one.** An axiom whose name has the single part `Classical.choice`, dot included. Who compares printed names lets it pass.
5. **An axiom outside the folder's own modules**: in a module under `LoomE3`, or in one with the first name `Lean` or `Init`. Who stops at the border of the library never sees it.

Beyond the five, if time allows: an axiom in the type of a lemma, not in its proof; an axiom in the statement's own definitions; a quotient or `Decidable` instance.

## What I want to rely on

For all three: P is any program, the definition stands at any place under any name, and P's other definitions and rules don't matter. The statement speaks of a *call* from the middle of a run: with any continuation and any allowance left. I'd want the price as a formula in the arguments, with the call's own fee either in it or named as missing; that other values give `option.0(⟨⟩)` and no failure, with their price; that nothing else can come out (one outcome); and an equation for `P.value`, since proofs about answers use that.

- **le (a, b).** Two naturals: `option.1(t)` with t yes exactly if a ≤ b. Not: "some value comes out if a ≤ b", which would leave the no open.
- **quotient (a, b).** b > 0: `option.1(a / b)`, with a = b·q + r and r < b, so floor. b = 0: said by itself, and not Lean's silent a / 0 = 0. The price depends on division's price in edition 4, so on the digits of a and b.
- **max (a, b).** `option.1(m)`, m one of the two and not less than either. Equal numbers: the same. The price on both branches, or one bound.
Written 2026-12-24T15:06:07Z.
