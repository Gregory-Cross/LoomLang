import Shelf.Poly.PolyConverse
import PrimeInverse
namespace PolyMath
/-- Canonical representative: reduce every coefficient and strip only high zeros. -/
def normal (p:Nat) : List Nat → List Nat
  | [] => []
  | a::as =>
    let t:=normal p as
    if a%p=0 ∧ t=[] then [] else (a%p)::t

theorem coeff_normal (p:Nat) (a:List Nat) (i:Nat) :
    coeff (normal p a) i=coeff a i%p := by
  induction a generalizing i with
  | nil => simp [normal,coeff]
  | cons a as ih =>
    rw [normal]
    split
    · rename_i h
      rcases h with ⟨ha,ht⟩
      cases i with
      | zero => simp [coeff,ha]
      | succ i => change coeff [] (i+1)=coeff as i%p
                  rw [←ih i,ht]; rfl
    · cases i <;> simp [coeff,ih]

theorem normal_congruent (p:Nat) (a:List Nat) : Congruent p a (normal p a) := by
  intro i
  rw [coeff_normal,Nat.mod_mod]

theorem normal_zero {p:Nat} (a:List Nat) (h:Congruent p a []) : normal p a=[] := by
  induction a with
  | nil => rfl
  | cons a as ih =>
    have hh : a%p=0 := h 0
    have ht : Congruent p as [] := fun i => h (i+1)
    simp [normal,hh,ih ht]

theorem normal_eq {p:Nat} {a b:List Nat} (h:Congruent p a b) : normal p a=normal p b := by
  induction a generalizing b with
  | nil => exact (normal_zero b (congruent_symm h)).symm
  | cons a as ih =>
    cases b with
    | nil => exact normal_zero (a::as) h
    | cons b bs =>
      have hh : a%p=b%p := h 0
      have ht : Congruent p as bs := fun i=>h (i+1)
      simp [normal,hh,ih ht]

theorem normal_reduced {p:Nat} (hp:0<p) (a:List Nat) : Reduced p (normal p a) := by
  induction a with
  | nil => simp [normal,Reduced]
  | cons a as ih =>
    rw [normal]
    split
    · simp [Reduced]
    · intro x hx
      rcases List.mem_cons.mp hx with rfl|hh
      · exact Nat.mod_lt _ hp
      · exact ih _ hh

theorem normal_length_le (p:Nat) (a:List Nat) : (normal p a).length≤a.length := by
  induction a with
  | nil => simp [normal]
  | cons a as ih =>
    rw [normal]
    split <;> simp [ih]

theorem normal_last_nonzero {p:Nat} (a:List Nat) (h:normal p a≠[]) :
    (normal p a).getLastD 0 ≠ 0 := by
  induction a with
  | nil => simp [normal] at h
  | cons a as ih =>
    rw [normal] at h ⊢
    split
    · rename_i hh
      simp [hh] at h
    · rename_i hnot
      cases ht:normal p as with
      | nil => simp [ht] at hnot; simpa [ht] using hnot
      | cons t ts => simpa [ht,List.getLastD] using ih (by simp [ht])

theorem normal_idem (p:Nat) (a:List Nat) : normal p (normal p a)=normal p a :=
  normal_eq (congruent_symm (normal_congruent p a))

theorem normal_fixed {p:Nat} (a:List Nat) (hr:Reduced p a)
    (hc:a=[] ∨ a.getLastD 0≠0) : normal p a=a := by
  induction a with
  | nil => rfl
  | cons a as ih =>
    have ha := hr a (by simp)
    have ht : Reduced p as := fun x hx=>hr x (by simp [hx])
    cases as with
    | nil =>
      have hn : a≠0 := by simpa using hc
      simp [normal,Nat.mod_eq_of_lt ha,hn]
    | cons b bs =>
      have hcc : (b::bs).getLastD 0≠0 := by simpa [List.getLastD] using hc
      rw [normal,ih ht (.inr hcc)]
      simp [Nat.mod_eq_of_lt ha]

theorem coeff_last (a:List Nat) (ha:a≠[]) : coeff a (a.length-1)=a.getLastD 0 := by
  induction a with
  | nil => contradiction
  | cons a as ih =>
    cases as with
    | nil => rfl
    | cons b bs =>
      have e : (a::b::bs : List Nat).length-1 = (b::bs : List Nat).length-1+1 := by simp
      rw [e]
      exact ih (by simp)

theorem last_map_mod {p:Nat} (a:List Nat) (k:Nat) (ha:a≠[]) :
    (a.map fun x=>(k*x)%p).getLastD 0 = (k*a.getLastD 0)%p := by
  induction a with
  | nil => contradiction
  | cons a as ih =>
    cases as with
    | nil => rfl
    | cons b bs => simpa [List.getLastD] using ih (by simp)

theorem coeff_map_mod (p k:Nat) (a:List Nat) (i:Nat) :
    coeff (a.map fun x=>(k*x)%p) i = (k*coeff a i)%p := by
  induction a generalizing i with
  | nil => simp [coeff]
  | cons a as ih => cases i <;> simp [coeff,ih]

/-- A nonzero canonical polynomial can be made monic without changing length.
    A prime is used solely to invert its leading residue. -/
theorem scale_to_monic {p:Nat} (hp:PrimeInverse.Prime p) (a:List Nat)
    (ha:a≠[]) (hr:Reduced p a) (hl:a.getLastD 0≠0) :
    ∃ k m, k<p ∧ m.length=a.length ∧ Reduced p m ∧
      m.getLastD 0=1 ∧ Congruent p m (scale k a) := by
  have hpos : 0<a.getLastD 0 := by omega
  have hmem : a.getLastD 0∈a := by
    cases a with
    | nil => contradiction
    | cons x xs => simpa [List.getLastD] using List.getLast_mem (l:=x::xs) (by simp)
  rcases PrimeInverse.inverse hp hpos (hr _ hmem) with ⟨k,hk,hinv⟩
  let m:=a.map fun x=>(k*x)%p
  refine ⟨k,m,hk,by simp [m],?_ ,?_,?_⟩
  · intro x hx
    rcases List.mem_map.mp hx with ⟨y,_,rfl⟩
    exact Nat.mod_lt _ (by have:=hp.1;omega)
  · change (a.map fun x=>(k*x)%p).getLastD 0=1
    rw [last_map_mod a k ha,Nat.mul_comm,hinv]
  · intro i
    change coeff (a.map fun x=>(k*x)%p) i%p=coeff (scale k a) i%p
    rw [coeff_map_mod,coeff_scale,Nat.mod_mod]
#print axioms normal_eq
#print axioms scale_to_monic
end PolyMath
