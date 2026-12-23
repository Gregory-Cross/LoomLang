# Two small programs, proved right for every input

For a reader who knows mathematics and has never seen Loom.

## The setting
Loom is a small language for exact computations whose record can be checked. Its values are natural numbers, tuples, and marked values such as `none`. A program is a finite list of definitions that may call each other and themselves.

Every step that counts has a **price**, a pair of naturals (work, construction). Work is roughly the number of digits looked at; construction is the number of digits or places written down. The prices stand in a table: for instance, to add x and y with a and b binary digits costs a + b + 3(max(a,b) + 1) + 4·bits(2(a+b+2)) units of work and as much construction as the sum has digits. Here bits(n) is the number of binary digits of n, and bits(0) = 1.

A run gets a **grant** k = (W, C). Each step is paid whole from it. If a step can't be paid, the run is **cut** there: it ends without an answer and says which of the two was short. Grants are compared in both components: k covers p if W ≥ p.W and C ≥ p.C.

## The form of the theorems
"P returns v on x at the price p" means here:
> For every grant k there is exactly one outcome. If k covers p, the outcome is the value v, exactly p was paid, and k − p is left. If not, the run is cut, and it names a kind in which k is smaller than p.

So the program ends for every grant; no grant gives a wrong answer; and p is the least grant that is enough. In particular one unit less, in either kind, and the run is cut for want of that kind.

## Program 1: the remainder by two
    parity(n) = if n < 1 then 0, if n = 1 then 1, else parity(n − 2)

**Theorem.** For every natural n, parity returns n mod 2 at a price F(n). With m = ⌊n/2⌋:
- construction of F(n): m·bits(m) + 3m + 3 − 2^bits(m) for n ≥ 2, and 2 for n = 0, 1;
- work of F(n): 28 + Σ_{j=1..m} (5a + 14 + 4·bits(2a+6) + 4·bits(2a+8)), where a = bits(j) + 1.

For example F(0) = F(1) = (28, 2), F(2) = (84, 5), F(513) = (24102, 2563). On an input that is not a number the program returns `none` at the price (6, 0).

*Idea of the proof.* Induction from n to n + 2. The remainder stays, since (n+2) mod 2 = n mod 2, and one round adds its price. The closed form for the construction uses bits(1) + … + bits(m) = (m+1)·bits(m) − 2^bits(m) + 1.

## Program 2: the sum of a tuple
    sum(t)      = go(t, 0, 0)
    go(t, i, s) = if i < length(t) then go(t, i + 1, s + t[i]) else s

**Theorem.** For every tuple of naturals, of any length m ≥ 0, sum returns the sum S of its fields, at an exact price given by a recursion along the tuple. With L = bits(m) and B = bits(S) this price is at most
- work: m·(23 + 10L + 5B + 4(bits(4L+4) + bits(2L+6) + bits(4B+4))) + 13 + 5L + 4·bits(4L+4);
- construction: m·(2L + B + 2) + L + 2.

So the cost grows like m·(log m + log S). If some field is not a number, the answer is `none`; if the input is no tuple, it is `none` at the price (11 + h, 0), where h is bits(n) for a number n and 1 for a marked value.

*Idea of the proof.* Induction on the fields still to come: before round i the third argument is the sum of the first i fields.

## How one can see that the theorems say something
Seven wrong versions were tried, such as one that takes 1 away instead of 2, one that reads one field too far, one that never moves on, and one whose answers are all right but which costs more. For each Lean proves that the theorem is false for it, by one small input.

## What was checked
Lean 4.34.0 has checked every proof, on the Lean definition of Loom's edition 3 as it stood, without a change to it. No step is left out, and the proofs rest on no more than the three axioms that Lean's own library uses: equivalent propositions are equal, quotients behave as they should, and the axiom of choice.

## What must be believed
1. **Lean's kernel**, the program that checks the proofs.
2. **That the definition is Loom.** The theorems speak of a definition of runs and prices written in Lean. That it says what the pages of the language say is no theorem. It rests on quotations beside each definition and on comparisons with the reference evaluator. For these two programs there were 456 more runs: 114 inputs, each with the exact price, one unit less of either kind, and a little more. Every step's price and every end agreed.
3. **That the program is the program.** The theorems speak of a tree of symbols. A reader within the same text turns the written program into this tree, and gave the same one for both; that reader isn't proved.

## What is not said
Nothing about time, memory or a compiled program: a unit of work is a unit of the table. Nothing about runs that the machine interrupts from outside. Nothing about other programs, except the general lemmas, which hold for all.

The Lean files are in `lean/Proved/`: `General`, `Parity`, `TupleSum`, and the wrong versions. `lean/check.py` repeats the check, and `lean/evaluate.py` the comparison.
