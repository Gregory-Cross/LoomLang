import NegHelpers650
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxRecDepth 50000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false

def fs (x:String):Site:=⟨"finite",x⟩
def fsite (xs:List String)(i:Nat):Site:=fs (xs[i]?.getD "")
def ftEndSites := fsite ["s118","s119","s120","s121","s122","s123","s124","s125","s126","s127","s128","s129","s130","s131"]
def ftSumExpr:Expr:=
 .call (fs "s134") 8 [
  .prim (fs "s135") .add (.get (fs "s136") (.loc (fs "s137") 1) (.lit (fs "s138") (.nat 1))) (.get (fs "s139") (.loc (fs "s140") 2) (.lit (fs "s141") (.nat 1))),
  .prim (fs "s142") .add (.get (fs "s143") (.loc (fs "s144") 1) (.lit (fs "s145") (.nat 2))) (.get (fs "s146") (.loc (fs "s147") 2) (.lit (fs "s148") (.nat 0)))]
def ftInnerExpr:Expr:=
 .caseOf (fs "s133") ftSumExpr truth [(0,.lit (fs "s149") no),(1,.cas (fs "s150") ⟨"shortest",1⟩ 0 (.loc (fs "s151") 3))] none
def finiteTailExpr:Expr:=
 .caseOf (fs "s117") (endTest ftEndSites 0 20) truth [(0,.lit (fs "s132") no),(1,ftInnerExpr)] none
def ftSumBill (B:Nat):Pair:=bill B 9 0 2 0 4 0 0 0+scalarBill B
def finiteTailBill (B:Nat):Pair:=endTestBill B+U+(ftSumBill B+U+(U+F B))

theorem finiteTail_call (B n a b t:Nat)(env:List Value)(rW:Value)(tp:Nat×Nat)
 (hw:WalkOut n a b rW)(h0:env[0]?=some rW)(h1:env[1]?=some (pv tp))(ht:env[20]?=some (.nat t))
 (hn:bits n≤B)(htw:bits t≤B)(hpa:bits (a+tp.2)≤B)(hpb:bits (b+tp.1)≤B)(h6:bits 6≤B):
 ∃ v,BExpr program env finiteTailExpr v (finiteTailBill B):=by
 have hB:1≤B:=Nat.le_trans (by decide :1≤bits 6) h6
 have h0B:bits 0≤B:=hB
 have h1B:bits 1≤B:=hB
 have h2B:bits 2≤B:=Nat.le_trans (bits_mono (by decide :2≤6)) h6
 have hEnd:=endpoint_call B n a b t 0 20 env ftEndSites rW hw h0 ht hn htw h6
 unfold finiteTailExpr finiteTailBill
 apply negGuard hEnd (endFlag hw)
 intro hYes
 rcases hw with hno|⟨z,x,y,hz,hx,hy,hr⟩
 · simp [hno,endTestValue,no,yes,truth,Value.empty,Value.none,option] at hYes
 let e1:List Value:=.empty::env
 let e2:List Value:=.empty::e1
 have xa:bits x≤B:=Nat.le_trans (bits_mono (by omega : x≤a+tp.2)) hpa
 have yb:bits y≤B:=Nat.le_trans (bits_mono (by omega : y≤b+tp.1)) hpb
 have p1:bits tp.1≤B:=Nat.le_trans (bits_mono (by omega : tp.1≤b+tp.1)) hpb
 have p2:bits tp.2≤B:=Nat.le_trans (bits_mono (by omega : tp.2≤a+tp.2)) hpa
 have sumA:bits (x+tp.2)≤B:=Nat.le_trans (bits_mono (by omega : x+tp.2≤a+tp.2)) hpa
 have sumB:bits (y+tp.1)≤B:=Nat.le_trans (bits_mono (by omega : y+tp.1≤b+tp.1)) hpb
 have rWenv:e1[1]?=some (.tuple [.nat z,.nat x,.nat y]):=by simp [e1,h0,hr]
 have pvenv:e1[2]?=some (.tuple [.nat tp.1,.nat tp.2]):=by simp [e1,h1,pv]
 have gx:BExpr program e1 (.get (fs "s136") (.loc (fs "s137") 1) (.lit (fs "s138") (.nat 1))) (.nat x) (U+U+J B):=
   negGetConst rWenv rfl h1B
 have gp2:BExpr program e1 (.get (fs "s139") (.loc (fs "s140") 2) (.lit (fs "s141") (.nat 1))) (.nat tp.2) (U+U+J B):=
   negGetConst pvenv rfl h1B
 have gy:BExpr program e1 (.get (fs "s143") (.loc (fs "s144") 1) (.lit (fs "s145") (.nat 2))) (.nat y) (U+U+J B):=
   negGetConst rWenv rfl h2B
 have gp1:BExpr program e1 (.get (fs "s146") (.loc (fs "s147") 2) (.lit (fs "s148") (.nat 0))) (.nat tp.1) (U+U+J B):=
   negGetConst pvenv rfl h0B
 have addA:BExpr program e1
   (.prim (fs "s135") .add (.get (fs "s136") (.loc (fs "s137") 1) (.lit (fs "s138") (.nat 1))) (.get (fs "s139") (.loc (fs "s140") 2) (.lit (fs "s141") (.nat 1))))
   (.nat (x+tp.2)) ((U+U+J B)+(U+U+J B)+A B):=
   BExpr.prim (s:=fs "s135") (op:=.add) gx gp2 (add_bound xa p2 sumA)
 have addB:BExpr program e1
   (.prim (fs "s142") .add (.get (fs "s143") (.loc (fs "s144") 1) (.lit (fs "s145") (.nat 2))) (.get (fs "s146") (.loc (fs "s147") 2) (.lit (fs "s148") (.nat 0))))
   (.nat (y+tp.1)) ((U+U+J B)+(U+U+J B)+A B):=
   BExpr.prim (s:=fs "s142") (op:=.add) gy gp1 (add_bound yb p1 sumB)
 have hEq:BExpr program e1 ftSumExpr (flag (decide (x+tp.2=y+tp.1))) (ftSumBill B):=by
   unfold ftSumExpr ftSumBill
   have h:=BExpr.call (s:=fs "s134") (BArgs.cons addA (BArgs.cons addB (BArgs.nil _ _))) (leR _) (eq_call sumA sumB)
   exact h.weaken (by simp [bill,U,Q,A,S,J,L,T3,F,scale,Pair.le_def,callQuote,Quote.price,Quote.known] <;> omega)
 unfold ftInnerExpr
 apply negGuard hEq (boolFlag _)
 intro _
 have hLoc:BExpr program e2 (.loc (fs "s151") 3) (pv tp) U:=neg_loc (by simp [e2,e1,h1])
 have hb:(caseQuote (pv tp)).price≤F B:=by simp [pv,caseQuote,Quote.price,Quote.known,Value.h,F,Pair.le_def] <;> omega
 exact ⟨_,BExpr.cas hLoc hb⟩

#print axioms finiteTail_call
end LoomE3.Walk650
