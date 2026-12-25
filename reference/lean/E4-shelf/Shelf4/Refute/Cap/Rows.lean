import Shelf4.Refute.Program
import Shelf4.Cap.Body
import Shelf4.Cap.Tariff
namespace LoomE4.RefuteCap
set_option linter.unusedVariables false
set_option linter.unusedSimpArgs false
open ExactBody Caps Refute
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000
def rowV (r:List Nat):Value:=.tuple (r.map Value.nat)
def tableV (T:List (List Nat)):Value:=.tuple (T.map rowV)
def yesV : Value:=.case ⟨"truth",2⟩ 1 (.tuple [])
def noV : Value:=.case ⟨"truth",2⟩ 0 (.tuple [])
def inputV (T:List (List Nat))(m:Nat):Value:=.tuple [.nat m,tableV T]
def pickQuote (i:Nat):Quote:=.known .getInside (2+bits i) 0
def outsideQuote (i:Nat):Quote:=.known .getOutside (2+bits i) 0
def wrongPickQuote (i:Nat):Quote:=.known .getWrongKind (2+bits i) 0
theorem table_get_hit (T:List (List Nat))(i:Nat)(row:List Nat)(h:T[i]?=some row):
 getEvent (tableV T) (.nat i)=(pickQuote i,rowV row):=by simp [tableV,getEvent,pickQuote,List.getElem?_map,h]
theorem table_get_miss (T:List (List Nat))(i:Nat)(h:T[i]?=none):
 getEvent (tableV T) (.nat i)=(outsideQuote i,Value.none):=by simp [tableV,getEvent,outsideQuote,List.getElem?_map,h,Value.h]; congr 1 <;> omega
theorem row_get_hit (r:List Nat)(i x:Nat)(h:r[i]?=some x):
 getEvent (rowV r) (.nat i)=(pickQuote i,.nat x):=by simp [rowV,getEvent,pickQuote,List.getElem?_map,h]
theorem row_get_miss (r:List Nat)(i:Nat)(h:r[i]?=none):
 getEvent (rowV r) (.nat i)=(outsideQuote i,Value.none):=by simp [rowV,getEvent,outsideQuote,List.getElem?_map,h,Value.h]; congr 1 <;> omega
theorem row_len (r:List Nat):
 lengthEvent (rowV r)=(.known .lengthTuple (1+bits r.length) (bits r.length),.nat r.length):=by simp [rowV,lengthEvent]
theorem pick_quote_price (i:Nat):(pickQuote i).price=pickPrice i:=rfl
theorem outside_quote_price (i:Nat):(outsideQuote i).price=pickPrice i:=rfl
theorem wrong_pick_price (i:Nat):(wrongPickQuote i).price=pickPrice i:=rfl
theorem absent_get (i:Nat):getEvent Value.none (.nat i)=(wrongPickQuote i,Value.none):=by
 simp [getEvent,wrongPickQuote,Value.none,Value.h,Nat.add_comm,Nat.add_left_comm,Nat.add_assoc]
end LoomE4.RefuteCap
