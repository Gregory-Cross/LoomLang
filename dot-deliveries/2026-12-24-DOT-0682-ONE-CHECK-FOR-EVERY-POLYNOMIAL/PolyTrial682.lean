import PolyArithmetic682
namespace LoomE4.Poly682.Arithmetic
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false

/-- Actual source acceptance of trial covers every monic candidate digit index at the remaining degrees,
provided the running candidate range is the exact p^j enumeration. The polynomial meaning of digits
and modular arithmetic is a separate argument. -/
theorem trialSound (g d j i lim p T : Nat) (hj:0<j) (hi:i≤lim) (hl:lim=p^j)
    (h : program.value 9 [.nat g,.nat d,.nat j,.nat i,.nat lim,.nat p,.nat T] = some (.nat 1)) :
    ∀ k code, j≤k → 2*k≤d → code<p^k → (k≠j ∨ i≤code) →
      remainderCode g (candidateCode code p T k) k T p d ≠ 0 := by
  intro k code hkj hkd hc hbound
  by_cases hw:d<2*j
  · omega
  by_cases he:i=lim
  · have hnext : program.value 9 [.nat g,.nat d,.nat (j+1),.nat 0,.nat (lim*p),.nat p,.nat T] = some (.nat 1) := by
      rw [value_plain (d:=def_trial) rfl rfl] at h
      simpa [body_trial,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,hw,he] using h
    have hkj' : j+1≤k := by
      by_cases hh:k=j
      · subst k
        have hh' : i≤code := hbound.resolve_left (by simp)
        omega
      · omega
    have hl' : lim*p=p^(j+1) := by rw [hl,Nat.pow_succ]
    exact trialSound g d (j+1) 0 (lim*p) p T (by omega) (Nat.zero_le _) hl' hnext k code hkj' hkd hc (Or.inr (Nat.zero_le _))
  · have hilt:i<lim:=by omega
    have hrem : remainderCode g (candidateCode i p T j) j T p d ≠ 0 := by
      intro hz
      rw [value_plain (d:=def_trial) rfl rfl] at h
      simp [body_trial,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,hw,he,hilt,candidateValue,remainderValue,hj,hz] at h
    have hnext : program.value 9 [.nat g,.nat d,.nat j,.nat (i+1),.nat lim,.nat p,.nat T] = some (.nat 1) := by
      rw [value_plain (d:=def_trial) rfl rfl] at h
      simpa [body_trial,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,hw,he,hilt,candidateValue,remainderValue,hj,hrem] using h
    by_cases hk:k=j
    · subst k
      by_cases hci:code=i
      · simpa [hci] using hrem
      · have hh : i+1≤code := by
          have hbound' : i≤code := hbound.resolve_left (by simp)
          omega
        exact trialSound g d j (i+1) lim p T hj (by omega) hl hnext j code hkj hkd hc (Or.inr hh)
    · exact trialSound g d j (i+1) lim p T hj (by omega) hl hnext k code hkj hkd hc (Or.inl hk)
termination_by (d-j,lim-i)
decreasing_by all_goals simp_wf; omega

theorem irreducSound (P d p T : Nat)
    (h : program.value 10 [.nat P,.nat d,.nat p,.nat T] = some (.nat 1)) :
    ∀ k code, 1≤k → 2*k≤d → code<p^k →
      remainderCode (subCode P 0 T p (d+1)) (candidateCode code p T k) k T p d ≠ 0 := by
  rw [value_plain (d:=def_irreduc) rfl rfl] at h
  have ht : program.value 9 [.nat (subCode P 0 T p (d+1)),.nat d,.nat 1,.nat 0,.nat p,.nat p,.nat T] = some (.nat 1) := by
    simpa [body_irreduc,ev,evs,primEvent,normValue] using h
  intro k code hk hkd hc
  exact trialSound _ d 1 0 p p T (by decide) (Nat.zero_le _) (by simp) ht k code hk hkd hc (Or.inr (Nat.zero_le _))
#print axioms trialSound
#print axioms irreducSound
end LoomE4.Poly682.Arithmetic
