import PrimeProgram
namespace LoomE3.ShelfPrime
set_option maxRecDepth 20000

theorem addmodReturns (a b n : Nat) (ha : a<n) (hb : b<n) :
    ∃ p, Computes program [.nat a,.nat b,.nat n] addmodBody (.nat ((a+b)%n)) p := by
  unfold addmodBody
  have hinit : Computes program [.nat a,.nat b,.nat n]
      (.prim ⟨"addmod","s1"⟩ .add (.loc ⟨"addmod","s2"⟩ 0) (.loc ⟨"addmod","s3"⟩ 1))
      (.nat (a+b)) _ := computes_add (computes_loc rfl) (computes_loc rfl)
  have hcmp : Computes program [.nat (a+b),.nat a,.nat b,.nat n]
      (.prim ⟨"addmod","s5"⟩ .compare (.loc ⟨"addmod","s6"⟩ 0) (.loc ⟨"addmod","s7"⟩ 3))
      (orderOf (a+b) n) _ := computes_compare (computes_loc rfl) (computes_loc rfl)
  by_cases hlt : a+b<n
  · rw [Nat.mod_eq_of_lt hlt]
    refine ⟨_, computes_let hinit (computes_caseOf hcmp ?_ (computes_loc (P:=program) (env:=[.empty,.nat (a+b),.nat a,.nat b,.nat n]) (s:=⟨"addmod","s8"⟩) (i:=1) rfl))⟩
    simp [analyse,findArm,orderOf,hlt,order]
  · by_cases heq : a+b=n
    · have hm : (a+b)%n=0 := by simp [heq]
      rw [hm]
      refine ⟨_, computes_let hinit (computes_caseOf hcmp ?_ (computes_lit (P:=program) (env:=[.empty,.nat (a+b),.nat a,.nat b,.nat n]) (s:=⟨"addmod","s9"⟩)))⟩
      simp [analyse,findArm,orderOf,heq,order]
    · have hge : n≤a+b := by omega
      have hm : (a+b)%n=a+b-n := by
        rw [Nat.mod_eq_sub_mod hge,Nat.mod_eq_of_lt (by omega : a+b-n<n)]
      rw [hm]
      refine ⟨_, computes_let hinit (computes_caseOf hcmp ?_ (computes_sub (s:=⟨"addmod","s10"⟩) (computes_loc (P:=program) (env:=[.empty,.nat (a+b),.nat a,.nat b,.nat n]) (s:=⟨"addmod","s11"⟩) (i:=1) rfl) (computes_loc (P:=program) (env:=[.empty,.nat (a+b),.nat a,.nat b,.nat n]) (s:=⟨"addmod","s12"⟩) (i:=4) rfl)))⟩
      simp [analyse,findArm,orderOf,hlt,heq,order]

#print axioms addmodReturns
end LoomE3.ShelfPrime
