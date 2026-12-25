import Main25
import SquareBudget25
import Consequence23
namespace LoomE4.Squares
open Refute ExactBody687
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000

def allTerms (P:Poly25)(W:List Weight25):Nat:=P.length+termCount W
def allDigits (P:Poly25)(W:List Weight25):Nat:=expSum P+weightExpSum W
theorem wholeCap_join (B b0 E:Nat)(P:Poly25)(W:List Weight25):
 wholeCap B b0 E (allTerms P W) W.length (allDigits P W)=
 polyCap B b0 E P P.length+squareCap B b0 E W W.length+mainBill B:=by
 unfold wholeCap allTerms allDigits polyCap squareCap
 simp only [List.take_length]
 have he1:expSum P+weightExpSum W+(P.length+termCount W)=
   (expSum P+P.length)+(weightExpSum W+termCount W):=by omega
 have he2:P.length+termCount W+W.length+1=(P.length+1)+(termCount W+W.length):=by omega
 rw [he1,he2,scale_add (expSum P+P.length) (weightExpSum W+termCount W),
   scale_add (P.length+1) (termCount W+W.length)]
 apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega

/-- Exact mathematical input format produced by the adapter. The width
envelope is prior to evaluation and makes no assertion of equality
of the polynomials or of nonnegative weights. -/
theorem whole_budget (P:Poly25)(W:List Weight25)(h t sig K E b0 B N:Nat)
 (hh:0<h)(hteq:t=h+h-1)(ht:1≤t)(hht:h≤t)
 (hb0:3≤b0)(hB:B=b0+2*E)(hK:bits K≤b0)
 (hI:bits (t^N-1)≤B)(hE:sig*(t^N-1)≤E)(hEb:bits E≤B)
 (hN:bits N≤B)(hP:bits P.length≤B)(hWl:bits W.length≤B)
 (hhb:bits h≤B)(hh2:bits (h+h)≤B)(htb:bits t≤B)(hsb:bits sig≤B)
 (hPterms:∀ u∈P,u.2.2.length≤N ∧ ∀ d∈u.2.2,d<t ∧ d<t)
 (hW:∀ w∈W,bits w.2.2.length≤B ∧ (coeffSum w.2.2)^2≤K ∧ w.1+w.2.1≤K ∧
   (∀ u∈w.2.2,u.2.2.length≤N ∧ ∀ d∈u.2.2,d<h ∧ d<t))
 (hMass:coeffSum P+weightMass W≤K):
 ∃ v p,Returns program (inputV h sig P W) v p ∧
 p≤wholeCap B b0 E (allTerms P W) W.length (allDigits P W):=by
 have hpK:coeffSum P≤K:=by omega
 have hpPow:coeffSum P*2^E≤K*2^(2*E):=Nat.mul_le_mul hpK (Nat.pow_le_pow_right (by decide:0<2) (by omega))
 have hpRoom:0+0+coeffSum (P.take P.length)*2^E≤K*2^(2*E):=by simpa using hpPow
 have hpC:0+coeffSum (P.take P.length)≤K:=by simpa using hpK
 obtain ⟨A,D,C,p,hp,hAD,hC,hpc⟩:=poly_budget P P.length t t sig 0 0 0 K E b0 B N
   hb0 hB ht (by omega) hK hI hE hEb hP hN htb htb hsb hPterms hpRoom hpC
 have hAD0:A+D≤coeffSum P*2^E:=by simpa using hAD
 have hC0:C≤coeffSum P:=by simpa using hC
 have hpow:2^E≤2^(2*E):=Nat.pow_le_pow_right (by decide:0<2) (by omega)
 have hGp:=Nat.mul_le_mul_left (coeffSum P) hpow
 have htP:=Nat.mul_le_mul_right (2^(2*E)) hMass
 rw [Nat.add_mul] at htP
 have hroom:A+D+weightMass (W.take W.length)*2^(2*E)≤K*2^(2*E):=by
   rw [List.take_length]
   omega
 have hCroom:C+weightMass (W.take W.length)≤K:=by rw [List.take_length];omega
 obtain ⟨v,r,hr,hrc⟩:=squares_budget W W.length h t sig A D C K E b0 B N
   hb0 hB ht (by omega) hK hI hE hEb hN hWl hhb htb hsb hW hroom hCroom
 have hmain:=main_actual h sig P W A D C (.nat v) p r hh (by rw [←hteq]; exact hp) (by rw [←hteq]; exact hr)
 have hcap:=main_price_cap B h P.length W.length p r (by omega) hhb hh2 hP hWl
 refine ⟨.nat v,entryQuote.price+mainPrice h P.length W.length p r,hmain,?_⟩
 rw [wholeCap_join]
 simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega

/-- Generic source results are joined by specializing the exact Returns
price from whole_budget. The final theorems need no proof of polynomial
identity. The public cap is the same visible expression. -/
theorem typed_consequences {P:Poly25}{W:List Weight25}{h sig B b0 E:Nat}
 {v:Value}{p:Pair}(hr:Returns program (inputV h sig P W) v p)
 (hp:p≤wholeCap B b0 E (allTerms P W) W.length (allDigits P W)):
 (∀ k o,Runs program none (inputV h sig P W) k o→
      total o.trace≤wholeCap B b0 E (allTerms P W) W.length (allDigits P W)) ∧
 (∃ o,Runs program none (inputV h sig P W)
    (wholeCap B b0 E (allTerms P W) W.length (allDigits P W)) o ∧ o.result=.returned v):=by
 refine ⟨?_,?_⟩
 · intro k o ho
   exact Refute.every_price_of_Returns hr hp k o ho
 · obtain ⟨o,ho,hv,_⟩:=Refute.enough_of_Returns hr hp
   exact ⟨o,ho,hv⟩
theorem whole_typed_theorems (P:Poly25)(W:List Weight25)(h t sig K E b0 B N:Nat)
 (hh:0<h)(hteq:t=h+h-1)(ht:1≤t)(hht:h≤t)
 (hb0:3≤b0)(hB:B=b0+2*E)(hK:bits K≤b0)
 (hI:bits (t^N-1)≤B)(hE:sig*(t^N-1)≤E)(hEb:bits E≤B)
 (hN:bits N≤B)(hP:bits P.length≤B)(hWl:bits W.length≤B)
 (hhb:bits h≤B)(hh2:bits (h+h)≤B)(htb:bits t≤B)(hsb:bits sig≤B)
 (hPterms:∀ u∈P,u.2.2.length≤N ∧ ∀ d∈u.2.2,d<t ∧ d<t)
 (hW:∀ w∈W,bits w.2.2.length≤B ∧ (coeffSum w.2.2)^2≤K ∧ w.1+w.2.1≤K ∧
   (∀ u∈w.2.2,u.2.2.length≤N ∧ ∀ d∈u.2.2,d<h ∧ d<t))
 (hMass:coeffSum P+weightMass W≤K):
 (∀ k o,Runs program none (inputV h sig P W) k o→
      total o.trace≤wholeCap B b0 E (allTerms P W) W.length (allDigits P W)) ∧
 (∃ v o,Runs program none (inputV h sig P W)
    (wholeCap B b0 E (allTerms P W) W.length (allDigits P W)) o ∧ o.result=.returned v):=by
 obtain ⟨v,p,hr,hp⟩:=whole_budget P W h t sig K E b0 B N hh hteq ht hht hb0 hB hK
   hI hE hEb hN hP hWl hhb hh2 htb hsb hPterms hW hMass
 obtain ⟨hprice,⟨o,ho,hv⟩⟩:=typed_consequences hr hp
 exact ⟨hprice,v,o,ho,hv⟩
#print axioms whole_typed_theorems
#print axioms wholeCap_join
#print axioms whole_budget
#print axioms typed_consequences
end LoomE4.Squares
