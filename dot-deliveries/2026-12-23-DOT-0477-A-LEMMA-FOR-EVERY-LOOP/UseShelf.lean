import ContextLoop
import Shelf

namespace LoomE3.Loop477
open Card470

def se (s : String) : Site := ⟨"edgesValid", s⟩
def tc : Choice := ⟨"truth",2⟩
def truthVal (j : Nat) : Value := .case tc j .empty
def edgeEnv (es : List Value) (n m i : Nat) : List Value :=
  [.tuple es, .nat n, .nat m, .nat i]

def edgeTest : Expr := .prim (se "s001") .compare (.loc (se "s002") 3) (.loc (se "s003") 2)
def edgeCheck : Expr := .call (se "s005") 4 [
  .get (se "s006") (.loc (se "s007") 1) (.loc (se "s008") 4), .loc (se "s009") 2]
def edgeArgs : List Expr := [.loc (se "s012") 2, .loc (se "s013") 3, .loc (se "s014") 4,
  .prim (se "s015") .add (.loc (se "s016") 5) (.lit (se "s017") (.nat 1))]
def edgeRec : Expr := .call (se "s011") 7 edgeArgs
def edgeBranch : Expr := .caseOf (se "s004") edgeCheck tc
  [(0,.lit (se "s010") (truthVal 0)),(1,edgeRec)] none
def edgeBody : Expr := .caseOf (se "s000") edgeTest order
  [(0,edgeBranch),(1,.lit (se "s018") (truthVal 1)),(2,.lit (se "s019") (truthVal 0))] none

theorem body_exact : d_edgesValid.body = .plain edgeBody := rfl

def eTestP (m i : Nat) : Pair := localQuote.price + localQuote.price + (compareQuote i m).price
def eArgsP (i : Nat) : Pair :=
  localQuote.price + (localQuote.price + (localQuote.price + (localQuote.price + literalQuote.price + (addQuote i 1).price)))

def eTurnP (m : Nat) (checkP : Nat → Pair) (i : Nat) :=
  eTestP m i + (checkP i + (eArgsP i + callQuote.price))
def eStopP (m : Nat) (checkP : Nat → Pair) (i : Nat) :=
  if i = m then eTestP m i + literalQuote.price
  else eTestP m i + (checkP i + literalQuote.price)

theorem edge_test (es : List Value) (n m i : Nat) :
    Computes shelf (edgeEnv es n m i) edgeTest (orderOf i m) (eTestP m i) :=
  computes_compare (computes_loc rfl) (computes_loc rfl)

theorem edge_args (es : List Value) (n m i : Nat) :
    Obtains shelf (.empty :: .empty :: edgeEnv es n m i) edgeArgs (edgeEnv es n m (i+1)) (eArgsP i) :=
  obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl) (obtains_two
    (computes_loc rfl) (computes_add (computes_loc rfl) computes_lit)))

def edgeValidBody : Expr := match d_edgeValid.body with
  | .plain e => e
  | .ruled _ => .lit (se "unreachable") .none

theorem edgeValid_body_exact : d_edgeValid.body = .plain edgeValidBody := rfl

def checkPrice (i : Nat) (p : Pair) :=
  ((localQuote.price + localQuote.price + Quote.price (.known .getInside (2+bits i) 0)) +
    localQuote.price) + callQuote.price + p

/-- Discharge the get, read and call portion of edgeCheck. The only
    remaining hypothesis is the actual d_edgeValid's body. -/
theorem edge_check_lift (es : List Value) (n m i : Nat) (v w : Value) (p : Pair)
    (hi : es[i]? = some v)
    (hv : Computes shelf [v,.nat n] edgeValidBody w p) :
    Computes shelf (.empty :: edgeEnv es n m i) edgeCheck w (checkPrice i p) :=
  computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_loc rfl) hi)
    (computes_loc rfl)) rfl edgeValid_body_exact hv

/-- Exact actual-loop result/price, conditional only on edgeCheck (one bound
    nonrecursive call expression) at each visited index. stopAt is m if all
    checks pass, otherwise the index of the first failed edge check. -/
theorem edges_valid_checked (es : List Value) (n m stopAt : Nat) (checkP : Nat → Pair)
    (hlim : stopAt ≤ m)
    (hpass : ∀ i, i < stopAt →
      Computes shelf (.empty :: edgeEnv es n m i) edgeCheck (truthVal 1) (checkP i))
    (hfail : stopAt < m →
      Computes shelf (.empty :: edgeEnv es n m stopAt) edgeCheck (truthVal 0) (checkP stopAt))
    (i k : Nat) (h : i+k=stopAt) :
    Computes shelf (edgeEnv es n m i) edgeBody (truthVal (if stopAt=m then 1 else 0))
      (prefixPrice (·+1) (eTurnP m checkP) (eStopP m checkP) k i) := by
  apply context_countdown (env := edgeEnv es n m)
    (I := fun k i => i+k=stopAt) (next := (·+1)) (result := fun _ => truthVal (if stopAt=m then 1 else 0))
  · intro j hj
    have hj' : j = stopAt := by omega
    subst j
    by_cases he : stopAt = m
    · rw [he]
      simp only [eStopP, if_pos rfl]
      have ht := edge_test es n m m
      have hov : orderOf m m = .case order 1 .empty := by simp [orderOf]
      rw [hov] at ht
      exact computes_caseOf ht (env' := .empty :: edgeEnv es n m m) (e' := .lit (se "s018") (truthVal 1)) rfl computes_lit
    · have hl : stopAt < m := by omega
      have ht := edge_test es n m stopAt
      have hov : orderOf stopAt m = .case order 0 .empty := by simp [orderOf,hl]
      rw [hov] at ht
      simp only [eStopP, if_neg he]
      exact computes_caseOf ht rfl (computes_caseOf (hfail hl) rfl computes_lit)
  · intro j i' hi
    have hsmall : i' < stopAt := by omega
    have hlt : i' < m := by omega
    refine ⟨by omega, ?_⟩
    intro v p hrec
    have ht := edge_test es n m i'
    have hov : orderOf i' m = .case order 0 .empty := by simp [orderOf,hlt]
    rw [hov] at ht
    have hc : Computes shelf (.empty :: .empty :: edgeEnv es n m i') edgeRec v (eArgsP i' + callQuote.price + p) :=
      computes_call (edge_args es n m i') rfl (body_exact) hrec
    refine (computes_caseOf ht rfl (computes_caseOf (hpass i' hsmall) rfl hc)).cast ?_
    simp only [eTurnP, Pair.add_assoc']
  · exact h

/-- Directly names the actual definition and exact price on its ordinary
    mathematical domain, not a recreated edge walker. -/
theorem actual_edges_valid (es : List Value) (n stopAt : Nat)
    (checkP : Nat → Pair) (hlim : stopAt ≤ es.length)
    (hpass : ∀ i, i < stopAt →
      Computes shelf (.empty :: edgeEnv es n es.length i) edgeCheck (truthVal 1) (checkP i))
    (hfail : stopAt < es.length →
      Computes shelf (.empty :: edgeEnv es n es.length stopAt) edgeCheck (truthVal 0) (checkP stopAt)) :
    Computes shelf (edgeEnv es n es.length 0) edgeBody
      (truthVal (if stopAt=es.length then 1 else 0))
      (prefixPrice (·+1) (eTurnP es.length checkP) (eStopP es.length checkP) stopAt 0) :=
  edges_valid_checked es n es.length stopAt checkP hlim hpass hfail 0 stopAt (by omega)

/-- The actual loop, assuming only the exact evaluations of edgeValid
    on each passed edge and on the first failed edge. -/
theorem actual_edges_valid_from_edgeValid (es : List Value) (n stopAt : Nat)
    (p : Nat → Pair) (hlim : stopAt ≤ es.length)
    (hpass : ∀ i (hi : i < stopAt), Computes shelf [es[i]'(by omega), .nat n]
      edgeValidBody (truthVal 1) (p i))
    (hfail : ∀ hi : stopAt < es.length, Computes shelf [es[stopAt]'hi, .nat n]
      edgeValidBody (truthVal 0) (p stopAt)) :
    Computes shelf (edgeEnv es n es.length 0) edgeBody
      (truthVal (if stopAt=es.length then 1 else 0))
      (prefixPrice (·+1) (eTurnP es.length (fun i => checkPrice i (p i)))
        (eStopP es.length (fun i => checkPrice i (p i))) stopAt 0) := by
  apply actual_edges_valid es n stopAt _ hlim
  · intro i hi
    exact edge_check_lift es n es.length i _ _ _ (List.getElem?_eq_getElem (by omega)) (hpass i hi)
  · intro hi
    exact edge_check_lift es n es.length stopAt _ _ _ (List.getElem?_eq_getElem hi) (hfail hi)

#print axioms edge_check_lift
#print axioms edges_valid_checked
#print axioms actual_edges_valid
#print axioms actual_edges_valid_from_edgeValid
end LoomE3.Loop477
