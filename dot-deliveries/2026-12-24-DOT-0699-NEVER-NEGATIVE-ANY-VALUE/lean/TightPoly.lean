import TightPlace
import Poly25
namespace LoomE4.Squares
open Refute ExactBody687
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

theorem small_room_linear {K b0 E x:Nat}(hb:1≤b0)(hK:bits K≤b0)
 (hx:x≤K*2^E):bits x≤b0+E:=by
 have h1:K<2^b0:=(lt_two_pow_iff_bits_le hb).2 hK
 have h2:=Nat.mul_lt_mul_of_pos_right h1 (Nat.two_pow_pos E)
 rw [←Nat.pow_add] at h2
 exact (lt_two_pow_iff_bits_le (by omega)).1 (Nat.lt_of_le_of_lt hx h2)

theorem poly_step_linear {A B C H a b E K u : Nat}
    (hm : A+B+H*2^E ≤ K*2^E)
    (hc : C+H ≤ K) (hcoeff : a+b ≤ H) (hu : u≤E) :
    (A+a*2^u)+(B+b*2^u)+(H-(a+b))*2^E ≤ K*2^E ∧
    C+a+b+(H-(a+b)) ≤ K := by
  have hf : 2^u ≤ 2^E := Nat.pow_le_pow_right (by decide) hu
  have hA := Nat.mul_le_mul_left a hf
  have hB := Nat.mul_le_mul_left b hf
  have heq : H = (a+b)+(H-(a+b)) := by omega
  have hmeq := congrArg (fun n : Nat => n*2^E) heq
  rw [Nat.add_mul, Nat.add_mul] at hmeq
  constructor <;> omega
def polyCapTight (B b0 E:Nat)(P:Poly25)(i:Nat):Pair:=
 scale (i+1) (polyBill B b0 E)+scale (expSum (P.take i)+i) (placeBill b0)

theorem poly_budget_tight (P:Poly25)(i bound t sig A D C K E b0 B N J:Nat)
 (hb0:3≤b0)(hB:B=b0+E)(ht:1≤t)(hi:i≤P.length)
 (hK:bits K≤b0)(hI:bits J≤b0)(hE:sig*J≤E)(hEb:bits E≤b0)
 (hplen:bits P.length≤b0)(hN:bits N≤b0)(hb:bits bound≤b0)(htb:bits t≤b0)(hsb:bits sig≤b0)
 (hterms:∀ u∈P,u.2.2.length≤N ∧ actualIndex u.2.2 t≤J ∧ ∀ d∈u.2.2,d<bound ∧ d<t)
 (hroom:A+D+coeffSum (P.take i)*2^E≤K*2^E)(hCroom:C+coeffSum (P.take i)≤K):
 ∃ A' D' C' p,Call program 1 (envPoly P i bound t sig A D C) (tripleV A' D' C') p ∧
 A'+D'≤A+D+coeffSum (P.take i)*2^E ∧ C'≤C+coeffSum (P.take i) ∧ p≤polyCapTight B b0 E P i:=by
 have wide:∀ x,x≤K*2^E→bits x≤B:=by
   intro x hx
   rw [hB]; exact small_room_linear (by omega) hK hx
 have hKbig:K≤K*2^E:=by
   have h:=Nat.mul_le_mul_left K (show 1≤2^E by have:=Nat.two_pow_pos E;omega)
   simpa using h
 induction i generalizing A D C with
 | zero=>
   have hA:=wide A (by omega)
   have hD:=wide D (by omega)
   have hC:=wide C (by omega)
   refine ⟨A,D,C,polyZeroPrice A D C,poly_zero P bound t sig A D C,by omega,by omega,?_⟩
   have h:=poly_zero_cap B b0 E A D C (by omega) hA hD hC
   simp [polyCapTight,expSum,scale,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
 | succ i ih=>
   have hi':i<P.length:=by omega
   rcases heq:P[i]'hi' with ⟨a,b,e⟩
   have htmem:(a,b,e)∈P:=by rw [←heq];exact List.getElem_mem hi'
   have hdata:=hterms _ htmem
   have hl:bits e.length≤b0:=Nat.le_trans (bits_mono hdata.1) hN
   obtain ⟨z,pp,hplace,hz,hpp⟩:=place_actual_from_zero e bound t J b0 hb0 ht hI hdata.2.1 hl hb htb hdata.2.2
   let u:=sig*z
   have hu:u≤E:=Nat.le_trans (Nat.mul_le_mul_left sig hz) hE
   let H:=coeffSum (P.take (i+1))
   let G:=coeffSum (P.take i)
   have hG:H=G+a+b:=by
     have hh:=coeff_take_step P i hi'
     rw [heq] at hh
     exact hh
   have hrooms:A+D+H*2^E≤K*2^E:=hroom
   have hCs:C+H≤K:=hCroom
   let A1:=A+a*2^u
   let D1:=D+b*2^u
   let C1:=C+(a+b)
   have hnew:=poly_step_linear hrooms hCs (show a+b≤H by omega) hu
   have heHG:H-(a+b)=G:=by omega
   rw [heHG] at hnew
   have hnew1:A1+D1+G*2^E≤K*2^E:=hnew.1
   have hnew2:C1+G≤K:=by have hh:=hnew.2;change C+(a+b)+G≤K;omega
   obtain ⟨A',D',C',r,hrec,hsum,hcs,hpr⟩:=ih A1 D1 C1 (by omega) hnew1 hnew2
   have hget:P[i]?=some (a,b,e):=by rw [List.getElem?_eq_getElem hi',heq]
   have hcall:=poly_step P i bound t sig A D C a b z A' D' C' e pp r hget hplace hrec
   have ha:bits a≤b0:=Nat.le_trans (bits_mono (by omega:a≤K)) hK
   have hbb:bits b≤b0:=Nat.le_trans (bits_mono (by omega:b≤K)) hK
   have hAw:=wide A (by omega)
   have hDw:=wide D (by omega)
   have hCw:=wide C (by omega)
   have hA1:=wide A1 (by omega)
   have hD1:=wide D1 (by omega)
   have hC1:=wide C1 (by omega)
   have hsha:bits (a*2^u)≤B:=wide _ (by change A+a*2^u+ D1+G*2^E≤K*2^E at hnew1;omega)
   have hshb:bits (b*2^u)≤B:=wide _ (by change A1+(D+b*2^u)+G*2^E≤K*2^E at hnew1;omega)
   have hab:=wide (a+b) (by omega)
   have hcap:=poly_step_cap B b0 E i a b e.length sig z A D C pp r hb0 (by omega)
     (Nat.le_trans (bits_mono (by omega:i+1≤P.length)) (Nat.le_trans hplen (by omega))) ha hbb (Nat.le_trans hl (by omega)) (Nat.le_trans hsb (by omega))
     (Nat.le_trans (bits_mono hz) (Nat.le_trans hI (by omega))) hu (Nat.le_trans (bits_mono hu) (Nat.le_trans hEb (by omega)))
     hAw hDw hCw hsha hshb hA1 hD1 hab hC1
   refine ⟨A',D',C',polyStepPrice i a b e.length sig z A D C pp r,hcall,?_,?_,?_⟩
   · have hpow:=Nat.pow_le_pow_right (by decide:0<2) hu
     have hpa:=Nat.mul_le_mul_left a hpow
     have hpb:=Nat.mul_le_mul_left b hpow
     change A'+D'≤A+D+H*2^E
     rw [hG,Nat.add_mul,Nat.add_mul]
     change A'+D'≤(A+a*2^u)+(D+b*2^u)+G*2^E at hsum
     omega
   · change C'≤C+H
     change C'≤C+(a+b)+G at hcs
     omega
   · have hexp:expSum (P.take (i+1))=expSum (P.take i)+e.length:=by
       have hh:=exp_take_step P i hi'
       rwa [heq] at hh
     have he:expSum (P.take (i+1))+(i+1)=(expSum (P.take i)+i)+(e.length+1):=by omega
     unfold polyCapTight at *
     rw [scale_succ (i+1),he,scale_add (expSum (P.take i)+i) (e.length+1)]
     simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
#print axioms poly_budget_tight
end LoomE4.Squares
