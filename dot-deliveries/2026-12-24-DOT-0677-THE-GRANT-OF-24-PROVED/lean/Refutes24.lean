import Signs24
import Room24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
def refutesEnv (A:List (List (Bool×Nat)))(R:List Nat)(y:List (Bool×Nat))(n:Nat)(g:Value)(F:Nat):List Value:=
 [signedRows A,relList R,signedList y,.nat n,.nat A.length,g,.nat F]
def refZeroPrice (p:Pair):Pair:=⟨8,0⟩+(compareQuote 0 0).price+p
def refBasePrice (z u v:Nat)(p ps pd:Pair):Pair:=
 ⟨23,0⟩+(compareQuote z 0).price+scale 2 (pickCost 0)+scale 2 (pickCost 1)+(compareQuote u v).price+p+ps+pd
def refPosPrice (z u v:Nat)(p ps pd pc:Pair):Pair:=
 refBasePrice z u v p ps pd+
 (if u<v then ⟨6,0⟩+pc else if u=v then
    ⟨2,0⟩+(compareQuote z 1).price+(if 1<z then ⟨6,0⟩+pc else ⟨1,0⟩)
  else ⟨1,0⟩)
def RefColumn (A:List (List (Bool×Nat)))(y:List (Bool×Nat))(n H b:Nat)(g:Value)(goal:Bool):Prop:=
 ∃ a d u v ps pd, Call program 7 [g,.nat n] (pairV a d) ps ∧
 Call program 2 [signedRows A,signedList y,.nat n,.nat A.length,.nat a,.nat d] (pairV u v) pd ∧
 bits u≤H ∧ bits v≤H ∧ ps+pd≤columnCap H b A.length goal
def RefCancel (A:List (List (Bool×Nat)))(y:List (Bool×Nat))(n H b:Nat)(g:Value)(goal:Bool):Prop:=
 ∃ flag p,Call program 8 [signedRows A,signedList y,g,.nat A.length,.nat n] (truthV flag) p ∧ p≤cancelCap H b A.length n goal
theorem ref_zero (A:List (List (Bool×Nat)))(R:List Nat)(y:List (Bool×Nat))(n:Nat)(g:Value)(F:Nat)(p:Pair)
 (hs:Call program 6 [relList R,signedList y,.nat A.length,.nat F] (.nat 0) p):
 Call program 9 (refutesEnv A R y n g F) (truthV false) (refZeroPrice p):=by
 let o:=extendO NoCalls 6 [relList R,signedList y,.nat A.length,.nat F] (.nat 0) p
 have ho:=extendO_ok noCalls_ok hs
 refine ⟨refutesDef,refutesBody,rfl,rfl,eval_sound ho _ 100 _ _ _ ?_⟩
 simp [eval,args,refutesBody,refutesEnv,primEvent,analyse,findArm,orderOf,order,truthV,o,extendO_hit,refZeroPrice]
 apply Pair.ext' <;>simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;> omega
theorem ref_pos (A:List (List (Bool×Nat)))(R:List Nat)(y:List (Bool×Nat))(n:Nat)(g:Value)(F z a d u v:Nat)
 (p ps pd pc:Pair)(flag:Bool)(hz:0<z)
 (hs:Call program 6 [relList R,signedList y,.nat A.length,.nat F] (.nat z) p)
 (hstart:Call program 7 [g,.nat n] (pairV a d) ps)
 (hdown:Call program 2 [signedRows A,signedList y,.nat n,.nat A.length,.nat a,.nat d] (pairV u v) pd)
 (hc:Call program 8 [signedRows A,signedList y,g,.nat A.length,.nat n] (truthV flag) pc):
 Call program 9 (refutesEnv A R y n g F) (truthV (if u<v ∨ (u=v ∧ 1<z) then flag else false)) (refPosPrice z u v p ps pd pc):=by
 let o1:=extendO NoCalls 6 [relList R,signedList y,.nat A.length,.nat F] (.nat z) p
 let o2:=extendO o1 7 [g,.nat n] (pairV a d) ps
 let o3:=extendO o2 2 [signedRows A,signedList y,.nat n,.nat A.length,.nat a,.nat d] (pairV u v) pd
 let o:=extendO o3 8 [signedRows A,signedList y,g,.nat A.length,.nat n] (truthV flag) pc
 have ho:=extendO_ok (extendO_ok (extendO_ok (extendO_ok noCalls_ok hs) hstart) hdown) hc
 have hnz:z≠0:=by omega
 refine ⟨refutesDef,refutesBody,rfl,rfl,eval_sound ho _ 120 _ _ _ ?_⟩
 by_cases huv:u<v
 · have hne:u≠v:=by omega
   simp [eval,args,refutesBody,refutesEnv,primEvent,analyse,findArm,orderOf,order,truthV,pairV,getEvent,o,o1,o2,o3,extendO_hit,extendO_miss,refPosPrice,refBasePrice,scale,pickCost,hnz,hz,huv,hne]
   apply Pair.ext' <;>simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;> omega
 · by_cases he:u=v
   · by_cases hz1:1<z
     · have hz2:z≠1:=by omega
       simp [eval,args,refutesBody,refutesEnv,primEvent,analyse,findArm,orderOf,order,truthV,pairV,getEvent,o,o1,o2,o3,extendO_hit,extendO_miss,refPosPrice,refBasePrice,scale,pickCost,hnz,hz,huv,he,hz1,hz2]
       apply Pair.ext' <;>simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;> omega
     · have hz2:z=1:=by omega
       subst z
       simp [eval,args,refutesBody,refutesEnv,primEvent,analyse,findArm,orderOf,order,truthV,pairV,getEvent,o,o1,o2,o3,extendO_hit,extendO_miss,refPosPrice,refBasePrice,scale,pickCost,huv,he]
       apply Pair.ext' <;>simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;> omega
   · simp [eval,args,refutesBody,refutesEnv,primEvent,analyse,findArm,orderOf,order,truthV,pairV,getEvent,o,o1,o2,o3,extendO_hit,extendO_miss,refPosPrice,refBasePrice,scale,pickCost,hnz,hz,huv,he]
     apply Pair.ext' <;>simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.price,Quote.known] <;> omega
#print axioms ref_zero
#print axioms ref_pos
end LoomE4.Inequalities
