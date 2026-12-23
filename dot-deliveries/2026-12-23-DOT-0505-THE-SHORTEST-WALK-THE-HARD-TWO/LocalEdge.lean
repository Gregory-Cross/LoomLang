import MaskLocal
import Helpers
import JoinR1
namespace LoomE3.ShortestShelf
open Edges
theorem doneLit {env s v} : done (.lit s v) env v := ⟨_,computes_lit⟩
theorem doneLet {env s e b v w} (h : done e env v) (hb : done b (v::env) w) :
  done (.letIn s e b) env w := by
  obtain ⟨_,he⟩ := h
  obtain ⟨_,hb⟩ := hb
  exact ⟨_,computes_let he hb⟩
theorem doneBoth {env s test s₀ branch c d}
  (h : done test env (Edges.bool c))
  (hb : done branch (.empty :: env) (Edges.bool d)) :
  done (.caseOf s test truth [(0,.lit s₀ Edges.no),(1,branch)] none) env (Edges.bool (c && d)) := by
  obtain ⟨_,h⟩ := h
  obtain ⟨_,hb⟩ := hb
  exact ⟨_,computes_both h (fun _ => hb)⟩
theorem doneSkip {env s test s₀ branch c d}
  (h : done test env (Edges.bool c))
  (hb : done branch (.empty :: env) (Edges.bool d)) :
  done (.caseOf s test truth [(0,.lit s₀ Edges.yes),(1,branch)] none) env (Edges.bool (!c || d)) := by
  obtain ⟨_,h⟩ := h
  obtain ⟨_,hb⟩ := hb
  cases c
  · exact ⟨_,computes_caseOf h rfl computes_lit⟩
  · exact ⟨_,computes_caseOf h rfl hb⟩

theorem chosenBranchValue {env s test s₀ branch c d v p}
  (h : done test env (Edges.bool c)) (hb : done branch (.empty :: env) (Edges.bool d))
  (hr : Computes program env (.caseOf s test truth [(0,.lit s₀ Edges.no),(1,branch)] none) v p) :
  v = Edges.bool (c && d) := by
  obtain ⟨_,hc⟩ := doneBoth h hb
  exact computesValueUnique hr hc
theorem returnedCallValue {env s idx args vs d body v w p q}
  (ha : Obtains program env args vs p) (hd : program.defs[idx]? = some d) (hb : d.body = .plain body)
  (hc : Computes program vs body w q)
  (hr : done (.call s idx args) env v) : v = w := by
  obtain ⟨_,hr⟩ := hr
  exact computesValueUnique hr (computes_call ha hd hb hc)

def pairVal (p : Nat × Nat) : Value := signedPair p.1 p.2
def localBool (su sv tu tv : Nat) (u v : Nat × Nat) (e : Edges.Edge) : Bool :=
 markedForward su sv && (markedForward tv tu &&
  (!(su == 1) || (!(tu == 1) || (!(sv == 1) || (!(tv == 1) ||
    decide (v.1 + u.2 + e.b ≤ u.1 + e.a + v.2))))))

theorem localFiniteComputes (q : Input) (e : Edges.Edge)
    (su sv tu tv : Nat) (u v : Nat × Nat)
    (hsu : ck q.S e.u su) (hsv : ck q.S e.v sv)
    (htu : ck q.T e.u tu) (htv : ck q.T e.v tv)
    (hpu : q.P[e.u-1]? = some u) (hpv : q.P[e.v-1]? = some v) :
    done finiteEdgeBody (localEnv q e) (Edges.bool (localBool su sv tu tv u v e)) := by
  have hS₁ : (q.S.map Value.nat)[e.u-1]? = some (.nat su) := by simp [ck] at hsu; simp [hsu]
  have hS₂ : (q.S.map Value.nat)[e.v-1]? = some (.nat sv) := by simp [ck] at hsv; simp [hsv]
  have hT₁ : (q.T.map Value.nat)[e.u-1]? = some (.nat tu) := by simp [ck] at htu; simp [htu]
  have hT₂ : (q.T.map Value.nat)[e.v-1]? = some (.nat tv) := by simp [ck] at htv; simp [htv]
  have hP₁ : (q.P.map pairVal)[e.u-1]? = some (pairVal u) := by simp [hpu]
  have hP₂ : (q.P.map pairVal)[e.v-1]? = some (pairVal v) := by simp [hpv]
  obtain ⟨pf,hf⟩ := forward_computes q.S e.u e.v su sv hsu hsv
  obtain ⟨pb,hb⟩ := backward_computes q.T e.v e.u tv tu htv htu
  unfold finiteEdgeBody localBool
  apply doneLet (v := .nat e.u)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply doneLet (v := .nat e.v)
  · exact ⟨_,computes_get_inside (computes_loc rfl) computes_lit rfl⟩
  apply doneBoth
  · exact ⟨_, computes_call (obtains_cons (computes_loc rfl) (obtains_two (computes_loc rfl) (computes_loc rfl))) rfl rfl hf⟩
  apply doneBoth
  · exact ⟨_, computes_call (obtains_cons (computes_loc rfl) (obtains_two (computes_loc rfl) (computes_loc rfl))) rfl rfl hb⟩
  apply doneSkip
  · exact ⟨_, computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hS₁) computes_lit) rfl rfl (eq_computes su 1)⟩
  apply doneSkip
  · exact ⟨_, computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hT₁) computes_lit) rfl rfl (eq_computes tu 1)⟩
  apply doneSkip
  · exact ⟨_, computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hS₂) computes_lit) rfl rfl (eq_computes sv 1)⟩
  apply doneSkip
  · exact ⟨_, computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hT₂) computes_lit) rfl rfl (eq_computes tv 1)⟩
  exact ⟨_, computes_call (obtains_cons
    (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hP₁)
    (obtains_two (computes_get_inside (computes_loc rfl) (computes_sub (computes_loc rfl) computes_lit) hP₂)
       (computes_get_inside (computes_loc rfl) computes_lit rfl))) rfl rfl (ineq_computes u.1 u.2 v.1 v.2 e.a e.b)⟩

#print axioms localFiniteComputes
#print axioms chosenBranchValue
#print axioms returnedCallValue
end LoomE3.ShortestShelf
namespace LoomE3.ShortestShelf
theorem localBool_sound (q : Input) (e : Edges.Edge) (su sv tu tv : Nat) (u v : Nat × Nat)
    (hsu : ck q.S e.u su) (hsv : ck q.S e.v sv)
    (htu : ck q.T e.u tu) (htv : ck q.T e.v tv)
    (hpu : q.P[e.u-1]? = some u) (hpv : q.P[e.v-1]? = some v)
    (h : localBool su sv tu tv u v e = true) : LocalGood q e := by
  unfold ck at hsu hsv htu htv
  simp only [localBool, Bool.and_eq_true, markedForward, Bool.or_eq_true,
    Bool.not_eq_true, beq_iff_eq, decide_eq_true_eq] at h
  unfold LocalGood Input.markS Input.markT Input.pot
  rw [hsu,hsv,htu,htv,hpu,hpv]
  obtain ⟨hf,hb,hi⟩ := h
  constructor
  · intro hu
    have he : su = 1 := by simpa using hu
    rcases hf with hf | hf
    · simp [he] at hf
    · simpa using hf
  constructor
  · intro hv
    have he : tv = 1 := by simpa using hv
    rcases hb with hb | hb
    · simp [he] at hb
    · simpa using hb
  · intro a b c d
    have h1 : su = 1 := by simpa using a
    have h2 : tu = 1 := by simpa using b
    have h3 : sv = 1 := by simpa using c
    have h4 : tv = 1 := by simpa using d
    have hh : v.1 + u.2 + e.b ≤ u.1 + e.a + v.2 := by simpa [h1,h2,h3,h4] using hi
    exact CertifiedWalk.ineqEncoding u.1 u.2 v.1 v.2 e.a e.b |>.mp hh

def HasFields (q : Input) : Prop :=
 ∀ e ∈ q.G, ∃ (su sv tu tv : Nat) (u v : Nat × Nat),
    ck q.S e.u su ∧ ck q.S e.v sv ∧ ck q.T e.u tu ∧ ck q.T e.v tv ∧
    q.P[e.u-1]? = some u ∧ q.P[e.v-1]? = some v

theorem localFiniteEffect (q : Input) (e : Edges.Edge)
  (h : HasFields q) (he : e ∈ q.G) :
    ∃ b p, Computes program (localEnv q e) finiteEdgeBody (Edges.bool b) p ∧ (b = true → LocalGood q e) := by
  obtain ⟨su,sv,tu,tv,u,v,hsu,hsv,htu,htv,hpu,hpv⟩ := h e he
  obtain ⟨p,hp⟩ := localFiniteComputes q e su sv tu tv u v hsu hsv htu htv hpu hpv
  exact ⟨_,p,hp,localBool_sound q e su sv tu tv u v hsu hsv htu htv hpu hpv⟩

theorem localFiniteEdge_fromFields (q : Input) (h : HasFields q) :
    ∃ good : Edges.Edge → Bool, ∃ pc : Edges.Edge → Pair,
      (∀ e ∈ q.G, Computes program (localEnv q e) finiteEdgeBody (Edges.bool (good e)) (pc e)) ∧
      (∀ e ∈ q.G, good e = true → LocalGood q e) := by
  classical
  have hh : ∀ e : Edges.Edge, ∃ b p, e ∈ q.G →
      Computes program (localEnv q e) finiteEdgeBody (Edges.bool b) p ∧ (b = true → LocalGood q e) := by
    intro e
    by_cases he : e ∈ q.G
    · obtain ⟨b,p,hc,hs⟩ := localFiniteEffect q e h he
      exact ⟨b,p,fun _ => ⟨hc,hs⟩⟩
    · exact ⟨false,⟨0,0⟩,fun hm => False.elim (he hm)⟩
  let g := fun e => Classical.choose (hh e)
  let pc := fun e => Classical.choose (Classical.choose_spec (hh e))
  have hp (e : Edges.Edge) := Classical.choose_spec (Classical.choose_spec (hh e))
  exact ⟨g,pc,fun e he => (hp e he).1,fun e he => (hp e he).2⟩
#print axioms localFiniteEdge_fromFields
end LoomE3.ShortestShelf
