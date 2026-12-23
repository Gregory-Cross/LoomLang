import LoomE3.Programs.Parity
/-
Wrong versions of the parity program. For each the statement `Parity.correct`, read for that program, is false, and
so is `Parity.solves`. One input refutes it; the runs are computed by the kernel. The fourth has every answer right and
is refuted by its price alone.
-/
namespace LoomE3.ParityWrong
open Parity

/-- `Parity.correct` as a statement about any program. -/
def Correct (P : Program) : Prop := ∀ n : Nat,
  Price P none (.nat n) (fullPrice n) ∧
  ∀ k o, Runs P none (.nat n) k o → fullPrice n ≤ k →
    o.result = .returned (.nat (n % 2)) ∧ total o.trace = fullPrice n

theorem right : Correct program := correct

/-- `Parity.solves` says at least as much, so a program that is not `Correct` doesn't satisfy it either. -/
theorem correct_of_solves {P : Program} (h : Solves P .nat (fun n => .nat (n % 2)) fullPrice) : Correct P := fun n =>
  ⟨(h.2 n).2.price, fun k o ho hk => by
    obtain ⟨o', _, hu, h₁, _⟩ := (h.2 n).2 k
    obtain rfl := hu o ho
    exact ⟨(h₁ hk).1, (h₁ hk).2.1⟩⟩

/-- A program with the shape of parity: the value for one, and what is done otherwise. -/
def variant (one : Nat) (els : Expr) : Program :=
  ⟨[], [⟨"parity", 1, .plain (.caseOf (at_ "test")
    (.prim (at_ "cmp") .compare (.loc (at_ "n1") 0) (.lit (at_ "one") (.nat 1)))
    order [(0, .lit (at_ "zero") (.nat 0)), (1, .lit (at_ "oneBase") (.nat one))] (some els))⟩], 0⟩

theorem variant_right : variant 1 branch = program := rfl

/-- An odd number ends in 0. -/
def wrongBase : Program := variant 0 branch
/-- One is taken away, not two. -/
def wrongStep : Program := variant 1 (.call (at_ "rec") 0 [.prim (at_ "sub") .sub
    (.loc (at_ "n2") 0) (.lit (at_ "two") (.nat 1))])
/-- The number itself instead of the call. -/
def wrongReturn : Program := variant 1 (.loc (at_ "rec") 0)
/-- One is taken away twice: the answers are right, the price is not. -/
def dear : Program := variant 1 (.call (at_ "rec") 0 [.prim (at_ "sub") .sub
    (.prim (at_ "sub1") .sub (.loc (at_ "n2") 0) (.lit (at_ "two") (.nat 1))) (.lit (at_ "two1") (.nat 1))])

-- all four pass the check of the text, so it doesn't tell them from the right one
example : [wrongBase, wrongStep, wrongReturn, dear].map Program.admitted = [true, true, true, true] := by decide

/-- On 1 it returns 0, at the right price (28,2). -/
theorem wrongBase_run : Returns wrongBase (.nat 1) (.nat 0) ⟨28, 2⟩ :=
  returns_of_computed (n := 40) (k := ⟨1000, 100⟩) rfl
/-- On 2 it returns 1, at (83,5) instead of (84,5). -/
theorem wrongStep_run : Returns wrongStep (.nat 2) (.nat 1) ⟨83, 5⟩ :=
  returns_of_computed (n := 40) (k := ⟨1000, 100⟩) rfl
/-- On 2 it returns 2, at (27,2) instead of (84,5). -/
theorem wrongReturn_run : Returns wrongReturn (.nat 2) (.nat 2) ⟨27, 2⟩ :=
  returns_of_computed (n := 40) (k := ⟨1000, 100⟩) rfl
/-- On 2 it returns 0, which is right, at (107,6) instead of (84,5). -/
theorem dear_run : Returns dear (.nat 2) (.nat 0) ⟨107, 6⟩ :=
  returns_of_computed (n := 60) (k := ⟨1000, 100⟩) rfl

theorem wrongBase_fails : ¬ Correct wrongBase := fun h => by
  have := (returns_of_price (h 1)).unique wrongBase_run
  exact absurd (congrArg (fun | Value.nat n => n | _ => 7) this.1) (by decide)
theorem wrongStep_fails : ¬ Correct wrongStep := fun h => by
  have := (returns_of_price (h 2)).unique wrongStep_run
  exact absurd (congrArg (fun | Value.nat n => n | _ => 7) this.1) (by decide)
theorem wrongReturn_fails : ¬ Correct wrongReturn := fun h => by
  have := (returns_of_price (h 2)).unique wrongReturn_run
  exact absurd (congrArg (fun | Value.nat n => n | _ => 7) this.1) (by decide)
theorem dear_fails : ¬ Correct dear := fun h => by
  have := (returns_of_price (h 2)).unique dear_run
  exact absurd this.2 (by decide)

end LoomE3.ParityWrong
