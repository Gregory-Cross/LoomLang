import PlanarParent
namespace LoomE3.ShelfPlanar
open LoomE3.Invert
set_option maxRecDepth 20000
set_option maxHeartbeats 20000000

def LinkFact (A G : List Value) (u r dep pe : Nat) : Prop :=
  (dep=0 ∧ r=u ∧ pe=G.length) ∨
  ∃ w rw dw ew : Nat, pe<G.length ∧
    (G[pe]?=some (.tuple [.nat u,.nat w]) ∨ G[pe]?=some (.tuple [.nat w,.nat u])) ∧
    A[w]?=some (.tuple [.nat rw,.nat dw,.nat ew]) ∧ rw=r ∧ dw+1=dep

theorem forestLinkInv (A G : List Value) (u r dep pe : Nat) (p : Value)
    (hrow:A[u]?=some (.tuple [.nat r,.nat dep,.nat pe]))
    (hA:ForestRows A G.length 0) (hG:EdgeRows G A.length 0)
    (h:Eval program [.tuple A,.tuple G,.nat G.length,.nat u] forestLinkBody (.case truth 1 p)) :
    LinkFact A G u r dep pe := by
  have hf := tagTrueNotFalse p
  have hn := tagTrueNotNone p
  obtain ⟨w,hget,h⟩ := letInv h
  have hw := valUnique hget (getLocLocVal rfl rfl hrow)
  subst w
  obtain ⟨r0,hget,h⟩ := letInv h
  have hr0 := knownGet hget rfl rfl
  subst r0
  obtain ⟨d0,hget,h⟩ := letInv h
  have hd0 := knownGet hget rfl rfl
  subst d0
  obtain ⟨e0,hget,h⟩ := letInv h
  have he0 := knownGet hget rfl rfl
  subst e0
  obtain ⟨j,payload,body,hcmp,harm,hbody⟩ := choiceInv h hn
  cases j with
  | zero =>
    simp [findArm] at harm
    subst body
    obtain ⟨p0,h0,hbody⟩ := guardInv hbody hf hn
    obtain ⟨x,y,hx,hy,hlt,rfl⟩ := ltCallInv h0
    have hx' := knownLoc hx rfl
    have hy' := knownLoc hy rfl
    cases hx'; cases hy'
    obtain ⟨a,b,heg,ha,hb⟩ := hG pe (by omega) hlt
    obtain ⟨e,hget,hbody⟩ := letInv hbody
    have he := valUnique hget (getLocLocVal rfl rfl heg)
    subst e
    obtain ⟨j2,payload2,body2,hcmp2,harm2,hbody2⟩ := choiceInv hbody hn
    cases j2 with
    | zero =>
      simp [findArm] at harm2
      subst body2
      obtain ⟨p1,h1,hcall⟩ := guardInv hbody2 hf hn
      obtain ⟨b0,hb0,hu0,rfl⟩ := eqCallInv h1
      have h1' := knownGet hb0 rfl rfl
      have hu0' := knownLoc hu0 rfl
      cases h1'; cases hu0'
      obtain ⟨rw,dw,ew,hw,_,_,_⟩ := hA a (by omega) ha
      obtain ⟨args,has,ht⟩ := callInv hcall
      have hargs : args=[.tuple A,.nat u,.nat r,.nat dep,.nat a] := by
        apply argsValues has
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (getVal rfl rfl) .nil))))
      subst args
      have hpar := plainInv (d:=parentDef) rfl rfl ht
      obtain ⟨hr,hd⟩ := parentInv A u r dep a rw dw ew p hw hpar
      exact Or.inr ⟨a,rw,dw,ew,hlt,Or.inr heg,hw,hr,hd⟩
    | succ j2 =>
      cases j2 with
      | zero =>
        simp [findArm] at harm2
        subst body2
        obtain ⟨a0,ha0,hu0,rfl⟩ := eqCallInv hcmp2
        have h1' := knownGet ha0 rfl rfl
        have hu0' := knownLoc hu0 rfl
        cases h1'; cases hu0'
        obtain ⟨rw,dw,ew,hw,_,_,_⟩ := hA b (by omega) hb
        obtain ⟨args,has,ht⟩ := callInv hbody2
        have hargs : args=[.tuple A,.nat u,.nat r,.nat dep,.nat b] := by
          apply argsValues has
          exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (getVal rfl rfl) .nil))))
        subst args
        have hpar := plainInv (d:=parentDef) rfl rfl ht
        obtain ⟨hr,hd⟩ := parentInv A u r dep b rw dw ew p hw hpar
        exact Or.inr ⟨b,rw,dw,ew,hlt,Or.inl heg,hw,hr,hd⟩
      | succ j2 => simp [findArm] at harm2
  | succ j =>
    cases j with
    | zero =>
      simp [findArm] at harm
      subst body
      obtain ⟨a,ha,hb,rfl⟩ := eqCallInv hcmp
      have hda := knownLoc ha rfl
      have hdb := litInv hb
      cases hda; cases hdb
      obtain ⟨p0,h0,hbody⟩ := guardInv hbody hf hn
      obtain ⟨a,ha,hb,rfl⟩ := eqCallInv h0
      have hra := knownLoc ha rfl
      have hrb := knownLoc hb rfl
      cases hra; cases hrb
      obtain ⟨p1,h1,hbody⟩ := guardInv hbody hf hn
      obtain ⟨a,ha,hb,rfl⟩ := eqCallInv h1
      have hpa := knownLoc ha rfl
      have hpb := knownLoc hb rfl
      cases hpa; cases hpb
      exact Or.inl ⟨rfl,rfl,rfl⟩
    | succ j => simp [findArm] at harm

def ForestLinks (A G : List Value) (i : Nat) : Prop :=
  ∀ u, i≤u → u<A.length → ∃ r d pe : Nat,
    A[u]?=some (.tuple [.nat r,.nat d,.nat pe]) ∧ LinkFact A G u r d pe

theorem forestLinksInv (A G : List Value) (i : Nat) (p : Value)
    (hi:i≤A.length) (hA:ForestRows A G.length 0) (hG:EdgeRows G A.length 0)
    (h:Eval program [.tuple A,.tuple G,.nat A.length,.nat G.length,.nat i] forestLinksBody (.case truth 1 p)) :
    ForestLinks A G i := by
  have aux : ∀ d i p, A.length-i=d → i≤A.length →
      Eval program [.tuple A,.tuple G,.nat A.length,.nat G.length,.nat i] forestLinksBody (.case truth 1 p) →
      ForestLinks A G i := by
    intro d
    induction d with
    | zero => intro i p hd hi h u hu hu'; omega
    | succ d ih =>
      intro i p hd hi h
      have hlt:i<A.length := by omega
      obtain ⟨x,y,e,hx,hy,harm,hbody⟩ := compareCaseInv h (tagTrueNotNone p)
      have hx' := knownLoc hx rfl
      have hy' := knownLoc hy rfl
      cases hx'; cases hy'
      simp [kOrder,hlt,findArm] at harm
      subst e
      obtain ⟨pg,hg,hr⟩ := guardInv hbody (tagTrueNotFalse p) (tagTrueNotNone p)
      obtain ⟨args,ha,ht⟩ := callInv hg
      have he : args=[.tuple A,.tuple G,.nat G.length,.nat i] := by
        apply argsValues ha
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) .nil)))
      subst args
      have hev := plainInv (d:=forestLinkDef) rfl rfl ht
      obtain ⟨r,d0,pe,hrow,_,_,_⟩ := hA i (by omega) hlt
      have hlink := forestLinkInv A G i r d0 pe pg hrow hA hG hev
      obtain ⟨args,hargs,htransfer⟩ := callInv hr
      have he : args=[.tuple A,.tuple G,.nat A.length,.nat G.length,.nat (i+1)] := by
        apply argsValues hargs
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) .nil))))
      subst args
      have hrec := plainInv (d:=forestLinksDef) rfl rfl htransfer
      have hnext := ih (i+1) p (by omega) (by omega) hrec
      intro j hj hj'
      by_cases he:j=i
      · subst j
        exact ⟨r,d0,pe,hrow,hlink⟩
      · exact hnext j (by omega) hj'
  exact aux _ i p rfl hi h
#print axioms forestLinkInv
#print axioms forestLinksInv
end LoomE3.ShelfPlanar
