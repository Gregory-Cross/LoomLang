import Shelf4.Squares.Cap.Place
namespace LoomE4.SquaresCap
open Caps Squares ExactBody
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

theorem poly_zero_cap (b S A C D:Nat)(hb:3≤b)
 (ha:bits A≤b+S)(hc:bits C≤b+S)(hd:bits D≤b+S):
 polyZeroPrice A C D≤polyEnd b S:=by
 have h0:bits 0≤b:=Nat.le_trans (by decide:bits 0≤3) hb
 have cq:=cmp_cap h0 h0
 have tq:=form3_cap ha hc hd
 simp [polyZeroPrice,polyEnd,qCmp,qTuple3,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega

theorem poly_step_cap (B S i a b l sig z A C D:Nat)(p q r:Pair)
 (hB:3≤B)
 (hi:bits (i+1)≤B)(ha:bits a≤B)(hb:bits b≤B)
 (hl:bits l≤B)(hs:bits sig≤B)(hz:bits z≤B)(hu:sig*z≤S)(hub:bits (sig*z)≤B)
 (hA:bits A≤B+S)(hC:bits C≤B+S)(hD:bits D≤B)
 (hsa:bits (a*2^(sig*z))≤B+S)(hsb:bits (b*2^(sig*z))≤B+S)
 (hA':bits (A+a*2^(sig*z))≤B+S)(hC':bits (C+b*2^(sig*z))≤B+S)
 (hab:bits (a+b)≤B)(hD':bits (D+(a+b))≤B)(hp:p≤q+placeEnd B):
 polyStepPrice i a b l sig z A C D p r≤polyBill B S+q+r:=by
 have h0:bits 0≤B:=Nat.le_trans (by decide:bits 0≤3) hB
 have h1:bits 1≤B:=Nat.le_trans (by decide:bits 1≤3) hB
 have h2:bits 2≤B:=Nat.le_trans (by decide:bits 2≤3) hB
 have h3:bits 3≤B:=Nat.le_trans (by decide:bits 3≤3) hB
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
 have sha:=shl_cap hB (Nat.le_refl (B+S)) ha hu
 have shb:=shl_cap hB (Nat.le_refl (B+S)) hb hu
 have ad1:=add_cap hA hsa hA'
 have ad2:=add_cap hC hsb hC'
 have ad3:=add_cap ha hb hab
 have ad4:=add_cap hD hab hD'
 simp [polyStepPrice,polyBill,placeEnd,qCmp,qSub,qGet,qLen,qMul,qShl,qAdd,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega

def polyCap (b S:Nat)(P:Poly25)(i:Nat):Pair:=
 scale i (polyBill b S)+polyEnd b S+scale (expSum (P.take i)) (placeBill b)

/-- c = 1: the exponents are below t. c = 2: they are below half of it, and S may be half as large. -/
theorem poly_budget (P:Poly25)(i bound t sig A D C K S b N c:Nat)
 (hb:3≤b)(hc:1≤c)(ht:1≤t)(hi:i≤P.length)
 (hK:bits K≤b)(hI:bits (t^N-1)≤b)(hS:∀ z,c*z+1≤t^N→sig*z≤S)(hSb:bits S≤b)
 (hplen:bits P.length≤b)(hN:bits N≤b)(hbb:bits bound≤b)(htb:bits t≤b)(hsb:bits sig≤b)
 (hterms:∀ u∈P,u.2.2.length≤N ∧ ∀ d∈u.2.2,d<bound ∧ c*d+1≤t)
 (hroom:A+D+coeffSum (P.take i)*2^S≤K*2^S)(hCroom:C+coeffSum (P.take i)≤K):
 ∃ A' D' C' p,Call program 1 (envPoly P i bound t sig A D C) (tripleV A' D' C') p ∧
 A'+D'≤A+D+coeffSum (P.take i)*2^S ∧ C'≤C+coeffSum (P.take i) ∧ p≤polyCap b S P i:=by
 have wide:∀ x,x≤K*2^S→bits x≤b+S:=fun x hx=>room hx hK
 have near:∀ x,x≤K→bits x≤b:=fun x hx=>Nat.le_trans (bits_mono hx) hK
 induction i generalizing A D C with
 | zero=>
   have hA:=wide A (by omega)
   have hD:=wide D (by omega)
   have hC:=near C (by omega)
   refine ⟨A,D,C,polyZeroPrice A D C,poly_zero P bound t sig A D C,by omega,by omega,?_⟩
   have h:=poly_zero_cap b S A D C hb hA hD (by omega)
   simp [polyCap,expSum,scale,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
 | succ i ih=>
   have hi':i<P.length:=by omega
   rcases heq:P[i]'hi' with ⟨x,y,e⟩
   have hdata:=hterms (x,y,e) (by rw [←heq];exact List.getElem_mem hi')
   have hl:bits e.length≤b:=Nat.le_trans (bits_mono hdata.1) hN
   obtain ⟨z,pp,hplace,hz,hpp⟩:=place_from_zero e bound t N b c hb hc ht hdata.1 hI hl hbb htb hdata.2
   let u:=sig*z
   have hu:u≤S:=hS z hz
   have hzc:z≤c*z:=Nat.le_mul_of_pos_left _ hc
   let H:=coeffSum (P.take (i+1))
   let G:=coeffSum (P.take i)
   have hG:H=G+x+y:=by
     have hh:=coeff_take_step P i hi'
     rw [heq] at hh
     exact hh
   have hCs:C+H≤K:=hCroom
   let A1:=A+x*2^u
   let D1:=D+y*2^u
   let C1:=C+(x+y)
   have hnew:=SOSWidth.poly_budget_step (show A+D+H*2^S≤K*2^S from hroom) hCs (show x+y≤H by omega) hu
   rw [show H-(x+y)=G by omega] at hnew
   have hnew1:A1+D1+G*2^S≤K*2^S:=hnew.1
   have hnew2:C1+G≤K:=by have hh:=hnew.2;change C+(x+y)+G≤K;omega
   obtain ⟨A',D',C',r,hrec,hsum,hcs,hpr⟩:=ih A1 D1 C1 (by omega) hnew1 hnew2
   have hget:P[i]?=some (x,y,e):=by rw [List.getElem?_eq_getElem hi',heq]
   have hcall:=poly_step P i bound t sig A D C x y z A' D' C' e pp r hget hplace hrec
   have hsx:x*2^u≤K*2^S:=by change A+x*2^u+D1+G*2^S≤K*2^S at hnew1;omega
   have hsy:y*2^u≤K*2^S:=by change A1+(D+y*2^u)+G*2^S≤K*2^S at hnew1;omega
   have hcap:=poly_step_cap b S i x y e.length sig z A D C pp _ r hb
     (Nat.le_trans (bits_mono (by omega:i+1≤P.length)) hplen) (near x (by omega)) (near y (by omega)) hl hsb
     (Nat.le_trans (bits_mono (by omega:z≤t^N-1)) hI) hu (Nat.le_trans (bits_mono hu) hSb)
     (wide A (by omega)) (wide D (by omega)) (near C (by omega)) (wide _ hsx) (wide _ hsy) (wide A1 (by omega)) (wide D1 (by omega))
     (near _ (by omega)) (near C1 (by omega)) hpp
   refine ⟨A',D',C',polyStepPrice i x y e.length sig z A D C pp r,hcall,?_,?_,?_⟩
   · have hpow:=Nat.pow_le_pow_right (by decide:0<2) hu
     have hpa:=Nat.mul_le_mul_left x hpow
     have hpb:=Nat.mul_le_mul_left y hpow
     change A'+D'≤A+D+H*2^S
     rw [hG,Nat.add_mul,Nat.add_mul]
     change A'+D'≤(A+x*2^u)+(D+y*2^u)+G*2^S at hsum
     omega
   · change C'≤C+H
     change C'≤C+(x+y)+G at hcs
     omega
   · have hexp:expSum (P.take (i+1))=expSum (P.take i)+e.length:=by
       have hh:=exp_take_step P i hi'
       rwa [heq] at hh
     unfold polyCap at *
     rw [scale_succ i,hexp,scale_add (expSum (P.take i)) e.length]
     simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
end LoomE4.SquaresCap
