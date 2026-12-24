import SearchLeaves667
namespace LoomE4.Ramsey668
open ExactBody668 Tariff668 Tree667
set_option maxRecDepth 40000
set_option maxHeartbeats 60000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

def bitAt (mask i:Nat):Nat:=(mask>>>i)&&&1
def preCost (n k i mask:Nat)(flag:Nat):Pair :=
 guardCost k 0 0 + guardCost i n 1 +
 (⟨1,0⟩+(subQuote n i).price+guardCost (n-i) k 0) +
 (⟨1,0⟩+(shrQuote mask i).price+guardCost (mask>>>i) 0 0) +
 (⟨2,0⟩+bitPrice mask i+guardCost (bitAt mask i) 1 flag)
def takeCost (rs:List Nat)(n k i mask w mode:Nat):Pair :=
 ⟨17,0⟩+(subQuote k 1).price+(addQuote i 1).price+
 (.known .getInside (2+bits i) 0:Quote).price+
 neighborPrice n (rowAt rs i) mode+(andQuote mask (neighborValue n (rowAt rs i) mode)).price+
 (shlQuote 1 i).price+(orQuote w (1<<<i)).price
def skipCost (i:Nat):Pair:=⟨9,0⟩+(addQuote i 1).price

theorem args_ne (rs:List Nat)(n k i mask w mode:Nat)(hk:0<k):
 skipArgs rs n k i mask w mode≠takeArgs rs n k i mask w mode:=by
 intro he
 have h:=congrArg (fun vs:List Value=>vs[2]?) he
 simp [skipArgs,takeArgs,argv] at h
 omega

theorem search_step (rs:List Nat)(n k i mask w mode B:Nat)
 (hB:3≤B)(hk:0<k)(hi:i<n)(hki:k≤n-i)(hm:mask>>>i≠0)
 (hkw:bits k≤B)(hn:bits n≤B)(hinc:bits (i+1)≤B)(hmask:bits mask≤B)
 (hw:bits w≤B)(hmode:bits mode≤B)(hshift:bits (1<<<i)≤B)
 (hn1:n+1≤B)(hl:rs.length=n)(hrow:rowAt rs i<2^n)
 (vT vS:Nat)(pT pS:Pair)(hvT:bits vT≤B)
 (ht:Call program 6 (takeArgs rs n k i mask w mode) (.nat vT) pT)
 (hs:Call program 6 (skipArgs rs n k i mask w mode) (.nat vS) pS):
 ∃ p,Call program 6 (argv rs n k i mask w mode)
   (.nat (if bitAt mask i=1 ∧ vT≠0 then vT else vS)) p ∧ p≤searchUnit B n+pT+pS:=by
 have h0:bits 0≤B:=by change 1≤B;omega
 have h1:bits 1≤B:=by change 1≤B;omega
 have hiw:bits i≤B:=Nat.le_trans (bits_mono (by omega : i≤n)) hn
 have hsw:bits (n-i)≤B:=Nat.le_trans (bits_mono (Nat.sub_le _ _)) hn
 have hsh:bits (mask>>>i)≤B:=by rw [shr_width];omega
 have hb:bits (bitAt mask i)≤B:=by have hh:bits ((mask>>>i)&&&1)≤min (bits (mask>>>i)) (bits 1):=(and_range _ _).2;unfold bitAt;omega
 have hrw:=widthSmall hrow hn1
 have hneigh:=neighbor_width (mode:=mode) hrow
 have hneww:=widthSmall hneigh hn1
 have hq:=eq_cap hkw h0
 have hlt:=eq_cap hiw hn
 have hlt2:=eq_cap hsw hkw
 have he:=eq_cap hsh h0
 have he2:=eq_cap hb h1
 have he3:=eq_cap hvT h0
 have hc0:=compare_cap h0 h1
 have hc1:=compare_cap h1 h1
 have hsub:=sub_cap hn hiw
 have hsub2:=sub_cap hkw h1
 have hr:=shr_cap hmask (show i≤n by omega)
 have hbq:=bit_cap (B:=B) (n:=n) (by omega) hmask (show i≤n by omega)
 have hnei:=neighbor_cap hB hn1 hrw hmode
 have hget:(.known .getInside (2+bits i) 0:Quote).price≤qGet B:=by simp [Quote.known,Quote.price,qGet,Pair.le_def];omega
 have hAnd:=and_cap hmask hneww
 have hShl:=shift1_cap (n:=n) (y:=i) (by omega)
 have hOr:=or_cap hw hshift
 have hAdd:=add_cap hiw h1 (show bits (i+1)≤B+1 by omega)
 have hne:k≠0:=by omega
 have hnot:¬n-i<k:=by omega
 have hKDiff:k≠k-1:=by omega
 have hArgs:=args_ne rs n k i mask w mode hk
 let o:=withSearch (takeArgs rs n k i mask w mode) (skipArgs rs n k i mask w mode) (some (.nat vT,pT)) (some (.nat vS,pS))
 have hok:OracleOK program o:=withSearch_ok (some_search ht) (some_search hs)
 have hidx:i<rs.length:=by omega
 by_cases hb1:bitAt mask i=1
 · simp [bitAt] at hb1
   by_cases hvz:vT=0
   · refine ⟨preCost n k i mask 1 + takeCost rs n k i mask w mode + pT + guardCost vT 0 1 + skipCost i + pS,⟨searchDef,searchBody,rfl,rfl,eval_sound hok _ 256 _ _ _ ?_⟩,?_⟩
     · simp [eval,args,searchBody,argv,o,withSearch,baseOracle,primEvent,analyse,findArm,orderOf,order,hne,hi,hnot,hm,hb1,hvz,row_get,hidx,takeArgs,skipArgs,bitAt,hArgs,hKDiff] <;>
          (apply Pair.ext' <;> simp [preCost,takeCost,skipCost,guardCost,bitAt,localQuote,literalQuote,callQuote,Quote.price,Quote.known,hm,hvz,hb1] <;> omega)
     · simp [preCost,takeCost,skipCost,guardCost,searchUnit,smul,localQuote,literalQuote,callQuote,Quote.price,Quote.known,Pair.le_def] at * <;> omega
   · refine ⟨preCost n k i mask 1 + takeCost rs n k i mask w mode + pT + guardCost vT 0 0 + ⟨1,0⟩,⟨searchDef,searchBody,rfl,rfl,eval_sound hok _ 256 _ _ _ ?_⟩,?_⟩
     · simp [eval,args,searchBody,argv,o,withSearch,baseOracle,primEvent,analyse,findArm,orderOf,order,hne,hi,hnot,hm,hb1,hvz,row_get,hidx,takeArgs,skipArgs,bitAt,hArgs,hKDiff] <;>
          (apply Pair.ext' <;> simp [preCost,takeCost,skipCost,guardCost,bitAt,localQuote,literalQuote,callQuote,Quote.price,Quote.known,hm,hvz,hb1] <;> omega)
     · simp [preCost,takeCost,skipCost,guardCost,searchUnit,smul,localQuote,literalQuote,callQuote,Quote.price,Quote.known,Pair.le_def] at * <;> omega
 · simp [bitAt] at hb1
   refine ⟨preCost n k i mask 0 + skipCost i + pS,⟨searchDef,searchBody,rfl,rfl,eval_sound hok _ 256 _ _ _ ?_⟩,?_⟩
   · simp [eval,args,searchBody,argv,o,withSearch,baseOracle,primEvent,analyse,findArm,orderOf,order,hne,hi,hnot,hm,hb1,row_get,hidx,takeArgs,skipArgs,bitAt,hArgs,hKDiff] <;>
      (apply Pair.ext' <;> simp [preCost,takeCost,skipCost,guardCost,bitAt,localQuote,literalQuote,callQuote,Quote.price,Quote.known,hm,hb1] <;> omega)
   · simp [preCost,takeCost,skipCost,guardCost,searchUnit,smul,localQuote,literalQuote,callQuote,Quote.price,Quote.known,Pair.le_def] at * <;> omega

#print axioms args_ne
#print axioms search_step
end LoomE4.Ramsey668
