import AccBudget24
import Start24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

def rowPrice (n:Nat) (a b c:Pair):Pair:=⟨18,0⟩+pickCost n+scale 2 (pickCost 0)+scale 2 (pickCost 1)+a+b+c

theorem row_exact (rs xs:List (Bool×Nat)) (rel n d p q u v:Nat) (hn:n<rs.length)
 (out:Value) (a b c:Pair)
 (ha:Call program 0 [sV rs[n].1 rs[n].2,.nat d] (pairV p q) a)
 (hb:Call program 1 [signedList rs,signedList xs,.nat n,.nat p,.nat q] (pairV u v) b)
 (hc:Call program 3 [rV rel,.nat u,.nat v] out c):
 Call program 4 [signedList rs,rV rel,signedList xs,.nat n,.nat d] out (rowPrice n a b c):=by
 let oa:=extendO NoCalls 0 [sV rs[n].1 rs[n].2,.nat d] (pairV p q) a
 let ob:=extendO oa 1 [signedList rs,signedList xs,.nat n,.nat p,.nat q] (pairV u v) b
 let oc:=extendO ob 3 [rV rel,.nat u,.nat v] out c
 have hO:=extendO_ok (extendO_ok (extendO_ok noCalls_ok ha) hb) hc
 have hget:(rs.map (fun z=>sV z.1 z.2))[n]?=some (sV rs[n].1 rs[n].2):=by rw [List.getElem?_map,(List.getElem?_eq_some_getElem_iff hn).2 trivial];rfl
 refine ⟨rowDef,rowBody,rfl,rfl,eval_sound hO _ 100 _ _ _ ?_⟩
 simp [eval,args,rowBody,signedList,rV,pairV,getEvent,hget,oc,ob,oa,extendO_miss,extendO_hit,rowPrice,pickCost,scale]
 apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.known,Quote.price,localQuote,literalQuote,callQuote] <;> omega

theorem row_budget (rs xs:List (Bool×Nat)) (rel n d H b:Nat) (hn:n<rs.length) (hxn:n≤xs.length)
 (hrel:rel<3) (hnB:bits n≤H) (hH:3≤H) (hb:1≤b) (hbH:2*b≤H)
 (hrs:∀ z∈rs,bits z.2≤b) (hxs:∀ z∈xs,bits z.2≤b) (hd:bits d≤b)
 (hroom:(n+1)*2^(2*b)<2^H):
 ∃ flag:Bool,∃ price:Pair, Call program 4 [signedList rs,rV rel,signedList xs,.nat n,.nat d] (truthV flag) price ∧
 price≤rowCap H b n:=by
 let P:=if rs[n].1 then rs[n].2*d else 0
 let N:=if rs[n].1 then 0 else rs[n].2*d
 have hpn:P+N=rs[n].2*d:=by dsimp [P,N];split <;> omega
 have hx:=hrs rs[n] (List.getElem_mem hn)
 have hp0:rs[n].2*d<2^(2*b):=by
  exact Nat.lt_of_lt_of_le lt_two_pow_mul (Nat.pow_le_pow_right (by decide) (by omega))
 have hspace:P+N+n*2^(2*b)<2^H:=by rw [hpn];rw [Nat.add_mul] at hroom;omega
 obtain ⟨u,v,c,hc,hcv,hcp⟩:=along_budget rs xs n P N H b (by omega) hxn hH hb hnB hrs hxs hspace
 have hout:u+v<2^H:=Nat.lt_of_le_of_lt hcv hspace
 have hu:bits u≤H:=(lt_two_pow_iff_bits_le (by omega)).1 (by omega)
 have hv:bits v≤H:=(lt_two_pow_iff_bits_le (by omega)).1 (by omega)
 have hminus:Call program 0 [sV rs[n].1 rs[n].2,.nat d] (pairV P N) (minusPrice rs[n].1 rs[n].2 d):=by
  have he:=minus_exact rs[n].1 rs[n].2 d
  cases hs:rs[n].1 <;> simpa [P,N,hs,minusOut] using he
 have hcc:Call program 1 [signedList rs,signedList xs,.nat n,.nat P,.nat N] (pairV u v) c:=by
  exact hc
 let flag:Bool:=if rel=0 then decide (u≤v) else if rel=1 then decide (u<v) else decide (u=v)
 have hf:Call program 3 [rV rel,.nat u,.nat v] (truthV flag) (fitsPrice u v):=fits_exact rel u v hrel
 let price:=rowPrice n (minusPrice rs[n].1 rs[n].2 d) c (fitsPrice u v)
 refine ⟨flag,price,row_exact rs xs rel n d P N u v hn _ _ _ _ hminus hcc hf,?_⟩
 have hc0:=fits_budget u v H b hu hv
 have hm:=minus_budget rs[n].1 rs[n].2 d H b hx hd hH hbH
 have hb0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) hH
 have hb1:bits 1≤H:=Nat.le_trans (by decide:bits 1≤3) hH
 simp [price,rowPrice,pickCost,scale,rowCap,rowBill,bill,Pair.le_def,Pair.add_W,Pair.add_C,qGet,qLen,qTuple,qCase,qAdd,qSub,qCmp,qMul] at *
 omega
#print axioms row_budget
end LoomE4.Inequalities
