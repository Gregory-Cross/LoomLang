import PlanarNext
namespace LoomE3.ShelfPlanar
open LoomE3.Invert
set_option maxRecDepth 20000
set_option maxHeartbeats 20000000

def FaceSlots (row R D : List Value) (h i : Nat) : Prop :=
  ∀ j, i≤j → j<row.length → ∃ (d d' : Nat) (fields : List Value),
    row[j]?=some (.nat d) ∧ d<D.length ∧ D[d]?=some (.tuple fields) ∧
    fields[2]?=some (.nat h) ∧ fields[3]?=some (.nat j) ∧
    row[nextIndexSpec j row.length]?=some (.nat d') ∧
    Eval program [.tuple R,.tuple D,.nat d] faceNextBody (.nat d')

theorem facePositionsInv (row R D : List Value) (h i : Nat) (p : Value)
    (hi:i≤row.length)
    (he:Eval program [.tuple row,.tuple R,.tuple D,.nat D.length,.nat h,.nat i,.nat row.length] facePositionsBody (.case truth 1 p)) :
    FaceSlots row R D h i := by
  have aux : ∀ k i p, row.length-i=k → i≤row.length →
      Eval program [.tuple row,.tuple R,.tuple D,.nat D.length,.nat h,.nat i,.nat row.length] facePositionsBody (.case truth 1 p) →
      FaceSlots row R D h i := by
    intro k
    induction k with
    | zero => intro i p he hi h j hj hj'; omega
    | succ k ih =>
      intro i p hd hi he
      have hlt:i<row.length := by omega
      obtain ⟨x,y,e,hx,hy,harm,hbody⟩ := compareCaseInv he (tagTrueNotNone p)
      have hx' := knownLoc hx rfl
      have hy' := knownLoc hy rfl
      cases hx'; cases hy'
      simp [kOrder,hlt,findArm] at harm
      subst e
      obtain ⟨dv,hget,hbody⟩ := letInv hbody
      obtain ⟨pg,hg,hr⟩ := guardInv hbody (tagTrueNotFalse p) (tagTrueNotNone p)
      obtain ⟨d,nd,hdv,hnd,hdb,rfl⟩ := ltCallInv hg
      have hdv' := knownLoc hdv rfl
      have hnd' := knownLoc hnd rfl
      subst dv; cases hnd'
      obtain ⟨row0,i0,hh,hi0,hrow0⟩ := getNatural hget
      have hh' := knownLoc hh rfl
      have hi0' := knownLoc hi0 rfl
      cases hh'; cases hi0'
      obtain ⟨meta0,hmg,hr⟩ := letInv hr
      obtain ⟨p1,h1,hr⟩ := guardInv hr (tagTrueNotFalse p) (tagTrueNotNone p)
      obtain ⟨u0,hu0,hu1,rfl⟩ := eqCallInv h1
      have hu1' := knownLoc hu1 rfl
      cases hu1'
      obtain ⟨fields,j0,hm,hi0,hmeta0⟩ := getNatural hu0
      have hm' := knownLoc hm rfl
      subst meta0
      have hi0' := litInv hi0
      cases hi0'
      obtain ⟨D0,d0,hD,hd,hDrow⟩ := getTuple hmg
      have hD' := knownLoc hD rfl
      have hd' := knownLoc hd rfl
      cases hD'; cases hd'
      obtain ⟨p2,h2,hr⟩ := guardInv hr (tagTrueNotFalse p) (tagTrueNotNone p)
      obtain ⟨i0,hi0,hi1,rfl⟩ := eqCallInv h2
      have hi1' := knownLoc hi1 rfl
      cases hi1'
      obtain ⟨meta1,j1,hm,hi0,hmeta1⟩ := getNatural hi0
      have hm' := knownLoc hm rfl
      cases hm'
      have hi0' := litInv hi0
      cases hi0'
      obtain ⟨p3,h3,hr⟩ := guardInv hr (tagTrueNotFalse p) (tagTrueNotNone p)
      obtain ⟨d',hd',hd'',rfl⟩ := eqCallInv h3
      obtain ⟨args,has,ht⟩ := callInv hd'
      have hh : args=[.tuple R,.tuple D,.nat d] := by
        apply argsValues has
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) .nil))
      subst args
      have hnextval := plainInv (d:=faceNextDef) rfl rfl ht
      obtain ⟨row1,k1,hrow1,hk1,hnextrow⟩ := getNatural hd''
      have hrow1' := knownLoc hrow1 rfl
      cases hrow1'
      obtain ⟨args,has,ht⟩ := callInv hk1
      have hh : args=[.nat i,.nat row.length] := by
        apply argsValues has
        exact .cons (.loc rfl) (.cons (.loc rfl) .nil)
      subst args
      have hidx := nextIndexInv i row.length k1 (plainInv (d:=nextIndexDef) rfl rfl ht)
      subst k1
      obtain ⟨args,hargs,htransfer⟩ := callInv hr
      have he : args=[.tuple row,.tuple R,.tuple D,.nat D.length,.nat h,.nat (i+1),.nat row.length] := by
        apply argsValues hargs
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) (.cons (.loc rfl) .nil))))))
      subst args
      have hrec := plainInv (d:=facePositionsDef) rfl rfl htransfer
      have hnext := ih (i+1) p (by omega) (by omega) hrec
      intro j hj hj'
      by_cases he:j=i
      · subst j
        exact ⟨d,d',fields,hrow0,hdb,hDrow,hmeta0,hmeta1,hnextrow,hnextval⟩
      · exact hnext j (by omega) hj'
  exact aux _ i p rfl hi he

def FaceRows (H R D : List Value) (i : Nat) : Prop :=
  ∀ j, i≤j → j<H.length → ∃ row, H[j]?=some (.tuple row) ∧ 0<row.length ∧ FaceSlots row R D j 0

theorem facesInv (H R D : List Value) (i : Nat) (p : Value)
    (hi:i≤H.length)
    (he:Eval program [.tuple H,.tuple R,.tuple D,.nat D.length,.nat H.length,.nat i] facesBody (.case truth 1 p)) :
    FaceRows H R D i := by
  have aux : ∀ k i p, H.length-i=k → i≤H.length →
      Eval program [.tuple H,.tuple R,.tuple D,.nat D.length,.nat H.length,.nat i] facesBody (.case truth 1 p) →
      FaceRows H R D i := by
    intro k
    induction k with
    | zero => intro i p he hi h j hj hj'; omega
    | succ k ih =>
      intro i p hd hi h
      have hlt:i<H.length := by omega
      obtain ⟨x,y,e,hx,hy,harm,hbody⟩ := compareCaseInv h (tagTrueNotNone p)
      have hx' := knownLoc hx rfl
      have hy' := knownLoc hy rfl
      cases hx'; cases hy'
      simp [kOrder,hlt,findArm] at harm
      subst e
      obtain ⟨rv,hget,hbody⟩ := letInv hbody
      obtain ⟨lv,hlen,hbody⟩ := letInv hbody
      obtain ⟨pg,hg,hr⟩ := guardInv hbody (tagTrueNotFalse p) (tagTrueNotNone p)
      obtain ⟨z,l,hz,hl,hpos,rfl⟩ := ltCallInv hg
      have hz' := litInv hz
      cases hz'
      have hl' := knownLoc hl rfl
      subst lv
      obtain ⟨row,hrow,hl⟩ := lengthNatural hlen
      have hrow' := knownLoc hrow rfl
      subst rv
      subst l
      obtain ⟨H0,i0,hH,hi0,hHs⟩ := getTuple hget
      have hH' := knownLoc hH rfl
      have hi0' := knownLoc hi0 rfl
      cases hH'; cases hi0'
      obtain ⟨ps,hs,hr⟩ := guardInv hr (tagTrueNotFalse p) (tagTrueNotNone p)
      obtain ⟨args,has,ht⟩ := callInv hs
      have he : args=[.tuple row,.tuple R,.tuple D,.nat D.length,.nat i,.nat 0,.nat row.length] := by
        apply argsValues has
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit (.cons (.loc rfl) .nil))))))
      subst args
      have hslots := facePositionsInv row R D i 0 ps (by omega) (plainInv (d:=facePositionsDef) rfl rfl ht)
      obtain ⟨args,has,ht⟩ := callInv hr
      have he : args=[.tuple H,.tuple R,.tuple D,.nat D.length,.nat H.length,.nat (i+1)] := by
        apply argsValues has
        exact .cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) .nil)))))
      subst args
      have hrec := plainInv (d:=facesDef) rfl rfl ht
      have hnext := ih (i+1) p (by omega) (by omega) hrec
      intro j hj hj'
      by_cases he:j=i
      · subst j
        exact ⟨row,hHs,hpos,hslots⟩
      · exact hnext j (by omega) hj'
  exact aux _ i p rfl hi he

theorem faceNextInv (D R : List Value) (d t u rp h1 fp1 u0 rp0 h0 fp0 t0 : Nat) (rr : List Value) (d' : Nat)
    (hd:D[d]?=some (.tuple [.nat u0,.nat rp0,.nat h0,.nat fp0,.nat t]))
    (ht:D[t]?=some (.tuple [.nat u,.nat rp,.nat h1,.nat fp1,.nat t0]))
    (hR:R[u]?=some (.tuple rr))
    (he:Eval program [.tuple R,.tuple D,.nat d] faceNextBody (.nat d')) :
    rr[nextIndexSpec rp rr.length]?=some (.nat d') := by
  obtain ⟨tv0,ht0v,h⟩ := letInv he
  have htv := valUnique ht0v (nestedGetVal rfl rfl hd rfl)
  subst tv0
  obtain ⟨dv,hget,h⟩ := letInv h
  have hDv := valUnique hget (getLocLocVal rfl rfl ht)
  subst dv
  obtain ⟨rv,hget,h⟩ := letInv h
  have hRv := valUnique hget (getEvalVal (.loc rfl) (getVal rfl rfl) hR)
  subst rv
  obtain ⟨rr0,k,hrr,hk,hres⟩ := getNatural h
  have hrr' := knownLoc hrr rfl
  cases hrr'
  obtain ⟨args,has,htr⟩ := callInv hk
  have he : args=[.nat rp,.nat rr.length] := by
    apply argsValues has
    exact .cons (getVal rfl rfl) (.cons (lengthVal rfl) .nil)
  subst args
  have hnext := nextIndexInv rp rr.length k (plainInv (d:=nextIndexDef) rfl rfl htr)
  subst k
  exact hres

#print axioms facePositionsInv
#print axioms facesInv
#print axioms faceNextInv
end LoomE3.ShelfPlanar
