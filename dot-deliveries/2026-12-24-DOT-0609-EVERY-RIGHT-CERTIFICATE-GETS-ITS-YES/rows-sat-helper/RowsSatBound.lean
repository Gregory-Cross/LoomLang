import Shelf4.Rows.RowCost
import Shelf4.Rows.SatCost
import Shelf4.Rows.TariffBound
namespace LoomE4.ShelfRows.Price
open RowsMath
set_option maxRecDepth 100000
set_option maxHeartbeats 15000000
set_option linter.unusedSimpArgs false
def dim (n m:Nat):Nat := n+m+10
def rowUnit (n m:Nat):Pair := ⟨256*dim n m,256*dim n m⟩
def satUnit (n m b:Nat):Pair := ⟨384*dim n m,384*dim n m⟩+scale (b+1) ⟨128*dim n m,128*dim n m⟩
theorem and_slot2 (D a b:Nat)(ha:bits a≤D)(hb:bits b≤D) :
 cp .band a b≤slotBound D := by
 have hp:=pw_coarse D (bits a) (bits b) ha hb
 have hc:=bits_mono (Nat.and_le_right (n:=a) (m:=b))
 constructor <;> simp [cp,primEvent,andQuote,bitSteps,Quote.price,slotBound] <;> omega
theorem idx_width (n m i:Nat)(hi:i≤m): bits i≤dim n m := by
 have h:=bits_coarse i
 simp [dim];omega
theorem row_width (n m r:Nat)(hr:r<2^(n+1)):bits r≤dim n m := by
 have h:=width_word (n+1) r hr
 simp [dim];omega
theorem limit_width (n m:Nat):bits (2^(n+1))≤dim n m := by simp [bits_two_pow,dim];omega
theorem get_price (rs:List Nat)(i:Nat)(hi:i<rs.length):readRow rs i=⟨2+bits i,0⟩ := by
 have hh:i<(rs.map Value.nat).length:=by simpa using hi
 simp [readRow,nrows,getEvent,List.getElem?_eq_getElem hh,Quote.price,Quote.known]
theorem row_local (rs:List Nat)(n i:Nat)(hi:i<rs.length)(hv:Valid n rs):
 vguard rs.length i+rowTest rs i (2^(n+1)) rs[i]+validateTurn i≤rowUnit n rs.length := by
 let D:=dim n rs.length
 have hd:10≤D:=by simp [D,dim]
 have hI:bits i≤D:=idx_width n rs.length i (by omega)
 have hM:bits rs.length≤D:=idx_width n rs.length _ (by omega)
 have hR:bits rs[i]≤D:=row_width n rs.length _ (hv _ (List.getElem_mem hi))
 have hL:bits (2^(n+1))≤D:=limit_width n rs.length
 have hI1:bits (i+1)≤D:=idx_width n rs.length _ (by omega)
 have hOne:bits 1≤D:=by
   rw [show bits 1=1 by decide];omega
 have h1:=cmp_slot D i rs.length hI hM
 have h2:=cmp_slot D rs[i] (2^(n+1)) hR hL
 have h3:=add_slot D i 1 hI hOne hI1
 constructor
 · have a:=h1.1;have b:=h2.1;have c:=h3.1
   simp only [slotBound] at a b c
   simp [vguard,rowTest,validateTurn,get_price rs i hi,scalarPrice,rd,lit,call,Pair.add_W,localQuote,literalQuote,callQuote,Quote.price,Quote.known,rowUnit]
   change _≤256*D
   omega
 · have a:=h1.2;have b:=h2.2;have c:=h3.2
   simp only [slotBound] at a b c
   simp [vguard,rowTest,validateTurn,get_price rs i hi,scalarPrice,rd,lit,call,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known,rowUnit]
   change _≤256*D
   omega
theorem row_end (n m i:Nat)(hi:i≤m): vguard m i+lit≤rowUnit n m := by
 let D:=dim n m
 have hd:10≤D:=by simp [D,dim]
 have h:=cmp_slot D i m (idx_width n m i hi) (idx_width n m m (by omega))
 constructor
 · have a:=h.1
   simp only [slotBound] at a
   simp [vguard,scalarPrice,rd,lit,call,Pair.add_W,localQuote,literalQuote,callQuote,Quote.price,Quote.known,rowUnit]
   change _≤256*D
   omega
 · have a:=h.2
   simp only [slotBound] at a
   simp [vguard,scalarPrice,rd,lit,call,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known,rowUnit]
   change _≤256*D
   omega
theorem rowsPrice_bound (rs:List Nat)(n i:Nat)(hi:i≤rs.length)(hv:Valid n rs):
 rowsPrice rs (2^(n+1)) i≤scale (rs.length-i+1) (rowUnit n rs.length) := by
 rw [rowsPrice]
 split
 · rename_i h
   have hloc:=row_local rs n i h hv
   have hrec:=rowsPrice_bound rs n (i+1) (by omega) hv
   rw [show rs.length-i+1=(rs.length-(i+1)+1)+1 by omega]
   constructor
   · have a:=hloc.1;have b:=hrec.1
     simp only [Pair.add_W,scale,Nat.add_mul,Nat.one_mul] at a b ⊢
     omega
   · have a:=hloc.2;have b:=hrec.2
     simp only [Pair.add_C,scale,Nat.add_mul,Nat.one_mul] at a b ⊢
     omega
 · have he:i=rs.length:=by omega
   simp only [he,Nat.sub_self,Nat.zero_add]
   simpa [scale] using row_end n rs.length rs.length (by omega)
termination_by rs.length-i
decreasing_by omega

theorem bit_width (b:Bool)(D:Nat)(hd:1≤D):bits (bitNat b)≤D := by cases b <;> simp [bitNat] <;> exact hd
theorem sat_local (rs:List Nat)(n x i b:Nat)(hi:i<rs.length)(hv:Valid n rs)(hx:x<2^n)(hk:n≤2^b):
 sg rs.length i+sc rs n x i rs[i]+sr i≤satUnit n rs.length b := by
 let D:=dim n rs.length
 have hd:10≤D:=by simp [D,dim]
 have hI:bits i≤D:=idx_width n rs.length i (by omega)
 have hM:bits rs.length≤D:=idx_width n rs.length _ (by omega)
 have hR:bits rs[i]≤D:=row_width n rs.length _ (hv _ (List.getElem_mem hi))
 have hN:bits n≤D:=by
   have h:=bits_coarse n
   dsimp [D,dim];omega
 have hX:bits x≤D:=row_width n rs.length x (Nat.lt_of_lt_of_le hx (Nat.pow_le_pow_right (by decide) (by omega)))
 have hI1:bits (i+1)≤D:=idx_width n rs.length _ (by omega)
 have hOne:bits 1≤D:=by
   rw [show bits 1=1 by decide];omega
 have h1:=cmp_slot D i rs.length hI hM
 have h2:=and_slot2 D rs[i] x hR hX
 have h3:=shr_slot D rs[i] n hR hN
 have h4:=and_slot D (rs[i]>>>n) (Nat.le_trans (bits_mono (Nat.shiftRight_le _ _)) hR) (by omega)
 have h5:=cmp_slot D (bitNat (dot n rs[i] x)) (bitNat (rs[i].testBit n)) (bit_width _ _ (by omega)) (bit_width _ _ (by omega))
 have h6:=add_slot D i 1 hI hOne hI1
 have hp:=parityPrice_concrete n rs.length (rs[i]&&&x) b (Nat.and_lt_two_pow _ hx) hk
 constructor
 · have a:=h1.1;have c:=h2.1;have d:=h3.1;have e:=h4.1;have f:=h5.1;have g:=h6.1;have p:=hp.1
   simp only [slotBound] at a c d e f g
   simp only [scale] at p
   simp [sg,sc,sr,readRow,scalarPrice,rd,lit,call,Pair.add_W,localQuote,literalQuote,callQuote,Quote.price,Quote.known,satUnit]
   have hget:=congrArg Pair.W (get_price rs i hi)
   change (getEvent (nrows rs) (.nat i)).1.work=2+bits i at hget
   rw [hget]
   simp only [scale]
   change _≤384*D+(b+1)*(128*D)
   change (parityPrice n 1 (rs[i]&&&x)).W≤(b+1)*(128*D) at p
   omega
 · have a:=h1.2;have c:=h2.2;have d:=h3.2;have e:=h4.2;have f:=h5.2;have g:=h6.2;have p:=hp.2
   simp only [slotBound] at a c d e f g
   simp only [scale] at p
   simp [sg,sc,sr,scalarPrice,rd,lit,call,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known,satUnit]
   have hget:=congrArg Pair.C (get_price rs i hi)
   change (getEvent (nrows rs) (.nat i)).1.cons=0 at hget
   rw [hget]
   simp only [scale]
   change _≤384*D+(b+1)*(128*D)
   change (parityPrice n 1 (rs[i]&&&x)).C≤(b+1)*(128*D) at p
   omega
theorem satPrice_bound (rs:List Nat)(n x i b:Nat)(hi:i≤rs.length)(hv:Valid n rs)(hx:x<2^n)(hk:n≤2^b):
 satPrice rs n x i≤scale (rs.length-i+1) (satUnit n rs.length b) := by
 rw [satPrice]
 split
 · rename_i h
   have hloc:=sat_local rs n x i b h hv hx hk
   by_cases he:dot n rs[i] x=rs[i].testBit n
   · rw [ite_eq_left he]
     have hrec:=satPrice_bound rs n x (i+1) b (by omega) hv hx hk
     rw [show rs.length-i+1=(rs.length-(i+1)+1)+1 by omega]
     constructor
     · have a:=hloc.1;have c:=hrec.1
       simp only [Pair.add_W,scale,Nat.add_mul,Nat.one_mul] at a c ⊢
       omega
     · have a:=hloc.2;have c:=hrec.2
       simp only [Pair.add_C,scale,Nat.add_mul,Nat.one_mul] at a c ⊢
       omega
   · rw [ite_eq_right he]
     constructor
     · have a:=hloc.1
       have hs:1≤(sr i).W:=by simp [sr,rd,lit,call,Pair.add_W,localQuote,literalQuote,callQuote,Quote.price,Quote.known]
       simp only [Pair.add_W] at a ⊢
       change _+1≤_
       have hmul: (satUnit n rs.length b).W≤(scale (rs.length-i+1) (satUnit n rs.length b)).W:=by
         change _≤(rs.length-i+1)*_
         exact Nat.le_mul_of_pos_left _ (by omega)
       omega
     · have a:=hloc.2
       simp only [Pair.add_C] at a ⊢
       change _+0≤_
       have hmul: (satUnit n rs.length b).C≤(scale (rs.length-i+1) (satUnit n rs.length b)).C:=by
         change _≤(rs.length-i+1)*_
         exact Nat.le_mul_of_pos_left _ (by omega)
       omega
 · have he:i=rs.length:=by omega
   have hh:=row_end n rs.length i hi
   change vguard rs.length i+lit≤_ at hh
   constructor
   · have a:=hh.1
     simp [rowUnit,he,scale,satUnit,Pair.add_W,sg,vguard] at a ⊢
     omega
   · have a:=hh.2
     simp [rowUnit,he,scale,satUnit,Pair.add_C,sg,vguard] at a ⊢
     omega
termination_by rs.length-i
decreasing_by omega
#print axioms rowsPrice_bound
#print axioms satPrice_bound
end LoomE4.ShelfRows.Price
