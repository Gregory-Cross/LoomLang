1. Lean is a program that checks proofs step by step. It has checked five theorems, each about one small Loom program and all of its inputs, infinitely many.
2. The five programs: the remainder of n by two; the sum of a tuple of numbers of any length; 0 + 1 + … + n; the greatest common divisor of two numbers; the first place of a number in a list.
3. Each theorem says: Loom accepts the program and the input. If the allowance covers a certain price, in work and in construction, the program ends with the right answer, pays exactly this price, and the rest is left.
4. And if the allowance is smaller, in one kind or both, the run is refused and names a kind that was short. It never gives a wrong answer and never runs on for ever.
5. The price is known for each input before the run: a formula for the remainder, a recursion for the others, and for the tuple also a simple upper bound.
6. The theorems can fail: for programs with a wrong answer, with a right answer at a wrong price, with a loop, or refused by Loom, Lean has proved that they don't have the property.
7. Not proved: that the Lean text describes Loom rightly. For this there are quotations from Loom's pages, and runs of these five programs on the reference evaluator, where every answer and price agreed.
8. Not covered: runs that the host stops from outside, the written record of a run, and limits of real machines such as memory, time and depth.
9. Not covered: inputs of another form, such as a tuple given to the remainder. For two programs there are separate theorems on these, but Loom refuses some such inputs before the start.
10. One has to believe Lean's kernel and the three usual axioms of Lean: equivalent statements are equal, quotients behave as they should, and the axiom of choice.
