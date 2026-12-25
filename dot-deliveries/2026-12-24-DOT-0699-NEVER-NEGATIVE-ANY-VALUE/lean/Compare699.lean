import TightWhole
namespace LoomE4.Squares
open Refute
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000

theorem horner_upper (e:List Nat)(j t n r:Nat)(ht:1≤t)(hj:j≤e.length)
 (hn:n+1≤t^r)(hd:∀ a∈e,a<t):hornerRemaining e t j n+1≤t^(r+j):=by
 induction j generalizing n r with
 | zero=>simpa [hornerRemaining] using hn
 | succ j ih=>
   have hj':j<e.length:=by omega
   let d:=e[j]'hj'
   have he:e[j]?=some d:=by rw[List.getElem?_eq_getElem hj']
   have hlt:=hd d (List.getElem_mem hj')
   have hnext:=SOSWidth.place_step hn hlt
   have hrec:=ih (n*t+d) (r+1) (by omega) hnext
   have hidx:r+(j+1)=r+1+j:=by omega
   simpa [hornerRemaining,he,hidx] using hrec

theorem actual_index_le (e:List Nat)(t N:Nat)(ht:1≤t)(he:e.length≤N)
 (hd:∀ d∈e,d<t):actualIndex e t≤t^N-1:=by
 have hh:=horner_upper e e.length t 0 0 ht (by omega) (by simp) hd
 have hp:t^e.length≤t^N:=Nat.pow_le_pow_right (by omega) he
 unfold actualIndex
 simp only [Nat.zero_add] at hh
 omega

theorem shiftW_mono {b0 c0 E F:Nat}(hb:b0≤c0)(he:E≤F):
 qShiftW b0 E≤qShiftW c0 F:=by
 have hd:=bits_mono he
 have hu:2^(bits E)≤2^(bits F):=Nat.pow_le_pow_right (by decide:0<2) hd
 have hp:bits (2*(b0+(2^(bits E)-1)+2))≤bits (2*(c0+(2^(bits F)-1)+2)):=bits_mono (by omega)
 unfold qShiftW
 omega
theorem placeBill_mono {A B:Nat}(h:A≤B):placeBill A≤placeBill B:=by
 have hp:bits (4*A+4)≤bits (4*B+4):=bits_mono (by omega)
 have hm:=Nat.mul_le_mul h h
 simp [placeBill,Pair.le_def];omega
theorem polyBill_mono {A B b0 c0 E F:Nat}(h:A≤B)(hb:b0≤c0)(he:E≤F):
 polyBill A b0 E≤polyBill B c0 F:=by
 have hp:bits (4*A+4)≤bits (4*B+4):=bits_mono (by omega)
 have hm:=Nat.mul_le_mul h h
 have hs:=shiftW_mono hb he
 simp [polyBill,Pair.le_def];omega
theorem squareBill_mono {A B:Nat}(h:A≤B):squareBill A≤squareBill B:=by
 have hp:bits (4*A+4)≤bits (4*B+4):=bits_mono (by omega)
 have hm:=Nat.mul_le_mul h h
 have hA:7*A*A=7*(A*A):=Nat.mul_assoc ..
 have hB:7*B*B=7*(B*B):=Nat.mul_assoc ..
 simp [squareBill,Pair.le_def,hA,hB];omega
theorem mainBill_mono {A B:Nat}(h:A≤B):mainBill A≤mainBill B:=by
 have hp:bits (4*A+4)≤bits (4*B+4):=bits_mono (by omega)
 simp [mainBill,Pair.le_def];omega
theorem tight_le_old (L b0 E F m k V:Nat)(hl:L≤b0)(he:E≤F):
 wholeCapTight (L+2*E) L E m k V≤wholeCap (b0+2*F) b0 F m k V:=by
 have h0:=placeBill_mono (by omega:L≤b0+2*F)
 have h1:=polyBill_mono (by omega:L+E≤b0+2*F) hl he
 have h2:=squareBill_mono (by omega:L+2*E≤b0+2*F)
 have h3:=mainBill_mono (by omega:L≤b0+2*F)
 have r0:=Nat.mul_le_mul_left (V+m) h0.1
 have r1:=Nat.mul_le_mul_left (m+k+1) h1.1
 have r2:=Nat.mul_le_mul_left (k+1) h2.1
 have s0:=Nat.mul_le_mul_left (V+m) h0.2
 have s1:=Nat.mul_le_mul_left (m+k+1) h1.2
 have s2:=Nat.mul_le_mul_left (k+1) h2.2
 simp [wholeCapTight,wholeCap,scale,Pair.le_def,Pair.add_W,Pair.add_C]
 have w:=h3.1
 have c:=h3.2
 omega
#print axioms actual_index_le
#print axioms tight_le_old
end LoomE4.Squares
