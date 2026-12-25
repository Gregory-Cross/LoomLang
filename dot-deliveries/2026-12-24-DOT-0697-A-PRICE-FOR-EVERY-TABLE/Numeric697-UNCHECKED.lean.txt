import Units697
namespace Cover697
open LoomE4 Cover693
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000
structure Widths (B a b M:Nat)(rs:List CoverFib690.Row):Prop where
 hB : 1≤B
 ha : bits a≤B
 hb : bits b≤B
 hM : bits M≤B
 hL : bits rs.length≤B
 hr : ∀ r∈rs,bits r.p≤B ∧ bits r.r≤B ∧ bits r.s≤B

theorem bits_to_K {B x:Nat}(hx:bits x≤B):x≤2^B-1:=by
 have hp:x<2^bits x:=by unfold bits;split <;> first | subst x;decide | exact Nat.lt_log2_self
 have h: x<2^B:=Nat.lt_of_lt_of_le hp (Nat.pow_le_pow_right (by decide) hx)
 omega

theorem envelope (K L M:Nat)(hM:M≤K):
 1+mainCount K L M≤1024*(L+1)*(K+1)+1:=by
 have hcov : coverCount L M≤coverCount L K:=Nat.add_le_add_left (Nat.mul_le_mul_left _ hM) _
 have hmain:1+mainCount K L M≤1+mainCount K L K:=by unfold mainCount;omega
 apply Nat.le_trans hmain
 unfold mainCount allCount rowCount coverCount hasCount
 simp only [Nat.mul_add,Nat.add_mul,Nat.mul_assoc,Nat.mul_one,Nat.one_mul]
 simp only [Nat.mul_comm K L]
 omega

def widthGrant (B L:Nat):Pair:=cap (B+2) (1024*(L+1)*2^B+1)

#print axioms envelope
#print axioms bits_to_K
end Cover697
