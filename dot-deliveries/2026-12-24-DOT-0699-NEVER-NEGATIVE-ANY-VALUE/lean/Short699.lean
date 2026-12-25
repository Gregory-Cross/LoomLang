import Tariff25
namespace LoomE4.Squares
open Refute
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000

theorem pow_room_p (n:Nat)(hn:3≤n):4*n+4<2^(n+2):=by
 obtain ⟨k,hk⟩:=Nat.exists_eq_add_of_le hn
 subst n
 induction k with
 | zero=>decide
 | succ k ih=>
   have he:3+(k+1)+2=(3+k+2)+1:=by omega
   rw [he,Nat.pow_succ]
   omega
theorem p_short (B:Nat)(hB:3≤B):bits (4*B+4)≤B+2:=
 (lt_two_pow_iff_bits_le (by omega:B+2≥1)).1 (pow_room_p B hB)
theorem pow2_gt (n:Nat):n<2^(n+1):=by
 induction n with
 | zero=>decide
 | succ n ih=>rw [Nat.add_assoc,Nat.pow_succ];omega
theorem d_short (E:Nat):bits E≤E+1:=
 (lt_two_pow_iff_bits_le (by omega:E+1≥1)).1 (pow2_gt E)
theorem U_short (E:Nat):2^(bits E)-1≤2*E+1:=by
 by_cases hz:E=0
 · subst E;decide
 have hn:1≤E:=by omega
 have hmin:2^(bits E-1)≤E:=by
   by_cases h:2^(bits E-1)≤E
   · exact h
   · have hlt:E<2^(bits E-1):=by omega
     by_cases hb:bits E=1
     · simp [hb] at hlt;omega
     · have hb':1≤bits E-1:=by have:=bits_pos E;omega
       have hh:bits E≤bits E-1:=(lt_two_pow_iff_bits_le hb').1 hlt
       have hp:=bits_pos E
       omega
 have he:bits E-1+1=bits E:=by have:=bits_pos E;omega
 have hpow:2^(bits E)=2^(bits E-1)*2:=by
   calc
     2^(bits E)=2^(bits E-1+1):=congrArg (fun a:Nat=>2^a) he.symm
     _=2^(bits E-1)*2:=Nat.pow_succ ..
 rw [hpow]
 omega
theorem shift_short (b0 E B:Nat)(hb:3≤b0)(hB:B=b0+2*E):
 qShiftW b0 E≤7*B+12:=by
 have hp:=p_short B (by omega)
 have hd:=d_short E
 have hu:=U_short E
 have hf:2*(b0+(2^(bits E)-1)+2)≤4*B+4:=by omega
 have hz:=Nat.le_trans (bits_mono hf) hp
 unfold qShiftW
 omega
def shortCap (B m k V:Nat):Pair:=
 ⟨(V+m)*(B*B+53*B+79)+(m+k+1)*(B*B+103*B+170)+(k+1)*(7*B*B+223*B+291)+46*B+103,
  (V+m)*(3*B+4)+(m+k+1)*(10*B+8)+(k+1)*(16*B+6)+5*B+4⟩
theorem short_cap (B b0 E m k V:Nat)(hb:3≤b0)(hB:B=b0+2*E):
 wholeCap B b0 E m k V≤shortCap B m k V:=by
 have hp:=p_short B (by omega)
 have hs:=shift_short b0 E B hb hB
 have h0:B*B+29*B+24*bits (4*B+4)+31≤B*B+53*B+79:=by omega
 have h1:B*B+53*B+36*bits (4*B+4)+74+2*qShiftW b0 E≤B*B+103*B+170:=by omega
 have h2:7*B*B+127*B+96*bits (4*B+4)+99≤7*B*B+223*B+291:=by omega
 have h3:30*B+16*bits (4*B+4)+71≤46*B+103:=by omega
 have q0:=Nat.mul_le_mul_left (V+m) h0
 have q1:=Nat.mul_le_mul_left (m+k+1) h1
 have q2:=Nat.mul_le_mul_left (k+1) h2
 simp [shortCap,wholeCap,placeBill,polyBill,squareBill,mainBill,scale,Pair.le_def,Pair.add_W,Pair.add_C]
 omega
#print axioms short_cap
end LoomE4.Squares
