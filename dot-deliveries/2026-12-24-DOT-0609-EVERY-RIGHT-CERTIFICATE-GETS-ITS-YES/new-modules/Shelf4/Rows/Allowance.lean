import Shelf4.Rows.MainSatCost
import Shelf4.Rows.MainUnsatCost
import Shelf4.Rows.RowsSatBound
import Shelf4.Rows.UnsatBound
namespace LoomE4.ShelfRows.Price
open LoomE4 RowsMath Classical
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false

def grant (n m b:Nat):Pair :=
 let D:=n+m+10
 let p:=512*D+(m+1)*(256*D+384*D+(b+1)*(128*D))
 ⟨p,p⟩

theorem mainSat_bound (n:Nat) (rs:List Nat) (w b:Nat) (hv:Valid n rs) (hw:w<2^n) (hb:n≤2^b):
    entryQuote.price+mainSatPrice n rs w≤grant n rs.length b := by
  let D:=n+rs.length+10
  have hd:10≤D:=by dsimp [D];omega
  have hN:bits n≤D:=by have h:=bits_coarse n;dsimp [D];omega
  have hN1:bits (n+1)≤D:=by have h:=bits_coarse (n+1);dsimp [D];omega
  have hM:bits rs.length≤D:=by have h:=bits_coarse rs.length;dsimp [D];omega
  have hW:bits w≤D:=by have h:=width_word n w hw;dsimp [D];omega
  have hP:bits (2^n)≤D:=by rw [bits_two_pow];dsimp [D];omega
  have h0:bits 0≤D:=by change 1≤D;omega
  have h1:bits 1≤D:=by change 1≤D;omega
  have h4:bits 4≤D:=by change 3≤D;omega
  have h2:bits 2≤D:=by change 2≤D;omega
  have h3:bits 3≤D:=by change 2≤D;omega
  have c1:=cmp_slot D 4 4 h4 h4
  have c2:=cmp_slot D 0 n h0 hN
  have c3:=cmp_slot D 0 rs.length h0 hM
  have c4:=cmp_slot D 0 w h0 hW
  have c5:=cmp_slot D 0 0 h0 h0
  have c6:=cmp_slot D w (2^n) hW hP
  have ca:=add_slot D n 1 hN h1 hN1
  have sh1:=shl_one_slot D (n+1) (by dsimp [D];omega) hd
  have sh2:=shl_one_slot D n (by dsimp [D];omega) hd
  have rv:=rowsPrice_bound rs n 0 (Nat.zero_le _) hv
  have sv:=satPrice_bound rs n w 0 b (Nat.zero_le _) hv hw hb
  constructor
  · have a1:=c1.1;have a2:=c2.1;have a3:=c3.1;have a4:=c4.1;have a5:=c5.1;have a6:=c6.1
    have aa:=ca.1;have as1:=sh1.1;have as2:=sh2.1;have ar:=rv.1;have asv:=sv.1
    simp only [slotBound,scale,rowUnit,satUnit,dim,Nat.sub_zero,Pair.add_W,Nat.mul_add] at a1 a2 a3 a4 a5 a6 aa as1 as2 ar asv
    simp [mainSatPrice,scalarPrice,rd,lit,call,Pair.add_W,entryQuote,localQuote,literalQuote,callQuote,question,nrows,lengthEvent,getEvent,Quote.price,Quote.known,grant,Nat.mul_add]
    dsimp [D] at *
    omega
  · have a1:=c1.2;have a2:=c2.2;have a3:=c3.2;have a4:=c4.2;have a5:=c5.2;have a6:=c6.2
    have aa:=ca.2;have as1:=sh1.2;have as2:=sh2.2;have ar:=rv.2;have asv:=sv.2
    simp only [slotBound,scale,rowUnit,satUnit,dim,Nat.sub_zero,Pair.add_C,Nat.mul_add] at a1 a2 a3 a4 a5 a6 aa as1 as2 ar asv
    simp [mainSatPrice,scalarPrice,rd,lit,call,Pair.add_C,entryQuote,localQuote,literalQuote,callQuote,question,nrows,lengthEvent,getEvent,Quote.price,Quote.known,grant,Nat.mul_add]
    dsimp [D] at *
    omega

theorem mainUnsat_bound (n:Nat) (rs:List Nat) (w b:Nat) (hv:Valid n rs) (hw:w<2^rs.length):
    entryQuote.price+mainUnsatPrice n rs w≤grant n rs.length b := by
  let D:=n+rs.length+10
  have hd:10≤D:=by dsimp [D];omega
  have hN:bits n≤D:=by have h:=bits_coarse n;dsimp [D];omega
  have hN1:bits (n+1)≤D:=by have h:=bits_coarse (n+1);dsimp [D];omega
  have hM:bits rs.length≤D:=by have h:=bits_coarse rs.length;dsimp [D];omega
  have hW:bits w≤D:=by have h:=width_word rs.length w hw;dsimp [D];omega
  have hP:bits (2^rs.length)≤D:=by rw [bits_two_pow];dsimp [D];omega
  have h0:bits 0≤D:=by change 1≤D;omega
  have h1:bits 1≤D:=by change 1≤D;omega
  have h4:bits 4≤D:=by change 3≤D;omega
  have h2:bits 2≤D:=by change 2≤D;omega
  have h3:bits 3≤D:=by change 2≤D;omega
  have c1:=cmp_slot D 4 4 h4 h4
  have c2:=cmp_slot D 0 n h0 hN
  have c3:=cmp_slot D 0 rs.length h0 hM
  have c4:=cmp_slot D 0 w h0 hW
  have c5:=cmp_slot D 1 0 h1 h0
  have c6:=cmp_slot D 1 1 h1 h1
  have c7:=cmp_slot D w (2^rs.length) hW hP
  have ca:=add_slot D n 1 hN h1 hN1
  have sh1:=shl_one_slot D (n+1) (by dsimp [D];omega) hd
  have sh2:=shl_one_slot D rs.length (by dsimp [D];omega) hd
  have rv:=rowsPrice_bound rs n 0 (Nat.zero_le _) hv
  have uv:=unsatPrice_bound rs n w 0 0 (Nat.zero_le _) hv hw (Nat.two_pow_pos _)
  have hExtra:0≤(rs.length+1)*((b+1)*(128*(n+rs.length+10))):=Nat.zero_le _
  constructor
  · have a1:=c1.1;have a2:=c2.1;have a3:=c3.1;have a4:=c4.1;have a5:=c5.1;have a6:=c6.1;have a7:=c7.1
    have aa:=ca.1;have as1:=sh1.1;have as2:=sh2.1;have ar:=rv.1;have au:=uv.1
    simp only [slotBound,scale,rowUnit,dim,Nat.sub_zero,Pair.add_W,Nat.mul_add] at a1 a2 a3 a4 a5 a6 a7 aa as1 as2 ar au
    simp [mainUnsatPrice,scalarPrice,rd,lit,call,Pair.add_W,entryQuote,localQuote,literalQuote,callQuote,question,nrows,lengthEvent,getEvent,Quote.price,Quote.known,grant,Nat.mul_add]
    dsimp [D] at *
    omega
  · have a1:=c1.2;have a2:=c2.2;have a3:=c3.2;have a4:=c4.2;have a5:=c5.2;have a6:=c6.2;have a7:=c7.2
    have aa:=ca.2;have as1:=sh1.2;have as2:=sh2.2;have ar:=rv.2;have au:=uv.2
    simp only [slotBound,scale,rowUnit,dim,Nat.sub_zero,Pair.add_C,Nat.mul_add] at a1 a2 a3 a4 a5 a6 a7 aa as1 as2 ar au
    simp [mainUnsatPrice,scalarPrice,rd,lit,call,Pair.add_C,entryQuote,localQuote,literalQuote,callQuote,question,nrows,lengthEvent,getEvent,Quote.price,Quote.known,grant,Nat.mul_add]
    dsimp [D] at *
    omega

theorem enough_sat (n:Nat) (rs:List Nat) (w b:Nat) (hv:Valid n rs) (hw:w<2^n) (hb:n≤2^b) (k:Pair) (hk:grant n rs.length b≤k):
    ∃ o, Runs program none (question n rs 0 w) k o ∧
      (∀ o',Runs program none (question n rs 0 w) k o'→o'=o) ∧
      o.result=.returned (if ∀ r∈rs,dot n r w=r.testBit n then yesSat else no) ∧ total o.trace≤grant n rs.length b := by
  obtain ⟨o,ho,hu,hr,_⟩:=mainSatReturns n rs w hv hw k
  have hp:=mainSat_bound n rs w b hv hw hb
  have ht:entryQuote.price+mainSatPrice n rs w≤k:=⟨Nat.le_trans hp.1 hk.1,Nat.le_trans hp.2 hk.2⟩
  obtain ⟨he,htot,_⟩:=hr ht
  exact ⟨o,ho,hu,he,htot ▸ hp⟩
theorem enough_unsat (n:Nat) (rs:List Nat) (w b:Nat) (hv:Valid n rs) (hw:w<2^rs.length) (k:Pair) (hk:grant n rs.length b≤k):
    ∃ o, Runs program none (question n rs 1 w) k o ∧
      (∀ o',Runs program none (question n rs 1 w) k o'→o'=o) ∧
      o.result=.returned (if combine rs w=2^n then yesUnsat else no) ∧ total o.trace≤grant n rs.length b := by
  obtain ⟨o,ho,hu,hr,_⟩:=mainUnsatReturns n rs w hv hw k
  have hp:=mainUnsat_bound n rs w b hv hw
  have ht:entryQuote.price+mainUnsatPrice n rs w≤k:=⟨Nat.le_trans hp.1 hk.1,Nat.le_trans hp.2 hk.2⟩
  obtain ⟨he,htot,_⟩:=hr ht
  exact ⟨o,ho,hu,he,htot ▸ hp⟩
#print axioms mainSat_bound
#print axioms mainUnsat_bound
#print axioms enough_sat
#print axioms enough_unsat
end LoomE4.ShelfRows.Price
