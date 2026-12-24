import Shelf.Walk.ValueArrays
namespace LoomE3.ShortestShelf
open Edges CertifiedWalk
set_option maxRecDepth 30000
set_option linter.unusedSimpArgs false
def ck (A : List Nat) (u x : Nat) : Prop := A[u-1]?=some x
def markedForward (x y : Nat) : Bool := !(x==1) || y==1
def pairVal (p:Nat×Nat) : Value := .tuple [.nat p.1,.nat p.2]
def localBool (su sv tu tv : Nat) (u v : Nat × Nat) (e : Edges.Edge) : Bool :=
 markedForward su sv && (markedForward tv tu &&
  (!(su == 1) || (!(tu == 1) || (!(sv == 1) || (!(tv == 1) ||
    decide (v.1 + u.2 + e.b ≤ u.1 + e.a + v.2))))))
def LocalGood (q : Input) (e : Edges.Edge) : Prop :=
 (q.markS e.u → q.markS e.v) ∧ (q.markT e.v → q.markT e.u) ∧
 (q.markS e.u → q.markT e.u → q.markS e.v → q.markT e.v →
 q.pot e.v - q.pot e.u ≤ (↑e.a : Int)-(↑e.b : Int))
def HasFields (q : Input) : Prop :=
 ∀ e ∈ q.G, ∃ (su sv tu tv : Nat) (u v : Nat × Nat),
    ck q.S e.u su ∧ ck q.S e.v sv ∧ ck q.T e.u tu ∧ ck q.T e.v tv ∧
    q.P[e.u-1]? = some u ∧ q.P[e.v-1]? = some v

theorem mask_get (A:List Nat) (u x:Nat) (h:ck A u x) :
    (getEvent (maskVal A) (.nat (u-1))).2 = .nat x := by
  unfold ck at h; simp [maskVal,get_nat,List.getElem?_map,h]
theorem pot_get (A:List (Nat×Nat)) (u:Nat) (x:Nat×Nat) (h:A[u-1]?=some x) :
    (getEvent (potsVal A) (.nat (u-1))).2 = pairVal x := by
  simp [potsVal,get_nat,List.getElem?_map,h,pairVal]

theorem forward_value (A:List Nat) (u v x y:Nat) (hx:ck A u x) (hy:ck A v y) :
    program.value 11 [maskVal A,.nat u,.nat v] = some (Edges.bool (markedForward x y)) := by
  rw [forward_def,forwardBody]
  simp only [ev,evs,evArms,evElse,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,sub_nat,mask_get A u x hx,mask_get A v y hy,eq_value,truth]
  cases h:x==1 <;> simp [h,markedForward,Edges.bool,Value.empty,truth]

theorem backward_value (A:List Nat) (u v x y:Nat) (hx:ck A u x) (hy:ck A v y) :
    program.value 0 [maskVal A,.nat u,.nat v] = some (Edges.bool (markedForward y x)) := by
  rw [backward_def,backwardBody]
  simp only [ev,evs,evArms,evElse,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,sub_nat,mask_get A u x hx,mask_get A v y hy,eq_value,truth]
  cases h:y==1 <;> simp [h,markedForward,Edges.bool,Value.empty,truth]

theorem ineq_value (u v w:Nat×Nat) :
    program.value 12 [pairVal u,pairVal v,pairVal w] =
    some (Edges.bool (decide (v.1+u.2+w.2≤u.1+w.1+v.2))) := by
  rw [ineq_def,ineqBody]
  simp [ev,evs,evArms,evElse,pairVal,get_first,get_second,add_nat,le_value]

theorem finiteEdge_value (q:Input) (e:Edges.Edge) (su sv tu tv:Nat) (u v:Nat×Nat)
    (hsu:ck q.S e.u su) (hsv:ck q.S e.v sv) (htu:ck q.T e.u tu) (htv:ck q.T e.v tv)
    (hpu:q.P[e.u-1]?=some u) (hpv:q.P[e.v-1]?=some v) :
    program.value 10 [e.value,maskVal q.S,maskVal q.T,potsVal q.P] =
    some (Edges.bool (localBool su sv tu tv u v e)) := by
  rw [finiteEdge_def,finiteEdgeBody]
  rcases e with ⟨a,b,c,d⟩
  cases h1:su==1 <;> cases h2:sv==1 <;> cases h3:tu==1 <;> cases h4:tv==1 <;>
    simp (config := {maxSteps:=1000000}) [ev,evs,evArms,evElse,Edges.Edge.value,get_first,get_second,
      sub_nat,mask_get _ _ _ hsu,mask_get _ _ _ hsv,mask_get _ _ _ htu,mask_get _ _ _ htv,
      pot_get _ _ _ hpu,pot_get _ _ _ hpv,forward_value _ _ _ _ _ hsu hsv,backward_value _ _ _ _ _ htu htv,
      eq_value,h1,h2,h3,h4,localBool,markedForward,Edges.bool,Value.empty,truth,pairVal,ineq_value,get_nat]
  exact ineq_value u v (c,d)

theorem localBool_sound (q : Input) (e : Edges.Edge) (su sv tu tv : Nat) (u v : Nat × Nat)
    (hsu : ck q.S e.u su) (hsv : ck q.S e.v sv)
    (htu : ck q.T e.u tu) (htv : ck q.T e.v tv)
    (hpu : q.P[e.u-1]? = some u) (hpv : q.P[e.v-1]? = some v)
    (h : localBool su sv tu tv u v e = true) : LocalGood q e := by
  unfold ck at hsu hsv htu htv
  simp only [localBool, Bool.and_eq_true, markedForward, Bool.or_eq_true,
    beq_iff_eq, decide_eq_true_eq] at h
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

theorem fieldsOfGoodLengths (q : Input)
    (hg : q.G.all (Edge.good q.n) = true)
    (hs : q.S.length = q.n) (ht : q.T.length = q.n) (hp : q.P.length = q.n) :
    HasFields q := by
  intro e he
  obtain ⟨⟨hu,hu'⟩,⟨hv,hv'⟩,hn⟩ := Edge.good_iff.1 (List.all_eq_true.1 hg e he)
  have hsu : e.u-1 < q.S.length := by omega
  have hsv : e.v-1 < q.S.length := by omega
  have htu : e.u-1 < q.T.length := by omega
  have htv : e.v-1 < q.T.length := by omega
  have hpu : e.u-1 < q.P.length := by omega
  have hpv : e.v-1 < q.P.length := by omega
  exact ⟨q.S[e.u-1], q.S[e.v-1],q.T[e.u-1],q.T[e.v-1],q.P[e.u-1],q.P[e.v-1],
    List.getElem?_eq_getElem hsu,List.getElem?_eq_getElem hsv,List.getElem?_eq_getElem htu,
    List.getElem?_eq_getElem htv,List.getElem?_eq_getElem hpu,List.getElem?_eq_getElem hpv⟩

theorem edgesFinite_value (q:Input) (good:Edges.Edge→Bool)
    (H:∀ e∈q.G,program.value 10 [e.value,maskVal q.S,maskVal q.T,potsVal q.P]=some (Edges.bool (good e)))
    (i:Nat) (hi:i≤q.G.length) :
    program.value 5 [q.graph,.nat q.G.length,.nat i,maskVal q.S,maskVal q.T,potsVal q.P] =
    some (Edges.bool ((q.G.drop i).all good)) := by
  rw [edgesFinite_def,edgesFiniteBody]
  by_cases h:i<q.G.length
  · have hg:=graph_get h
    change (getEvent q.graph (.nat i)).2=q.G[i].value at hg
    have he:=H q.G[i] (List.getElem_mem _)
    have hr:=edgesFinite_value q good H (i+1) (by omega)
    simp only [ev,evs,evArms,evElse,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,primEvent,orderOf,order,h,ite_true,truth,hg,he,hr]
    rw [List.drop_eq_getElem_cons h,List.all_cons]
    cases hx:good q.G[i] <;> simp [hx,Edges.bool,Value.empty,truth]
  · have he:i=q.G.length:=by omega
    subst i
    simp [ev,evs,evArms,evElse,primEvent,orderOf,order,Edges.bool,Value.empty]
termination_by q.G.length-i

theorem edgesForward_value (q:Input) (good:Edges.Edge→Bool)
    (H:∀ e∈q.G,program.value 11 [maskVal q.S,.nat e.u,.nat e.v]=some (Edges.bool (good e)))
    (i:Nat) (hi:i≤q.G.length) :
    program.value 6 [q.graph,.nat q.G.length,.nat i,maskVal q.S] =
    some (Edges.bool ((q.G.drop i).all good)) := by
  rw [edgesForward_def,edgesForwardBody]
  by_cases h:i<q.G.length
  · have hg:=graph_get h
    change (getEvent q.graph (.nat i)).2=q.G[i].value at hg
    have he:=H q.G[i] (List.getElem_mem _)
    have hr:=edgesForward_value q good H (i+1) (by omega)
    simp only [ev,evs,evArms,evElse,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,primEvent,orderOf,order,h,ite_true,truth,hg,Edges.Edge.value,get_first,get_second,he,hr]
    rw [List.drop_eq_getElem_cons h,List.all_cons]
    cases hx:good q.G[i] <;> simp [hx,Edges.bool,Value.empty,truth,Edges.Edge.value] at *
  · have he:i=q.G.length:=by omega
    subst i
    simp [ev,evs,evArms,evElse,primEvent,orderOf,order,Edges.bool,Value.empty]
termination_by q.G.length-i

#print axioms edgesFinite_value
#print axioms edgesForward_value
end LoomE3.ShortestShelf
