import Shelf4.Squares.Program
import Shelf4.Cap.Body
import Shelf4.Squares.Cap.Tariff
namespace LoomE4.SquaresCap
set_option linter.unusedSimpArgs false
open ExactBody Caps Squares
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000
abbrev Term25 := Nat×Nat×List Nat
abbrev Poly25 := List Term25
abbrev Weight25 := Nat×Nat×Poly25
def expV (e:List Nat):Value:=.tuple (e.map Value.nat)
def termV (u:Term25):Value:=.tuple [.nat u.1,.nat u.2.1,expV u.2.2]
def polyV (P:Poly25):Value:=.tuple (P.map termV)
def weightV (w:Weight25):Value:=.tuple [.nat w.1,.nat w.2.1,polyV w.2.2]
def weightsV (W:List Weight25):Value:=.tuple (W.map weightV)
def inputV (h sig:Nat)(P:Poly25)(W:List Weight25):Value:=.tuple [.nat h,.nat sig,polyV P,weightsV W]
def coeffSum (P:Poly25):Nat:=(P.map fun u=>u.1+u.2.1).sum
def expSum (P:Poly25):Nat:=(P.map fun u=>u.2.2.length).sum
def weightMass (W:List Weight25):Nat:=(W.map fun w=>(w.1+w.2.1)*(coeffSum w.2.2)^2).sum
def termCount (W:List Weight25):Nat:=(W.map fun w=>w.2.2.length).sum
def weightExpSum (W:List Weight25):Nat:=(W.map fun w=>expSum w.2.2).sum
def envPlace (e:List Nat)(j b t n:Nat):List Value:=[expV e,.nat j,.nat b,.nat t,.nat n]
def envPoly (P:Poly25)(i b t sig A B C:Nat):List Value:=[polyV P,.nat i,.nat b,.nat t,.nat sig,.nat A,.nat B,.nat C]
def envSquares (W:List Weight25)(i h t sig A B C:Nat):List Value:=[weightsV W,.nat i,.nat h,.nat t,.nat sig,.nat A,.nat B,.nat C]
def tripleV (A B C:Nat):Value:=.tuple [.nat A,.nat B,.nat C]
def pickQ (i:Nat):Quote:=.known .getInside (2+bits i) 0
theorem exp_get (e:List Nat)(i x:Nat)(he:e[i]?=some x):
 getEvent (expV e) (.nat i)=(pickQ i,.nat x):=by simp [expV,getEvent,pickQ,List.getElem?_map,he]
theorem poly_get (P:Poly25)(i:Nat)(u:Term25)(hu:P[i]?=some u):
 getEvent (polyV P) (.nat i)=(pickQ i,termV u):=by simp [polyV,getEvent,pickQ,List.getElem?_map,hu]
theorem weight_get (W:List Weight25)(i:Nat)(w:Weight25)(hw:W[i]?=some w):
 getEvent (weightsV W) (.nat i)=(pickQ i,weightV w):=by simp [weightsV,getEvent,pickQ,List.getElem?_map,hw]
theorem triple_get0 (a b c:Nat):getEvent (tripleV a b c) (.nat 0)=(pickQ 0,.nat a):=rfl
theorem triple_get1 (a b c:Nat):getEvent (tripleV a b c) (.nat 1)=(pickQ 1,.nat b):=rfl
theorem triple_get2 (a b c:Nat):getEvent (tripleV a b c) (.nat 2)=(pickQ 2,.nat c):=rfl

theorem coeff_take_step (P:Poly25)(i:Nat)(hi:i<P.length):
 coeffSum (P.take (i+1))=coeffSum (P.take i)+P[i].1+P[i].2.1:=by
 have ht:P.take (i+1)=P.take i++[P[i]]:=by
   rw [List.take_add_one,List.getElem?_eq_getElem hi];rfl
 unfold coeffSum
 rw [ht]
 simp only [List.map_append,List.map_cons,List.map_nil,List.sum_append,List.sum_cons,List.sum_nil,Nat.add_zero,Nat.add_assoc]
theorem exp_take_step (P:Poly25)(i:Nat)(hi:i<P.length):
 expSum (P.take (i+1))=expSum (P.take i)+P[i].2.2.length:=by
 have ht:P.take (i+1)=P.take i++[P[i]]:=by
   rw [List.take_add_one,List.getElem?_eq_getElem hi];rfl
 unfold expSum
 rw [ht]
 simp only [List.map_append,List.map_cons,List.map_nil,List.sum_append,List.sum_cons,List.sum_nil,Nat.add_zero,Nat.add_assoc]
theorem weight_take_step (W:List Weight25)(i:Nat)(hi:i<W.length):
 weightMass (W.take (i+1))=weightMass (W.take i)+(W[i].1+W[i].2.1)*(coeffSum W[i].2.2)^2:=by
 have ht:W.take (i+1)=W.take i++[W[i]]:=by rw [List.take_add_one,List.getElem?_eq_getElem hi];rfl
 unfold weightMass
 rw [ht]
 simp only [List.map_append,List.map_cons,List.map_nil,List.sum_append,List.sum_cons,List.sum_nil,Nat.add_zero,Nat.add_assoc]
theorem term_take_step (W:List Weight25)(i:Nat)(hi:i<W.length):
 termCount (W.take (i+1))=termCount (W.take i)+W[i].2.2.length:=by
 have ht:W.take (i+1)=W.take i++[W[i]]:=by rw [List.take_add_one,List.getElem?_eq_getElem hi];rfl
 unfold termCount
 rw [ht]
 simp only [List.map_append,List.map_cons,List.map_nil,List.sum_append,List.sum_cons,List.sum_nil,Nat.add_zero,Nat.add_assoc]
theorem weightExp_take_step (W:List Weight25)(i:Nat)(hi:i<W.length):
 weightExpSum (W.take (i+1))=weightExpSum (W.take i)+expSum W[i].2.2:=by
 have ht:W.take (i+1)=W.take i++[W[i]]:=by rw [List.take_add_one,List.getElem?_eq_getElem hi];rfl
 unfold weightExpSum
 rw [ht]
 simp only [List.map_append,List.map_cons,List.map_nil,List.sum_append,List.sum_cons,List.sum_nil,Nat.add_zero,Nat.add_assoc]
end LoomE4.SquaresCap
