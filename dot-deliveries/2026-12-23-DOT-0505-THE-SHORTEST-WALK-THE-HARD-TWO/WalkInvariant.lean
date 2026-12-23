import LocalEdge
namespace LoomE3.ShortestShelf
open CertifiedWalk
open Edges hiding cost

def walkEnv (q : Input) (i c a b : Nat) : List Value :=
  [q.graph,.nat q.G.length,maskVal q.ids,.nat q.ids.length,.nat i,.nat c,.nat a,.nat b]

theorem boundedComputes (q : Input) (v : Value)
    (h : q.ids.length ≤ q.n-1)
    (hw : done walkBody (walkEnv q 0 q.s 0 0) v) :
    done boundedWalkBody q.walkArgs v := by
  obtain ⟨pw,hw⟩ := hw
  unfold boundedWalkBody
  apply doneLet (v := .nat q.ids.length)
  · exact ⟨_, by simpa [Input.walkArgs,maskVal] using
      (computes_len_tuple (P := program) (s := ⟨"boundedWalk","s001"⟩)
        (computes_loc (env := q.walkArgs) (s := ⟨"boundedWalk","s002"⟩) (i := 2) (v := maskVal q.ids) rfl))⟩
  have hc : Computes program (.nat q.ids.length :: q.walkArgs)
      (.call ⟨"boundedWalk","s004"⟩ 13 [.loc ⟨"boundedWalk","s005"⟩ 0,.loc ⟨"boundedWalk","s006"⟩ 4])
      (Edges.bool (decide (q.ids.length ≤ q.n-1))) _ :=
    computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl (le_computes _ _)
  rw [show decide (q.ids.length ≤ q.n-1) = true by simp [h]] at hc
  exact ⟨_,computes_caseOf hc rfl (computes_call
    (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
      (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
      (obtains_cons computes_lit (obtains_cons (computes_loc rfl) (obtains_two computes_lit computes_lit)))))))
    rfl rfl hw)⟩

theorem boundedTooLong (q : Input) (h : q.n-1 < q.ids.length) :
    done boundedWalkBody q.walkArgs Edges.no := by
  unfold boundedWalkBody
  apply doneLet (v := .nat q.ids.length)
  · exact ⟨_, by simpa [Input.walkArgs,maskVal] using
      (computes_len_tuple (P := program) (s := ⟨"boundedWalk","s001"⟩)
        (computes_loc (env := q.walkArgs) (s := ⟨"boundedWalk","s002"⟩) (i := 2) (v := maskVal q.ids) rfl))⟩
  have hc : Computes program (.nat q.ids.length :: q.walkArgs)
      (.call ⟨"boundedWalk","s004"⟩ 13 [.loc ⟨"boundedWalk","s005"⟩ 0,.loc ⟨"boundedWalk","s006"⟩ 4])
      (Edges.bool (decide (q.ids.length ≤ q.n-1))) _ :=
    computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl (le_computes _ _)
  rw [show decide (q.ids.length ≤ q.n-1) = false by simp; omega] at hc
  exact ⟨_, computes_caseOf hc rfl computes_lit⟩

theorem boundedReturnedLength (q : Input) (x y z : Nat)
    (h : done boundedWalkBody q.walkArgs (.tuple [.nat x,.nat y,.nat z])) :
    q.ids.length ≤ q.n-1 := by
  by_cases hlen : q.ids.length ≤ q.n-1
  · exact hlen
  · obtain ⟨p,hp⟩ := h
    obtain ⟨r,hr⟩ := boundedTooLong q (by omega)
    have hh := computesValueUnique hp hr
    cases hh

/-- Mathematical invariant for an indexed prefix: carry the current endpoint and two natural sums.
It is intentionally separate from the operational walkBody theorem. -/
def mathEdge (e : Edges.Edge) : CertifiedWalk.Edge := ⟨e.u,e.v,(↑e.a : Int)-(↑e.b : Int)⟩
inductive Prefix (G : List Edges.Edge) : Nat → List Nat → Nat → Nat → Nat → List CertifiedWalk.Edge → Prop
 | empty (s) : Prefix G s [] s 0 0 []
 | next {s ids j c a b es e} :
    Prefix G s ids c a b es → 1 ≤ j → G[j-1]? = some e → e.u = c →
    Prefix G s (ids ++ [j]) e.v (a+e.a) (b+e.b) (es ++ [mathEdge e])

theorem walkAppend {G : List CertifiedWalk.Edge} {s t u es fs} (h₁ : Walk G s t es) (h₂ : Walk G t u fs) :
    Walk G s u (es ++ fs) := by
  induction h₁ with
  | nil => simpa using h₂
  | cons he hw ih => exact .cons he (ih h₂)
theorem costAppend (es fs : List CertifiedWalk.Edge) : cost (es ++ fs) = cost es + cost fs := by
  induction es with
  | nil => simp [cost]
  | cons e es ih => simp [cost,ih,Int.add_assoc]
theorem prefixSound {G : List Edges.Edge} {s ids t a b es}
    (h : Prefix G s ids t a b es) :
    Walk (G.map mathEdge) s t es ∧ cost es = (↑a : Int)-(↑b : Int) := by
  induction h with
  | empty => exact ⟨.nil s,by simp [cost]⟩
  | @next ids j c a b es e hp hj he hu ih =>
    have hm : e ∈ G := List.mem_of_getElem? he
    have hx : Walk (G.map mathEdge) e.u e.v [mathEdge e] :=
      .cons (List.mem_map.2 ⟨e,hm,rfl⟩) (.nil e.v)
    rw [hu] at hx
    refine ⟨walkAppend ih.1 hx,?_⟩
    rw [costAppend,ih.2]
    simp [cost,mathEdge]
    omega
#print axioms boundedComputes
#print axioms boundedTooLong
#print axioms boundedReturnedLength
#print axioms prefixSound
end LoomE3.ShortestShelf
