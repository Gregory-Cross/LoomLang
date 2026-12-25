import Shelf4.Pell.Prices
/-
Program 10 gives the yes to the least solution with the right rows, and the edition lets it in.
-/
namespace LoomE4.ShelfPell
open LoomE3.Pell LoomE3.Pell501
set_option maxRecDepth 100000
set_option maxHeartbeats 2000000
theorem strict_root_pos {d a0:Nat} (hf:floorBound d a0) : 0<a0 := by
  cases a0 with
  | zero => simp [floorBound] at hf; omega
  | succ _ => omega
theorem acceptsLeast (d a0 x y:Nat) (rs:List LoomE3.Pell501.Row)
    (hf:floorBound d a0) (hc:checkedRows d a0 (LoomE3.Pell.start a0) rs)
    (hy:0<y) (hs:x*x=d*y*y+1) (hl:∀ X Y:Nat, 0<Y → X*X=d*Y*Y+1 → y≤Y ∧ x≤X) :
    ∃ p, Returns program (inputV d a0 x y rs) yes p := by
  rcases ha:answer d a0 rs.length with ⟨X,Y⟩
  obtain ⟨_,hY,hsol,hmin⟩:=checkedAnswerSmallest d a0 X Y rs hf hc ha
  have h1:=hmin x y hy hs
  have h2:=hl X Y hY hsol
  obtain ⟨rfl,rfl⟩ : X=x ∧ Y=y := by omega
  exact acceptsAnswer d a0 X Y rs (strict_root_pos hf) hf hc ha
theorem admitted10 : program.admitted=true := by decide +kernel
theorem screened10 : program.screened=true := by decide +kernel
theorem entersPell (d a0 x y:Nat) (rs:List LoomE3.Pell501.Row) :
    program.enters none (inputV d a0 x y rs)=true := by
  have hr:Value.allOk program (rs.map pv)=true := by
    rw [Value.allOk_iff]
    intro v hv
    obtain ⟨r,_,rfl⟩:=List.mem_map.mp hv
    rcases r with ⟨m,z,a⟩
    rfl
  simp [Program.enters,admitted10,screened10,Program.scheduleOk,inputV,Value.ok,Value.allOk,hr]
end LoomE4.ShelfPell
