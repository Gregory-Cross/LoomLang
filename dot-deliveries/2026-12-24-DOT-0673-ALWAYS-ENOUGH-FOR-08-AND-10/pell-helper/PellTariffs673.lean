import PellLedger673
namespace PellGrant673
theorem bits_mono {a b:Nat}(h:a≤b):bits a≤bits b:=by
  by_cases h0:a=0
  · subst a; simp [bits]
  · have hb:b≠0:=by omega
    have hp:2^a.log2≤a:=(Nat.le_log2 h0).mp (Nat.le_refl _)
    have hlog:a.log2≤b.log2:=(Nat.le_log2 hb).mpr (Nat.le_trans hp h)
    simpa [bits] using Nat.add_le_add_right hlog 1
theorem pw_le {H a b:Nat}(ha:a≤H)(hb:b≤H):
    bits (2*(a+b+2))≤bits (4*H+4):=bits_mono (by omega)
theorem mul_work_le {H a b:Nat}(ha:a≤H)(hb:b≤H):
    a*b+5*(a+b)+8*bits (2*(a+b+2))≤W H 1:=by
  have hprod:=Nat.mul_le_mul ha hb
  have hp:=pw_le ha hb
  change a*b+5*(a+b)+8*bits (2*(a+b+2))≤H*H+10*H+8*bits (4*H+4)
  omega
theorem add_work_le {H a b:Nat}(ha:a≤H)(hb:b≤H):
    a+b+3*(max a b+1)+4*bits (2*(a+b+2))≤W H 2:=by
  have hm:max a b≤H:=Nat.max_le.mpr ⟨ha,hb⟩
  have hp:=pw_le ha hb
  change a+b+3*(max a b+1)+4*bits (2*(a+b+2))≤5*H+4*bits (4*H+4)+3
  omega
theorem sub_work_le {H a b:Nat}(ha:a≤H)(hb:b≤H):
    a+b+a+2*(max a b+1)+4*bits (2*(a+b+2))≤W H 2:=by
  have hm:max a b≤H:=Nat.max_le.mpr ⟨ha,hb⟩
  have hp:=pw_le ha hb
  change a+b+a+2*(max a b+1)+4*bits (2*(a+b+2))≤5*H+4*bits (4*H+4)+3
  omega
theorem cmp_work_le {H a b:Nat}(ha:a≤H)(hb:b≤H):
    a+b+4+4*bits (2*(a+b+2))+2*max a b≤W H 3:=by
  have hm:max a b≤H:=Nat.max_le.mpr ⟨ha,hb⟩
  have hp:=pw_le ha hb
  change a+b+4+4*bits (2*(a+b+2))+2*max a b≤4*H+4*bits (4*H+4)+4
  omega
theorem bits_upper {x H:Nat}(h:bits x≤H):x<2^H:=by
  by_cases hz:x=0
  · subst x;exact Nat.two_pow_pos _
  · apply (Nat.log2_lt hz).mp
    unfold bits at h;omega
theorem bits_of_lt {x H:Nat}(hh:0<H)(h:x<2^H):bits x≤H:=by
  by_cases hz:x=0
  · subst x; simp [bits]; omega
  · have hl: x.log2 < H := (Nat.log2_lt hz).mpr h
    unfold bits;omega
theorem mul_cons_le {H x y:Nat}(hx:bits x≤H)(hy:bits y≤H):
    bits (x*y)≤C H 1:=by
  have hh:0<H:=by unfold bits at hx;omega
  have hx':=bits_upper hx
  have hy':=bits_upper hy
  have hp:x*y<2^(H+H):=by
    rw [Nat.pow_add]
    have h1:=Nat.mul_le_mul_left x (Nat.le_of_lt hy')
    have h2:=Nat.mul_lt_mul_of_pos_right hx' (Nat.two_pow_pos H)
    exact Nat.lt_of_le_of_lt h1 h2
  change bits (x*y)≤2*H
  rw [Nat.two_mul]
  exact bits_of_lt (by omega) hp
theorem add_cons_le {H x y:Nat}(hx:bits x≤H)(hy:bits y≤H):
    bits (x+y)≤C H 2:=by
  have hx':=bits_upper hx
  have hy':=bits_upper hy
  have hp:x+y<2^(H+1):=by rw [Nat.pow_succ];omega
  change bits (x+y)≤H+1
  exact bits_of_lt (by omega) hp
theorem sub_cons_le {H x y:Nat}(hx:bits x≤H):
    bits (x-y)≤C H 2:=by
  have h:=bits_mono (Nat.sub_le x y)
  change bits (x-y)≤H+1
  omega
#print axioms mul_work_le
#print axioms add_work_le
#print axioms sub_work_le
#print axioms cmp_work_le
#print axioms mul_cons_le
#print axioms add_cons_le
#print axioms sub_cons_le
end PellGrant673
