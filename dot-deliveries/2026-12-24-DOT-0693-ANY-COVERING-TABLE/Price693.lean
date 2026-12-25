import Source693
namespace Cover693
open LoomE4
set_option maxHeartbeats 10000000

def maxWork (H:Nat):Nat:=H*H+20*H+8*bits (4*H+4)+32
def maxCons (H:Nat):Nat:=2*H+4
def eventBound (L M:Nat):Nat:=1024*(L+1)*(M+1)+1
def budget (B L M:Nat):Pair:=⟨eventBound L M * maxWork (B+2),eventBound L M * maxCons (B+2)⟩

theorem bits_mono {x y:Nat}(h:x≤y):bits x≤bits y:=by
 by_cases h0:x=0
 · subst x
   unfold bits; split <;> split <;> omega
 · have hy:y≠0:=by omega
   have hp:2^x.log2≤x:=(Nat.le_log2 h0).mp (Nat.le_refl _)
   have hlog:x.log2≤y.log2:=(Nat.le_log2 hy).mpr (Nat.le_trans hp h)
   simpa [bits,h0,hy] using Nat.add_le_add_right hlog 1

theorem pw_cap {H x y:Nat}(hx:bits x≤H)(hy:bits y≤H):pw (bits x) (bits y)≤bits (4*H+4):=by
 unfold pw
 apply bits_mono
 omega

theorem divmod_cap {H x y:Nat}(hx:bits x≤H)(hy:bits y≤H):
 (divmodQuote x y).price≤⟨maxWork H,maxCons H⟩:=by
 have hp:=pw_cap hx hy
 have hq:bits (x/y)≤H:=Nat.le_trans (bits_mono (Nat.div_le_self _ _)) hx
 have hr:bits (x%y)≤H:=Nat.le_trans (bits_mono (Nat.mod_le _ _)) hx
 rw [Pair.le_def]
 by_cases hz:y=0
 · simp only [divmodQuote,hz,ite_true,Quote.price,Quote.known,maxWork,maxCons,show bits 0=1 from rfl]
   omega
 · by_cases hs:bits x<bits y
   · simp only [divmodQuote,hz,hs,ite_false,ite_true,Quote.price,Quote.known,maxWork,maxCons]
     omega
   · have hK:bits x-bits y+1≤H+1:=by omega
     have hB:bits y+1+1≤H+2:=by omega
     have hprod:(bits x-bits y+1)*(bits y+1+1)≤H*H+3*H+2:=by
       calc
         _≤(H+1)*(H+2):=Nat.mul_le_mul hK hB
         _=H*H+3*H+2:=by simp only [Nat.mul_add,Nat.add_mul,Nat.mul_one,Nat.one_mul];omega
     simp only [divmodQuote,hz,hs,ite_false,Quote.price,maxWork,maxCons]
     omega

theorem add_cap {H x y:Nat}(hx:bits x≤H)(hy:bits y≤H):
 (addQuote x y).price≤⟨maxWork H,maxCons H⟩:=by
 have hp:=pw_cap hx hy
 have hm:max (bits x) (bits y)≤H:=Nat.max_le.mpr ⟨hx,hy⟩
 have hex (z:Nat):z<2^bits z:=by unfold bits;split <;> first | subst z;decide | exact Nat.lt_log2_self
 have h1:x<2^H:=Nat.lt_of_lt_of_le (hex x) (Nat.pow_le_pow_right (by decide) hx)
 have h2:y<2^H:=Nat.lt_of_lt_of_le (hex y) (Nat.pow_le_pow_right (by decide) hy)
 have hsum:x+y<2^(H+1):=by rw [Nat.pow_succ];omega
 have hw:bits (x+y)≤H+1:=by
   unfold bits
   split
   · omega
   · rename_i hn
     have hlog:= (Nat.le_log2 hn).mp (Nat.le_refl _)
     have hlt:=Nat.lt_of_le_of_lt hlog hsum
     have he:= (Nat.pow_lt_pow_iff_right (a:=2) (by decide)).mp hlt
     omega
 rw [Pair.le_def]
 simp only [addQuote,Quote.price,maxWork,maxCons]
 omega

theorem sub_cap {H x y:Nat}(hx:bits x≤H)(hy:bits y≤H):
 (subQuote x y).price≤⟨maxWork H,maxCons H⟩:=by
 have hp:=pw_cap hx hy
 have hm:max (bits x) (bits y)≤H:=Nat.max_le.mpr ⟨hx,hy⟩
 have hw:bits (x-y)≤H:=Nat.le_trans (bits_mono (Nat.sub_le _ _)) hx
 rw [Pair.le_def]
 simp only [subQuote,Quote.price,maxWork,maxCons]
 omega

theorem cmp_cap {H x y:Nat}(hx:bits x≤H)(hy:bits y≤H):
 (compareQuote x y).price≤⟨maxWork H,maxCons H⟩:=by
 have hp:=pw_cap hx hy
 have hm:max (bits x) (bits y)≤H:=Nat.max_le.mpr ⟨hx,hy⟩
 rw [Pair.le_def]
 have hp2:=pw_cap hy hy
 by_cases he:bits x=bits y <;> simp only [compareQuote,he,ite_true,ite_false,Quote.price,Quote.known,maxWork,maxCons,Nat.max_self] <;> omega

theorem get_cap {H i:Nat}{vs:List Value}(hi:i<vs.length)(hw:bits i≤H):
 (getEvent (.tuple vs) (.nat i)).1.price≤⟨maxWork H,maxCons H⟩:=by
 rw [Pair.le_def]
 simp only [getEvent,List.getElem?_eq_getElem hi,Quote.price,Quote.known,maxWork,maxCons]
 omega

theorem len_cap {H:Nat}{vs:List Value}(hw:bits vs.length≤H):
 (lengthEvent (.tuple vs)).1.price≤⟨maxWork H,maxCons H⟩:=by
 rw [Pair.le_def]
 simp only [lengthEvent,Quote.price,Quote.known,maxWork,maxCons]
 omega

theorem invocation_envelope (L M:Nat):
 1+(L+1)+L+2*L*(M+1)+(M+1)+M*(L+1)≤4*(L+1)*(M+1):=by
 simp only [Nat.mul_add,Nat.add_mul,Nat.mul_one,Nat.one_mul,Nat.mul_assoc]
 rw [Nat.mul_comm M L]
 omega

#print axioms divmod_cap
#print axioms add_cap
#print axioms sub_cap
#print axioms cmp_cap
#print axioms invocation_envelope
end Cover693
