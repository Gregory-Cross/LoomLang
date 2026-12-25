import Evidence683
namespace LoomE3.Pell683
open Pell Pell501
theorem row_width683 (d s i:Nat)(hf:floorBound d s):
 (state d s i).m≤s ∧ (state d s i).z≤2*s ∧ (state d s i).a≤2*s:=by
 let u:=state d s i
 have hu:=floorInvariant d s i hf
 have hm:u.m≤s:=hu.2.1
 have hz:u.z≤s+u.m:=hu.2.2.1
 have hp:u.a*u.z≤s+u.m:=hu.2.2.2.2.1
 have hZ:1≤u.z:=hu.1
 have he:=Nat.mul_le_mul_left u.a hZ
 rw [Nat.mul_one] at he
 change u.m≤s ∧ u.z≤2*s ∧ u.a≤2*s
 exact ⟨hm,by omega,by omega⟩

theorem row_payload683 (d s i L:Nat)(hf:floorBound d s):
 ∀ r∈rowsFrom683 d s i L,r.1≤s ∧ r.2.1≤2*s ∧ r.2.2≤2*s:=by
 induction L generalizing i with
 | zero=>simp [rowsFrom683]
 | succ L ih=>
   intro r hr
   change r∈data (state d s (i+1))::rowsFrom683 d s (i+1) L at hr
   rcases List.mem_cons.1 hr with he|ht
   · subst r
     exact row_width683 d s (i+1) hf
   · exact ih (i+1) r ht

theorem scalar_count683 (d s L:Nat)(hf:floorBound d s)
 (hL:L≤cap683 s): 1+3*(rowsFrom683 d s 0 L).length≤1+3*cap683 s ∧
                 1+3*(rowsFrom683 d s 0 L).length<1+6*d:=by
 rw [rows_length683]
 have hh:=cap_lt683 hf
 omega
#print axioms row_payload683
#print axioms scalar_count683
end LoomE3.Pell683
