# A question, a witness, and a checked answer

Can 45 be written as the difference of two integer squares? Try 7²−2²=49−4=45. The witness is the pair (7,2); it is easier to check than to search for. Which nonnegative integers have such a witness? A square is 0 or 1 modulo 4, so a difference of squares cannot be 2 modulo 4. Odd numbers have the witness (k+1,k) for n=2k+1; positive multiples of 4 have (k+1,k−1) for n=4k, and zero has (0,0). These are familiar mathematical facts, not a discovery by Loom.

**Write the checker.** I considered Pythagorean triples and nontrivial idempotents modulo m, then chose the difference of squares: just compare two naturally nonnegative expressions. Writing a−b directly would invite confusion about Loom's truncated subtraction. Here is all the computation, in the usual mathematical shorthand:

    check(x) =
      if length(x)=3 then
        compare(get(x,1)*get(x,1), get(x,0)+get(x,2)*get(x,2))
      else none

The actual E4 program document uses separate sites for the repeated reads and the case_of branch. get counts from zero. order.1 means yes, order.0 or order.2 means no to this particular witness, and option.0(empty) means malformed input. Wrong-kind arithmetic produces none. A cut for want of allowance is **not** an answer. A no for (6,2) does not rule out (7,2). Supply the file starts/yes.json to the exact E4 reference evaluator, not to a different edition. That document, not the shorthand, is the checked graph.

**The actual proof.** I first guessed that one catch-all list pattern and simp_all would establish a three-element tuple. Lean objected: the missing length premise was not a constructor equality. Writing a little lemma to recover the three named fields from length=3 solved it. The proof that every permitted residue has a witness had another false turn: omega treats two syntactically different square terms as unrelated. Naming k first, reusing the explicit square-expansion identity and rewriting the linear equality worked.

The statement about runs, not just arithmetic, is this:

    actual_yes(x) :
      (there exists schedule, paired grant and actual logical run
       returning order.1(empty)) iff
      x = [natural n,natural a,natural b] and a²=n+b².

There is the corresponding actual_no iff the exact triple has unequal quantities; the general answer_run says what every returning run returns for every raw model Value (also malformed kinds). whole proves exact paid work/construction and adequate-grant completion for every ordinary unmarked run. The proof existence_in_program(n) combines this with the elementary theorem: a yes-bearing witness exists iff n modulo 4 is not 2. That does not say an arbitrary interrupted run finishes. Lean4.34 checked these statements for the actual resolved graph, with only the standard permitted axioms.

**Price and run.** Count entry, arity guard, field reads, two multiplication quotes, one addition quote, final comparison quote. For [45,7,2] the exact price is (294,21); [45,6,2] costs the same but returns order.0. An adequate grant of (294,21) suffices logically; the actual run used a large grant. All nine full price examples were also checked in Lean. The independently calculated endpoints and totals matched 20 actual ordinary/linked-exact Linux offers (ten starts, including an inadequate grant). The first build attempt failed because the output folder was inside the source tree; a sibling folder worked. The experiment does not certify a machine-code compiler, a host memory/time guarantee, or any new mathematical theorem.

The real timestamped diary includes the failed proof logs, the fresh Linux build, the second draft certificate about idempotent residues (only program and statement, not run or proved), and the limitations of my clock. A reusable lesson: separate checking the witness, proving the returned-answer statement for the real graph, and proving its price. None of those steps substitutes for the other.
