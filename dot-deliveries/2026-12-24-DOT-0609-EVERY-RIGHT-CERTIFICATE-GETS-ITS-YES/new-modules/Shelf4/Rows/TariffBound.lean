import Shelf4.Rows.ParityBound
namespace LoomE4.ShelfRows.Price
open LoomE4
set_option maxHeartbeats 10000000
set_option linter.unusedSimpArgs false
theorem lt_pow_succ (x:Nat):x<2^(x+1) := by
 induction x with
 | zero=>decide
 | succ x ih=>rw [Nat.pow_succ];omega
theorem bits_coarse (x:Nat):bits x≤x+1 :=
 (lt_two_pow_iff_bits_le (by omega)).1 (lt_pow_succ x)
theorem width_count (n s:Nat)(h:s≤2*n+1): bits s≤n+2 := by
 apply (lt_two_pow_iff_bits_le (by omega)).1
 have hp:=lt_pow_succ n
 rw [Nat.pow_succ]
 omega
theorem width_word (n v:Nat)(hv:v<2^n):bits v≤n+1 := by
 apply (lt_two_pow_iff_bits_le (by omega)).1
 rw [Nat.pow_succ]
 omega
theorem pw_coarse (D a b:Nat)(ha:a≤D)(hb:b≤D):pw a b≤4*D+5 := by
 have h:=bits_coarse (2*(a+b+2))
 unfold pw
 omega
def slotBound (D:Nat):Pair := ⟨24*D+24,D+2⟩
theorem cmp_slot (D a b:Nat)(ha:bits a≤D)(hb:bits b≤D) :
 cp .compare a b≤slotBound D := by
 have hp:=pw_coarse D (bits a) (bits b) ha hb
 by_cases h:bits a=bits b
 · rw [h] at hp
   constructor <;> simp [cp,primEvent,compareQuote,Quote.price,Quote.known,slotBound,h] <;> omega
 · constructor <;> simp [cp,primEvent,compareQuote,Quote.price,Quote.known,slotBound,h] <;> omega
theorem add_slot (D a b:Nat)(ha:bits a≤D)(hb:bits b≤D)(hc:bits (a+b)≤D) :
 cp .add a b≤slotBound D := by
 have hp:=pw_coarse D (bits a) (bits b) ha hb
 constructor <;> simp [cp,primEvent,addQuote,Quote.price,slotBound] <;> omega
theorem shr_slot (D a b:Nat)(ha:bits a≤D)(hb:bits b≤D) :
 cp .shr a b≤slotBound D := by
 have hpa:=bits_coarse (2*(bits a+2))
 have hpos:=bits_pos a
 by_cases h:bits b≤bits (bits a)
 <;> constructor <;> simp [cp,primEvent,shrQuote,Quote.price,slotBound,h] <;> omega
theorem xor_slot (D a b:Nat)(ha:bits a≤D)(hb:bits b≤D)(hc:bits (a^^^b)≤D) :
 cp .bxor a b≤slotBound D := by
 have hp:=pw_coarse D (bits a) (bits b) ha hb
 constructor <;> simp [cp,primEvent,xorQuote,bitSteps,Quote.price,slotBound] <;> omega
theorem and_slot (D a:Nat)(ha:bits a≤D)(hd:1≤D) :
 cp .band a 1≤slotBound D := by
 have hb:bits 1=1:=by decide
 have hp:=pw_coarse D (bits a) (bits 1) ha (by omega)
 have hc:=bits_mono (Nat.and_le_right (n:=a) (m:=1))
 rw [hb] at hp hc
 rw [Nat.and_one_is_mod] at hc
 constructor <;> simp [cp,primEvent,andQuote,bitSteps,Quote.price,slotBound,hb] <;> omega
theorem uniform_concrete (n m:Nat):Uniform n ⟨128*(n+m+10),128*(n+m+10)⟩ := by
 let D:=n+m+10
 have hd:10≤D:=by dsimp [D];omega
 constructor
 · intro s v hs hn hv
   have hS:bits s≤D:=Nat.le_trans (width_count n s (by omega)) (by dsimp [D];omega)
   have hN:bits n≤D:=Nat.le_trans (width_count n n (by omega)) (by dsimp [D];omega)
   have hSS:bits (s+s)≤D:=Nat.le_trans (width_count n (s+s) (by omega)) (by dsimp [D];omega)
   have hV:bits v≤D:=Nat.le_trans (width_word n v hv) (by dsimp [D];omega)
   have hV':v>>>s<2^n:=Nat.lt_of_le_of_lt (Nat.shiftRight_le v s) hv
   have hSh:bits (v>>>s)≤D:=Nat.le_trans (width_word n _ hV') (by dsimp [D];omega)
   have hX:bits (v^^^(v>>>s))≤D:=Nat.le_trans (width_word n _ (Nat.xor_lt_two_pow hv hV')) (by dsimp [D];omega)
   have h1:=cmp_slot D s n hS hN
   have h2:=add_slot D s s hS hS hSS
   have h3:=shr_slot D v s hV hS
   have h4:=xor_slot D v (v>>>s) hV hSh hX
   constructor
   · have a:=h1.1;have b:=h2.1;have c:=h3.1;have d:=h4.1
     simp only [slotBound] at a b c d
     simp [guardPrice,scalarPrice,stepPrice,rd,lit,call,Pair.add_W,localQuote,literalQuote,callQuote,Quote.price,Quote.known]
     change _≤128*D
     omega
   · have a:=h1.2;have b:=h2.2;have c:=h3.2;have d:=h4.2
     simp only [slotBound] at a b c d
     simp [guardPrice,scalarPrice,stepPrice,rd,lit,call,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known]
     change _≤128*D
     omega
 · intro s v hs hn hsl hv
   have hS:bits s≤D:=Nat.le_trans (width_count n s hsl) (by dsimp [D];omega)
   have hN:bits n≤D:=Nat.le_trans (width_count n n (by omega)) (by dsimp [D];omega)
   have hV:bits v≤D:=Nat.le_trans (width_word n v hv) (by dsimp [D];omega)
   have h1:=cmp_slot D s n hS hN
   have h2:=and_slot D v hV (by omega)
   constructor
   · have a:=h1.1;have b:=h2.1
     simp only [slotBound] at a b
     simp [guardPrice,scalarPrice,endPrice,rd,lit,call,Pair.add_W,localQuote,literalQuote,callQuote,Quote.price,Quote.known]
     change _≤128*D
     omega
   · have a:=h1.2;have b:=h2.2
     simp only [slotBound] at a b
     simp [guardPrice,scalarPrice,endPrice,rd,lit,call,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known]
     change _≤128*D
     omega
theorem parityPrice_concrete (n m z k:Nat)(hz:z<2^n)(hk:n≤2^k):
 parityPrice n 1 z≤scale (k+1) ⟨128*(n+m+10),128*(n+m+10)⟩ :=
 parityPrice_bound n 1 z k _ (by decide) (by omega) hz (by simpa using hk) (uniform_concrete n m)
#print axioms parityPrice_concrete
end LoomE4.ShelfRows.Price
