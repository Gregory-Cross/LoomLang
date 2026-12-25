import PolyMain685
namespace LoomE4.Poly682.Valid
open LoomE4.Poly682 LoomE4.Poly682.Arithmetic LoomE4.Poly682.Guards LoomE4.Poly682.Subsets LoomE4.Poly682.Main
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false

/-- The complete source acceptance conditions of every validated factor, including the final degree/product.
Distinct/irreduc calls are actual program-value facts and their polynomial meanings are separate. -/
def validFacts (raw:List Value) (n p M T target:Nat) : List (Nat×Nat)→Nat→Nat→Nat→Prop
 | [],_,d,P => d=n ∧ P=target
 | g::gs,i,d,P =>
   0<g.1 ∧ d+g.1≤n ∧ digitsCode g.2 T M 1 g.1=1 ∧
   program.value 10 [.nat g.2,.nat g.1,.nat p,.nat T]=some (.nat 1) ∧
   program.value 11 [.tuple raw,.nat i,.nat 0,.nat (subCode g.2 0 T p (g.1+1)),.nat p,.nat T]=some (.nat 1) ∧
   validFacts raw n p M T target gs (i+1) (d+g.1) (subCode (P*g.2) 0 T M (d+g.1+1))

theorem validHeadShape (pre rest:List Value)(x:Value)(d P n p M T target:Nat)
  (h:program.value 12 [.tuple (pre++x::rest),.nat pre.length,.nat (pre.length+(rest.length+1)),.nat d,.nat P,.nat n,.nat p,.nat M,.nat T,.nat target]=some (.nat 1)) :
  ∃ dg hp:Nat, x=fval (dg,hp) := by
  have hne:pre.length≠pre.length+(rest.length+1) := by omega
  have hget:(pre++x::rest)[pre.length]?=some x := by simp [List.getElem?_append_right]
  rw [value_plain (d:=def_valid) rfl rfl] at h
  simp only [body_valid,ev_branch,rloc,rlit,rlet,rget,rlen,List.getElem?_cons_zero,List.getElem?_cons_succ,
    Option.bind_some,getEvent,List.getElem?_append_right,List.length_append,branch_nat,ord1,
    hne,hget,List.length_cons,Nat.succ_ne_zero,if_false] at h
  obtain ⟨xs,hx,hl,hh⟩ := (len_guard _ _ _).mp h
  subst x
  rcases xs with _|⟨x1,xs⟩
  · simp at hl
  rcases xs with _|⟨x2,xs⟩
  · simp at hl
  have he:xs=[]:=by simpa using hl
  subst xs
  simp only [rlet,rget,rloc,rlit,ev_branch,List.getElem?_cons_zero,List.getElem?_cons_succ,
    Option.bind_some,getEvent,self_guard] at hh
  obtain ⟨⟨dg,rfl⟩,⟨hp,rfl⟩,_⟩:=hh
  exact ⟨dg,hp,rfl⟩

theorem validStepTyped (pre rest:List Value)(g:Nat×Nat)(d P n p M T target:Nat)
  (h:program.value 12 [.tuple (pre++fval g::rest),.nat pre.length,.nat (pre.length+(rest.length+1)),.nat d,.nat P,.nat n,.nat p,.nat M,.nat T,.nat target]=some (.nat 1)) :
  0<g.1 ∧ d+g.1≤n ∧ digitsCode g.2 T M 1 g.1=1 ∧
  program.value 10 [.nat g.2,.nat g.1,.nat p,.nat T]=some (.nat 1) ∧
  program.value 11 [.tuple (pre++fval g::rest),.nat pre.length,.nat 0,.nat (subCode g.2 0 T p (g.1+1)),.nat p,.nat T]=some (.nat 1) ∧
  program.value 12 [.tuple (pre++fval g::rest),.nat (pre.length+1),.nat (pre.length+(rest.length+1)),
    .nat (d+g.1),.nat (subCode (P*g.2) 0 T M (d+g.1+1)),.nat n,.nat p,.nat M,.nat T,.nat target]=some (.nat 1) := by
  rw [value_plain (d:=def_valid) rfl rfl] at h
  simpa [body_valid,ev_branch,rlet,rget,rlen,rloc,rlit,rcall,rprim,evs,fval,primEvent,getEvent,lengthEvent,
    digitsValue,normValue,guard_value,if_yes_zero,if_zero_yes,List.getElem?_append_right] using h

theorem validAll (pre rest:List Value)(d P n p M T target:Nat)
  (h:program.value 12 [.tuple (pre++rest),.nat pre.length,.nat (pre.length+rest.length),.nat d,.nat P,.nat n,.nat p,.nat M,.nat T,.nat target]=some (.nat 1)) :
  ∃ gs:List (Nat×Nat), rest=gs.map fval ∧ validFacts (pre++rest) n p M T target gs pre.length d P := by
  induction rest generalizing pre d P with
  | nil =>
    refine ⟨[],rfl,?_⟩
    rw [value_plain (d:=def_valid) rfl rfl] at h
    simpa [body_valid,ev_branch,rlet,rget,rlen,rloc,rlit,rcall,rprim,evs,validFacts,
      if_yes_zero,if_zero_yes] using h
  | cons x xs ih =>
    have hh : program.value 12 [.tuple (pre++x::xs),.nat pre.length,.nat (pre.length+(xs.length+1)),.nat d,.nat P,.nat n,.nat p,.nat M,.nat T,.nat target]=some (.nat 1) := h
    obtain ⟨dg,hp,hx⟩:=validHeadShape pre xs x d P n p M T target hh
    let g:Nat×Nat := (dg,hp)
    have hx' : x=fval g := hx
    subst x
    obtain ⟨hd,hnew,hvalid,hirred,hdist,hnext⟩:=validStepTyped pre xs g d P n p M T target hh
    have hrec:program.value 12 [.tuple ((pre++[fval g])++xs),.nat (pre++[fval g]).length,.nat ((pre++[fval g]).length+xs.length),.nat (d+g.1),.nat (subCode (P*g.2) 0 T M (d+g.1+1)),.nat n,.nat p,.nat M,.nat T,.nat target]=some (.nat 1) := by
      have hl:(pre++[fval g]).length+xs.length=pre.length+(xs.length+1):=by simp;omega
      rw [hl]
      simpa [List.append_assoc,List.length_append] using hnext
    obtain ⟨gs,hxs,hfacts⟩:=ih (pre++[fval g]) _ _ hrec
    refine ⟨g::gs,by simp [hxs,g],?_⟩
    exact ⟨hd,hnew,hvalid,hirred,hdist,by simpa [List.append_assoc,List.length_append,g] using hfacts⟩

#print axioms validHeadShape
#print axioms validStepTyped
#print axioms validAll
end LoomE4.Poly682.Valid
