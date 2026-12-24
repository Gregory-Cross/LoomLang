import PlanarCheck
namespace LoomE3.ShelfPlanar
open LoomE3.Invert
set_option maxRecDepth 20000
set_option maxHeartbeats 20000000

def GuardFacts (n : Nat) (G : List Value) (R D H A : List Value) : Prop :=
  R.length=n ∧ D.length=G.length+G.length ∧ A.length=n ∧ H.length≤G.length+G.length ∧
  (∃ p, Eval program [.tuple A,.nat n,.nat G.length,.nat 0] forestRowsBody (.case truth 1 p)) ∧
  (∃ p, Eval program [.tuple A,.tuple G,.nat n,.nat G.length,.nat 0] forestLinksBody (.case truth 1 p)) ∧
  (∃ p, Eval program [.tuple G,.tuple A,.tuple D,.tuple R,.tuple H,.nat G.length,.nat 0] edgeDartsBody (.case truth 1 p)) ∧
  (∃ p, Eval program [.tuple R,.tuple D,.nat (G.length+G.length),.nat n,.nat 0] rotationsBody (.case truth 1 p)) ∧
  (∃ p, Eval program [.tuple H,.tuple R,.tuple D,.nat (G.length+G.length),.nat H.length,.nat 0] facesBody (.case truth 1 p)) ∧
  (∃ p, Eval program [.tuple A,.tuple G,.tuple H,.tuple D,.nat n,.nat G.length,.nat H.length,.nat 0] eulerBody (.case truth 1 p))

theorem planInv (n : Nat) (G : List Value) (cert : Value)
    (h : Eval program [.tuple G,.nat n,.nat G.length,cert] planBody yes) :
    ∃ (R D H A : List Value), cert=.tuple [.tuple R,.tuple D,.tuple H,.tuple A] ∧ GuardFacts n G R D H A := by
  have hf := yesNotFalse
  have hn := yesNotNone
  obtain ⟨p0,h0,h⟩ := guardInv h hf hn
  obtain ⟨l,hl,hlit,rfl⟩ := eqCallInv h0
  have he := litInv hlit
  cases he
  obtain ⟨xs,hx,hlen⟩ := lengthNatural hl
  have hin := knownLoc hx rfl
  subst cert
  rcases xs with _|⟨Rv,xs⟩
  · simp at hlen
  rcases xs with _|⟨Dv,xs⟩
  · simp at hlen
  rcases xs with _|⟨Hv,xs⟩
  · simp at hlen
  rcases xs with _|⟨Av,xs⟩
  · simp at hlen
  have hz:xs.length=0 := by change xs.length+1+1+1+1=4 at hlen; omega
  have hz := List.length_eq_zero_iff.mp hz
  subst xs
  obtain ⟨r0,hg,h⟩ := letInv h
  have hr0 := knownGet hg rfl rfl
  subst r0
  obtain ⟨d0,hg,h⟩ := letInv h
  have hd0 := knownGet hg rfl rfl
  subst d0
  obtain ⟨h0,hg,h⟩ := letInv h
  have hh0 := knownGet hg rfl rfl
  subst h0
  obtain ⟨a0,hg,h⟩ := letInv h
  have ha0 := knownGet hg rfl rfl
  subst a0
  obtain ⟨nd,hnd,h⟩ := letInv h
  obtain ⟨m1,m2,h1,h2,h3⟩ := primInv hnd
  have hm1 := knownLoc h1 rfl
  have hm2 := knownLoc h2 rfl
  subst m1; subst m2
  subst nd
  obtain ⟨nh,hnh,h⟩ := letInv h
  obtain ⟨p1,h1,h⟩ := guardInv h hf hn
  obtain ⟨nr,hr,hnr,rfl⟩ := eqCallInv h1
  have hnr' := knownLoc hnr rfl
  cases hnr'
  obtain ⟨R,hr,hR⟩ := lengthNatural hr
  have hRv := knownLoc hr rfl
  subst Rv
  obtain ⟨p2,h2,h⟩ := guardInv h hf hn
  obtain ⟨nd0,hd,hnd0,rfl⟩ := eqCallInv h2
  have hnd0' := knownLoc hnd0 rfl
  cases hnd0'
  obtain ⟨D,hd,hD⟩ := lengthNatural hd
  have hDv := knownLoc hd rfl
  subst Dv
  obtain ⟨p3,h3,h⟩ := guardInv h hf hn
  obtain ⟨na,ha,hna,rfl⟩ := eqCallInv h3
  have hna' := knownLoc hna rfl
  cases hna'
  obtain ⟨A,ha,hA⟩ := lengthNatural ha
  have hAv := knownLoc ha rfl
  subst Av
  obtain ⟨p4,h4,h⟩ := guardInv h hf hn
  obtain ⟨nh0,hnh0,rfl⟩ := natokCallInv h4
  have hnh0' := knownLoc hnh0 rfl
  subst nh
  obtain ⟨H,hh,hH⟩ := lengthNatural hnh
  have hHv := knownLoc hh rfl
  subst Hv
  subst nh0
  obtain ⟨p5,h5,h⟩ := guardInv h hf hn
  obtain ⟨a,b,ha,hb,hle,rfl⟩ := leCallInv h5
  have ha' := knownLoc ha rfl
  have hb' := knownLoc hb rfl
  cases ha'; cases hb'
  obtain ⟨p6,h6,h⟩ := guardInv h hf hn
  obtain ⟨ws,has,ht⟩ := callInv h6
  have he : ws=[.tuple A,.nat n,.nat G.length,.nat 0] := by
    apply argsValues has
    exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit .nil)))
  subst ws
  have hfr := plainInv (d:=forestRowsDef) rfl rfl ht
  obtain ⟨p7,h7,h⟩ := guardInv h hf hn
  obtain ⟨ws,has,ht⟩ := callInv h7
  have he : ws=[.tuple A,.tuple G,.nat n,.nat G.length,.nat 0] := by
    apply argsValues has
    exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit .nil))))
  subst ws
  have hfl := plainInv (d:=forestLinksDef) rfl rfl ht
  obtain ⟨p8,h8,h⟩ := guardInv h hf hn
  obtain ⟨ws,has,ht⟩ := callInv h8
  have he : ws=[.tuple G,.tuple A,.tuple D,.tuple R,.tuple H,.nat G.length,.nat 0] := by
    apply argsValues has
    exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit .nil))))))
  subst ws
  have hed := plainInv (d:=edgeDartsDef) rfl rfl ht
  obtain ⟨p9,h9,h⟩ := guardInv h hf hn
  obtain ⟨ws,has,ht⟩ := callInv h9
  have he : ws=[.tuple R,.tuple D,.nat (G.length+G.length),.nat n,.nat 0] := by
    apply argsValues has
    exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit .nil))))
  subst ws
  have hrot := plainInv (d:=rotationsDef) rfl rfl ht
  obtain ⟨p10,h10,h⟩ := guardInv h hf hn
  obtain ⟨ws,has,ht⟩ := callInv h10
  have he : ws=[.tuple H,.tuple R,.tuple D,.nat (G.length+G.length),.nat H.length,.nat 0] := by
    apply argsValues has
    exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit .nil)))))
  subst ws
  have hface := plainInv (d:=facesDef) rfl rfl ht
  obtain ⟨p11,h11,h⟩ := guardInv h hf hn
  obtain ⟨ws,has,ht⟩ := callInv h11
  have he : ws=[.tuple A,.tuple G,.tuple H,.tuple D,.nat n,.nat G.length,.nat H.length,.nat 0] := by
    apply argsValues has
    exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit .nil)))))))
  subst ws
  have heu := plainInv (d:=eulerDef) rfl rfl ht
  exact ⟨R,D,H,A,rfl,hR,hD,hA,hle,⟨p6,hfr⟩,⟨p7,hfl⟩,⟨p8,hed⟩,⟨p9,hrot⟩,⟨p10,hface⟩,⟨p11,heu⟩⟩

theorem wholePlanGuards {input : Value} {σ : Schedule} {grant : Pair} {o : Outcome}
    (h : Runs program σ input grant o) (hy:o.result=.returned yes) :
    ∃ (n : Nat) (G R D H A : List Value) (p : Value),
      input=.tuple [.nat n,.tuple G,.nat 0,.tuple [.tuple R,.tuple D,.tuple H,.tuple A]] ∧
      Eval program [.tuple G,.nat n,.nat G.length,.nat 0] edgesValidBody (.case truth 1 p) ∧ GuardFacts n G R D H A := by
  obtain ⟨n,G,cert,p,hshape,he,hp⟩ := wholeCheckInv h hy
  obtain ⟨R,D,H,A,rfl,hg⟩ := planInv n G cert hp
  exact ⟨n,G,R,D,H,A,p,hshape,he,hg⟩
#print axioms planInv
#print axioms wholePlanGuards
end LoomE3.ShelfPlanar
