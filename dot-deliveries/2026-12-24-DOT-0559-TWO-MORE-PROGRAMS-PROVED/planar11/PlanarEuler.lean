import PlanarCounts
import PlanarMath
namespace LoomE3.Invert
theorem addNatural {P : Program} {env : List Value} {s : Site} {l r : Expr} {z : Nat}
    (h:Eval P env (.prim s .add l r) (.nat z)) :
    ∃ x y, Eval P env l (.nat x) ∧ Eval P env r (.nat y) ∧ z=x+y := by
  obtain ⟨a,b,ha,hb,he⟩ := primInv h
  cases a <;> cases b <;> try cases he
  exact ⟨_,_,ha,hb,rfl⟩
#print axioms addNatural
end LoomE3.Invert

namespace LoomE3.ShelfPlanar
open LoomE3.Invert
set_option maxRecDepth 20000
set_option maxHeartbeats 20000000

def eulerSpec (A G H D : List Value) (rt : Nat) : Prop :=
  RotationCertificate.EulerGuard
    (countFrom (rootOf A) rt 0 A.length)
    (countFrom (edgeRoot A G) rt 0 G.length)
    (countFrom (faceRoot A H D) rt 0 H.length)

theorem eulerRootInv (A G H D R : List Value) (rt : Nat) (p : Value)
    (hA:ForestRows A G.length 0) (hG:EdgeRows G A.length 0) (hD:D.length=G.length+G.length)
    (hDarts:EdgeDartFacts G A D R H 0) (hFaces:FaceRows H R D 0)
    (h:Eval program [.tuple A,.tuple G,.tuple H,.tuple D,.nat A.length,.nat G.length,.nat H.length,.nat rt] eulerRootBody (.case truth 1 p)) :
    eulerSpec A G H D rt := by
  have hf := tagTrueNotFalse p
  have hn := tagTrueNotNone p
  obtain ⟨cv,hv,h⟩ := letInv h
  obtain ⟨ws,has,ht⟩ := callInv hv
  have he : ws=[.tuple A,.nat A.length,.nat rt,.nat 0,.nat 0] := by
    apply argsValues has
    exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit (.cons .lit .nil))))
  subst ws
  have hCountV := plainInv (d:=countVDef) rfl rfl ht
  obtain ⟨ce,he,h⟩ := letInv h
  obtain ⟨ws,has,ht⟩ := callInv he
  have he0 : ws=[.tuple A,.tuple G,.nat G.length,.nat rt,.nat 0,.nat 0] := by
    apply argsValues has
    exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit (.cons .lit .nil)))))
  subst ws
  have hCountE := plainInv (d:=countEDef) rfl rfl ht
  obtain ⟨cf,hf0,h⟩ := letInv h
  obtain ⟨ws,has,ht⟩ := callInv hf0
  have he0 : ws=[.tuple A,.tuple H,.tuple D,.nat H.length,.nat rt,.nat 0,.nat 0] := by
    apply argsValues has
    exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit (.cons .lit .nil))))))
  subst ws
  have hCountF := plainInv (d:=countFDef) rfl rfl ht
  obtain ⟨j,payload,body,hcmp,harm,hbody⟩ := choiceInv h hn
  cases j with
  | zero =>
    simp [findArm] at harm
    subst body
    obtain ⟨en,zero,hen,hzero,hneq,rfl⟩ := eqCallFalseInv hcmp
    have hen' := knownLoc hen rfl
    subst ce
    have hzero' := litInv hzero
    cases hzero'
    obtain ⟨sum,hsum,hsum2,rfl⟩ := eqCallInv (s:=⟨"eulerRoot","s028"⟩) hbody
    obtain ⟨vn,fn,hvn,hfn,hvsum⟩ := addNatural hsum
    obtain ⟨en0,two,hen0,htwo,hesum⟩ := addNatural hsum2
    have hvn' := knownLoc hvn rfl
    have hfn' := knownLoc hfn rfl
    have hen0' := knownLoc hen0 rfl
    subst cv; subst cf
    cases hen0'
    have htwo' := litInv htwo
    cases htwo'
    have hvc := countVInv A G.length rt 0 0 vn (by omega) hA hCountV
    have hec := countEInv A G rt 0 0 en (by omega) hA hG hCountE
    have hfc := countFInv A G H D R rt 0 0 fn (by omega) hA hD hDarts hFaces hCountF
    simp only [Nat.sub_zero,Nat.zero_add] at hvc hec hfc
    unfold eulerSpec RotationCertificate.EulerGuard
    rw [← hvc,← hec,← hfc]
    simp [hneq]
    omega
  | succ j =>
    cases j with
    | zero =>
      simp [findArm] at harm
      subst body
      obtain ⟨en,hen,hzero,rfl⟩ := eqCallInv hcmp
      have hen' := knownLoc hen rfl
      subst ce
      have hzero' := litInv hzero
      cases hzero'
      obtain ⟨p1,h1,hbody⟩ := guardInv hbody hf hn
      obtain ⟨vn,hvn,hone,rfl⟩ := eqCallInv h1
      have hvn' := knownLoc hvn rfl
      subst cv
      have hone' := litInv hone
      cases hone'
      obtain ⟨p2,h2,hbody⟩ := guardInv hbody hf hn
      obtain ⟨fn,hfn,hz,rfl⟩ := eqCallInv h2
      have hfn' := knownLoc hfn rfl
      subst cf
      have hz' := litInv hz
      cases hz'
      have hvc := countVInv A G.length rt 0 0 1 (by omega) hA hCountV
      have hec := countEInv A G rt 0 0 0 (by omega) hA hG hCountE
      have hfc := countFInv A G H D R rt 0 0 0 (by omega) hA hD hDarts hFaces hCountF
      simp only [Nat.sub_zero,Nat.zero_add] at hvc hec hfc
      unfold eulerSpec RotationCertificate.EulerGuard
      rw [← hvc,← hec,← hfc]
      simp
    | succ j => simp [findArm] at harm

def EulerRoots (A G H D : List Value) (i : Nat) : Prop :=
  ∀ u, i≤u → u<A.length → rootOf A u=u → eulerSpec A G H D u

theorem eulerInv (A G H D R : List Value) (i : Nat) (p : Value)
    (hi:i≤A.length) (hA:ForestRows A G.length 0) (hG:EdgeRows G A.length 0) (hD:D.length=G.length+G.length)
    (hDarts:EdgeDartFacts G A D R H 0) (hFaces:FaceRows H R D 0)
    (h:Eval program [.tuple A,.tuple G,.tuple H,.tuple D,.nat A.length,.nat G.length,.nat H.length,.nat i] eulerBody (.case truth 1 p)) :
    EulerRoots A G H D i := by
  have aux : ∀ k i p, A.length-i=k → i≤A.length →
      Eval program [.tuple A,.tuple G,.tuple H,.tuple D,.nat A.length,.nat G.length,.nat H.length,.nat i] eulerBody (.case truth 1 p) →
      EulerRoots A G H D i := by
    intro k
    induction k with
    | zero => intro i p he hi h j hj hj'; omega
    | succ k ih =>
      intro i p hd hi h
      have hlt:i<A.length := by omega
      obtain ⟨x,y,e,hx,hy,harm,hbody⟩ := compareCaseInv h (tagTrueNotNone p)
      have hx' := knownLoc hx rfl
      have hy' := knownLoc hy rfl
      cases hx'; cases hy'
      simp [kOrder,hlt,findArm] at harm
      subst e
      obtain ⟨pg,hg,hr⟩ := guardInv hbody (tagTrueNotFalse p) (tagTrueNotNone p)
      obtain ⟨args,hargs,htransfer⟩ := callInv hr
      have he : args=[.tuple A,.tuple G,.tuple H,.tuple D,.nat A.length,.nat G.length,.nat H.length,.nat (i+1)] := by
        apply argsValues hargs
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) .nil)))))))
      subst args
      have hrec := plainInv (d:=eulerDef) rfl rfl htransfer
      have hnext := ih (i+1) p (by omega) (by omega) hrec
      intro j hj hj' hroot
      by_cases he:j=i
      · subst j
        obtain ⟨r,d,pe,hrow,_,_,_⟩ := hA i (by omega) hlt
        have hroot' : rootOf A i=r := by simp [rootOf,field,asNat,hrow]
        have heq:r=i := hroot'.symm.trans hroot
        subst r
        rw [hroot] at hrow
        obtain ⟨w,next,hcmp,han,hb⟩ := branchInv hg
        have hw : w=tv true := by
          apply valUnique hcmp
          have ht : decide (i=i)=true := by simp
          rw [← ht]
          exact eqCallVal (nestedGetVal rfl rfl hrow rfl) (.loc rfl)
        subst w
        simp [tv,truth,analyse,findArm] at han
        subst next
        obtain ⟨args,has,ht⟩ := callInv hb
        have he : args=[.tuple A,.tuple G,.tuple H,.tuple D,.nat A.length,.nat G.length,.nat H.length,.nat i] := by
          apply argsValues has
          exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) .nil)))))))
        subst args
        exact eulerRootInv A G H D R i pg hA hG hD hDarts hFaces (plainInv (d:=eulerRootDef) rfl rfl ht)
      · exact hnext j (by omega) hj' hroot
  exact aux _ i p rfl hi h

#print axioms eulerRootInv
#print axioms eulerInv
end LoomE3.ShelfPlanar
