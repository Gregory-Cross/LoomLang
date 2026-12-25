# Paper-only example from shelf 03 (NOT RUN)
Source: bound reference/lean/E3-shelf/Shelf/First.lean namespace LoomE3.First03, upTo and upTo_succ. The statement is the recurrence for triangular numbers. This proposal extracts the exact mathematical theorem and its definition, not the entire source-level evaluator theorem; it cannot accept or refute the evaluator. The two modules independently declare the same namespace and definitions. The trust author owns Challenge and comparator configuration, not the solution author. Use reviewed core dependency only; never import the untrusted module into Challenge. This is a paper module/config example, **not an executable package or instruction to run unreviewed code**.

Challenge.lean (statement placeholder, intentional, not a proved theorem):

    import Lean
    namespace LoomE3.First03
    def upTo (n : Nat) : Nat := n * (n + 1) / 2
    theorem upTo_succ (n : Nat) :
      upTo (n + 1) = n + 1 + upTo n := by
      sorry
    end LoomE3.First03

Solution.lean (the original bound shelf proof, no placeholder):

    import Lean
    namespace LoomE3.First03
    def upTo (n : Nat) : Nat := n * (n + 1) / 2
    theorem upTo_succ (n : Nat) : upTo (n + 1) = n + 1 + upTo n := by
      rw [upTo, upTo, show (n + 1) * (n + 1 + 1) = n * (n + 1) + (n + 1) * 2 by rw [Nat.mul_comm n, ← Nat.mul_add], Nat.add_mul_div_right _ _ (by omega), Nat.add_comm]
    end LoomE3.First03

Proposed owner-controlled comparator configuration (4.37.1 help schema):

    {
      "challenge_module": "Challenge",
      "solution_module": "Solution",
      "theorem_names": ["LoomE3.First03.upTo_succ"],
      "permitted_axioms": ["propext", "Quot.sound", "Classical.choice"]
    }

The trusted challenge contains a placeholder proof per the documented challenge format; its statement and dependencies, not that placeholder, are the mathematical task. The *solution* must not use sorryAx or trust the challenge placeholder. The permission list deliberately omits sorryAx and native evaluation assumptions. Expected theorem is true by elementary arithmetic, but copied proof's elaboration under 4.37.1 is **NOT RUN**. The artifact is not a verified Lake package: a trusted manifest and configuration specifying the two separate module targets would still need owner-approved preparation; no new repository settings or executable package supplied here. Do not treat a passing mathematical recurrence as validation of source correspondence or the tariff proof.

Hand control n=3: upTo 4=4*5/2=10; 3+1+upTo 3=4+6=10. It is an exact arithmetic equality, not a run. The universal bound original theorem is stated without any condition on n beyond natural numbers.
