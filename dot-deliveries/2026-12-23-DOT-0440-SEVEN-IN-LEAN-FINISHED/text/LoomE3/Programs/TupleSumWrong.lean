import LoomE3.Programs.TupleSum
/-
Wrong versions of the sum of a tuple. For each the statement `TupleSum.correct`, read for that program, is false,
and one short tuple refutes it.
-/
namespace LoomE3.TupleSumWrong
open TupleSum

/-- `TupleSum.correct` as a statement about any program. -/
def Correct (P : Program) : Prop :=
  ∀ l : List Nat, Returns P (.tuple (l.map .nat)) (.nat l.sum) (fullPrice (l.map .nat))

theorem right : Correct program := correct

/-- A program with the shape of the sum: where it begins, how far a round goes on, and when there is a round. -/
def variant (first up : Nat) (arms : Expr → List (Nat × Expr)) : Program :=
  ⟨[], [⟨"sum", 1, .plain (.call ⟨"sum", "call"⟩ 1
      [.loc ⟨"sum", "t"⟩ 0, .lit ⟨"sum", "i0"⟩ (.nat first), .lit ⟨"sum", "s0"⟩ (.nat 0)])⟩,
    ⟨"go", 3, .plain (.caseOf (at_ "test")
      (.prim (at_ "cmp") .compare (.loc (at_ "i1") 1) (.len (at_ "len") (.loc (at_ "t1") 0))) order
      (arms (.call (at_ "rec") 1 [.loc (at_ "t3") 1,
        .prim (at_ "up") .add (.loc (at_ "i2") 2) (.lit (at_ "one") (.nat up)),
        .prim (at_ "add") .add (.loc (at_ "s1") 3) (.get (at_ "field") (.loc (at_ "t2") 1) (.loc (at_ "i3") 2))]))
      (some (.loc (at_ "s2") 2)))⟩], 0⟩

theorem variant_right : variant 0 1 (fun e => [(0, e)]) = program := rfl

/-- It begins with the second field. -/
def skipsFirst : Program := variant 1 1 (fun e => [(0, e)])
/-- It goes on when i equals the length, so one field too far. -/
def pastEnd : Program := variant 0 1 (fun e => [(0, e), (1, e)])
/-- It never raises i. -/
def noStep : Program := variant 0 0 (fun e => [(0, e)])

example : [skipsFirst, pastEnd, noStep].map Program.admitted = [true, true, true] := by decide

/-- On ⟨7⟩ it returns 0. -/
theorem skipsFirst_run : ∃ p, Returns skipsFirst (.tuple [.nat 7]) (.nat 0) p :=
  ⟨_, returns_of_computed (n := 100) (k := ⟨1000, 100⟩) rfl⟩
/-- On the empty tuple it returns none. -/
theorem pastEnd_run : ∃ p, Returns pastEnd (.tuple []) .none p :=
  ⟨_, returns_of_computed (n := 100) (k := ⟨1000, 100⟩) rfl⟩

theorem skipsFirst_fails : ¬ Correct skipsFirst := fun h => by
  obtain ⟨_, hr⟩ := skipsFirst_run
  exact absurd (congrArg (fun | Value.nat n => n | _ => 1) ((h [7]).unique hr).1) (by decide)
theorem pastEnd_fails : ¬ Correct pastEnd := fun h => by
  obtain ⟨_, hr⟩ := pastEnd_run
  exact absurd (congrArg (fun | Value.nat n => n | _ => 1) ((h []).unique hr).1) (by decide)
/-- On ⟨7⟩ it is still running when the claimed price, and much more, is spent. -/
theorem noStep_fails : ¬ Correct noStep := fun h =>
  not_returns_of_cut (n := 200) (k := ⟨300, 30⟩) (by constructor <;> decide) rfl (h [7])

end LoomE3.TupleSumWrong
