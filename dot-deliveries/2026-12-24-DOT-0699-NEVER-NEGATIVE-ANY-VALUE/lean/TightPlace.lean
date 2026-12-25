import Place25
namespace LoomE4.Squares
open Refute ExactBody687
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000

/-- Final Horner accumulator, consuming high-index digits first,
exactly in the source's order. Used only at an in-range length. -/
def hornerRemaining (e:List Nat)(t:Nat)(j:Nat)(n:Nat):Nat:=
 match j with
 | 0 => n
 | j+1 => hornerRemaining e t j (n*t+(e[j]?.getD 0))

def actualIndex (e:List Nat)(t:Nat):Nat:=hornerRemaining e t e.length 0

theorem hr_ge_initial (e:List Nat)(t j n:Nat)(ht:1≤t):
 n≤hornerRemaining e t j n:=by
 induction j generalizing n with
 | zero=>exact Nat.le_refl n
 | succ j ih=>
   have hm:n≤n*t:=by
     have h:=Nat.mul_le_mul_left n ht
     simpa using h
   exact Nat.le_trans (by omega:n≤n*t+(e[j]?.getD 0)) (ih _)

theorem place_actual_budget (e:List Nat)(j b t n J L:Nat)
 (hL:3≤L)(ht:1≤t)(hje:j≤e.length)(hJ:bits J≤L)
 (hfinal:hornerRemaining e t j n≤J)
 (hj:bits j≤L)(hb:bits b≤L)(htb:bits t≤L)
 (hdigits:∀ d∈e,d<b ∧ d<t):
 ∃ p, Call program 0 (envPlace e j b t n)
   (.nat (hornerRemaining e t j n)) p ∧ p≤scale (j+1) (placeBill L):=by
 induction j generalizing n with
 | zero=>exact ⟨placeZeroPrice,place_zero e b t n,by simpa [scale] using place_zero_cap L hL⟩
 | succ j ih=>
   have hjlt:j<e.length:=by omega
   let d:=e[j]'hjlt
   have he:e[j]?=some d:=by rw [List.getElem?_eq_getElem hjlt]
   have hd:=hdigits d (List.getElem_mem hjlt)
   have hf:hornerRemaining e t j (n*t+d)≤J:=by simpa [hornerRemaining,he] using hfinal
   have hj0:bits j≤L:=Nat.le_trans (bits_mono (Nat.le_succ j)) hj
   obtain ⟨p,hp,hpc⟩:=ih (n*t+d) (by omega) hf hj0
   have hq:n*t+d≤J:=Nat.le_trans (hr_ge_initial e t j (n*t+d) ht) hf
   have hn:n≤J:=Nat.le_trans (hr_ge_initial e t (j+1) n ht) hfinal
   have hnb:=Nat.le_trans (bits_mono hn) hJ
   have hdb:=Nat.le_trans (bits_mono (by omega:d≤t)) htb
   have hmul:=Nat.le_trans (bits_mono (by omega:n*t≤J)) hJ
   have hadd:=Nat.le_trans (bits_mono hq) hJ
   have hcap:=place_step_cap L j n t b d p hL hj hnb htb hb hdb hmul hadd
   have hcall:=place_step e j b t n d (hornerRemaining e t j (n*t+d)) p he hd.1 hp
   refine ⟨placeStepPrice j n t b d p,?_,?_⟩
   · simpa [hornerRemaining,he] using hcall
   · rw [scale_succ];simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega

theorem place_actual_from_zero (e:List Nat)(b t J L:Nat)(hL:3≤L)(ht:1≤t)
 (hJ:bits J≤L)(hactual:actualIndex e t≤J)(he:bits e.length≤L)
 (hb:bits b≤L)(htb:bits t≤L)(hd:∀ d∈e,d<b ∧ d<t):
 ∃ z p,Call program 0 (envPlace e e.length b t 0) (.nat z) p ∧ z≤J ∧
 p≤scale (e.length+1) (placeBill L):=by
 obtain ⟨p,hp,hpc⟩:=place_actual_budget e e.length b t 0 J L hL ht (by omega) hJ hactual he hb htb hd
 exact ⟨actualIndex e t,p,hp,hactual,hpc⟩
#print axioms place_actual_budget
#print axioms place_actual_from_zero
end LoomE4.Squares
