import Negative650
import Arrays650
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxHeartbeats 50000000
set_option maxRecDepth 50000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
def finSiteP (s:String):Site:=⟨"finite",s⟩
def fsSeqP (xs:List String)(i:Nat):Site:=finSiteP (xs[i]?.getD "")
theorem boolToNeg {v:Value}(h:boolOut v):NegFlag v:=by rcases h with h|h;exact Or.inr (Or.inr h);exact Or.inl h

theorem finGuardKnown {env:List Value}{site noSite:Site}{e f:Expr}{p q:Pair}
 (h:BExpr program env e yes p)(k:∃ v,BExpr program (.empty::env) f v q):
 ∃ v,BExpr program env (.caseOf site e truth [(0,.lit noSite no),(1,f)] none) v (p+q):=by
 obtain ⟨v,hv⟩:=k
 exact ⟨v,BExpr.caseOf h rfl hv⟩

def subGetExpr (p:Nat→Site)(a b:Nat):Expr:=.get (p 0) (.loc (p 1) a) (.prim (p 2) .sub (.loc (p 3) b) (.lit (p 4) (.nat 1)))
def subGetBill (B:Nat):Pair:=bill B 3 0 0 1 1 0 0 0
theorem finSubGet {B i a b:Nat}{env:List Value}{p:Nat→Site}{v w:Value}
 (ha:env[a]?=some v)(hb:env[b]?=some (.nat i))(hi:bits i≤B)(h1:1≤B)
 (hg:getEvent v (.nat (i-1))=(.known .getInside (2+bits (i-1)) 0,w)):
 BExpr program env (subGetExpr p a b) w (subGetBill B):=by
 have hsub:BExpr program env (.prim (p 2) .sub (.loc (p 3) b) (.lit (p 4) (.nat 1))) (.nat (i-1)) (U+U+S B):=
   BExpr.prim (s:=p 2) (op:=.sub) (neg_loc hb) neg_lit (sub_bound hi h1)
 have hh:=BExpr.get (s:=p 0) (neg_loc (s:=p 1) ha) hsub (show (getEvent v (.nat (i-1))).1.price≤J B from by rw [hg];exact get_inside_bound (hsmall (Nat.sub_le _ _) hi))
 rw [hg] at hh
 exact hh.weaken (by simp [subGetBill,bill,U,Q,A,S,J,L,T3,F,scale,Pair.le_def] <;> omega)

def finMaskCheckBill (B:Nat):Pair:=subGetBill B+U+U+scalarBill B
theorem finMaskCheck {B i x a b:Nat}{env:List Value}{p:Nat→Site}{xs:List Nat}
 (ha:env[a]?=some (nv xs))(hb:env[b]?=some (.nat i))(hi:bits i≤B)(h1:1≤B)
 (hg:getEvent (nv xs) (.nat (i-1))=(.known .getInside (2+bits (i-1)) 0,.nat x))(hx:bits x≤B):
 BExpr program env (.call (p 0) 8 [subGetExpr (fun j=>p (j+1)) a b,.lit (p 6) (.nat 1)]) (flag (decide (x=1))) (finMaskCheckBill B):=by
 have h:=finSubGet (p:=fun j=>p (j+1)) ha hb hi h1 hg
 exact (twoCall h (neg_lit (v:=.nat 1)) (eq_call hx h1)).weaken (by simp [finMaskCheckBill,U,Pair.le_def] <;> omega)

def finPotCheckBill (B:Nat):Pair:=subGetBill B+U+J B+U+U+scalarBill B
theorem finPotCheck {B i x a b j:Nat}{env:List Value}{p:Nat→Site}{ps:List (Nat×Nat)}{tp:Nat×Nat}
 (ha:env[a]?=some (pvs ps))(hb:env[b]?=some (.nat i))(hi:bits i≤B)(h1:1≤B)(hj:bits j≤B)
 (hg:getEvent (pvs ps) (.nat (i-1))=(.known .getInside (2+bits (i-1)) 0,pv tp))
 (hjv:getEvent (pv tp) (.nat j)=(.known .getInside (2+bits j) 0,.nat x))(hx:bits x≤B):
 BExpr program env (.call (p 0) 8 [.get (p 1) (subGetExpr (fun k=>p (k+2)) a b) (.lit (p 7) (.nat j)),.lit (p 8) (.nat 0)]) (flag (decide (x=0))) (finPotCheckBill B):=by
 have h:=finSubGet (p:=fun k=>p (k+2)) ha hb hi h1 hg
 have hh:=BExpr.get (s:=p 1) h (neg_lit (s:=p 7) (v:=.nat j)) (show (getEvent (pv tp) (.nat j)).1.price≤J B from by rw [hjv];exact get_inside_bound hj)
 rw [hjv] at hh
 exact (twoCall hh (neg_lit (v:=.nat 0)) (eq_call hx h1)).weaken (by simp [finPotCheckBill,U,Pair.le_def] <;> omega)

def localCallBill (b:Pair):Pair:=U+(U+⟨0,0⟩)+U+b
 theorem finLocalCall {env:List Value}{s a b:Site}{i j f:Nat}{x y v:Value}{p:Pair}
 (hi:env[i]?=some x)(hj:env[j]?=some y)(h:BCall program f [x,y] v p):
 BExpr program env (.call s f [.loc a i,.loc b j]) v (localCallBill p):=
 twoCall (neg_loc hi) (neg_loc hj) h

#print axioms finGuardKnown
#print axioms finSubGet
#print axioms finMaskCheck
#print axioms finPotCheck
#print axioms finLocalCall
end LoomE3.Walk650
