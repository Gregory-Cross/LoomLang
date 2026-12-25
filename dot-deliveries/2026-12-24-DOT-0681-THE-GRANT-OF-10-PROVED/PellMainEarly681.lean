import PellHelpers681
import Shelf4.Pell.Main
namespace LoomE4.PellMainEarly681
open PellGrant673 LoomE4.PellBody676 LoomE4.PellShape681 LoomE4.PellRoute681 LoomE4.PellQuote676 LoomE4.PellHelpers681
set_option maxRecDepth 100000
set_option maxHeartbeats 50000000

def lr:=localQuote.price
def li:=literalQuote.price
def ca:=callQuote.price
def done:Pair:=li+(caseQuote Value.empty).price
def reject:Value×Pair:=(.case truth 0 .empty,done)
def pre (p:Pair)(r:Option (Value×Pair)):Option (Value×Pair):=r.map fun (v,q)=>(v,p+q)
def cmpL (x z:Nat):Pair:=lr+li+(compareQuote x z).price
def lenP (xs:List Value):Pair:=lr+(lengthEvent (.tuple xs)).1.price
def getP (xs:List Value)(i:Nat):Pair:=lr+li+(getEvent (.tuple xs) (.nat i)).1.price
def natP (x:Nat):Pair:=lr+ca+isp (.nat x)+li+(compareQuote 1 1).price
def mulP (x y:Nat):Pair:=lr+lr+ca+mp x y
def add1P (x:Nat):Pair:=lr+li+(addQuote x 1).price
def lowP (a0 d:Nat):Pair:=mulP a0 a0+lr+(compareQuote (a0*a0) d).price
def highP (d a0:Nat):Pair:=lr+add1P a0+add1P a0+ca+mp (a0+1) (a0+1)+(compareQuote d ((a0+1)*(a0+1))).price
def inputFields (d x y mode a0:Nat)(per:List Value):List Value:=[.nat d,.nat x,.nat y,.nat mode,.nat a0,.tuple per]
def mainInit (d x y mode a0:Nat)(per:List Value):Pair:=
 lenP (inputFields d x y mode a0 per)+li+(compareQuote 6 6).price+ca+li+li+(compareQuote 1 1).price+
 getP (inputFields d x y mode a0 per) 0+getP (inputFields d x y mode a0 per) 1+getP (inputFields d x y mode a0 per) 2+
 getP (inputFields d x y mode a0 per) 3+getP (inputFields d x y mode a0 per) 4+getP (inputFields d x y mode a0 per) 5+
 natP d+natP x+natP y+natP mode+natP a0+cmpL mode 2

def mainFormula (o:Oracle)(d x y mode a0:Nat)(per:List Value):Option (Value×Pair):=
 pre (mainInit d x y mode a0 per)
 (if mode≤2 then pre (cmpL a0 0) (if 0<a0 then pre (lowP a0 d)
  (if a0*a0<d then pre (highP d a0) (if d<(a0+1)*(a0+1) then
     pre (lenP per+natP per.length+cmpL per.length 0) (if 0<per.length then pre ⟨17,0⟩ (o 4 (LoomE4.ShelfPell.loopArgs d a0 per 0 0 1 a0 0 1 1 0 0 mode x y)) else some reject)
   else some reject) else some reject) else some reject) else some reject)

private theorem zero_add (q:Pair):(⟨0,0⟩:Pair)+q=q:=by apply Pair.ext' <;> simp
private theorem add_zero (q:Pair):q+(⟨0,0⟩:Pair)=q:=by apply Pair.ext' <;> simp

private theorem eqtag1 (k:Nat):close prog 100 (k+1) 7 [.case ⟨"order",3⟩ 1 (.tuple [])]=some (.nat 1,literalQuote.price):=rfl
theorem main_early (k d x y mode a0:Nat)(per:List Value)(hm:2<mode):close prog 100 (k+3) 5 [.tuple (inputFields d x y mode a0 per)]=some (reject.1, mainInit d x y mode a0 per+reject.2):=by
  change eval (close prog 100 (k+2)) [.tuple (inputFields d x y mode a0 per)] 100 PellGenerated.body_main= _
  have hc:¬mode<2:=by omega
  have he:mode≠2:=by omega
  simp [PellGenerated.body_main,eval,args,analyse,findArm,primEvent,orderOf,order,Value.empty,truth,inputFields,mainInit,pre,reject,done,cmpL,lenP,getP,natP,mulP,add1P,lowP,highP,lr,li,ca,isp,mp,zero_add,add_zero,Pair.add_assoc',getEvent,lengthEvent,eqtag1,eqtag_exact,eqflag,ord,isnat_exact_nat,mul_exact,hc,he,Nat.not_lt_zero,LoomE4.ShelfPell.loopArgs]
#print axioms main_early
end LoomE4.PellMainEarly681
