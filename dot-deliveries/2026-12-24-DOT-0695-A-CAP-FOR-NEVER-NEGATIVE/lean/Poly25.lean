import Place25
namespace LoomE4.Squares
open Refute ExactBody687
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
def polyZeroPrice (A B C:Nat):Pair:=⟨5,0⟩+(compareQuote 0 0).price+(tupleQuote [.nat A,.nat B,.nat C]).price
def polyStepPrice (i a b l sig z A B C:Nat)(p r:Pair):Pair:=
 let u:=sig*z
 ⟨36,0⟩+(compareQuote (i+1) 0).price+(subQuote (i+1) 1).price+
 pickPrice i+lenPrice 3+(compareQuote 3 3).price+pickPrice 0+pickPrice 1+
 pickPrice 2+pickPrice 2+lenPrice l+p+(mulQuote sig z).price+
 (shlQuote a u).price+(addQuote A (a*2^u)).price+
 (shlQuote b u).price+(addQuote B (b*2^u)).price+
 (addQuote a b).price+(addQuote C (a+b)).price+r
theorem poly_zero (P:Poly25)(b t sig A B C:Nat):
 Call program 1 (envPoly P 0 b t sig A B C) (tripleV A B C) (polyZeroPrice A B C):=by
 refine Or.inl ⟨def_poly,body_poly,rfl,rfl,eval_sound noCalls_ok _ 140 _ _ _ ?_⟩
 simp [eval,args,body_poly,envPoly,primEvent,analyse,findArm,orderOf,order,tripleV,polyZeroPrice,Quote.price,Quote.known,localQuote,literalQuote,tupleQuote,Value.h] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega

theorem poly_step (P:Poly25)(i bound t sig A B C a b z A' B' C':Nat)(e:List Nat)(p r:Pair)
 (h:P[i]?=some (a,b,e))
 (hp:Call program 0 (envPlace e e.length bound t 0) (.nat z) p)
 (hr:Call program 1 (envPoly P i bound t sig (A+a*2^(sig*z)) (B+b*2^(sig*z)) (C+(a+b))) (tripleV A' B' C') r):
 Call program 1 (envPoly P (i+1) bound t sig A B C) (tripleV A' B' C') (polyStepPrice i a b e.length sig z A B C p r):=by
 let op:=extendO NoCalls 0 (envPlace e e.length bound t 0) (.nat z) p
 let o:=extendO op 1 (envPoly P i bound t sig (A+a*2^(sig*z)) (B+b*2^(sig*z)) (C+(a+b))) (tripleV A' B' C') r
 have ho:=extendO_ok (extendO_ok noCalls_ok hp) hr
 have hs:i+1-1=i:=by omega
 have hg:=poly_get P i (a,b,e) h
 have hl:lengthEvent (termV (a,b,e))=(.known .lengthTuple (1+bits 3) (bits 3),.nat 3):=rfl
 have h0:getEvent (termV (a,b,e)) (.nat 0)=(pickQ 0,.nat a):=rfl
 have h1:getEvent (termV (a,b,e)) (.nat 1)=(pickQ 1,.nat b):=rfl
 have h2:getEvent (termV (a,b,e)) (.nat 2)=(pickQ 2,expV e):=rfl
 have he:lengthEvent (expV e)=(.known .lengthTuple (1+bits e.length) (bits e.length),.nat e.length):=by simp [expV,lengthEvent]
 refine Or.inl ⟨def_poly,body_poly,rfl,rfl,eval_sound ho _ 140 _ _ _ ?_⟩
 simp [eval,args,body_poly,envPoly,envPlace,hs,hg,hl,h0,h1,h2,he,primEvent,analyse,findArm,orderOf,order,option,op,o,extendO_hit,extendO_miss,Nat.shiftLeft_eq,polyStepPrice,pickQ,pickPrice,lenPrice,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega

theorem poly_zero_cap (B b0 E A C D:Nat)(hB:3≤B)
 (ha:bits A≤B)(hc:bits C≤B)(hd:bits D≤B):
 polyZeroPrice A C D≤polyBill B b0 E:=by
 have h0:bits 0≤B:=Nat.le_trans (by decide:bits 0≤3) hB
 have cq:=cmp_cap h0 h0
 have tq:=form3_cap ha hc hd
 simp [polyZeroPrice,polyBill,qCmp,qTuple3,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega

theorem poly_step_cap (B b0 E i a b l sig z A C D:Nat)(p r:Pair)
 (hb0:3≤b0)(hB:b0+E≤B)
 (hi:bits (i+1)≤B)(ha:bits a≤b0)(hb:bits b≤b0)
 (hl:bits l≤B)(hs:bits sig≤B)(hz:bits z≤B)(hu:sig*z≤E)(hub:bits (sig*z)≤B)
 (hA:bits A≤B)(hC:bits C≤B)(hD:bits D≤B)
 (hsa:bits (a*2^(sig*z))≤B)(hsb:bits (b*2^(sig*z))≤B)
 (hA':bits (A+a*2^(sig*z))≤B)(hC':bits (C+b*2^(sig*z))≤B)
 (hab:bits (a+b)≤B)(hD':bits (D+(a+b))≤B):
 polyStepPrice i a b l sig z A C D p r≤polyBill B b0 E+p+r:=by
 have h0:bits 0≤B:=Nat.le_trans (by decide:bits 0≤3) (by omega)
 have h1:bits 1≤B:=Nat.le_trans (by decide:bits 1≤3) (by omega)
 have h2:bits 2≤B:=Nat.le_trans (by decide:bits 2≤3) (by omega)
 have h3:bits 3≤B:=Nat.le_trans (by decide:bits 3≤3) (by omega)
 have gi:=pick_cap (Nat.le_trans (bits_mono (Nat.le_succ i)) hi)
 have g0:=pick_cap h0
 have g1:=pick_cap h1
 have g2:=pick_cap h2
 have c0:=cmp_cap hi h0
 have c3:=cmp_cap h3 h3
 have su:=sub_cap hi h1
 have ln3:=len_cap h3
 have lne:=len_cap hl
 have mu:=mul_cap hs hz hub
 have sha:=shl_cap hb0 hB ha hu
 have shb:=shl_cap hb0 hB hb hu
 have ad1:=add_cap hA hsa hA'
 have ad2:=add_cap hC hsb hC'
 have ad3:=add_cap (show bits a≤B by omega) (show bits b≤B by omega) hab
 have ad4:=add_cap hD hab hD'
 simp [polyStepPrice,polyBill,qCmp,qSub,qGet,qLen,qMul,qShl,qAdd,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega

def polyCap (B b0 E:Nat)(P:Poly25)(i:Nat):Pair:=
 scale (i+1) (polyBill B b0 E)+scale (expSum (P.take i)+i) (placeBill B)

theorem poly_budget (P:Poly25)(i bound t sig A D C K E b0 B N:Nat)
 (hb0:3≤b0)(hB:B=b0+2*E)(ht:1≤t)(hi:i≤P.length)
 (hK:bits K≤b0)(hI:bits (t^N-1)≤B)(hE:sig*(t^N-1)≤E)(hEb:bits E≤B)
 (hplen:bits P.length≤B)(hN:bits N≤B)(hb:bits bound≤B)(htb:bits t≤B)(hsb:bits sig≤B)
 (hterms:∀ u∈P,u.2.2.length≤N ∧ ∀ d∈u.2.2,d<bound ∧ d<t)
 (hroom:A+D+coeffSum (P.take i)*2^E≤K*2^(2*E))(hCroom:C+coeffSum (P.take i)≤K):
 ∃ A' D' C' p,Call program 1 (envPoly P i bound t sig A D C) (tripleV A' D' C') p ∧
 A'+D'≤A+D+coeffSum (P.take i)*2^E ∧ C'≤C+coeffSum (P.take i) ∧ p≤polyCap B b0 E P i:=by
 have wide:∀ x,x≤K*2^(2*E)→bits x≤B:=by
   intro x hx
   rw [hB]; exact small_room (by omega) hK hx
 have hKbig:K≤K*2^(2*E):=by
   have h:=Nat.mul_le_mul_left K (show 1≤2^(2*E) by have:=Nat.two_pow_pos (2*E);omega)
   simpa using h
 induction i generalizing A D C with
 | zero=>
   have hA:=wide A (by omega)
   have hD:=wide D (by omega)
   have hC:=wide C (by omega)
   refine ⟨A,D,C,polyZeroPrice A D C,poly_zero P bound t sig A D C,by omega,by omega,?_⟩
   have h:=poly_zero_cap B b0 E A D C (by omega) hA hD hC
   simp [polyCap,expSum,scale,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
 | succ i ih=>
   have hi':i<P.length:=by omega
   rcases heq:P[i]'hi' with ⟨a,b,e⟩
   have htmem:(a,b,e)∈P:=by rw [←heq];exact List.getElem_mem hi'
   have hdata:=hterms _ htmem
   have hl:bits e.length≤B:=Nat.le_trans (bits_mono hdata.1) hN
   obtain ⟨z,pp,hplace,hz,hpp⟩:=place_from_zero e bound t N B (by omega) ht hdata.1 hI hl hb htb hdata.2
   let u:=sig*z
   have hu:u≤E:=Nat.le_trans (Nat.mul_le_mul_left sig hz) hE
   let H:=coeffSum (P.take (i+1))
   let G:=coeffSum (P.take i)
   have hG:H=G+a+b:=by
     have hh:=coeff_take_step P i hi'
     rw [heq] at hh
     exact hh
   have hrooms:A+D+H*2^E≤K*2^(2*E):=hroom
   have hCs:C+H≤K:=hCroom
   let A1:=A+a*2^u
   let D1:=D+b*2^u
   let C1:=C+(a+b)
   have hnew:=SOSWidth.poly_budget_step hrooms hCs (show a+b≤H by omega) hu
   have heHG:H-(a+b)=G:=by omega
   rw [heHG] at hnew
   have hnew1:A1+D1+G*2^E≤K*2^(2*E):=hnew.1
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
   have hsha:bits (a*2^u)≤B:=wide _ (by change A+a*2^u+ D1+G*2^E≤K*2^(2*E) at hnew1;omega)
   have hshb:bits (b*2^u)≤B:=wide _ (by change A1+(D+b*2^u)+G*2^E≤K*2^(2*E) at hnew1;omega)
   have hab:=wide (a+b) (by omega)
   have hcap:=poly_step_cap B b0 E i a b e.length sig z A D C pp r hb0 (by omega)
     (Nat.le_trans (bits_mono (by omega:i+1≤P.length)) hplen) ha hbb hl hsb
     (Nat.le_trans (bits_mono hz) hI) hu (Nat.le_trans (bits_mono hu) hEb)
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
     unfold polyCap at *
     rw [scale_succ (i+1),he,scale_add (expSum (P.take i)+i) (e.length+1)]
     simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
#print axioms poly_budget
end LoomE4.Squares
