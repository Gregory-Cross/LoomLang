import Shelf4.Reading
namespace LoomE4.ShelfGraph
def tr (j:Nat):Value := .case ⟨"truth",2⟩ j (.tuple [])
def ask (i j k:Nat) (x y:Value) : Option Value := cmp x y (some (tr i)) (some (tr j)) (some (tr k))
theorem ev_two {call:Nat→List Value→Option Value} {env:List Value} {s:Site} {e a b:Expr} :
 ev call env (.caseOf s e ⟨"truth",2⟩ [(0,a),(1,b)] none) =
 (ev call env e).bind (fun w=>onCase ⟨"truth",2⟩ w (fun v j=>
 if 0=j then ev call (v::env) a else if 1=j then ev call (v::env) b else none)) := by rw [ev_on];rfl
macro "reads" : tactic => `(tactic| simp (config := {maxSteps := 2000000}) (disch := decide) only [ev_loc, ev_lit, ev_let, ev_call, ev_tup, ev_prim, ev_len, ev_get,
  ev_two, ev_onLoc, ev_onCall, ev_cmp, ev_test, evs, evArms, Option.bind_some, List.getElem?_cons_zero, List.getElem?_cons_succ])
theorem ev_ask {x y:Value} : cmp x y (some (tr i)) (some (tr j)) (some (tr k))=ask i j k x y := rfl
theorem eq_ask {m n:Nat}:ask 0 1 0 (.nat m) (.nat n)=some (if m=n then tr 1 else tr 0) := by
  by_cases h:m<n
  · simp [ask,cmp_nat,h,Nat.ne_of_lt h]
  · by_cases he:m=n <;> simp [ask,cmp_nat,h,he]
theorem get_inside {vs:List Value} {i:Nat} {v:Value} (h:vs[i]?=some v): (getEvent (.tuple vs) (.nat i)).2=v := by simp [get_nat,h]
theorem list_of {vs:List Value} {f:Nat→Value} {Q:Nat→Nat→Prop}
 (h:∀ i,i<vs.length→∃ r,vs[i]?=some (f r)∧Q i r) :
 ∃ rs:List Nat,vs=rs.map f∧∀ i r,rs[i]?=some r→Q i r := by
 induction vs generalizing Q with
 | nil=>exact ⟨[],rfl,by simp⟩
 | cons v vs ih=>
   obtain ⟨r,hr,hq⟩:=h 0 (by simp)
   simp at hr
   subst v
   obtain ⟨rs,he,hs⟩:=ih (Q:=fun i r=>Q (i+1) r) (fun i hi=>by simpa using h (i+1) (by simp;omega))
   refine ⟨r::rs,by simp [he],?_⟩
   intro i x hx
   cases i with
   | zero=>simp at hx; simpa [← hx] using hq
   | succ i=>exact hs i x (by simpa using hx)
theorem is_if {S:Value→Prop} (hS:¬S .none) {o a b:Option Value} :
 Is S (o.bind fun w=>onCase ⟨"truth",2⟩ w fun _ j=>if 0=j then a else if 1=j then b else none) ↔
 ((Is (fun w=>∃ p,w=Value.case ⟨"truth",2⟩ 0 p) o ∧ Is S a) ∨ (Is Yes o ∧ Is S b)) := by
 simp only [is_bind,is_onCase hS]
 constructor
 · rintro ⟨_,ho,j,v,rfl,h⟩
   split at h
   · rename_i hj; subst j; exact Or.inl ⟨⟨_,ho,v,rfl⟩,h⟩
   · split at h
     · rename_i hj; subst j; exact Or.inr ⟨⟨_,ho,v,rfl⟩,h⟩
     · exact False.elim (is_none h)
 · rintro (⟨⟨_,ho,v,rfl⟩,h⟩|⟨⟨_,ho,v,rfl⟩,h⟩)
   · exact ⟨_,ho,0,v,rfl,h⟩
   · exact ⟨_,ho,1,v,rfl,h⟩
theorem eq_yes {x y:Value}:Is Yes (ask 0 1 0 x y) ↔ ∃ m n,x=.nat m∧y=.nat n∧m=n := by
 simp [ask,is_cmp not_yes_none,is_some,tr,not_yes_no,yes_yes]
theorem le_yes {x y:Value}:Is Yes (ask 1 1 0 x y) ↔ ∃ m n,x=.nat m∧y=.nat n∧m≤n := by
 simp [ask,is_cmp not_yes_none,is_some,tr,not_yes_no,yes_yes,Nat.le_iff_lt_or_eq]
theorem lt_yes {x y:Value}:Is Yes (ask 1 0 0 x y) ↔ ∃ m n,x=.nat m∧y=.nat n∧m<n := by
 simp [ask,is_cmp not_yes_none,is_some,tr,not_yes_no,yes_yes]
theorem eq_no {x y:Value}:Is (fun w=>∃ p,w=Value.case ⟨"truth",2⟩ 0 p) (ask 0 1 0 x y) ↔ ∃ m n,x=.nat m∧y=.nat n∧m≠n := by
 have hn:¬(∃ p,Value.none=Value.case ⟨"truth",2⟩ 0 p):=by simp [Value.none,option]
 simp [ask,is_cmp (S:=fun w=>∃ p,w=Value.case ⟨"truth",2⟩ 0 p) hn,is_some,tr]
 constructor <;> rintro ⟨m,n,hx,hy,h⟩ <;> exact ⟨m,n,hx,hy,by omega⟩
theorem lt_no {x y:Value}:Is (fun w=>∃ p,w=Value.case ⟨"truth",2⟩ 0 p) (ask 1 0 0 x y) ↔ ∃ m n,x=.nat m∧y=.nat n∧n≤m := by
 have hn:¬(∃ p,Value.none=Value.case ⟨"truth",2⟩ 0 p):=by simp [Value.none,option]
 simp [ask,is_cmp (S:=fun w=>∃ p,w=Value.case ⟨"truth",2⟩ 0 p) hn,is_some,tr]
 constructor <;> rintro ⟨m,n,hx,hy,h⟩ <;> exact ⟨m,n,hx,hy,by omega⟩
end LoomE4.ShelfGraph
