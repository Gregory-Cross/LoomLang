# The proofs of A and B

SOURCE, unless marked. Base: `proofs-joined` as its INSTALL.md says, `e3/` and `e4/`; its tree of `reference/lean` came out as recorded there (`a1abaf74`). Lean 4.34.0.

**Both build on that base, unchanged.** From an empty folder, one Lean thread. A's modules came in a second pass, because I had first declared their folder wrongly; that was my slip. Axioms: only `propext`, `Classical.choice`, `Quot.sound`. `leanchecker` over the 24 modules of A and B: passed. The programs of the theorems are those of the delivered files, compared whole.

**Why B's folder doesn't pass its old check: the base, not the proof.** Its folder comes from an earlier delivery (dot/0585), whose module `Shelf4/Compat/Adapters.lean` calls `ShelfPell.main_bad`, a lemma of edition 3's proofs on program 10. The shorter series that B was put on (`three-proofs-read`, way A) had left that lemma out. The joined series has it again (`e3/03`) and no longer has the module. None of B's own files names either.

## What the statements say

**A: what I asked for, all three parts.** For every N, allowance and schedule, a run that returns something returns the number of primes strictly below N. For every N there is such a run. Anything that isn't a number gives `truth.0(⟨⟩)`; this last part is stated for the value of the program, not for runs, but follows in one line. *Prime* is the usual word, in a copy of the definition of program 08. It isn't empty and not true of everything. Trial division: the same first two parts.

**B: right, one direction.** For every input, allowance and schedule: if a run returns 1, the input has the shape, the certificate is right clause by clause, and no flow of whole numbers on the same edges has a greater value. The zero flow is a flow, so *largest* is not over nothing. Two examples with a yes are proved, so the theorem isn't about nothing. Missing: **that a right certificate gets the yes.** And flows with fractions are covered by the mathematics (INFERENCE), not by the theorem.

## Five changes each, all proofs still building

`tools/plant_delivered.py`; the pins are in `pins/`. A brings no check but the comparison of its file. B brings `Audit.lean`.

| | Change | Proofs | Delivered check | My pins |
|---|---|---|---|---|
| A | the theorem speaks only of N below 2^20 | builds | no check delivered but the comparison of the file: NOT noticed | noticed: Application type mismatch: The argument |
| A | the theorem speaks only of runs without a schedule | builds | no check delivered but the comparison of the file: NOT noticed | noticed: Application type mismatch: The argument |
| A | nothing promises a run any more | builds | no check delivered but the comparison of the file: NOT noticed | noticed: Type mismatch |
| A | the count of primes is defined as what the program answers | builds | no check delivered but the comparison of the file: NOT noticed | noticed: Type mismatch |
| A | the file has another program: it strikes from p·p on | builds | no check delivered but the comparison of the file: notices | noticed: count-A is another program than that of the theorems |
| B | largest means only: a flow | builds | NOT noticed | noticed: Type mismatch |
| B | the rival has to be the same flow | builds | NOT noticed | noticed: Type mismatch |
| B | a right certificate is any | builds | NOT noticed | noticed: Type mismatch |
| B | a flow needn't keep to the capacities, in the claim on the certificate and in the word largest | builds | NOT noticed | noticed: Type mismatch |
| B | the theorem asks for an allowance | builds | noticed | noticed: Type mismatch |

So 2 of 10 are noticed by what was delivered, 10 of 10 by the pins. B's audit repeats the theorem in B's own words, and nothing says what the words mean.

## The proof of program 18 (mine)

`patches/proofs-18.patch`, 738 lines less one lemma, in `reference/lean/E4-shelf/Shelf4/Count`. From A: rows of marks and the counting of digits (`Mask.lean`, `Fields.lean`), the best part of A, nearly unchanged. New: `Sieve.lean`, `Proved.lean`. The program is read from the shelf's own file. The audit says once more, in plain words, what is proved: the answer is the length of a list without repetition that holds exactly the q < n with 2 ≤ q and no divisor but 1 and q.

Five faults are added to the folder's check, all noticed (`results/faults18.txt`). Two of them keep every proof intact: the theorem only for runs without a schedule, and "the primes below n" defined as what the program answers.
