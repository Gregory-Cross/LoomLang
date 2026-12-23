import WalkInvariant
namespace LoomE3.ShortestShelf
open Edges

theorem walkTurn (q : Input) (i c a b j : Nat) (edge : Edges.Edge)
    (hi : i < q.ids.length) (hj : q.ids[i]? = some j)
    (hlo : 1 ≤ j) (hhi : j ≤ q.G.length) (he : q.G[j-1]? = some edge)
    (hu : edge.u = c) :
    ∃ p, Passes program (walkEnv q i c a b) walkBody
        (walkEnv q (i+1) edge.v (a+edge.a) (b+edge.b)) walkBody p := by
  have hids : (q.ids.map Value.nat)[i]? = some (.nat j) := by simp [hj]
  have hgraph : (q.G.map Edges.Edge.value)[j-1]? = some edge.value := by simp [he]
  let env := walkEnv q i c a b
  have h₀ : Computes program env
      (.prim ⟨"walk","s001"⟩ .compare (.loc ⟨"walk","s002"⟩ 4) (.loc ⟨"walk","s003"⟩ 3))
      (orderOf i q.ids.length) _ := computes_compare (computes_loc rfl) (computes_loc rfl)
  rw [orderOf_lt hi] at h₀
  have h₁ : Computes program (.empty :: env)
      (.get ⟨"walk","s005"⟩ (.loc ⟨"walk","s006"⟩ 3) (.loc ⟨"walk","s007"⟩ 5)) (.nat j) _ :=
    computes_get_inside (computes_loc rfl) (computes_loc rfl) hids
  have h₂ : Computes program (.nat j :: .empty :: env)
      (.call ⟨"walk","s009"⟩ 23 [.loc ⟨"walk","s010"⟩ 0,.loc ⟨"walk","s011"⟩ 3])
      (Edges.bool (isVertex q.G.length j)) _ :=
    computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl (vertex_computes edges_has _ _)
  rw [show isVertex q.G.length j = true by simp [isVertex,hlo,hhi]] at h₂
  have h₃ : Computes program (.empty :: .nat j :: .empty :: env)
      (.get ⟨"walk","s014"⟩ (.loc ⟨"walk","s015"⟩ 3)
        (.prim ⟨"walk","s016"⟩ .sub (.loc ⟨"walk","s017"⟩ 1) (.lit ⟨"walk","s018"⟩ (.nat 1))))
      edge.value _ :=
    computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hgraph
  have h₄ : Computes program (edge.value :: .empty :: .nat j :: .empty :: env)
      (.call ⟨"walk","s020"⟩ 8
        [.get ⟨"walk","s021"⟩ (.loc ⟨"walk","s022"⟩ 0) (.lit ⟨"walk","s023"⟩ (.nat 0)),
        .loc ⟨"walk","s024"⟩ 9]) (Edges.bool (edge.u == c)) _ :=
    computes_call (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl)
      (computes_loc rfl)) rfl rfl (eq_computes _ _)
  rw [show (edge.u == c) = true by simp [hu]] at h₄
  have h₅ : Computes program (.empty :: edge.value :: .empty :: .nat j :: .empty :: env)
      (.get ⟨"walk","s027"⟩ (.loc ⟨"walk","s028"⟩ 1) (.lit ⟨"walk","s029"⟩ (.nat 2)))
      (signedPair edge.a edge.b) _ :=
    computes_get_inside (computes_loc rfl) computes_lit rfl
  exact ⟨_, ((passes_caseOf h₀ rfl).trans ((passes_let h₁).trans
      ((passes_caseOf h₂ rfl).trans ((passes_let h₃).trans
      ((passes_caseOf h₄ rfl).trans (passes_let h₅)))))).trans
    (passes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
      (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
      (obtains_cons (computes_add (computes_loc rfl) computes_lit)
      (obtains_cons (computes_get_inside (computes_loc rfl) computes_lit rfl)
      (obtains_two (computes_add (computes_loc rfl) (computes_get_inside (computes_loc rfl) computes_lit rfl))
        (computes_add (computes_loc rfl) (computes_get_inside (computes_loc rfl) computes_lit rfl))))))))) rfl rfl)⟩

theorem walkBadId (q : Input) (i c a b j : Nat)
    (hi : i < q.ids.length) (hj : q.ids[i]? = some j)
    (hb : ¬ (1 ≤ j ∧ j ≤ q.G.length)) :
    done walkBody (walkEnv q i c a b) Edges.no := by
  have hids : (q.ids.map Value.nat)[i]? = some (.nat j) := by simp [hj]
  let env := walkEnv q i c a b
  have h₀ : Computes program env
      (.prim ⟨"walk","s001"⟩ .compare (.loc ⟨"walk","s002"⟩ 4) (.loc ⟨"walk","s003"⟩ 3))
      (orderOf i q.ids.length) _ := computes_compare (computes_loc rfl) (computes_loc rfl)
  rw [orderOf_lt hi] at h₀
  have h₁ : Computes program (.empty :: env)
      (.get ⟨"walk","s005"⟩ (.loc ⟨"walk","s006"⟩ 3) (.loc ⟨"walk","s007"⟩ 5)) (.nat j) _ :=
    computes_get_inside (computes_loc rfl) (computes_loc rfl) hids
  have h₂ : Computes program (.nat j :: .empty :: env)
      (.call ⟨"walk","s009"⟩ 23 [.loc ⟨"walk","s010"⟩ 0,.loc ⟨"walk","s011"⟩ 3])
      (Edges.bool (isVertex q.G.length j)) _ :=
    computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl (vertex_computes edges_has _ _)
  rw [show isVertex q.G.length j = false by simp [isVertex]; omega] at h₂
  exact ⟨_, computes_caseOf h₀ rfl (computes_let h₁ (computes_caseOf h₂ rfl computes_lit))⟩

theorem walkBadAdj (q : Input) (i c a b j : Nat) (edge : Edges.Edge)
    (hi : i < q.ids.length) (hj : q.ids[i]? = some j)
    (hlo : 1 ≤ j) (hhi : j ≤ q.G.length) (he : q.G[j-1]? = some edge)
    (hu : edge.u ≠ c) :
    done walkBody (walkEnv q i c a b) Edges.no := by
  have hids : (q.ids.map Value.nat)[i]? = some (.nat j) := by simp [hj]
  have hgraph : (q.G.map Edges.Edge.value)[j-1]? = some edge.value := by simp [he]
  let env := walkEnv q i c a b
  have h₀ : Computes program env
      (.prim ⟨"walk","s001"⟩ .compare (.loc ⟨"walk","s002"⟩ 4) (.loc ⟨"walk","s003"⟩ 3))
      (orderOf i q.ids.length) _ := computes_compare (computes_loc rfl) (computes_loc rfl)
  rw [orderOf_lt hi] at h₀
  have h₁ : Computes program (.empty :: env)
      (.get ⟨"walk","s005"⟩ (.loc ⟨"walk","s006"⟩ 3) (.loc ⟨"walk","s007"⟩ 5)) (.nat j) _ :=
    computes_get_inside (computes_loc rfl) (computes_loc rfl) hids
  have h₂ : Computes program (.nat j :: .empty :: env)
      (.call ⟨"walk","s009"⟩ 23 [.loc ⟨"walk","s010"⟩ 0,.loc ⟨"walk","s011"⟩ 3])
      (Edges.bool (isVertex q.G.length j)) _ :=
    computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl (vertex_computes edges_has _ _)
  rw [show isVertex q.G.length j = true by simp [isVertex,hlo,hhi]] at h₂
  have h₃ : Computes program (.empty :: .nat j :: .empty :: env)
      (.get ⟨"walk","s014"⟩ (.loc ⟨"walk","s015"⟩ 3)
        (.prim ⟨"walk","s016"⟩ .sub (.loc ⟨"walk","s017"⟩ 1) (.lit ⟨"walk","s018"⟩ (.nat 1))))
      edge.value _ :=
    computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hgraph
  have h₄ : Computes program (edge.value :: .empty :: .nat j :: .empty :: env)
      (.call ⟨"walk","s020"⟩ 8
        [.get ⟨"walk","s021"⟩ (.loc ⟨"walk","s022"⟩ 0) (.lit ⟨"walk","s023"⟩ (.nat 0)),
        .loc ⟨"walk","s024"⟩ 9]) (Edges.bool (edge.u == c)) _ :=
    computes_call (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl)
      (computes_loc rfl)) rfl rfl (eq_computes _ _)
  rw [show (edge.u == c) = false by simp [hu]] at h₄
  exact ⟨_,computes_caseOf h₀ rfl (computes_let h₁ (computes_caseOf h₂ rfl
    (computes_let h₃ (computes_caseOf h₄ rfl computes_lit))))⟩

theorem walkEnd (q : Input) (c a b : Nat) :
    done walkBody (walkEnv q q.ids.length c a b) (.tuple [.nat c,.nat a,.nat b]) := by
  have h : Computes program (walkEnv q q.ids.length c a b)
      (.prim ⟨"walk","s001"⟩ .compare (.loc ⟨"walk","s002"⟩ 4) (.loc ⟨"walk","s003"⟩ 3))
      (orderOf q.ids.length q.ids.length) _ := computes_compare (computes_loc rfl) (computes_loc rfl)
  rw [orderOf_eq] at h
  exact ⟨_, computes_caseOf h rfl (computes_tup (obtains_cons (computes_loc rfl)
    (obtains_two (computes_loc rfl) (computes_loc rfl))))⟩
#print axioms walkTurn
#print axioms walkBadId
#print axioms walkBadAdj
#print axioms walkEnd
end LoomE3.ShortestShelf
namespace LoomE3.ShortestShelf
open CertifiedWalk
def suffixPath (q : Input) (i : Nat) : List CertifiedWalk.Edge :=
 (q.ids.drop i).filterMap fun j => q.edges[j-1]?
/-- Complete operational result of typed scan: either rejects or returns a real suffix walk and exact
positive-minus-negative accumulators, for every cursor within the actual ID-list length. -/
theorem walkSuffix (q : Input) (n i c a b : Nat) (hlen : i+n = q.ids.length) :
    done walkBody (walkEnv q i c a b) Edges.no ∨
    ∃ t x y,
      done walkBody (walkEnv q i c a b) (.tuple [.nat t,.nat x,.nat y]) ∧
      Walk q.edges c t (suffixPath q i) ∧
      cost (suffixPath q i) + ((↑a : Int) - (↑b : Int)) = (↑x : Int) - (↑y : Int) := by
  induction n generalizing i c a b with
  | zero =>
    have hi : i = q.ids.length := by omega
    subst i
    exact .inr ⟨c,a,b,walkEnd q c a b, by simp [suffixPath]; exact Walk.nil c, by simp [suffixPath,cost]⟩
  | succ n ih =>
    have hi : i < q.ids.length := by omega
    let j := q.ids[i]
    have hj : q.ids[i]? = some j := List.getElem?_eq_getElem hi
    by_cases hvalid : 1 ≤ j ∧ j ≤ q.G.length
    · have hidx : j-1 < q.G.length := by omega
      let edge := q.G[j-1]
      have he : q.G[j-1]? = some edge := List.getElem?_eq_getElem hidx
      by_cases hu : edge.u = c
      · obtain ⟨p,hturn⟩ := walkTurn q i c a b j edge hi hj hvalid.1 hvalid.2 he hu
        rcases ih (i+1) edge.v (a+edge.a) (b+edge.b) (by omega) with hbad | ⟨t,x,y,hret,hwalk,hcost⟩
        · obtain ⟨r,hbad⟩ := hbad
          exact .inl ⟨_,hturn.computes hbad⟩
        · obtain ⟨r,hret⟩ := hret
          have hlist : q.ids.drop i = j :: q.ids.drop (i+1) := by
            exact List.drop_eq_getElem_cons hi
          have hedge : q.edges[j-1]? = some (mathEdge edge) := by
            simp [Input.edges,mathEdge,he]
          have hsuf : suffixPath q i = mathEdge edge :: suffixPath q (i+1) := by
            unfold suffixPath
            rw [hlist]
            simp [hedge]
          have hmem : mathEdge edge ∈ q.edges := List.mem_of_getElem? hedge
          have hwalk' : Walk q.edges edge.u t (mathEdge edge :: suffixPath q (i+1)) :=
            .cons hmem hwalk
          rw [hu] at hwalk'
          refine .inr ⟨t,x,y,⟨_,hturn.computes hret⟩,hsuf ▸ ?_,?_⟩
          · exact hwalk'
          · rw [hsuf]
            simp [cost,mathEdge] at *
            omega
      · exact .inl (walkBadAdj q i c a b j edge hi hj hvalid.1 hvalid.2 he hu)
    · exact .inl (walkBadId q i c a b j hi hj hvalid)

theorem boundedWalkSoundTyped (q : Input) (x y : Nat)
    (accepts : done boundedWalkBody q.walkArgs (.tuple [.nat q.t,.nat x,.nat y])) :
    Walk q.edges q.s q.t q.path ∧ cost q.path = (↑x : Int)-(↑y : Int) := by
  have hl := boundedReturnedLength q q.t x y accepts
  obtain ⟨p,hp⟩ := accepts
  rcases walkSuffix q q.ids.length 0 q.s 0 0 (by simp) with hbad | ⟨t,u,v,hret,hwalk,hcost⟩
  · obtain ⟨_,hb⟩ := boundedComputes q Edges.no hl hbad
    have hh := computesValueUnique hp hb
    cases hh
  · obtain ⟨_,hr⟩ := boundedComputes q (.tuple [.nat t,.nat u,.nat v]) hl hret
    have hh := computesValueUnique hp hr
    have hvals : q.t = t ∧ x = u ∧ y = v := by simpa using hh
    obtain ⟨ht,hx,hy⟩ := hvals
    subst t; subst u; subst v
    exact ⟨by simpa [suffixPath,Input.path] using hwalk, by simpa [suffixPath,Input.path] using hcost⟩

#print axioms walkSuffix
#print axioms boundedWalkSoundTyped
end LoomE3.ShortestShelf
namespace LoomE3.ShortestShelf
/-- Same actual good-turn proof packaged through the existing Loop.loop theorem, when an indexed
trajectory is supplied. This complements walkSuffix, which also covers early rejection.
Prices are obtained from the witnessed good-turn computations. -/
theorem walkAllTurnsViaLoop (q : Input) (c a b : Nat → Nat)
    (h : ∀ i, i < q.ids.length → ∃ (j : Nat) (e : Edges.Edge), q.ids[i]? = some j ∧ 1 ≤ j ∧ j ≤ q.G.length ∧
      q.G[j-1]? = some e ∧ e.u = c i ∧ c (i+1) = e.v ∧
      a (i+1) = a i + e.a ∧ b (i+1) = b i + e.b) :
    done walkBody (walkEnv q 0 (c 0) (a 0) (b 0))
      (.tuple [.nat (c q.ids.length),.nat (a q.ids.length),.nat (b q.ids.length)]) := by
  classical
  have hturn (i : Nat) : ∃ p : Pair, i < q.ids.length →
    Passes program (walkEnv q i (c i) (a i) (b i)) walkBody
      (walkEnv q (i+1) (c (i+1)) (a (i+1)) (b (i+1))) walkBody p := by
    by_cases hi : i < q.ids.length
    · obtain ⟨j,e,hj,hlo,hhi,he,hu,hc,ha,hb⟩ := h i hi
      obtain ⟨p,hp⟩ := walkTurn q i (c i) (a i) (b i) j e hi hj hlo hhi he hu
      exact ⟨p,fun _ => by simpa [hc,ha,hb] using hp⟩
    · exact ⟨⟨0,0⟩,fun hh => False.elim (hi hh)⟩
  let pc := fun i => Classical.choose (hturn i)
  obtain ⟨p,hp⟩ := walkEnd q (c q.ids.length) (a q.ids.length) (b q.ids.length)
  exact ⟨_, loop (cost := pc) (fun j hj => Classical.choose_spec (hturn j) hj) hp⟩
#print axioms walkAllTurnsViaLoop
end LoomE3.ShortestShelf
