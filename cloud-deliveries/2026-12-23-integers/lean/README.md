# Integers in Lean

Lean 4 proofs about sections I-a to I-d of [PAGE.md](../PAGE.md), on top of the Lean text of edition 3 (`reference/lean/E3`). Only Lean's own library is used. Nothing here has authority. The definitions are a reading of the page (PROPOSED); that they say what the page says is INFERENCE, since no program compares them with an evaluator. What Lean proves holds of the definitions. Sentences marked SOURCE in the files are copied from the page.

## What is proved

| File in `LoomE3/Integers/` | Content | Main theorems |
|---|---|---|
| `Number` | a number is `natural n` or `negative m` with a proof of m ≥ 1; value in `Int`, magnitude, width | one number for one integer (`value_injective`), every integer has one (`value_surjective`), `one_zero`, `no_negative_zero` |
| `Division` | the rows short, short-negative, funded, funded-negative, from Q = \|x\| / \|y\| and s = \|x\| % \|y\| | for all x and all y ≠ 0: x = yq + r and 0 ≤ r < \|y\| (`quotRem_right`), the four sign cases, r is a natural (`rem_natural`), uniqueness (`IsQuotRem.unique`), agreement with `Int.ediv` and `Int.emod` (`quotRem_eq_ediv_emod`) |
| `Digits` | sweeps over lists of binary digits: compare down, subtract up with borrow, note a width, Q+1 from the lowest zero place t | `compareDown_eq`, `subtractUp_right`, `noteDown_right`, `val_plusOne`, `bits_succ_noted` |
| `Schedule` | load, K = a−b+1 rounds, last sweep, emission | the invariant after every round (`rounds_inv`); Q, s, t and the width of Q at the end (`divide_right`); the second pass forms exactly the digits of \|q\| and r (`emitFunded_right`, `emitFundedNegative_right`); the digit at place K is formed exactly if t = K and s ≠ 0 (`place_K_formed`); the sweeps of short-negative and of a difference (`schedule_shortNegative`, `difference_pass`) |
| `Widths` | columns R and N of I-c | c ≤ R in the four rows (`pairCells_le`), and a+5 is reached; the lists of reserved steps have N and N+1 members (`length_reservedFunded`, `length_reservedNegative`); t, the widths and the cells formed are below 2^p (`fields_fit`) |
| `ByZero` | the three answers to y = 0 | no pair can satisfy the promise (`no_pair_by_zero`). (a) pair (0,x): the identity holds, 0 ≤ r fails for x = −1 (`zeroPair_nonneg_fails`), and r < \|y\| fails for x ≥ 0. (b) `undefined`: a theorem without y ≠ 0, as a distinction of cases (`idivmod_right`, `idivmod_pair_iff`). (c) no value: nothing to prove, a remark in the file |
| `Operations` | `iadd`, `isub`, `imul`, `ineg`, `iabs`, `icompare` by cases of signs | each agrees with `Int` (`iadd_right`, …, `icompare_right`); widths at most m+1, m, a+b, a; where results are 0 they are the natural 0 (`zero_results`, `quotient_zero_iff`) |

## What is not proved

- **Steps and model are two texts.** The list of reserved steps in `Widths` and the sweeps in `Schedule` are not derived from each other. That a sweep does one step for each place is by construction, not a theorem. Skipped steps and ones(Q) are not counted.
- The step for place K stands between load and rounds in the list of steps; in `Schedule` its digit is part of the list of Q+1.
- The two passes are not run one after the other: the second is modelled as the digits of the full lists, cut to the noted widths. A cursor, the state of a field and the cell buffer of the machine are not modelled.
- `fields_fit` covers the fields that the page adds or enlarges. That T = B+10p, 4p, 8p, 2p are enough fields is not proved.
- No theorem for the multiplication schedule (only xy and its width), for w = α+R+T+γ, for the sets S of I-c, for the ranges of digits read, for wrong kinds, records, names, or start documents.
- `Number` is not yet part of `LoomE3.Value`, so no run of the language has integers.

## Which text of the page

The second text, at the digest in `results/SHA256SUMS.txt`. The answers, rows of division and c of its examples (I-i) are checked by Lean in `Operations`; the prices are not.
One remark (INFERENCE): "one more if all digits of Q are 1" means Q at its own width. It is not the condition t = K: for Q = 1 with K = 2 the width grows, and place K isn't used. From the noted fields the width of Q+1 is max(noted width of Q, t+1).

## Build from a clone

Needed: `elan`, which fetches Lean 4.34.0, or that Lean on the path. The edition's folder stays as it is; work in a copy with a short path. In the root of the clone:

Linux, macOS:
~~~
cp -r reference/lean/E3 /tmp/E3
cp -r cloud-deliveries/2026-12-23-integers/lean/. /tmp/E3/
cd /tmp/E3
~~~
Windows (PowerShell):
~~~
Copy-Item -Recurse reference\lean\E3 C:\w\E3
Copy-Item -Recurse -Force cloud-deliveries\2026-12-23-integers\lean\* C:\w\E3
cd C:\w\E3
~~~
(`C:\w` must exist and `C:\w\E3` must not.) In the copy this README replaces that of edition 3; no other file is replaced. Then, on each system:
~~~
lake -f lakefile-integers.toml build
lake -f lakefile-integers.toml env lean checks/IntegersAudit.lean
python3 -B checks/integers_faults.py
~~~
The first builds the proofs, in about 12 seconds from nothing. The second prints the axioms and fails on `sorry`, `native_decide` or an added axiom. The third takes under a minute: it plants six faults in copies, and each must break the proof named beside it. Where `python3` is unknown, write `py`.

## Results

In `results/`: `build.txt`, `axioms.txt`, `faults.txt`, `kernel.txt`, and `SHA256SUMS.txt` with the digests of these files and of the inputs. The axioms are `propext`, `Quot.sound` and `Classical.choice` at most, which are Lean's own. The number of theorems in `axioms.txt` includes those that Lean generates.

A proof that breaks shows that it depends on the changed place, not yet that the changed statement is false. For three faults falsity is shown too: `no_correction_wrong` for the dropped step to Q+1, `zeroPair_nonneg_fails` for r ≥ 0 at y = 0, and the example −28 by 9 for R = a+4.
