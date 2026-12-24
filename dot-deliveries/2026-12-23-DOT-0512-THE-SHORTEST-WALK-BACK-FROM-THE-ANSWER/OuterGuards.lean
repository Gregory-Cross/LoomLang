import Fields
import JoinR2
namespace LoomE3.ShortestShelf
open Edges

/-- A guard on its actual subject: no if false; any continuation value if true.
Only a passing guard needs a continuation computation. -/
theorem guardForward {env s test s₀ branch c v}
    (h : done test env (Edges.bool c))
    (hb : c = true → done branch (.empty :: env) v) :
    done (.caseOf s test truth [(0,.lit s₀ Edges.no),(1,branch)] none)
       env (if c then v else Edges.no) := by
  obtain ⟨_,h⟩ := h
  cases c
  · exact ⟨_,computes_caseOf h rfl computes_lit⟩
  · obtain ⟨_,hb⟩ := hb rfl
    exact ⟨_,computes_caseOf h rfl hb⟩

theorem guardNoOnFalse {env s test s₀ branch}
    (h : done test env Edges.no) :
    done (.caseOf s test truth [(0,.lit s₀ Edges.no),(1,branch)] none) env Edges.no := by
  obtain ⟨_,h⟩ := h
  exact ⟨_,computes_caseOf h rfl computes_lit⟩

theorem guardTrue {env s test s₀ branch v}
    (h : done test env Edges.yes)
    (hb : done branch (.empty :: env) v) :
    done (.caseOf s test truth [(0,.lit s₀ Edges.no),(1,branch)] none) env v := by
  obtain ⟨_,h⟩ := h
  obtain ⟨_,hb⟩ := hb
  exact ⟨_,computes_caseOf h rfl hb⟩

theorem anyTrue {env s test f branch v}
    (h : done test env Edges.yes)
    (hb : done branch (.empty :: env) v) :
    done (.caseOf s test truth [(0,f),(1,branch)] none) env v := by
  obtain ⟨_,h⟩ := h
  obtain ⟨_,hb⟩ := hb
  exact ⟨_,computes_caseOf h rfl hb⟩

def checkOK (q : Input) : Bool :=
  decide (1 ≤ q.n) && (isVertex q.n q.s && (isVertex q.n q.t && q.G.all (Edge.good q.n)))

/-- All typed check guards, evaluated in actual order. Terminal result is propagated only when they pass. -/
theorem checkForward (q : Input) (v : Value)
    (hd : checkOK q = true → done dispatchBody q.args v) :
    done checkBody [q.encode] (if checkOK q then v else Edges.no) := by
  unfold checkBody
  apply guardTrue
  · exact ⟨_,computes_call (obtains_two (computes_len_tuple (computes_loc rfl)) computes_lit)
      rfl rfl (eq_computes 5 5)⟩
  apply doneLet (v := .nat q.n)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply doneLet (v := .nat q.s)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply doneLet (v := .nat q.t)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply doneLet (v := q.graph)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply doneLet (v := q.cert)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply doneLet (v := .nat q.G.length)
  · refine ⟨localQuote.price + lenOf q.G.length,?_⟩
    simpa [Input.graph] using
      (computes_len_tuple (P := program) (s := ⟨"check","s027"⟩)
        (computes_loc (s := ⟨"check","s028"⟩) (i := 1) (v := q.graph) (env := [q.cert,q.graph,.nat q.t,.nat q.s,.nat q.n,.empty,q.encode]) rfl))
  unfold checkOK at *
  by_cases hn : 1 ≤ q.n
  · simp only [decide_eq_true hn, Bool.true_and] at hd ⊢
    apply guardTrue
    · have hh := le_computes (P := program) 1 q.n
      rw [show decide (1 ≤ q.n) = true by simp [hn]] at hh
      exact ⟨_,computes_call (obtains_two computes_lit (computes_loc rfl)) rfl rfl hh⟩
    cases hs : isVertex q.n q.s
    · simp only [hs,Bool.false_and,ite_false]
      apply guardNoOnFalse
      have hh := vertex_computes edges_has q.n q.s
      rw [hs] at hh
      exact ⟨_,computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl hh⟩
    · simp only [hs,Bool.true_and] at hd ⊢
      apply guardTrue
      · have hh := vertex_computes edges_has q.n q.s
        rw [hs] at hh
        exact ⟨_,computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl hh⟩
      cases ht : isVertex q.n q.t
      · simp only [ht,Bool.false_and,ite_false]
        apply guardNoOnFalse
        have hh := vertex_computes edges_has q.n q.t
        rw [ht] at hh
        exact ⟨_,computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl hh⟩
      · simp only [ht,Bool.true_and] at hd ⊢
        apply guardTrue
        · have hh := vertex_computes edges_has q.n q.t
          rw [ht] at hh
          exact ⟨_,computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) rfl rfl hh⟩
        apply guardTrue
        · exact ⟨_,computes_call (obtains_one (computes_loc rfl)) rfl rfl (natok_computes edges_has q.G.length)⟩
        apply guardForward
        · exact ⟨_,computes_call (obtains_cons (computes_loc rfl)
              (obtains_cons (computes_loc rfl) (obtains_two (computes_loc rfl) computes_lit))) rfl rfl
              (edgesValid_computes edges_has q.n q.G)⟩
        intro hg
        obtain ⟨_,hh⟩ := hd hg
        exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
          (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
          (obtains_two (computes_loc rfl) (computes_loc rfl)))))) rfl rfl hh⟩
  · simp only [show decide (1 ≤ q.n) = false by simp [hn],Bool.false_and,ite_false]
    apply guardNoOnFalse
    have hh := le_computes (P := program) 1 q.n
    rw [show decide (1 ≤ q.n) = false by simp [hn]] at hh
    exact ⟨_,computes_call (obtains_two computes_lit (computes_loc rfl)) rfl rfl hh⟩

/-- Typed certificate selector is zero, so dispatch is exactly the finite branch. -/
theorem dispatchForward (q : Input) (v : Value) (hf : done finiteBody q.args v) :
    done dispatchBody q.args v := by
  unfold dispatchBody
  apply doneLet (v := .nat 0)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply guardTrue
  · exact ⟨_,computes_call (obtains_two (computes_loc rfl) computes_lit) rfl rfl (le_computes 0 2)⟩
  apply anyTrue
  · exact ⟨_,computes_call (obtains_two (computes_loc rfl) computes_lit) rfl rfl (eq_computes 0 0)⟩
  obtain ⟨_,hf⟩ := hf
  exact ⟨_,computes_call (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
    (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl)
    (obtains_two (computes_loc rfl) (computes_loc rfl)))))) rfl rfl hf⟩

theorem checkYesOK (q : Input) (a b : Nat)
    (h : done checkBody [q.encode] (finiteResult a b)) : checkOK q = true := by
  cases hc : checkOK q
  · have hbad := checkForward q Edges.no (fun hh => by rw [hc] at hh; cases hh)
    rw [hc] at hbad
    obtain ⟨_,hp⟩ := h
    obtain ⟨_,hr⟩ := hbad
    have he := computesValueUnique hp hr
    simp [finiteResult,Edges.no,truth] at he
  · rfl

theorem checkDispatchFromTotal (q : Input) (a b : Nat)
    (h : done checkBody [q.encode] (finiteResult a b))
    (htotal : ∃ v, done dispatchBody q.args v) :
    done dispatchBody q.args (finiteResult a b) := by
  obtain ⟨v,hv⟩ := htotal
  have ho := checkYesOK q a b h
  have hc := checkForward q v (fun _ => hv)
  rw [ho] at hc
  obtain ⟨_,hc⟩ := hc
  obtain ⟨_,h⟩ := h
  have he := computesValueUnique h hc
  exact he ▸ hv

theorem dispatchFiniteFromTotal (q : Input) (a b : Nat)
    (h : done dispatchBody q.args (finiteResult a b)) (htotal : ∃ v, done finiteBody q.args v) :
    done finiteBody q.args (finiteResult a b) := by
  obtain ⟨v,hv⟩ := htotal
  obtain ⟨_,hc⟩ := dispatchForward q v hv
  obtain ⟨_,h⟩ := h
  have he := computesValueUnique h hc
  exact he ▸ hv

theorem acceptedEdgesYes (q : Input) (a b : Nat)
    (h : done checkBody [q.encode] (finiteResult a b)) :
    done edgesValidBody (Edges.env q.n q.G 0) Edges.yes := by
  have ho := checkYesOK q a b h
  have hg : q.G.all (Edge.good q.n) = true := by
    simp [checkOK] at ho
    exact List.all_eq_true.2 ho.2.2.2
  have hc := edgesValid_computes edges_has q.n q.G
  rw [hg] at hc
  exact ⟨_,hc⟩

#print axioms checkForward
#print axioms dispatchForward
#print axioms checkYesOK
#print axioms checkDispatchFromTotal
#print axioms dispatchFiniteFromTotal
#print axioms acceptedEdgesYes
end LoomE3.ShortestShelf
