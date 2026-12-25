import Tariff24
namespace LoomE4.Inequalities
theorem initial_room24 {s k J H b:Nat}
 (hs:s<2^(2*b))(hk:k+1≤J)(hH:2*b+bits J≤H):
 s+k*2^(2*b)<2^H:=by
 have hJ:=lt_two_pow_bits J
 have hL:=Nat.two_pow_pos (2*b)
 have h1:s+k*2^(2*b)<(k+1)*2^(2*b):=by rw [Nat.add_mul,Nat.one_mul];omega
 have h2:=Nat.mul_le_mul_right (2^(2*b)) hk
 have h3:=Nat.mul_lt_mul_of_pos_right hJ hL
 have h4:2^bits J*2^(2*b)=2^(2*b+bits J):=by rw [←Nat.pow_add];congr 1;omega
 have h5:=Nat.pow_le_pow_right (by decide : 0<2) hH
 omega
theorem zeros_room24 {k J H b:Nat}(hk:k+1≤J)(hH:2*b+bits J≤H):
 0+0+k*2^(2*b)<2^H:=by
 simpa using initial_room24 (s:=0) (Nat.two_pow_pos (2*b)) hk hH
#print axioms initial_room24
end LoomE4.Inequalities
