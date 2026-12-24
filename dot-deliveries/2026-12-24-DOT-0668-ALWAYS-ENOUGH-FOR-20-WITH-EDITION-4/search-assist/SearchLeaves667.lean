import Search667
namespace LoomE4.Ramsey668
open ExactBody668 Tariff668 Tree667
set_option maxRecDepth 40000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

theorem one_unit {r k B n:Nat}{p:Pair}(hp:p≤searchUnit B n):
 p≤smul (nodes r k) (searchUnit B n):=by
 have h:=nodes_at_least_one r k
 exact ⟨Nat.le_trans hp.1 (by simp [smul]; exact Nat.le_mul_of_pos_left _ (by omega)),
        Nat.le_trans hp.2 (by simp [smul]; exact Nat.le_mul_of_pos_left _ (by omega))⟩

def guardCost (a b flag:Nat):Pair:=⟨4,0⟩+eqPrice a b+(compareQuote flag 1).price

theorem search_zero (rs:List Nat)(n i mask w mode B:Nat)
 (hB:3≤B)(hw:bits w≤B):
 ∃ p,Call program 6 (argv rs n 0 i mask w mode) (.nat (w+1)) p ∧ p≤searchUnit B n:=by
 have h0:bits 0≤B:=by change 1≤B;omega
 have h1:bits 1≤B:=by change 1≤B;omega
 have hq:=eq_cap h0 h0
 have hc:=compare_cap h1 h1
 have ha:=add_cap hw h1 (show bits (w+1)≤B+1 from by
   have ha:bits (w+1)≤max (bits w) (bits 1)+1:=(add_range w 1).2
   omega)
 refine ⟨guardCost 0 0 1 + ⟨2,0⟩ + (addQuote w 1).price,⟨searchDef,searchBody,rfl,rfl,eval_sound base_ok _ 256 _ _ _ ?_⟩,?_⟩
 · simp [eval,args,searchBody,argv,baseOracle,primEvent,analyse,findArm,orderOf,order] <;> (apply Pair.ext' <;> simp [guardCost,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;> omega)
 · simp [guardCost,searchUnit,smul,localQuote,literalQuote,callQuote,Quote.price,Quote.known,Pair.le_def] at * <;> omega

theorem search_end (rs:List Nat)(n k mask w mode B:Nat)
 (hB:3≤B)(hk:0<k)(hkw:bits k≤B)(hn:bits n≤B):
 ∃ p,Call program 6 (argv rs n k n mask w mode) (.nat 0) p ∧ p≤searchUnit B n:=by
 have h0:bits 0≤B:=by change 1≤B;omega
 have h1:bits 1≤B:=by change 1≤B;omega
 have hq:=eq_cap hkw h0
 have hlt:=eq_cap hn hn
 have hc:=compare_cap h0 h1
 have hne:k≠0:=by omega
 refine ⟨guardCost k 0 0 + guardCost n n 0 + ⟨1,0⟩,⟨searchDef,searchBody,rfl,rfl,eval_sound base_ok _ 256 _ _ _ ?_⟩,?_⟩
 · simp [eval,args,searchBody,argv,baseOracle,primEvent,analyse,findArm,orderOf,order,hne] <;> (apply Pair.ext' <;> simp [guardCost,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;> omega)
 · simp [guardCost,searchUnit,smul,localQuote,literalQuote,callQuote,Quote.price,Quote.known,Pair.le_def] at * <;> omega

theorem search_impossible (rs:List Nat)(n k i mask w mode B:Nat)
 (hB:3≤B)(hk:0<k)(hi:i<n)(hki:n-i<k)
 (hkw:bits k≤B)(hn:bits n≤B):
 ∃ p,Call program 6 (argv rs n k i mask w mode) (.nat 0) p ∧ p≤searchUnit B n:=by
 have h0:bits 0≤B:=by change 1≤B;omega
 have h1:bits 1≤B:=by change 1≤B;omega
 have hiw:bits i≤B:=Nat.le_trans (bits_mono (by omega : i≤n)) hn
 have hsw:bits (n-i)≤B:=Nat.le_trans (bits_mono (Nat.sub_le _ _)) hn
 have hq:=eq_cap hkw h0
 have hlt:=eq_cap hiw hn
 have hlt2:=eq_cap hsw hkw
 have hc0:=compare_cap h0 h1
 have hc1:=compare_cap h1 h1
 have hs:=sub_cap hn hiw
 have hne:k≠0:=by omega
 refine ⟨guardCost k 0 0 + guardCost i n 1 + (⟨1,0⟩+(subQuote n i).price+guardCost (n-i) k 1) + ⟨1,0⟩,⟨searchDef,searchBody,rfl,rfl,eval_sound base_ok _ 256 _ _ _ ?_⟩,?_⟩
 · simp [eval,args,searchBody,argv,baseOracle,primEvent,analyse,findArm,orderOf,order,hne,hi,hki] <;> (apply Pair.ext' <;> simp [guardCost,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;> omega)
 · simp [guardCost,searchUnit,smul,localQuote,literalQuote,callQuote,Quote.price,Quote.known,Pair.le_def] at * <;> omega

theorem search_empty_remaining (rs:List Nat)(n k i mask w mode B:Nat)
 (hB:3≤B)(hk:0<k)(hi:i<n)(hki:k≤n-i)(hm:mask>>>i=0)
 (hkw:bits k≤B)(hn:bits n≤B)(hmask:bits mask≤B):
 ∃ p,Call program 6 (argv rs n k i mask w mode) (.nat 0) p ∧ p≤searchUnit B n:=by
 have h0:bits 0≤B:=by change 1≤B;omega
 have h1:bits 1≤B:=by change 1≤B;omega
 have hiw:bits i≤B:=Nat.le_trans (bits_mono (by omega : i≤n)) hn
 have hsw:bits (n-i)≤B:=Nat.le_trans (bits_mono (Nat.sub_le _ _)) hn
 have hq:=eq_cap hkw h0
 have hlt:=eq_cap hiw hn
 have hlt2:=eq_cap hsw hkw
 have he:=eq_cap h0 h0
 have hc0:=compare_cap h0 h1
 have hc1:=compare_cap h1 h1
 have hs:=sub_cap hn hiw
 have hr:=shr_cap hmask (show i≤n by omega)
 have hne:k≠0:=by omega
 have hnot:¬n-i<k:=by omega
 refine ⟨guardCost k 0 0 + guardCost i n 1 + (⟨1,0⟩+(subQuote n i).price+guardCost (n-i) k 0) + (⟨1,0⟩+(shrQuote mask i).price+guardCost 0 0 1) + ⟨1,0⟩,⟨searchDef,searchBody,rfl,rfl,eval_sound base_ok _ 256 _ _ _ ?_⟩,?_⟩
 · simp [eval,args,searchBody,argv,baseOracle,primEvent,analyse,findArm,orderOf,order,hne,hi,hnot,hm] <;> (apply Pair.ext' <;> simp [guardCost,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;> omega)
 · simp [guardCost,searchUnit,smul,localQuote,literalQuote,callQuote,Quote.price,Quote.known,Pair.le_def] at * <;> omega

#print axioms search_zero
#print axioms search_end
#print axioms search_impossible
#print axioms search_empty_remaining
end LoomE4.Ramsey668
