import PlanarDartMeta
namespace LoomE3.ShelfPlanar
open LoomE3.Invert
set_option maxRecDepth 20000
set_option maxHeartbeats 20000000
def EdgeDartFacts (G A D R H : List Value) (i : Nat) : Prop :=
  ∀ j, i≤j → j<G.length → ∃ u v ru du eu rv dv ev : Nat,
    G[j]?=some (.tuple [.nat u,.nat v]) ∧
    A[u]?=some (.tuple [.nat ru,.nat du,.nat eu]) ∧ A[v]?=some (.tuple [.nat rv,.nat dv,.nat ev]) ∧
    ru=rv ∧ DartMetaFact D R H (j+j) u (j+j+1) ∧ DartMetaFact D R H (j+j+1) v (j+j)

theorem edgeDartsInv (G A D R H : List Value) (i : Nat) (p : Value)
    (hi:i≤G.length) (hA:ForestRows A G.length 0) (hG:EdgeRows G A.length 0)
    (h:Eval program [.tuple G,.tuple A,.tuple D,.tuple R,.tuple H,.nat G.length,.nat i] edgeDartsBody (.case truth 1 p)) :
    EdgeDartFacts G A D R H i := by
  have aux : ∀ k i p, G.length-i=k → i≤G.length →
      Eval program [.tuple G,.tuple A,.tuple D,.tuple R,.tuple H,.nat G.length,.nat i] edgeDartsBody (.case truth 1 p) →
      EdgeDartFacts G A D R H i := by
    intro k
    induction k with
    | zero => intro i p he hi h j hj hj'; omega
    | succ k ih =>
      intro i p hd hi h
      have hlt:i<G.length := by omega
      obtain ⟨x,y,e,hx,hy,harm,hbody⟩ := compareCaseInv h (tagTrueNotNone p)
      have hx' := knownLoc hx rfl
      have hy' := knownLoc hy rfl
      cases hx'; cases hy'
      simp [kOrder,hlt,findArm] at harm
      subst e
      obtain ⟨u,v,hG0,hu,hv⟩ := hG i (by omega) hlt
      obtain ⟨ev,hget,h⟩ := letInv hbody
      have he := valUnique hget (getLocLocVal rfl rfl hG0)
      subst ev
      obtain ⟨uv,hget,h⟩ := letInv h
      have huv := knownGet hget rfl rfl
      subst uv
      obtain ⟨vv,hget,h⟩ := letInv h
      have hvv := knownGet hget rfl rfl
      subst vv
      obtain ⟨dv,hadd,h⟩ := letInv h
      obtain ⟨a,b,ha,hb,he⟩ := primInv hadd
      have ha' := knownLoc ha rfl
      have hb' := knownLoc hb rfl
      subst a; subst b; subst dv
      obtain ⟨ru,du,eu,hAu,_,_,_⟩ := hA u (by omega) hu
      obtain ⟨rv,dv,ev,hAv,_,_,_⟩ := hA v (by omega) hv
      obtain ⟨p1,h1,h⟩ := guardInv h (tagTrueNotFalse p) (tagTrueNotNone p)
      obtain ⟨r0,hr1,hr2,rfl⟩ := eqCallInv h1
      have hr1' := valUnique hr1 (nestedGetVal rfl rfl hAu rfl)
      have hr2' := valUnique hr2 (nestedGetVal rfl rfl hAv rfl)
      cases hr1'
      have hroot : ru=rv := Value.nat.inj hr2'
      obtain ⟨p2,h2,h⟩ := guardInv h (tagTrueNotFalse p) (tagTrueNotNone p)
      obtain ⟨args,has,ht⟩ := callInv h2
      have he : args=[.tuple D,.tuple R,.tuple H,.nat (i+i),.nat u,.nat (i+i+1)] := by
        apply argsValues has
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) .nil)))))
      subst args
      have hmetaU := dartMetaInv D R H (i+i) u (i+i+1) p2 (plainInv (d:=dartMetaDef) rfl rfl ht)
      obtain ⟨p3,h3,hr⟩ := guardInv h (tagTrueNotFalse p) (tagTrueNotNone p)
      obtain ⟨args,has,ht⟩ := callInv h3
      have he : args=[.tuple D,.tuple R,.tuple H,.nat (i+i+1),.nat v,.nat (i+i)] := by
        apply argsValues has
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) (.cons (.loc rfl) (.cons (.loc rfl) .nil)))))
      subst args
      have hmetaV := dartMetaInv D R H (i+i+1) v (i+i) p3 (plainInv (d:=dartMetaDef) rfl rfl ht)
      obtain ⟨args,hargs,htransfer⟩ := callInv hr
      have he : args=[.tuple G,.tuple A,.tuple D,.tuple R,.tuple H,.nat G.length,.nat (i+1)] := by
        apply argsValues hargs
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) .nil))))))
      subst args
      have hrec := plainInv (d:=edgeDartsDef) rfl rfl htransfer
      have hnext := ih (i+1) p (by omega) (by omega) hrec
      intro j hj hj'
      by_cases he:j=i
      · subst j
        exact ⟨u,v,ru,du,eu,rv,dv,ev,hG0,hAu,hAv,hroot,hmetaU,hmetaV⟩
      · exact hnext j (by omega) hj'
  exact aux _ i p rfl hi h
#print axioms edgeDartsInv
end LoomE3.ShelfPlanar
