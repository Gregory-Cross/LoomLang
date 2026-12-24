import Shelf4.Rows.UnsatCost
import Shelf4.Rows.TariffBound
namespace LoomE4.ShelfRows.Price
open LoomE4 RowsMath
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false

theorem mostOf_coarse (t:Nat) : mostOf (bits t)≤2*t+1 := by
  by_cases h:t=0
  · subst t;decide
  · have hp:=two_pow_le h
    have hb:=bits_pos t
    have he:2^(bits t)=2^(bits t-1)*2 := by
      rw [← Nat.pow_succ]
      congr 1
      omega
    unfold mostOf
    omega

theorem shl_one_slot (D t:Nat) (ht:t+1≤D) (hd:10≤D) :
    cp .shl 1 t ≤ ⟨32*D+32,D⟩ := by
  have hm:=mostOf_coarse t
  have hb:=bits_coarse t
  have hp:=bits_coarse (2*(1+mostOf (bits t)+2))
  constructor <;> simp [cp,primEvent,shlQuote,Quote.price,show bits 1=1 from by decide] <;> omega

theorem read_row_slot (D:Nat) (rs:List Nat) (i:Nat) (hi:i<rs.length)
    (hw:bits i≤D) :
    (getEvent (nrows rs) (.nat i)).1.price ≤ ⟨D+2,0⟩ := by
  have hh : i<(rs.map Value.nat).length := by simpa using hi
  constructor <;> simp [nrows,getEvent,List.getElem?_eq_getElem hh,Quote.price,Quote.known] <;> omega

theorem unsatPrice_bound (rs:List Nat) (n y i a:Nat) (hi:i≤rs.length)
    (hv:Valid n rs) (hy:y<2^rs.length) (ha:a<2^(n+1)) :
    unsatPrice rs n y i a ≤ scale (rs.length-i+1) ⟨384*(n+rs.length+10),384*(n+rs.length+10)⟩ := by
  let D:=n+rs.length+10
  have hd:10≤D:=by dsimp [D];omega
  have hiw:bits i≤D:=Nat.le_trans (bits_coarse i) (by dsimp [D];omega)
  have hmw:bits rs.length≤D:=Nat.le_trans (bits_coarse _) (by dsimp [D];omega)
  have h1w:bits 1≤D:=by rw [show bits 1=1 from by decide];omega
  have hgw:=cmp_slot D i rs.length hiw hmw
  rw [unsatPrice]
  by_cases h:i<rs.length
  · simp only [h,dite_eq_left]
    have hr:=hv rs[i] (List.getElem_mem h)
    have hyw:bits y≤D:=Nat.le_trans (width_word _ _ hy) (by dsimp [D];omega)
    have haw:bits a≤D:=Nat.le_trans (width_word _ _ ha) (by dsimp [D];omega)
    have hrw:bits rs[i]≤D:=Nat.le_trans (width_word _ _ hr) (by dsimp [D];omega)
    have hx:=Nat.xor_lt_two_pow ha hr
    have hxw:bits (a^^^rs[i])≤D:=Nat.le_trans (width_word _ _ hx) (by dsimp [D];omega)
    have hi1w:bits (i+1)≤D:=Nat.le_trans (bits_coarse _) (by dsimp [D];omega)
    have hbit:bits (y&&&1)≤D:=Nat.le_trans
      (bits_mono (Nat.and_le_right (n:=y) (m:=1))) h1w
    have hc:=cmp_slot D (y&&&1) 1 hbit h1w
    have hb:=and_slot D y hyw (by omega)
    have hshr:=shr_slot D y 1 hyw h1w
    have hadd:=add_slot D i 1 hiw h1w hi1w
    have hg:=read_row_slot D rs i h hiw
    have hxor:=xor_slot D a rs[i] haw hrw hxw
    have hy':y>>>1<2^rs.length:=Nat.lt_of_le_of_lt (Nat.shiftRight_le y 1) hy
    have ha':(if y.testBit 0 then a^^^rs[i] else a)<2^(n+1):=by split <;> assumption
    have ih:=unsatPrice_bound rs n (y>>>1) (i+1) _ (by omega) hv hy' ha'
    have hcount:rs.length-i+1=(rs.length-(i+1)+1)+1:=by omega
    rw [hcount]
    cases hh:y.testBit 0 <;> constructor
    all_goals
      have a1:=hgw.1; have a2:=hgw.2
      have b1:=hc.1; have b2:=hc.2
      have c1:=hb.1; have c2:=hb.2
      have d1:=hshr.1; have d2:=hshr.2
      have e1:=hadd.1; have e2:=hadd.2
      have f1:=hg.1; have f2:=hg.2
      have g1:=hxor.1; have g2:=hxor.2
      have k1:=ih.1; have k2:=ih.2
      simp only [slotBound] at a1 a2 b1 b2 c1 c2 d1 d2 e1 e2 g1 g2
      simp only [hh,ite_false,ite_true,scale,D,Nat.add_mul,Nat.one_mul] at k1 k2
      simp only [Quote.price] at f1 f2
      simp only [ug,ux,ur,h,dite_eq_left,hh,ite_false,ite_true,scalarPrice,rd,lit,call,
        localQuote,literalQuote,callQuote,Quote.price,Quote.known,Pair.add_W,Pair.add_C,
        scale,Nat.add_mul,Nat.one_mul]
      dsimp [D] at *
      omega
  · simp only [h,dite_eq_right]
    have haw:bits a≤D:=Nat.le_trans (width_word _ _ ha) (by dsimp [D];omega)
    have hnw:bits (2^n)≤D:=by rw [bits_two_pow]; dsimp [D];omega
    have hcmp:=cmp_slot D a (2^n) haw hnw
    have hsh:=shl_one_slot D n (by dsimp [D];omega) hd
    have hcount:rs.length-i+1=1:=by omega
    rw [hcount]
    constructor
    all_goals
      have a1:=hgw.1;have a2:=hgw.2
      have b1:=hcmp.1;have b2:=hcmp.2
      have c1:=hsh.1;have c2:=hsh.2
      simp only [slotBound] at a1 a2 b1 b2
      simp only [ug,ue,scalarPrice,rd,lit,call,localQuote,literalQuote,callQuote,Quote.price,
        Quote.known,Pair.add_W,Pair.add_C,scale,Nat.one_mul]
      dsimp [D] at *
      omega
termination_by rs.length-i
decreasing_by omega

#print axioms shl_one_slot
#print axioms read_row_slot
#print axioms unsatPrice_bound
end LoomE4.ShelfRows.Price
