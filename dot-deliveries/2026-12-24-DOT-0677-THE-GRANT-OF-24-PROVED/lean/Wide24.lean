import Leaves24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000

def widthRows (rs:List (List Value)):Value := .tuple (rs.map Value.tuple)
def getP (i:Nat):Pair:=⟨2+bits i,0⟩
def lenP (i:Nat):Pair:=⟨1+bits i,bits i⟩
def wideZeroPrice : Pair:=⟨3,0⟩+(compareQuote 0 0).price
def wideStepPrice (i l w:Nat) (yes:Bool) (tail:Pair):Pair:=
  ⟨if yes then 11 else 8,0⟩+(compareQuote (i+1) 0).price+(subQuote (i+1) 1).price+getP i+lenP l+(compareQuote l w).price+
  if yes then tail else ⟨0,0⟩

theorem wide_zero (rs:List (List Value)) (w:Nat):
 Call program 10 [widthRows rs,.nat w,.nat 0] (truthV true) wideZeroPrice:=by
 refine ⟨wideDef,wideBody,rfl,rfl,eval_sound noCalls_ok _ 100 _ _ _ ?_⟩
 rfl

theorem wide_equal (rs:List (List Value)) (i w:Nat) (h:i<rs.length) (hw:(rs[i]).length=w)
 (v:Value) (p:Pair) (hc:Call program 10 [widthRows rs,.nat w,.nat i] v p):
 Call program 10 [widthRows rs,.nat w,.nat (i+1)] v (wideStepPrice i w w true p):=by
 let o:=extendO NoCalls 10 [widthRows rs,.nat w,.nat i] v p
 have ho:=extendO_ok noCalls_ok hc
 have hg:(rs.map Value.tuple)[i]?=some (.tuple rs[i]):=by simp [List.getElem?_eq_some_getElem_iff h]
 refine ⟨wideDef,wideBody,rfl,rfl,eval_sound ho _ 100 _ _ _ ?_⟩
 simp [eval,args,wideBody,primEvent,analyse,findArm,orderOf,order,truthV,widthRows,subQuote,getEvent,hg,hw,lengthEvent,o,extendO_hit,wideStepPrice,getP,lenP,Pair.add_assoc']
 apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.known,Quote.price] <;> omega

theorem wide_unequal (rs:List (List Value)) (i w:Nat) (h:i<rs.length) (hw:(rs[i]).length≠w):
 Call program 10 [widthRows rs,.nat w,.nat (i+1)] (truthV false) (wideStepPrice i (rs[i]).length w false ⟨0,0⟩):=by
 have hg:(rs.map Value.tuple)[i]?=some (.tuple rs[i]):=by simp [List.getElem?_eq_some_getElem_iff h]
 refine ⟨wideDef,wideBody,rfl,rfl,eval_sound noCalls_ok _ 100 _ _ _ ?_⟩
 by_cases hl:(rs[i]).length<w <;>
   simp [eval,args,wideBody,primEvent,analyse,findArm,orderOf,order,truthV,widthRows,getEvent,hg,hw,hl,lengthEvent,wideStepPrice,getP,lenP,Pair.add_assoc'] <;>
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;> omega

theorem wide_zero_cap (H b:Nat) (hH:3≤H):wideZeroPrice≤wideBill H b:=by
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) hH
 have h:=cmp_cap h0 h0
 simp [wideZeroPrice,wideBill,bill,Pair.le_def,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul] at *;omega

theorem wide_step_cap {i l w H b:Nat}{yes:Bool}{p:Pair}
 (hH:3≤H) (hi:bits (i+1)≤H) (hl:bits l≤H) (hw:bits w≤H):
 wideStepPrice i l w yes p ≤ wideBill H b+ (if yes then p else ⟨0,0⟩) :=by
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) hH
 have h1:bits 1≤H:=Nat.le_trans (by decide:bits 1≤3) hH
 have hi0:=Nat.le_trans (bits_mono (Nat.le_succ i)) hi
 have hc:=cmp_cap hi h0
 have hc2:=cmp_cap hl hw
 have hs:=sub_cap hi h1
 cases yes <;>
   simp [wideStepPrice,wideBill,bill,Pair.le_def,getP,lenP,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul,Pair.add_W,Pair.add_C] at * <;>
   omega

theorem wide_budget (rs:List (List Value)) (i w H b:Nat) (hi:i≤rs.length) (hH:3≤H)
 (hiB:bits i≤H) (hwB:bits w≤H) (hcols:∀ row∈rs,bits row.length≤H):
 ∃ flag:Bool, ∃ p:Pair, Call program 10 [widthRows rs,.nat w,.nat i] (truthV flag) p ∧
   (flag=true ↔ ∀ j, (hj:j<i)→ (rs[j]'(Nat.lt_of_lt_of_le hj hi)).length=w) ∧ p≤scale (i+1) (wideBill H b) :=by
 induction i with
 | zero =>
   refine ⟨true,wideZeroPrice,wide_zero rs w,?_,?_⟩
   · simp
   · have hx:=wide_zero_cap H b hH
     simpa [scale] using hx
 | succ i ih =>
   have hilt:i<rs.length:=by omega
   have hij:i≤rs.length:=by omega
   have hib:=Nat.le_trans (bits_mono (Nat.le_succ i)) hiB
   have hr:=hcols rs[i] (List.getElem_mem hilt)
   by_cases hlen:rs[i].length=w
   · obtain ⟨flag,p,hp,hflag,hcap⟩:=ih hij hib
     refine ⟨flag,wideStepPrice i w w true p,wide_equal rs i w hilt hlen _ _ hp,?_,?_⟩
     · constructor
       · intro hf j hj
         by_cases e:j=i
         · subst j;exact hlen
         · exact (hflag.1 hf) j (by omega)
       · intro hh
         exact hflag.2 (fun j hj=>hh j (by omega))
     · have hs:=wide_step_cap (yes:=true) (p:=p) (b:=b) hH hiB hwB hwB
       rw [scale_succ];simp only [if_true] at hs
       simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
   · refine ⟨false,wideStepPrice i rs[i].length w false ⟨0,0⟩,wide_unequal rs i w hilt hlen,?_,?_⟩
     · simp only [Bool.false_eq_true, false_iff];intro hf;exact hlen (hf i (Nat.lt_succ_self i))
     · have hs:=wide_step_cap (yes:=false) (p:=⟨0,0⟩) (b:=b) hH hiB hr hwB
       rw [scale_succ]
       simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
#print axioms wide_budget
end LoomE4.Inequalities
