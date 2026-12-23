import CertificateEdges

namespace Reflection
open CertificateCore

-- Interpret a true closed finite support-check boolean as actual witnesses.
theorem coverSound (src dst : List Triple) (ps : List Support)
    (ok : cover src dst ps = true) :
    ∀ t ∈ dst, ∃ s ∈ src, ∃ k : MapKey, move s k = t := by
  simp only [cover, Bool.and_eq_true] at ok
  intro t ht
  have hthere := List.all_eq_true.mp ok.2 t ht
  obtain ⟨⟨s,u,k⟩, hp, he⟩ := List.any_eq_true.mp hthere
  have hw := List.all_eq_true.mp ok.1 (s,u,k) hp
  simp only [Bool.and_eq_true, List.contains_iff_mem, beq_iff_eq] at hw he
  exact ⟨s, hw.1.1, k, hw.2.trans he⟩

-- A goal state proves inv=maj once its representation equation is established.
theorem goalSound (N D h z : Int) (hd : 2*D = h*N+z)
    (hh : h = 0) (hz : z = 0) : D = 0 := by
  rw [hh,hz] at hd
  omega

#print axioms coverSound
#print axioms goalSound
end Reflection
