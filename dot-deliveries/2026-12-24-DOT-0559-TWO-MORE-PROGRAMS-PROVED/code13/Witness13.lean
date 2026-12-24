import Lower13
namespace LoomE3.ShelfCode
open Invert CodeMath

def cpEnv (G:List (List Nat)) (coef:List Nat) (m i j p:Nat) :=
  [.empty,encMat G,encVec coef,.nat m,.nat i,.nat j,.nat p]

theorem colStepVal (G:List (List Nat)) (coef:List Nat) (m i j p:Nat) (r:List Nat)
    (hc:j<coef.length) (hr:G[j]?=some r) (hi:i<r.length) (hj:j<G.length) :
    Eval program (cpEnv G coef m i j p)
      (.caseOf ⟨"colParity","s12"⟩
        (.call ⟨"colParity","s13"⟩ 0
          [(.get ⟨"colParity","s14"⟩ (.loc ⟨"colParity","s15"⟩ 2) (.loc ⟨"colParity","s16"⟩ 5)),.lit ⟨"colParity","s17"⟩ (.nat 1)])
        truth [(0,.loc ⟨"colParity","s18"⟩ 7),(1,.call ⟨"colParity","s19"⟩ 3
          [(.loc ⟨"colParity","s20"⟩ 7),(.get ⟨"colParity","s21"⟩
            (.get ⟨"colParity","s22"⟩ (.loc ⟨"colParity","s23"⟩ 2) (.loc ⟨"colParity","s24"⟩ 6))
            (.loc ⟨"colParity","s25"⟩ 5))])] none)
      (.nat (if bitAt coef j=1 then bitXor p (bitAt r i) else p)) := by
  have hcmp := eqVal (bitAt coef j) 1
  have hcv : Eval program (cpEnv G coef m i j p)
      (.call ⟨"colParity","s13"⟩ 0
          [(.get ⟨"colParity","s14"⟩ (.loc ⟨"colParity","s15"⟩ 2) (.loc ⟨"colParity","s16"⟩ 5)),.lit ⟨"colParity","s17"⟩ (.nat 1)])
      (tv (decide (bitAt coef j=1))) :=
    callEval (.cons (getLocNatVal rfl rfl (encGet hc)) (.cons .lit .nil)) (d:=eqDef) rfl rfl hcmp
  have hrow : (G.map encVec)[j]?=some (encVec r) := by simp [List.getElem?_map,hr]
  by_cases he:bitAt coef j=1
  · simp [he] at hcv ⊢
    have hget : Eval program (.empty::cpEnv G coef m i j p)
          (.get ⟨"colParity","s21"⟩ (.get ⟨"colParity","s22"⟩ (.loc ⟨"colParity","s23"⟩ 2) (.loc ⟨"colParity","s24"⟩ 6)) (.loc ⟨"colParity","s25"⟩ 5))
          (.nat (bitAt r i)) := by
      have hg := getAnyVal (s:=⟨"colParity","s21"⟩) (getLocNatVal (P:=program) (env:=.empty::cpEnv G coef m i j p) (j:=2) (ji:=6) (s:=⟨"colParity","s22"⟩) (st:=⟨"colParity","s23"⟩) (si:=⟨"colParity","s24"⟩) rfl rfl hrow) (Val.loc rfl :
        Eval program (.empty::cpEnv G coef m i j p) (.loc ⟨"colParity","s25"⟩ 5) (.nat i))
      simpa [encVec,atValue,encGet hi] using hg
    exact .caseOf hcv rfl (callEval (.cons (.loc rfl) (.cons hget .nil)) (d:=xorDef) rfl rfl (xorVal p (bitAt r i)))
  · simp [he] at hcv ⊢
    exact .caseOf hcv rfl (.loc rfl)

theorem colParityInv (G:List (List Nat)) (coef:List Nat) (m n i j p:Nat)
    (hm:G.length=m) (hc:coef.length=m) (hG:∀ r∈G,Good n r) (hi:i<n) (hj:j≤m)
    (hp:p=bitAt (combineAt n G coef j) i)
    {v:Value} (h:Eval program [encMat G,encVec coef,.nat m,.nat i,.nat j,.nat p] colParityBody v) :
    v=.nat (bitAt (combineAt n G coef m) i) := by
  have all : ∀ d j p v, m-j=d→j≤m→p=bitAt (combineAt n G coef j) i→
      Eval program [encMat G,encVec coef,.nat m,.nat i,.nat j,.nat p] colParityBody v→
      v=.nat (bitAt (combineAt n G coef m) i) := by
    intro d
    induction d using Nat.strongRecOn with
    | ind d ih =>
      intro j p v hd hj hp h
      by_cases hl:j<m
      · have h := orderKnown h (.loc rfl) (.loc rfl) (by simp [kOrder,hl,findArm] <;> rfl)
        have hjg:j<G.length := by omega
        have hjc:j<coef.length := by omega
        let r:=G[j]'hjg
        have hr:G[j]?=some r := List.getElem?_eq_getElem hjg
        have hrg:=hG r (List.getElem_mem _)
        have hri:i<r.length := by rw [hrg.1];exact hi
        have hstep := colStepVal G coef m i j p r hjc hr hri hjg
        let p2 := if bitAt coef j=1 then bitXor p (bitAt r i) else p
        have ht := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) (.cons hstep .nil)))))) (d:=colParityDef) rfl rfl h
        have hp2 : p2=bitAt (combineAt n G coef (j+1)) i := by
          unfold p2
          simp only [combineAt]
          by_cases he:bitAt coef j=1
          · simp only [ite_eq_left he,hr,Option.getD_some]
            rw [xorAt (combineGood hG coef j (by omega)) hrg hi,hp]
          · simp [he,hp]
        exact ih (m-(j+1)) (by omega) (j+1) p2 v rfl (by omega) hp2 ht
      · have heq:j=m := by omega
        have h := orderKnown h (.loc rfl) (.loc rfl) (by simp [kOrder,heq,findArm] <;> rfl)
        have he := knownLoc h rfl
        simpa [hp,heq] using he
  exact all (m-j) j p v rfl hj hp h

theorem wordScanInv (G:List (List Nat)) (coef word:List Nat) (m n i w out:Nat)
    (hm:G.length=m) (hc:coef.length=m) (hG:∀ r∈G,Good n r) (hword:Good n word) (hi:i≤n)
    (h:Eval program [encMat G,encVec coef,encVec word,.nat m,.nat n,.nat i,.nat w] wordScanBody (.nat out)) :
    (∀ j,i≤j→j<n→bitAt word j=bitAt (combineAt n G coef m) j) ∧ out=w+(word.drop i).sum := by
  have all : ∀ d i w out, n-i=d→i≤n→
    Eval program [encMat G,encVec coef,encVec word,.nat m,.nat n,.nat i,.nat w] wordScanBody (.nat out) →
    (∀ j,i≤j→j<n→bitAt word j=bitAt (combineAt n G coef m) j) ∧ out=w+(word.drop i).sum := by
    intro d
    induction d using Nat.strongRecOn with
    | ind d ih =>
      intro i w out hd hi h
      by_cases hl:i<n
      · have h := orderKnown h (.loc rfl) (.loc rfl) (by simp [kOrder,hl,findArm] <;> rfl)
        have hidx:i<word.length := by rw [hword.1];exact hl
        have h := letKnown (getLocNatVal rfl rfl (encGet hidx)) h
        obtain ⟨a,b,ha,hb,he,h⟩ := eqGuard h (natNotFalse out) (natNotNone out)
        have ha' := Value.nat.inj (knownLoc ha rfl)
        have hcp := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit (.cons .lit .nil)))))) (d:=colParityDef) rfl rfl hb
        have hb' := Value.nat.inj (colParityInv G coef m n i 0 0 hm hc hG hl (by omega) (combineAtZeroBit hl G coef).symm hcp)
        have hbit : bitAt word i=bitAt (combineAt n G coef m) i := by omega
        have ht := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) (.cons (primKnown (.loc rfl) (.loc rfl)) .nil))))))) (d:=wordScanDef) rfl rfl h
        obtain ⟨hall,hout⟩ := ih (n-(i+1)) (by omega) (i+1) (w+bitAt word i) out rfl (by omega) ht
        refine ⟨?_,?_⟩
        · intro j hj hjn
          by_cases heq:j=i
          · subst j;exact hbit
          · exact hall j (by omega) hjn
        · rw [hout,List.drop_eq_getElem_cons hidx,List.sum_cons]
          simp [bitAt,List.getElem?_eq_getElem hidx,Nat.add_assoc]
      · have heq:i=n := by omega
        have h := orderKnown h (.loc rfl) (.loc rfl) (by simp [kOrder,heq,findArm] <;> rfl)
        have he := Value.nat.inj (knownLoc h rfl)
        refine ⟨by intro j hj hjn;omega,?_⟩
        simpa [heq,←hword.1] using he
  exact all (n-i) i w out rfl hi h

theorem wordProofInv (G:List (List Nat)) (m n out:Nat) (wit:Value)
    (hm:G.length=m) (hG:∀ r∈G,Good n r)
    (h:Eval program [encMat G,.nat m,.nat n,wit] wordProofBody (.nat out)) :
    ∃ w : List Nat,rowSpan n G w ∧ weight w=out := by
  obtain ⟨a,b,ha,hb,he,h⟩ := eqGuard h (natNotFalse out) (natNotNone out)
  obtain ⟨vs,hvs,hvl⟩ := lengthNatural ha
  have hW := knownLoc hvs rfl
  subst wit
  have hb' := Value.nat.inj (litInv hb)
  subst b
  have hvl2:vs.length=2 := by omega
  rcases vs with _|⟨cv,vs⟩
  · simp at hvl2
  rcases vs with _|⟨wv,vs⟩
  · simp at hvl2
  have hn : vs.length=0 := by change vs.length+1+1=2 at hvl2;omega
  have hn := List.length_eq_zero_iff.mp hn
  subst vs
  have h := letKnown (getVal rfl rfl) h
  have h := letKnown (getVal rfl rfl) h
  obtain ⟨p,hc,h⟩ := guardInv h (natNotFalse out) (natNotNone out)
  have hcv := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) .nil)) (d:=vecDef) rfl rfl hc
  obtain ⟨coef,hce,hcoef,hp⟩ := vecInv cv m p hcv
  subst p; subst cv
  obtain ⟨p,hw,h⟩ := guardInv h (natNotFalse out) (natNotNone out)
  have hwv := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) .nil)) (d:=vecDef) rfl rfl hw
  obtain ⟨word,hwe,hword,hp⟩ := vecInv wv n p hwv
  subst p; subst wv
  have hscan := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit (.cons .lit .nil))))))) (d:=wordScanDef) rfl rfl h
  obtain ⟨hall,hout⟩ := wordScanInv G coef word m n 0 0 out hm hcoef.1 hG hword (by omega) hscan
  let combined:=combineAt n G coef m
  have hg:=combineGood hG coef m (by omega)
  have wordeq : word=combined := by
    apply List.ext_getElem?
    intro j
    by_cases hj:j<n
    · have he := hall j (by omega) hj
      have h1:j<word.length := by rw [hword.1];exact hj
      have h2:j<combined.length := by rw [hg.1];exact hj
      have h2a:j<(combineAt n G coef m).length := h2
      simp [bitAt,List.getElem?_eq_getElem h1,List.getElem?_eq_getElem h2a] at he
      change word[j]?=(combineAt n G coef m)[j]?
      rw [List.getElem?_eq_getElem h1,List.getElem?_eq_getElem h2a,he]
    · change word[j]?=(combineAt n G coef m)[j]?
      rw [List.getElem?_eq_none (by rw [hword.1];omega),List.getElem?_eq_none (by rw [hg.1];omega)]
  refine ⟨word,?_,?_⟩
  · rw [wordeq];unfold rowSpan;rw [hm]; exact combineSpan coef m (by omega)
  · simpa [weight] using hout.symm

#print axioms colParityInv
#print axioms wordScanInv
#print axioms wordProofInv
end LoomE3.ShelfCode
