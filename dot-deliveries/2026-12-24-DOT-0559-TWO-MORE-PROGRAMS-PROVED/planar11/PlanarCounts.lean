import PlanarTick
namespace LoomE3.ShelfPlanar
open LoomE3.Invert
set_option maxRecDepth 20000
set_option maxHeartbeats 20000000

theorem countVInv (A : List Value) (m rt i c z : Nat)
    (hi:i≤A.length) (hA:ForestRows A m 0)
    (h:Eval program [.tuple A,.nat A.length,.nat rt,.nat i,.nat c] countVBody (.nat z)) :
    z=c+countFrom (rootOf A) rt i (A.length-i) := by
  have aux : ∀ k i c z, A.length-i=k → i≤A.length →
    Eval program [.tuple A,.nat A.length,.nat rt,.nat i,.nat c] countVBody (.nat z) →
    z=c+countFrom (rootOf A) rt i k := by
    intro k
    induction k with
    | zero =>
      intro i c z hd hi h
      have heq:i=A.length := by omega
      have hn : (Value.nat z)≠Value.none := by simp [Value.none]
      obtain ⟨x,y,e,hx,hy,harm,hbody⟩ := compareCaseInv h hn
      have hx' := knownLoc hx rfl
      have hy' := knownLoc hy rfl
      cases hx'; cases hy'
      simp [kOrder,heq,findArm] at harm
      subst e
      have hh := knownLoc hbody rfl
      have hh' := Value.nat.inj hh
      simpa [countFrom] using hh'
    | succ k ih =>
      intro i c z hd hi h
      have hlt:i<A.length := by omega
      have hn : (Value.nat z)≠Value.none := by simp [Value.none]
      obtain ⟨x,y,e,hx,hy,harm,hbody⟩ := compareCaseInv h hn
      have hx' := knownLoc hx rfl
      have hy' := knownLoc hy rfl
      cases hx'; cases hy'
      simp [kOrder,hlt,findArm] at harm
      subst e
      obtain ⟨r,d,pe,hrow,_,_,_⟩ := hA i (by omega) hlt
      have hroot : rootOf A i=r := by simp [rootOf,field,asNat,hrow]
      obtain ⟨args,has,ht⟩ := callInv hbody
      have he : args=[.tuple A,.nat A.length,.nat rt,.nat (i+1),.nat (if r=rt then c+1 else c)] := by
        apply argsValues has
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) (.cons (tickEval (nestedGetVal rfl rfl hrow rfl) (.loc rfl) rfl) .nil))))
      subst args
      have hrec := plainInv (d:=countVDef) rfl rfl ht
      have hh := ih (i+1) (if r=rt then c+1 else c) z (by omega) (by omega) hrec
      rw [countFrom,hroot]; by_cases he:r=rt <;> simp [he] at hh ⊢ <;> omega
  exact aux _ i c z rfl hi h

theorem edgeRootEval {env : List Value} {s st sA sx sg sG si s0 s1 : Site}
    {jA jG ji i u v r d pe : Nat} {A G : List Value}
    (hA:env[jA]?=some (.tuple A)) (hG:env[jG]?=some (.tuple G)) (hi:env[ji]?=some (.nat i))
    (heg:G[i]?=some (.tuple [.nat u,.nat v])) (har:A[u]?=some (.tuple [.nat r,.nat d,.nat pe])) :
    Eval program env (.get s (.get st (.loc sA jA)
      (.get sx (.get sg (.loc sG jG) (.loc si ji)) (.lit s0 (.nat 0)))) (.lit s1 (.nat 0))) (.nat r) :=
  getEvalVal (getEvalVal (.loc hA) (nestedGetVal hG hi heg rfl) har) .lit rfl

theorem countEInv (A G : List Value) (rt i c z : Nat)
    (hi:i≤G.length) (hA:ForestRows A G.length 0) (hG:EdgeRows G A.length 0)
    (h:Eval program [.tuple A,.tuple G,.nat G.length,.nat rt,.nat i,.nat c] countEBody (.nat z)) :
    z=c+countFrom (edgeRoot A G) rt i (G.length-i) := by
  have aux : ∀ k i c z, G.length-i=k → i≤G.length →
    Eval program [.tuple A,.tuple G,.nat G.length,.nat rt,.nat i,.nat c] countEBody (.nat z) →
    z=c+countFrom (edgeRoot A G) rt i k := by
    intro k
    induction k with
    | zero =>
      intro i c z hd hi h
      have heq:i=G.length := by omega
      have hn : (Value.nat z)≠Value.none := by simp [Value.none]
      obtain ⟨x,y,e,hx,hy,harm,hbody⟩ := compareCaseInv h hn
      have hx' := knownLoc hx rfl
      have hy' := knownLoc hy rfl
      cases hx'; cases hy'
      simp [kOrder,heq,findArm] at harm
      subst e
      have hh := knownLoc hbody rfl
      have hh' := Value.nat.inj hh
      simpa [countFrom] using hh'
    | succ k ih =>
      intro i c z hd hi h
      have hlt:i<G.length := by omega
      have hn : (Value.nat z)≠Value.none := by simp [Value.none]
      obtain ⟨x,y,e,hx,hy,harm,hbody⟩ := compareCaseInv h hn
      have hx' := knownLoc hx rfl
      have hy' := knownLoc hy rfl
      cases hx'; cases hy'
      simp [kOrder,hlt,findArm] at harm
      subst e
      obtain ⟨u,v,heg,hu,hv⟩ := hG i (by omega) hlt
      obtain ⟨r,d,pe,hrow,_,_,_⟩ := hA u (by omega) hu
      have hroot : edgeRoot A G i=r := by simp [edgeRoot,rootOf,field,asNat,heg,hrow]
      obtain ⟨args,has,ht⟩ := callInv hbody
      have he : args=[.tuple A,.tuple G,.nat G.length,.nat rt,.nat (i+1),.nat (if r=rt then c+1 else c)] := by
        apply argsValues has
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) (.cons (tickEval (edgeRootEval rfl rfl rfl heg hrow) (.loc rfl) rfl) .nil)))))
      subst args
      have hrec := plainInv (d:=countEDef) rfl rfl ht
      have hh := ih (i+1) (if r=rt then c+1 else c) z (by omega) (by omega) hrec
      rw [countFrom,hroot]; by_cases he:r=rt <;> simp [he] at hh ⊢ <;> omega
  exact aux _ i c z rfl hi h

theorem allDartMeta {G A D R H : List Value} (hD:D.length=G.length+G.length)
    (hDarts:EdgeDartFacts G A D R H 0) (d : Nat) (hd:d<D.length) :
    ∃ u t rp h fp : Nat, u<A.length ∧ t<D.length ∧
      D[d]?=some (.tuple [.nat u,.nat rp,.nat h,.nat fp,.nat t]) := by
  have hj:d/2<G.length := by omega
  obtain ⟨u,v,ru,du,eu,rv,dv,ev,hG,hAu,hAv,hroot,hU,hV⟩ := hDarts (d/2) (by omega) hj
  have hu:A.length>u := by
    by_cases hu:u<A.length
    · exact hu
    · rw [List.getElem?_eq_none (by omega)] at hAu
      cases hAu
  have hv:A.length>v := by
    by_cases hv:v<A.length
    · exact hv
    · rw [List.getElem?_eq_none (by omega)] at hAv
      cases hAv
  by_cases he:d%2=0
  · have hEq:d=d/2+d/2 := by omega
    obtain ⟨rp,h,fp,rr,ff,hmeta,_,_,_,_⟩ := hU
    refine ⟨u,d/2+d/2+1,rp,h,fp,hu,by omega,?_⟩
    simpa only [← hEq] using hmeta
  · have hEq:d=d/2+d/2+1 := by omega
    obtain ⟨rp,h,fp,rr,ff,hmeta,_,_,_,_⟩ := hV
    refine ⟨v,d/2+d/2,rp,h,fp,hv,by omega,?_⟩
    rw [← hEq] at hmeta
    exact hmeta

theorem faceRootEval {env : List Value} {s st sA sx sd sD sy sf sH si s0 s1 s2 : Site}
    {jA jD jH ji i d u rp h fp t r dep pe : Nat} {A H D row : List Value}
    (hA:env[jA]?=some (.tuple A)) (hD:env[jD]?=some (.tuple D)) (hH:env[jH]?=some (.tuple H)) (hi:env[ji]?=some (.nat i))
    (hhr:H[i]?=some (.tuple row)) (hhd:row[0]?=some (.nat d))
    (hd:D[d]?=some (.tuple [.nat u,.nat rp,.nat h,.nat fp,.nat t]))
    (har:A[u]?=some (.tuple [.nat r,.nat dep,.nat pe])) :
    Eval program env (.get s (.get st (.loc sA jA)
      (.get sx (.get sd (.loc sD jD) (.get sy (.get sf (.loc sH jH) (.loc si ji)) (.lit s0 (.nat 0)))) (.lit s1 (.nat 0)))) (.lit s2 (.nat 0))) (.nat r) :=
  getEvalVal (getEvalVal (.loc hA) (getEvalVal (getEvalVal (.loc hD) (nestedGetVal hH hi hhr hhd) hd) .lit rfl) har) .lit rfl

theorem countFInv (A G H D R : List Value) (rt i c z : Nat)
    (hi:i≤H.length) (hA:ForestRows A G.length 0) (hD:D.length=G.length+G.length)
    (hDarts:EdgeDartFacts G A D R H 0) (hFaces:FaceRows H R D 0)
    (h:Eval program [.tuple A,.tuple H,.tuple D,.nat H.length,.nat rt,.nat i,.nat c] countFBody (.nat z)) :
    z=c+countFrom (faceRoot A H D) rt i (H.length-i) := by
  have aux : ∀ k i c z, H.length-i=k → i≤H.length →
    Eval program [.tuple A,.tuple H,.tuple D,.nat H.length,.nat rt,.nat i,.nat c] countFBody (.nat z) →
    z=c+countFrom (faceRoot A H D) rt i k := by
    intro k
    induction k with
    | zero =>
      intro i c z hd hi h
      have heq:i=H.length := by omega
      have hn : (Value.nat z)≠Value.none := by simp [Value.none]
      obtain ⟨x,y,e,hx,hy,harm,hbody⟩ := compareCaseInv h hn
      have hx' := knownLoc hx rfl
      have hy' := knownLoc hy rfl
      cases hx'; cases hy'
      simp [kOrder,heq,findArm] at harm
      subst e
      have hh := knownLoc hbody rfl
      have hh' := Value.nat.inj hh
      simpa [countFrom] using hh'
    | succ k ih =>
      intro i c z hd hi h
      have hlt:i<H.length := by omega
      have hn : (Value.nat z)≠Value.none := by simp [Value.none]
      obtain ⟨x,y,e,hx,hy,harm,hbody⟩ := compareCaseInv h hn
      have hx' := knownLoc hx rfl
      have hy' := knownLoc hy rfl
      cases hx'; cases hy'
      simp [kOrder,hlt,findArm] at harm
      subst e
      obtain ⟨row,hhr,hpos,hslots⟩ := hFaces i (by omega) hlt
      obtain ⟨d,d',fields,hhd,hdb,hdm,hh,hi0,hnxt,hval⟩ := hslots 0 (by omega) hpos
      obtain ⟨u,t,rp,hu,fp,hub,htb,hdrow⟩ := allDartMeta hD hDarts d hdb
      obtain ⟨r,dep,pe,hrow,_,_,_⟩ := hA u (by omega) hub
      have hroot : faceRoot A H D i=r := by simp [faceRoot,rootOf,field,asNat,hhr,hhd,hdrow,hrow]
      obtain ⟨args,has,ht⟩ := callInv hbody
      have he : args=[.tuple A,.tuple H,.tuple D,.nat H.length,.nat rt,.nat (i+1),.nat (if r=rt then c+1 else c)] := by
        apply argsValues has
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) (.cons (tickEval (faceRootEval rfl rfl rfl rfl hhr hhd hdrow hrow) (.loc rfl) rfl) .nil))))))
      subst args
      have hrec := plainInv (d:=countFDef) rfl rfl ht
      have hh := ih (i+1) (if r=rt then c+1 else c) z (by omega) (by omega) hrec
      rw [countFrom,hroot]; by_cases he:r=rt <;> simp [he] at hh ⊢ <;> omega
  exact aux _ i c z rfl hi h

#print axioms countVInv
#print axioms countEInv
#print axioms countFInv
#print axioms allDartMeta
end LoomE3.ShelfPlanar
