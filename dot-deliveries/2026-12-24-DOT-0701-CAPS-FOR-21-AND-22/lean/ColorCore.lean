import ColorProgram
import ExactBody23
import Tariff23
namespace LoomE4.Colours
open Refute ExactBody687
set_option maxHeartbeats 30000000
set_option maxRecDepth 30000

def natList (xs:List Nat):Value:=.tuple (xs.map Value.nat)
def colBill (B:Nat):Pair:=⟨5000*(B+1),250*(B+1)⟩
def edgeBill (B:Nat):Pair:=⟨300*(B+1),3*(B+1)⟩
def eqNat (a b:Nat):Nat:=if a=b then 1 else 0
def ltNat (a b:Nat):Nat:=if a<b then 1 else 0
def edgeValue (a j:Nat):Nat:=(a>>>j)&&&1
def pickQ (i:Nat):Quote:=.known .getInside (2+bits i) 0
theorem natList_get (xs:List Nat)(i a:Nat)(h:xs[i]?=some a):
 getEvent (natList xs) (.nat i)=(pickQ i,.nat a):=by simp [natList,getEvent,pickQ,List.getElem?_map,h]
theorem natList_len (xs:List Nat):lengthEvent (natList xs)=(.known .lengthTuple (1+bits xs.length) (bits xs.length),.nat xs.length):=by simp [natList,lengthEvent]

noncomputable def eqOracle : Oracle:=fun f vs =>
 if f=0 then do
   let (bs,e)←firstMatch rules_eqResult vs
   eval NoCalls bs 3 e
 else if f=1 then do
   let (bs,e)←firstMatch rules_ltResult vs
   eval NoCalls bs 3 e
 else none
theorem eqOracle_ok : OracleOK program eqOracle:=by
 intro f vs v p ho
 by_cases h0:f=0
 · subst f
   cases h:firstMatch rules_eqResult vs with
   | none=>simp [eqOracle,h] at ho
   | some bs=>rcases bs with ⟨bs,e⟩
              simp [eqOracle,h] at ho
              exact Or.inr ⟨def_eqResult,rules_eqResult,bs,e,rfl,rfl,h,eval_sound noCalls_ok bs 3 e v p ho⟩
 · by_cases h1:f=1
   · subst f
     cases h:firstMatch rules_ltResult vs with
     | none=>simp [eqOracle,h] at ho
     | some bs=>rcases bs with ⟨bs,e⟩
                simp [eqOracle,h] at ho
                exact Or.inr ⟨def_ltResult,rules_ltResult,bs,e,rfl,rfl,h,eval_sound noCalls_ok bs 3 e v p ho⟩
   · simp [eqOracle,h0,h1] at ho
@[simp] theorem eqOracle_nat (a b:Nat):
 eqOracle 0 [orderOf a b]=some (.nat (eqNat a b),⟨1,0⟩):=by
 by_cases h:a<b
 · simp [eqOracle,orderOf,rules_eqResult,firstMatch,fitHead,Pattern.fit,Value.empty,order,eval,literalQuote,Quote.price,Quote.known,eqNat,h,Nat.ne_of_lt h]
 · by_cases he:a=b <;> simp [eqOracle,orderOf,rules_eqResult,firstMatch,fitHead,Pattern.fit,Value.empty,order,eval,literalQuote,Quote.price,Quote.known,eqNat,h,he]
@[simp] theorem ltOracle_nat (a b:Nat):
 eqOracle 1 [orderOf a b]=some (.nat (ltNat a b),⟨1,0⟩):=by
 by_cases h:a<b
 · simp [eqOracle,orderOf,rules_ltResult,firstMatch,fitHead,Pattern.fit,Value.empty,order,eval,literalQuote,Quote.price,Quote.known,ltNat,h]
 · by_cases he:a=b <;> simp [eqOracle,orderOf,rules_ltResult,firstMatch,fitHead,Pattern.fit,Value.empty,order,eval,literalQuote,Quote.price,Quote.known,ltNat,h,he]
@[simp] theorem eqOrder0 : eqOracle 0 [.case order 0 .empty]=some (.nat 0,⟨1,0⟩):=rfl
@[simp] theorem eqOrder1 : eqOracle 0 [.case order 1 .empty]=some (.nat 1,⟨1,0⟩):=rfl
@[simp] theorem eqOrder2 : eqOracle 0 [.case order 2 .empty]=some (.nat 0,⟨1,0⟩):=rfl
@[simp] theorem ltOrder0 : eqOracle 1 [.case order 0 .empty]=some (.nat 1,⟨1,0⟩):=rfl
@[simp] theorem ltOrder1 : eqOracle 1 [.case order 1 .empty]=some (.nat 0,⟨1,0⟩):=rfl
@[simp] theorem ltOrder2 : eqOracle 1 [.case order 2 .empty]=some (.nat 0,⟨1,0⟩):=rfl

def edgePrice (i j a:Nat):Pair:=⟨4,0⟩+pickPrice i+(shrQuote a j).price+(andQuote (a>>>j) 1).price
theorem edge_call (G:List Nat)(I J a:Nat)(hg:G[I]?=some a):
 Call program 2 [natList G,.nat I,.nat J] (.nat (edgeValue a J)) (edgePrice I J a):=by
 refine Or.inl ⟨def_edge,body_edge,rfl,rfl,eval_sound noCalls_ok _ 30 _ _ _ ?_⟩
 have h:=natList_get G I a hg
 simp [eval,args,body_edge,h,edgePrice,edgeValue,primEvent,pickQ,pickPrice,localQuote,literalQuote,Quote.price,Quote.known] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega
def qShr21 (B:Nat):Pair:=⟨5*B+4*bits (4*B+4),B⟩
theorem shr_cap21 {B x y:Nat}(hB:1≤B)(hx:bits x≤B)(hy:bits y≤B):
 (shrQuote x y).price≤qShr21 B:=by
 have hp:bits (2*(bits x+2))≤bits (4*B+4):=bits_mono (by omega)
 have hr:max 1 (bits x-leastOf (bits y))≤B:=by omega
 have hc:max 1 (bits x-y)≤B:=by omega
 by_cases h:bits y≤bits (bits x)
 · simp [shrQuote,h,Quote.price,qShr21,Pair.le_def];omega
 · simp [shrQuote,h,Quote.price,qShr21,Pair.le_def];omega
theorem bits_succ_bound (n:Nat):bits n≤n+1:=by
 have h:n<2^(n+1):=by induction n with
   | zero=>decide
   | succ n ih=>rw [Nat.add_assoc,Nat.pow_succ];omega
 exact (lt_two_pow_iff_bits_le (by omega:n+1≥1)).1 h
theorem pp_bound (B:Nat):bits (4*B+4)≤4*B+5:=by simpa using bits_succ_bound (4*B+4)
theorem edge_cap (B i j a:Nat)(hB:3≤B)(hi:bits i≤B)(hj:bits j≤B)(ha:bits a≤B):
 edgePrice i j a≤edgeBill B:=by
 have h1:bits 1≤B:=Nat.le_trans (by decide:bits 1≤3) hB
 have hs:=shr_cap21 (by omega:1≤B) ha hj
 have hv:bits (a>>>j)≤B:=Nat.le_trans (bits_mono (Nat.shiftRight_le a j)) ha
 have hb:=and_cap hv h1
 have hg:=pick_cap hi
 have hp:=pp_bound B
 simp [edgePrice,edgeBill,qShr21,qBit,qGet,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
theorem lit_width (B n:Nat)(hB:3≤B)(hn:n≤7):bits n≤B:=
 Nat.le_trans (Nat.le_trans (bits_mono hn) (by decide:bits 7≤3)) hB

#print axioms eqOracle_ok
#print axioms edge_call
#print axioms edge_cap
end LoomE4.Colours
