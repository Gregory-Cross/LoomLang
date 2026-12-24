import OtherTariffs581
import Size
namespace LoomE4.Cost581.Numeric
set_option maxHeartbeats 2000000
set_option maxRecDepth 30000
theorem width_pos (v:Value) : 1≤width v := by
  cases v with
  | nat n => rw [width]; exact bits_pos n
  | tuple vs => rw [width]; exact Nat.le_trans (bits_pos _) (Nat.le_max_left ..)
  | case c j v => rw [width]; exact width_pos v
termination_by sizeOf v
decreasing_by simp_wf;omega
theorem header_width (v:Value) : v.h≤width v := by
  cases v with
  | nat n => rw [width]; exact Nat.le_refl _
  | tuple vs => exact width_pos (.tuple vs)
  | case c j v => exact width_pos (.case c j v)
theorem empty_width : width Value.empty=1 := by simp [Value.empty,width,widths,bits]
theorem none_width : width Value.none=1 := by simp [Value.none,width,empty_width]
theorem cmp_width_quote (D:Nat) (a b:Value) (hD:3≤D) (ha:width a≤D) (hb:width b≤D) :
    (primEvent .compare a b).1.price≤(tariffs D).compare :=
  compare_any_bound D a b hD (Nat.le_trans (header_width a) ha) (Nat.le_trans (header_width b) hb)
theorem cmp_width_result (D:Nat) (a b:Value) (hD:3≤D) :
    width (primEvent .compare a b).2≤D := by
  cases a <;> cases b
  case nat.nat a b =>
    change width (.case order _ .empty)≤D
    rw [width,empty_width]; omega
  all_goals change width Value.none≤D; rw [none_width]; omega
theorem length_width_quote (D:Nat) (v:Value) (hD:3≤D) (hv:width v≤D) :
    (lengthEvent v).1.price≤(tariffs D).length := by
  apply length_bound D v hD (Nat.le_trans (header_width v) hv)
  intro vs h; subst v; exact Nat.le_trans (width_arity vs) hv
theorem length_width_result (D:Nat) (v:Value) (hD:3≤D) (hv:width v≤D) :
    width (lengthEvent v).2≤D := by
  cases v with
  | nat n => change width Value.none≤D; rw [none_width];omega
  | tuple vs => change width (.nat vs.length)≤D;rw [width]; exact Nat.le_trans (width_arity vs) hv
  | case c j v => change width Value.none≤D;rw [none_width];omega
theorem get_width_quote (D:Nat) (vs:List Value) (i:Value) (hD:3≤D) (hi:width i≤D) :
    (getEvent (.tuple vs) i).1.price≤(tariffs D).get :=
  get_tuple_bound D vs i hD (Nat.le_trans (header_width i) hi)
theorem get_width_result (D:Nat) (vs:List Value) (i:Value) (hD:3≤D) (hv:width (.tuple vs)≤D) :
    width (getEvent (.tuple vs) i).2≤D := by
  cases i with
  | nat n =>
    cases hh:vs[n]? with
    | none => simp [getEvent,hh,none_width];omega
    | some w =>
      simp [getEvent,hh]
      apply Nat.le_trans _ hv
      exact width_mem (List.mem_of_getElem? hh)
  | tuple ts => change width Value.none≤D;rw [none_width];omega
  | case c j v => change width Value.none≤D;rw [none_width];omega
theorem mul_component (d:Nat) : M d=(components d).mul := by rfl
theorem mmul_component (d:Nat) : MM d=(components d).mmul := by rfl
theorem pow_component (d:Nat) : P d=(components d).pow := by
  apply Pair.ext' <;> simp [P,powBudget,powTurn,powEnd,MM,R,scale,components,tariffs,times,Tcmp,Tband,Tshr,Tmul,Tdiv,Nat.add_comm,Nat.add_left_comm,Nat.add_assoc] <;> omega
theorem prod_component (d:Nat) : Q d=(components d).prod := by
  have hm:=Nat.le_max_left (Tcmp d).W (3*d+4+4*bits (2*(3*d+2)))
  have h1: (Tcmp d).W≤(Tcmp2 d).W := hm
  have he: (Tcmp d).W + (Tcmp d).W + ((Tcmp2 d).W-(Tcmp d).W)=(Tcmp d).W+(Tcmp2 d).W := by omega
  apply Pair.ext'
  · change (prodBudget d d).W = (components d).prod.W
    simp only [prodBudget,prodTurn,prodEnd,R,scale,M,Pair.add_W,components,tariffs,times]
    have h2: 2*(4*d+4+4*bits (2*(2*d+2)))+
      (max (4*d+4+4*bits (2*(2*d+2))) (3*d+4+4*bits (2*(3*d+2)))-(4*d+4+4*bits (2*(2*d+2)))) =
      (4*d+4+4*bits (2*(2*d+2)))+max (4*d+4+4*bits (2*(2*d+2))) (3*d+4+4*bits (2*(3*d+2))) := by omega
    simp [Tcmp,Tcmp2,Tsub,Tmul,Pair.add_W] at *
    congr 1
    · congr 1; omega
  · simp [Q,prodBudget,prodTurn,prodEnd,R,M,scale,components,tariffs,times,Tcmp,Tcmp2,Tsub,Tmul,Nat.add_comm,Nat.add_assoc]
#print axioms cmp_width_quote
#print axioms length_width_quote
#print axioms get_width_quote
end LoomE4.Cost581.Numeric
