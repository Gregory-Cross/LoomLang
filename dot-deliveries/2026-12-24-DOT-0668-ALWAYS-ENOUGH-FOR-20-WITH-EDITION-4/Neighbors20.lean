import Helpers20
namespace LoomE4.Ramsey668
open ExactBody668 Tariff668
set_option maxRecDepth 30000
set_option maxHeartbeats 15000000
def baseOracle : Oracle := fun f vs=>match f,vs with
 | 0,[.nat a,.nat b]=>some (.nat (if a=b then 1 else 0),eqPrice a b)
 | 1,[.nat a,.nat b]=>some (.nat (if a<b then 1 else 0),eqPrice a b)
 | 2,[.nat a,.nat b]=>some (.nat ((a>>>b)&&&1),bitPrice a b)
 | _,_=>none
theorem base_ok:OracleOK program baseOracle := by
 intro f vs v q h
 unfold baseOracle at h
 split at h
 · rename_i a b;cases h;exact eq_exact a b
 · rename_i a b;cases h;exact lt_exact a b
 · rename_i a b;cases h;exact bit_exact a b
 · cases h
def neighborValue (n r mode:Nat):Nat:=if mode=0 then r else ((1<<<n)-1)^^^r
def neighborPre (mode:Nat):Pair:=
 (localQuote.price+literalQuote.price+⟨0,0⟩+callQuote.price+eqPrice mode 0)+literalQuote.price+(compareQuote (if mode=0 then 1 else 0) 1).price
def neighborPrice (n r mode:Nat):Pair :=
 if mode=0 then neighborPre mode+localQuote.price
 else neighborPre mode+((literalQuote.price+localQuote.price+(shlQuote 1 n).price)+literalQuote.price+(subQuote (1<<<n) 1).price+localQuote.price+(xorQuote ((1<<<n)-1) r).price)
theorem neighbor_exact (n r mode:Nat):
 Call program 3 [.nat n,.nat r,.nat mode] (.nat (neighborValue n r mode)) (neighborPrice n r mode):=by
 refine ⟨neighborsDef,neighborsBody,rfl,rfl,eval_sound base_ok _ 256 _ _ _ ?_⟩
 by_cases hz:mode=0
 · simp [eval,args,neighborsBody,baseOracle,neighborValue,neighborPrice,neighborPre,primEvent,analyse,findArm,orderOf,order,hz]
   apply Pair.ext' <;> simp <;> omega
 · simp [eval,args,neighborsBody,baseOracle,neighborValue,neighborPrice,neighborPre,primEvent,analyse,findArm,orderOf,order,hz]
   apply Pair.ext' <;> simp <;> omega

theorem neighbor_width {n r mode:Nat}(hr:r<2^n):neighborValue n r mode<2^n:=by
 unfold neighborValue
 split
 · exact hr
 · have h1:(1<<<n)-1<2^n:=by rw [Nat.shiftLeft_eq];simp;have:=Nat.two_pow_pos n;omega
   exact Nat.xor_lt_two_pow h1 hr

theorem neighbor_cap {B n r mode:Nat}(hB:3≤B)(hn:n+1≤B)(hr:bits r≤B)(hm:bits mode≤B):
 neighborPrice n r mode≤⟨11+2*(qCmp B).W+(qShl n).W+(qAB B).W+(qBit B).W,2*(qCmp B).C+(qShl n).C+(qAB B).C+(qBit B).C⟩:=by
 have h1:bits (0:Nat)≤B:=by rw [show bits (0:Nat)=1 by decide];omega
 have h2:bits (1:Nat)≤B:=by rw [show bits (1:Nat)=1 by decide];omega
 have he:=eq_cap hm h1
 have ht:bits (if mode=0 then 1 else 0)≤B:=by split <;> assumption
 have hc:=compare_cap ht h2
 have hs:=shift1_cap (n:=n) (y:=n) (Nat.le_refl n)
 have hi:bits (1<<<n)≤B:=by rw [shl_width];simp [show bits (1:Nat)=1 by decide];omega
 have hd:=sub_cap hi h2
 have hsub:bits ((1<<<n)-1)≤B:=Nat.le_trans (bits_mono (Nat.sub_le _ _)) hi
 have hx:=xor_cap hsub hr
 by_cases hz:mode=0 <;> simp [neighborPrice,neighborPre,hz,localQuote,literalQuote,callQuote,Quote.price,Quote.known,Pair.le_def] at * <;> omega
#print axioms neighbor_exact
#print axioms neighbor_width
#print axioms neighbor_cap
end LoomE4.Ramsey668
