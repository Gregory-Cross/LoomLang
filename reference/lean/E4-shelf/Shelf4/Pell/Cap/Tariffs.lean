import Shelf4.Pell.Cap.Ledger
namespace PellGrant
set_option linter.unusedVariables false
set_option linter.unusedSimpArgs false
theorem bits_mono {a b:Nat}(h:a≤b):bits a≤bits b:=by
  by_cases h0:a=0
  · subst a; simp [bits]
  · have hb:b≠0:=by omega
    have hp:2^a.log2≤a:=(Nat.le_log2 h0).mp (Nat.le_refl _)
    have hlog:a.log2≤b.log2:=(Nat.le_log2 hb).mpr (Nat.le_trans hp h)
    simpa [bits] using Nat.add_le_add_right hlog 1
theorem pw_le {H:Size}{a b:Nat}(ha:a≤H)(hb:b≤H):
    bits (2*(a+b+2))≤bits (4*H+4):=bits_mono (by omega)
theorem mul_work_le {H:Size}{a b:Nat}(ha:a≤H)(hb:b≤H)(hs:min a b≤H.small):
    a*b+5*(a+b)+8*bits (2*(a+b+2))≤W H 1:=by
  have hprod:a*b≤H.small*H:=by
    rcases Nat.le_total a b with h|h
    · exact Nat.mul_le_mul (by omega) hb
    · rw [Nat.mul_comm a b]; exact Nat.mul_le_mul (by omega) ha
  have hp:=pw_le ha hb
  change a*b+5*(a+b)+8*bits (2*(a+b+2))≤H.small*H+5*(H.small+H)+8*bits (4*H+4)
  omega
theorem add_work_le {H:Size}{a b:Nat}(ha:a≤H)(hb:b≤H):
    a+b+3*(max a b+1)+4*bits (2*(a+b+2))≤W H 2:=by
  have hm:max a b≤H:=Nat.max_le.mpr ⟨ha,hb⟩
  have hp:=pw_le ha hb
  change a+b+3*(max a b+1)+4*bits (2*(a+b+2))≤5*H+4*bits (4*H+4)+3
  omega
theorem sub_work_le {H:Size}{a b:Nat}(ha:a≤H)(hb:b≤H):
    a+b+a+2*(max a b+1)+4*bits (2*(a+b+2))≤W H 2:=by
  have hm:max a b≤H:=Nat.max_le.mpr ⟨ha,hb⟩
  have hp:=pw_le ha hb
  change a+b+a+2*(max a b+1)+4*bits (2*(a+b+2))≤5*H+4*bits (4*H+4)+3
  omega
theorem cmp_work_le {H:Size}{a b:Nat}(ha:a≤H)(hb:b≤H):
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
theorem mul_cons_le {H:Size}{x y:Nat}(hx:bits x≤H)(hy:bits y≤H)(hs:min (bits x) (bits y)≤H.small):
    bits (x*y)≤C H 1:=by
  have hx':=bits_upper (Nat.le_refl (bits x))
  have hy':=bits_upper (Nat.le_refl (bits y))
  have hp:x*y<2^(bits x+bits y):=by
    rw [Nat.pow_add]
    exact Nat.lt_of_le_of_lt (Nat.mul_le_mul_left x (Nat.le_of_lt hy')) (Nat.mul_lt_mul_of_pos_right hx' (Nat.two_pow_pos _))
  change bits (x*y)≤H.small+H
  have hh:0<bits x:=by unfold bits;omega
  exact Nat.le_trans (bits_of_lt (by omega) hp) (by omega)
theorem add_cons_le {H:Size}{x y:Nat}(hx:bits x≤H.wide)(hy:bits y≤H.wide):
    bits (x+y)≤C H 2:=by
  have hx':=bits_upper hx
  have hy':=bits_upper hy
  have hp:x+y<2^(H.wide+1):=by rw [Nat.pow_succ];omega
  change bits (x+y)≤H.wide+1
  exact bits_of_lt (by omega) hp
theorem sub_cons_le {H:Size}{x y:Nat}(hx:bits x≤H.wide):
    bits (x-y)≤C H 2:=by
  have h:=bits_mono (Nat.sub_le x y)
  change bits (x-y)≤H.wide+1
  omega
end PellGrant
