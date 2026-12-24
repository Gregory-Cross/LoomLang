import PrimeProgram
namespace LoomE3.ShelfPrime
/-- Exact three-field demo wrapper, with the underlying pow body's result and
price as the sole named hypothesis. No claim of full pow correctness. -/
theorem powerDemoFromPow (g e n : Nat) (v : Value) (p : Pair)
    (hp : Computes program [.nat g,.nat e,.nat n] powBody v p) :
    ∃ cost, Computes program [.tuple [.nat g,.nat e,.nat n]] power_demoBody v cost := by
  unfold power_demoBody
  let t : Value := .tuple [.nat g,.nat e,.nat n]
  have h0 : Computes program [t] (.get ⟨"power_demo","s1"⟩ (.loc ⟨"power_demo","s2"⟩ 0) (.lit ⟨"power_demo","s3"⟩ (.nat 0))) (.nat g) _ :=
    computes_get_inside (computes_loc rfl) computes_lit rfl
  have h1 : Computes program [.nat g,t] (.get ⟨"power_demo","s5"⟩ (.loc ⟨"power_demo","s6"⟩ 1) (.lit ⟨"power_demo","s7"⟩ (.nat 1))) (.nat e) _ :=
    computes_get_inside (computes_loc rfl) computes_lit rfl
  have h2 : Computes program [.nat e,.nat g,t] (.get ⟨"power_demo","s9"⟩ (.loc ⟨"power_demo","s10"⟩ 2) (.lit ⟨"power_demo","s11"⟩ (.nat 2))) (.nat n) _ :=
    computes_get_inside (computes_loc rfl) computes_lit rfl
  have hargs : Obtains program [.nat n,.nat e,.nat g,t]
      [(.loc ⟨"power_demo","s13"⟩ 2),(.loc ⟨"power_demo","s14"⟩ 1),(.loc ⟨"power_demo","s15"⟩ 0)]
      [.nat g,.nat e,.nat n] _ :=
    obtains_cons (computes_loc rfl) (obtains_two (computes_loc rfl) (computes_loc rfl))
  have hc : Computes program [.nat n,.nat e,.nat g,t] (.call ⟨"power_demo","s12"⟩ 6 [(.loc ⟨"power_demo","s13"⟩ 2),(.loc ⟨"power_demo","s14"⟩ 1),(.loc ⟨"power_demo","s15"⟩ 0)]) v _ :=
    computes_call hargs rfl rfl hp
  exact ⟨_, computes_let h0 (computes_let h1 (computes_let h2 hc))⟩
#print axioms powerDemoFromPow
end LoomE3.ShelfPrime
