import Shelf4.Refute.Cap.Follows
namespace LoomE4.RefuteCap
set_option linter.unusedVariables false
set_option linter.unusedSimpArgs false
open ExactBody Caps Refute
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000
theorem diff_width {B a p:Nat}(ha:bits a≤B)(hp:bits p≤B):bits (diffMask a p)≤B:=by
 exact xor_width_cap ha (and_width ha hp)
theorem pnext_width {B a b p q:Nat}(ha:bits a≤B)(hb:bits b≤B)(hp:bits p≤B)(hq:bits q≤B):
 bits (pNext (diffMask a p) (diffMask b q) p)≤B:=by
 unfold pNext
 split
 · exact or_width_cap hp (diff_width hb hq)
 · exact hp
theorem qnext_width {B a b p q:Nat}(ha:bits a≤B)(hb:bits b≤B)(hp:bits p≤B)(hq:bits q≤B):
 bits (qNext (diffMask a p) (diffMask b q) q)≤B:=by
 unfold qNext
 split
 · exact hq
 · exact or_width_cap hq (diff_width ha hp)
theorem missing_cap {B j k:Nat}(hB:2≤B)(hj:bits j≤B)(hk:bits k≤B):
 missingPrice j k≤followBill B:=by
 simp [missingPrice,followBill,pickPrice,Pair.le_def,Pair.add_W,Pair.add_C];omega
theorem late_cap {B j i k:Nat}(hB:2≤B)(hj:bits j≤B)(hi:bits i≤B)(hk:bits k≤B):
 latePrice j i k≤followBill B:=by
 have c:=cmp_cap hi hk
 simp [latePrice,followBill,pickPrice,qCmp,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
theorem valid_cap (B j i k a b p q:Nat)(r:Pair)(hB:2≤B)
 (hj:bits j≤B)(hj1:bits (j+1)≤B)(hi:bits i≤B)(hk:bits k≤B)
 (ha:bits a≤B)(hb:bits b≤B)(hp:bits p≤B)(hq:bits q≤B):
 fValidPrice j i k a b p q r≤followBill B+r:=by
 have h0:bits 0≤B:=Nat.le_trans (by decide:bits 0≤2) hB
 have h1:bits 1≤B:=Nat.le_trans (by decide:bits 1≤2) hB
 have Da:=diff_width ha hp
 have Eb:=diff_width hb hq
 have Dsub:=bits_mono (Nat.sub_le (diffMask a p) 1)
 have Esub:=bits_mono (Nat.sub_le (diffMask b q) 1)
 have hdsub:bits (diffMask a p-1)≤B:=by omega
 have hesub:bits (diffMask b q-1)≤B:=by omega
 have c0:=cmp_cap hi hk
 have cD:=cmp_cap Da h0
 have cE:=cmp_cap Eb h0
 have a1:=and_cap ha hp
 have a2:=and_cap hb hq
 have x1:=xor_cap ha (and_width ha hp)
 have x2:=xor_cap hb (and_width hb hq)
 have g0:=pick_cap h0
 have g1:=pick_cap h1
 have gi:=pick_cap hi
 have gj:=pick_cap hj
 have ad:=add_cap hj h1 hj1
 have sd:=sub_cap Da h1
 have se:=sub_cap Eb h1
 have andD:=and_cap Da hdsub
 have andE:=and_cap Eb hesub
 have cDd:=cmp_cap (and_width Da hdsub) h0
 have cEe:=cmp_cap (and_width Eb hesub) h0
 have od:=or_cap hq Da
 have oe:=or_cap hp Eb
 unfold fValidPrice
 dsimp only
 split
 · split
   · simp [fPrefix,followBill,qCmp,qBit,qGet,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
   · unfold fSinglePrice
     split <;> simp [fPrefix,followBill,qCmp,qBit,qGet,qAdd,qSub,Pair.le_def,Pair.add_W,Pair.add_C] at * <;> omega
 · split
   · unfold fSinglePrice
     split <;> simp [fPrefix,followBill,qCmp,qBit,qGet,qAdd,qSub,Pair.le_def,Pair.add_W,Pair.add_C] at * <;> omega
   · simp [fPrefix,followBill,qCmp,qBit,qGet,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega

def rowsOK (T:List (List Nat))(B:Nat):Prop:=
 ∀ i,i<T.length→∃ a b t,T[i]?=some (a::b::t) ∧ bits a≤B ∧ bits b≤B

theorem follows_budget (T:List (List Nat))(c:List Nat)(k j n p q B:Nat)
 (hB:2≤B)(hk:k≤T.length)(hkb:bits k≤B)
 (hjn:j+n=c.length)(hcl:bits c.length≤B)
 (hp:bits p≤B)(hq:bits q≤B)(hwidth:∀ x∈c,bits x≤B)(hrows:rowsOK T B):
 ∃ v r,Call program 1 (fEnv T k (rowV c) j (.nat p) (.nat q)) v r ∧ r≤scale (n+1) (followBill B):=by
 induction n generalizing j p q with
 | zero=>
   have hj:bits j≤B:=by have h:=bits_mono (show j≤c.length by omega);omega
   have hm:c[j]?=none:=List.getElem?_eq_none (by omega)
   exact ⟨Value.none,missingPrice j k,follows_missing T k j c (.nat p) (.nat q) hm,by simpa [scale] using missing_cap hB hj hkb⟩
 | succ n ih=>
   have hj:j<c.length:=by omega
   let i:=c[j]'hj
   have he:c[j]?=some i:=by rw [List.getElem?_eq_getElem hj]
   have hi:bits i≤B:=hwidth i (List.getElem_mem hj)
   have hjb:bits j≤B:=Nat.le_trans (bits_mono (by omega:j≤c.length)) hcl
   have hj1:bits (j+1)≤B:=Nat.le_trans (bits_mono (by omega:j+1≤c.length)) hcl
   by_cases hik:i<k
   · obtain ⟨a,b,t,ht,ha,hb⟩:=hrows i (by omega)
     have hp' :=pnext_width ha hb hp hq
     have hq' :=qnext_width ha hb hp hq
     obtain ⟨v,r,hr,hprice⟩:=ih (j+1) (pNext (diffMask a p) (diffMask b q) p) (qNext (diffMask a p) (diffMask b q) q)
       (by omega) hp' hq'
     refine ⟨fResult (diffMask a p) (diffMask b q) v,fValidPrice j i k a b p q r,follows_valid T k j i a b p q c t v r hik he ht hr,?_⟩
     have hcap:=valid_cap B j i k a b p q r hB hjb hj1 hi hkb ha hb hp hq
     rw [scale_succ]
     simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
   · have hc:=late_cap hB hjb hi hkb
     refine ⟨noV,latePrice j i k,follows_late T k j i c (.nat p) (.nat q) he (by omega),?_⟩
     have hscale:scale 1 (followBill B)≤scale (n+1+1) (followBill B):=scale_mono (by omega)
     simp [scale,Pair.le_def] at *;omega
end LoomE4.RefuteCap
