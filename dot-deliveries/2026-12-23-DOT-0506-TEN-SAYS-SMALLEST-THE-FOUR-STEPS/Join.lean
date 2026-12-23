import LoopBridge
import Entry
open LoomE3 Shelf10 Pell495 Pell501 Entry506
namespace Join506

/-- The main-entry premise of 0501 is discharged for all well-formed natural-mode-zero inputs
with strict floor bounds and checked nonempty rows. -/
theorem entryFromChecks (d a0 x y : Nat) (rs : List Pell501.Row)
    (h : floorBound d a0) (hc : checkedRows d a0 (Pell495.start a0) rs) :
    ∃ p, Passes shelf [inputV d a0 x y rs] mainRoot (env d a0 x y rs 0) loopRoot p := by
  have ha0 : 0<a0 := by
    by_cases hz : a0=0
    · simp [floorBound,hz] at h; omega
    · omega
  have hlen : 0<rs.length := (checkedFinal d a0 0 rs h hc).1
  obtain ⟨p,hp⟩ := positiveEntry d x y a0 (rs.map pv) ha0 h.1 h.2 (by simpa using hlen)
  refine ⟨p,?_⟩
  have hm : mainRoot=Proof506.root mainDef := rfl
  have hl : loopRoot=Proof506.root loopDef := rfl
  rw [hm,hl]
  simpa [inputV,periodV,env,state,Pell495.start,before,List.length_map] using hp

/-- Residual inversion and joined turn/last premises are kept as hypotheses, not axioms. -/
theorem smallestConditional (d a0 x y : Nat) (rs : List Pell501.Row) (actualPrice : Pair)
    (observed : Returns shelf (inputV d a0 x y rs) (.case ⟨"pell",3⟩ 0 .empty) actualPrice)
    (inversion : Returns shelf (inputV d a0 x y rs) (.case ⟨"pell",3⟩ 0 .empty) actualPrice →
      floorBound d a0 ∧ checkedRows d a0 (Pell495.start a0) rs)
    (turn : ∀ j, j+1<rs.length → ∃ p, Passes shelf (env d a0 x y rs j) loopRoot (env d a0 x y rs (j+1)) loopRoot p)
    (last : ∀ j, j+1=rs.length → ∃ p, Computes shelf (env d a0 x y rs j) loopRoot (positiveReturn d a0 x y rs) p) :
    0<x ∧ 0<y ∧ x*x=d*y*y+1 ∧
      ∀ X Y : Nat, 0<Y → X*X=d*Y*Y+1 → y≤Y ∧ x≤X := by
  obtain ⟨h,hc⟩ := inversion observed
  obtain ⟨pe,he⟩ := entryFromChecks d a0 x y rs h hc
  have hlen : 0<rs.length := (checkedFinal d a0 0 rs h hc).1
  let n := rs.length-1
  have hn : n+1=rs.length := by omega
  have turn' : ∀ j, j<n → ∃ p, Passes shelf (env d a0 x y rs j) loopRoot (env d a0 x y rs (j+1)) loopRoot p :=
    fun j hj => turn j (by omega)
  classical
  let cost : Nat → Pair := fun j => if hj : j<n then Classical.choose (turn' j hj) else ⟨0,0⟩
  have ht (j : Nat) (hj : j<n) : Passes shelf (env d a0 x y rs j) loopRoot (env d a0 x y rs (j+1)) loopRoot (cost j) := by
    simp only [cost,dif_pos hj]
    exact Classical.choose_spec (turn' j hj)
  obtain ⟨pl,hl⟩ := last n hn
  exact joinedSmallest d a0 x y rs n hn h hc pe pl cost actualPrice he ht hl observed

#print axioms entryFromChecks
#print axioms smallestConditional
end Join506
