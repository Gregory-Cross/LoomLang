import Shelf.Poly.ActualFactor
import Shelf.Poly.Degrees
namespace LoomE3.Poly12
open Generated
set_option linter.unusedSimpArgs false
set_option maxHeartbeats 4000000

/-- Tests nonzero remainder for each possible monic completion. The low-order prefix
is extended by prepending, exactly as in the program, so no permutation assumption. -/
def enumN (p : Nat) (f : List Nat) : Nat → List Nat → Bool
  | 0,d => !(remN p d f).all (·==0)
  | m+1,d => (List.range p).all fun i=>enumN p f m (i::d)

def digitsN (p : Nat) (f : List Nat) (m : Nat) (d : List Nat) (i : Nat) : Bool :=
  (List.range' i (p-i)).all fun a=>enumN p f m (a::d)

theorem digitsEnd (p : Nat) (f : List Nat) (m : Nat) (d : List Nat) :
    digitsN p f m d p=true := by simp [digitsN]

theorem digitsStep (p : Nat) (f : List Nat) (m : Nat) (d : List Nat) (i : Nat) (hi : i<p) :
    digitsN p f m d i = (enumN p f m (i::d) && digitsN p f m d (i+1)) := by
  unfold digitsN
  have h : p-i = (p-(i+1))+1 := by omega
  rw [h,List.range'_succ]
  rfl

theorem digitsZero (p : Nat) (f : List Nat) (m : Nat) (d : List Nat) :
    digitsN p f m d 0 = enumN p f (m+1) d := by
  simp [digitsN,enumN,List.range_eq_range']

theorem enumVal (p : Nat) (hp : 0<p) (f : List Nat) (hf : PolyMath.Reduced p f)
    (m : Nat) (d : List Nat) (hpos : 0<m+d.length) :
    program.value 37 [nl f,.nat p,.nat (m+d.length),.nat d.length,nl d] =
      some (natBool (enumN p f m d)) := by
  induction m generalizing d with
  | zero =>
    have hd : d≠[] := by intro h; simp [h] at hpos
    rw [f_enum_value,body_f_enum];read
    simp [cmp_nat,remVal p hp d f hd hf,nzNat,enumN,natBool]
    classical
    by_cases h : ∀ x ∈ remN p d f,x=0
    · have hn : ¬ ∃ x, x∈remN p d f ∧ x≠0 := by rintro ⟨x,hx,hne⟩; exact hne (h x hx)
      simp [h,hn]
    · have he : ∃ x, x∈remN p d f ∧ x≠0 := by
        obtain ⟨x,hx⟩ := Classical.not_forall.mp h
        by_cases hm : x∈remN p d f
        · exact ⟨x,hm,fun hz=>hx (fun _=>hz)⟩
        · exact False.elim (hx (fun hmem=>False.elim (hm hmem)))
      simp [h,he]
  | succ m ih =>
    let k := m+1+d.length
    have digits (i : Nat) (hi : i≤p) :
        program.value 38 [nl f,.nat p,.nat k,.nat d.length,nl d,.nat i] =
          some (natBool (digitsN p f m d i)) := by
      induction h : p-i generalizing i with
      | zero =>
        have he : i=p := by omega
        subst i
        rw [f_digits_value,body_f_digits];read
        simp [cmp_nat,digitsEnd,natBool]
      | succ r hr =>
        have hlt : i<p := by omega
        have hs : 0<m+(i::d).length := by simp; omega
        have he := ih (i::d) hs
        have hk : m+(i::d).length=k := by simp [k] <;> omega
        have hn : (i::d).length=d.length+1 := rfl
        rw [hk,hn] at he
        change program.value 37 [nl f,.nat p,.nat k,.nat (d.length+1),.tuple [.nat i,nl d]] = _ at he
        have hstep := hr (i+1) (by omega) (by omega)
        rw [f_digits_value,body_f_digits];read
        simp only [cmp_nat,add_nat,he,Option.bind_some,natBool]
        rw [digitsStep p f m d i hlt]
        simp [hlt,natBool,hstep,cmp_nat]
        cases h' : enumN p f m (i::d) <;> simp [h',natBool,cmp_nat,hstep]
    have hlt : d.length<k := by simp [k] <;> omega
    rw [f_enum_value,body_f_enum];read
    simp [k,cmp_nat,show d.length<m+1+d.length by omega, digits 0 (Nat.zero_le p),digitsZero]

/-- Export the inner enumerator equation too, for all bounded start digits. -/
theorem digitsVal (p : Nat) (hp : 0<p) (f : List Nat) (hf : PolyMath.Reduced p f)
    (m : Nat) (d : List Nat) (i : Nat) (hi : i≤p) :
    program.value 38 [nl f,.nat p,.nat (m+1+d.length),.nat d.length,nl d,.nat i] =
      some (natBool (digitsN p f m d i)) := by
  induction h : p-i generalizing i with
  | zero =>
    have he : i=p := by omega
    subst i
    rw [f_digits_value,body_f_digits];read
    simp [cmp_nat,digitsEnd,natBool]
  | succ r hr =>
    have hlt : i<p := by omega
    have hs : 0<m+(i::d).length := by simp; omega
    have he := enumVal p hp f hf m (i::d) hs
    have hk : m+(i::d).length=m+1+d.length := by simp; omega
    have hn : (i::d).length=d.length+1 := rfl
    rw [hk,hn] at he
    change program.value 37 [nl f,.nat p,.nat (m+1+d.length),.nat (d.length+1),.tuple [.nat i,nl d]] = _ at he
    have hstep := hr (i+1) (by omega) (by omega)
    rw [f_digits_value,body_f_digits];read
    simp only [cmp_nat,add_nat,he,Option.bind_some,natBool]
    rw [digitsStep p f m d i hlt]
    simp [hlt,natBool,hstep,cmp_nat]
    cases h' : enumN p f m (i::d) <;> simp [h',natBool,cmp_nat,hstep]

/-- Every admissible residue vector is represented: the relation keeps all completions
by repeatedly prepending a digit. -/
inductive Completion (p : Nat) : Nat → List Nat → List Nat → Prop where
  | base {d} : Completion p 0 d d
  | step {m d e i} : i<p → Completion p m (i::d) e → Completion p (m+1) d e

theorem enum_iff (p : Nat) (f : List Nat) (m : Nat) (d : List Nat) :
    enumN p f m d=true ↔ ∀ e, Completion p m d e → ¬ ∀ x ∈ remN p e f,x=0 := by
  induction m generalizing d with
  | zero =>
    simp [enumN]
    constructor
    · intro h e he; cases he; exact h
    · intro h; exact h d .base
  | succ m ih =>
    simp only [enumN,List.all_eq_true,List.mem_range,ih]
    constructor
    · intro h e he
      cases he with
      | step hlt hc => exact h _ hlt _ hc
    · intro h i hi e hc
      exact h e (.step hi hc)

theorem completion_reverse (p : Nat) (as d : List Nat) (h : PolyMath.Reduced p as) :
    Completion p as.length d (as.reverse++d) := by
  induction as generalizing d with
  | nil => exact .base
  | cons a as ih =>
    have ha := h a (by simp)
    have hs : PolyMath.Reduced p as := fun x hx=>h x (by simp [hx])
    simpa [List.reverse_cons,List.append_assoc] using (Completion.step ha (ih (a::d) hs))

theorem completion_append (p : Nat) (as d : List Nat) (h : PolyMath.Reduced p as) :
    Completion p as.length d (as++d) := by
  have hr : PolyMath.Reduced p as.reverse := fun x hx=>h x (List.mem_reverse.mp hx)
  simpa using completion_reverse p as.reverse d hr

#print axioms enumVal
#print axioms digitsVal
#print axioms enum_iff
#print axioms completion_append
end LoomE3.Poly12
