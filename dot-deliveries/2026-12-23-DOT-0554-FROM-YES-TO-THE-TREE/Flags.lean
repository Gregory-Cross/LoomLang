import Known
namespace LoomE3.Invert
theorem flagEQ {x y:Nat} (h:(if x<y then false else if x=y then true else false)=true) : x=y := by
  by_cases hlt:x<y
  · simp [hlt] at h
  · by_cases he:x=y
    · exact he
    · simp [hlt,he] at h
theorem flagLT {x y:Nat} (h:(if x<y then true else if x=y then false else false)=true) : x<y := by
  by_cases hlt:x<y <;> simp_all
theorem flagGT {x y:Nat} (h:(if x<y then false else if x=y then false else true)=true) : y<x := by
  by_cases hlt:x<y
  · simp [hlt] at h
  · by_cases he:x=y
    · simp [hlt,he] at h
    · omega
theorem flagLE {x y:Nat} (h:(if x<y then true else if x=y then true else false)=true) : x≤y := by
  by_cases hlt:x<y
  · omega
  · by_cases he:x=y
    · omega
    · simp [hlt,he] at h
theorem flagNE {x y:Nat} (h:(if x<y then true else if x=y then false else true)=true) : x≠y := by
  intro he; subst y; simp at h
end LoomE3.Invert
