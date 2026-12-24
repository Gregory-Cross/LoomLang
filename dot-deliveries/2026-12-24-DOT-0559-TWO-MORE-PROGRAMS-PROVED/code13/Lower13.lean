import Weight13
namespace LoomE3.ShelfCode
open Invert CodeMath

def atValue (W:List Value) (i:Nat) : Value := W[i]?.getD .none

theorem getAnyVal {env : List Value} {s : Site} {a b : Expr} {xs : List Value} {i : Nat}
    (ha:Eval program env a (.tuple xs)) (hb:Eval program env b (.nat i)) :
    Eval program env (.get s a b) (atValue xs i) := by
  have h : Eval program env (.get s a b) (getEvent (.tuple xs) (.nat i)).2 :=
    .get (.obtainCons ha (.obtainCons hb (.obtainNil rfl .ret)))
  have he:(getEvent (.tuple xs) (.nat i)).2=atValue xs i := by cases he:xs[i]? <;> simp [atValue,getEvent,he]
  exact he ▸ h

theorem atValueSome {W:List Value} {i:Nat} {w:List Nat}
    (h:atValue W i=encVec w) : W[i]?=some (encVec w) := by
  unfold atValue at h
  cases he:W[i]? with
  | none => simp [he,encVec,Value.none] at h
  | some z => simp [he] at h; rw [h]

theorem plainPairInv (X Y:List Nat) (Z:Value) (n d:Nat) (hx:Good n X) (hy:Good n Y) (p:Value)
    (h:Eval program [encVec X,encVec Y,Z,.nat n,.nat d] plainPairBody (.case truth 1 p)) :
    Z=encVec (wordXor X Y) ∧ (0<weight (wordXor X Y)→d≤weight (wordXor X Y)) := by
  have hf:=truthTrueNotFalse p
  have hn:=truthTrueNotNone p
  obtain ⟨a,b,ha,hb,he,h⟩ := eqGuard h hf hn
  obtain ⟨vs,hvs,hvl⟩ := lengthNatural ha
  have hZ:=knownLoc hvs rfl
  subst Z
  have hb' := Value.nat.inj (knownLoc hb rfl)
  subst b
  have hz:vs.length=n := by omega
  obtain ⟨w,hw,h⟩ := letInv h
  obtain ⟨a,out,hle,hw',hle',h⟩ := leGuard h hf hn
  have he' := knownLoc hw' rfl
  subst w
  have hword := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit (.cons .lit .nil)))))) (d:=plainWordDef) rfl rfl hw
  obtain ⟨hall,hout⟩ := plainWordInv X Y vs n 0 0 out hx hy hz (by omega) hword
  have hxy := goodXor hx hy
  have heq:vs=(wordXor X Y).map Value.nat := eqMapOfElems vs _ (hz.trans hxy.1.symm) (fun i hi=>hall i (by omega) (by rwa [hxy.1] at hi))
  refine ⟨by simp [encVec,heq],?_⟩
  intro hpos
  have hout':out=weight (wordXor X Y) := by simpa [weight] using hout
  obtain ⟨payload,hinner,hret⟩ := guardInv h hf hn
  have hne:out≠0 := by omega
  have hinner' := branchKnown hinner (callEval (d:=eqDef) (.cons (.loc rfl) (.cons .lit .nil)) rfl rfl (eqVal out 0)) (by simp [hne,analyse,findArm,tv,truth,Value.empty] <;> rfl)
  have hc := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) .nil)) (d:=leDef) rfl rfl hinner'
  obtain ⟨x,y,hx',hy',hxy',_⟩ := leBodyInv hc
  simp at hx' hy'
  subst x; subst y
  omega

theorem pairLoopInv (W:List Value) (Y:List Nat) (p k1 n d k:Nat) (hk:k≤k1) (z:Value)
    (h:Eval program [.tuple W,encVec Y,.nat p,.nat k1,.nat n,.nat d,.nat k] pairLoopBody (.case truth 1 z)) :
    ∀ i,k≤i→i<k1→∃ payload,Eval program [atValue W i,encVec Y,atValue W (p+i),.nat n,.nat d] plainPairBody (.case truth 1 payload) := by
  have all : ∀ delta k z, k1-k=delta → k≤k1 →
      Eval program [.tuple W,encVec Y,.nat p,.nat k1,.nat n,.nat d,.nat k] pairLoopBody (.case truth 1 z) →
      ∀ i,k≤i→i<k1→∃ payload,Eval program [atValue W i,encVec Y,atValue W (p+i),.nat n,.nat d] plainPairBody (.case truth 1 payload) := by
    intro delta
    induction delta using Nat.strongRecOn with
    | ind delta ih =>
      intro k z hd hk h i hki hik
      have hl:k<k1 := by omega
      have h := orderKnown h (.loc rfl) (.loc rfl) (by simp [kOrder,hl,findArm] <;> rfl)
      obtain ⟨payload,hpair,h⟩ := guardInv h (truthTrueNotFalse z) (truthTrueNotNone z)
      have he := callBodyInv (.cons (getAnyVal (.loc rfl) (.loc rfl)) (.cons (.loc rfl)
        (.cons (getAnyVal (.loc rfl) (primKnown (op:=.add) (a:=.nat p) (b:=.nat k) (.loc rfl) (.loc rfl))) (.cons (.loc rfl) (.cons (.loc rfl) .nil))))) (d:=plainPairDef) rfl rfl hpair
      by_cases hi:i=k
      · subst i; exact ⟨payload,he⟩
      ·
        -- Use arbitrary guard payload: local positions of source call are unaffected.
        have ht := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) .nil))))))) (d:=pairLoopDef) rfl rfl h
        exact ih (k1-(k+1)) (by omega) (k+1) z rfl (by omega) ht i (by omega) hik
  exact all (k1-k) k z rfl hk h

def VCover (n:Nat) (G:List (List Nat)) (W:List Value) (j p:Nat) : Prop :=
    ∀ w, Span n G j w → ∃ k,k<p ∧ W[k]?=some (encVec w)
def VLower (n d j:Nat) (G:List (List Nat)) : Prop :=
    ∀ w, Span n G j w → 0<weight w → d≤weight w

theorem blocksInv (W:List Value) (G:List (List Nat)) (n m d j p:Nat)
    (hm:G.length=m) (hG:∀ r∈G,Good n r) (hj:j≤m)
    (hc:VCover n G W j p) (hl:VLower n d j G) (z:Value)
    (h:Eval program [.tuple W,encMat G,.nat n,.nat m,.nat d,.nat j,.nat p] blocksBody (.case truth 1 z)) :
    VLower n d m G := by
  have all : ∀ delta j p z, m-j=delta→j≤m→VCover n G W j p→VLower n d j G→
    Eval program [.tuple W,encMat G,.nat n,.nat m,.nat d,.nat j,.nat p] blocksBody (.case truth 1 z)→VLower n d m G := by
    intro delta
    induction delta using Nat.strongRecOn with
    | ind delta ih =>
      intro j p z hd hj hc hl h
      by_cases hjm:j<m
      · have h := orderKnown h (.loc rfl) (.loc rfl) (by simp [kOrder,hjm,findArm] <;> rfl)
        obtain ⟨payload,hpair,h⟩ := guardInv h (truthTrueNotFalse z) (truthTrueNotNone z)
        have hjg:j<G.length := by omega
        let r:=G[j]'hjg
        have hr:G[j]?=some r := List.getElem?_eq_getElem hjg
        have hrGood:Good n r := hG _ (List.getElem_mem _)
        have hp := callBodyInv (.cons (.loc rfl) (.cons (getLocNatVal rfl rfl (encMatGet hjg)) (.cons (.loc rfl)
          (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons .lit .nil))))))) (d:=pairLoopDef) rfl rfl hpair
        have hpairs := pairLoopInv W r p p n d 0 (by omega) payload hp
        have hstep : ∀ w, Span n G j w → ∃ k,k<p ∧ W[p+k]?=some (encVec (wordXor w r)) ∧
            (0<weight (wordXor w r)→d≤weight (wordXor w r)) := by
          intro w hw
          obtain ⟨k,hk,he⟩ := hc w hw
          obtain ⟨payload,hp⟩ := hpairs k (by omega) hk
          have hx : atValue W k=encVec w := by simp [atValue,he]
          rw [hx] at hp
          have hgoodw := spanGood hG hw
          obtain ⟨hz,hlow⟩ := plainPairInv w r (atValue W (p+k)) n d hgoodw hrGood payload hp
          exact ⟨k,hk,atValueSome hz,hlow⟩
        have hcover : VCover n G W (j+1) (p+p) := by
          intro w hw
          cases hw with
          | skip hskip => obtain ⟨k,hk,he⟩ := hc _ hskip; exact ⟨k,by omega,he⟩
          | add hr' hskip =>
            rw [hr] at hr';cases hr'
            obtain ⟨k,hk,he,_⟩ := hstep _ hskip
            exact ⟨p+k,by omega,he⟩
        have hlow : VLower n d (j+1) G := by
          intro w hw hpos
          cases hw with
          | skip hs => exact hl _ hs hpos
          | add hr' hs =>
            rw [hr] at hr';cases hr'
            obtain ⟨_,_,_,he⟩ := hstep _ hs
            exact he hpos
        have ht := callBodyInv (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (.loc rfl) (.cons (plusVal rfl) (.cons (primKnown (.loc rfl) (.loc rfl)) .nil))))))) (d:=blocksDef) rfl rfl h
        exact ih (m-(j+1)) (by omega) (j+1) (p+p) z rfl (by omega) hcover hlow ht
      · have he:j=m := by omega
        simpa [he] using hl
  exact all (m-j) j p z rfl hj hc hl h

#print axioms plainPairInv
#print axioms pairLoopInv
#print axioms blocksInv
end LoomE3.ShelfCode
