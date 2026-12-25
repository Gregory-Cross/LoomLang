import Units697
namespace Cover697
open LoomE4 Cover693
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

theorem mod_budget (B p k x y :Nat)(hB:1≤B)(hp:0<p)(hpb:bits p≤B)(hkb:bits k≤B)(hx:bits x≤B)(hy:bits y≤B):
 BCall (B+2) (modCount k) 0 [.nat p,.nat k,.nat x,.nat y] (.nat (modRec p k x y)):=by
 let H:=B+2
 have h1:1≤H:=by omega
 have hzero:bits 0≤H:=by change 1≤H;exact h1
 have hone:bits 1≤H:=by change 1≤H;exact h1
 induction k generalizing x y with
 | zero=>
   let env:List Value:=[.nat p,.nat 0,.nat x,.nat y]
   have hcmp:BC H 3 env (prim "modRec" "cmp" .compare (loc "modRec" "k" 1) (nat "modRec" "zero" 0)) (orderOf 0 0):=
     bCmp (bLoc rfl) bLit hzero hzero
   have hrem:BC H 5 (.empty::env) (rem "modRec" "end" (loc "modRec" "x0" 3) (loc "modRec" "p0" 1)) (.nat (x%p)):=
     bRem (bLoc rfl) (bLoc rfl) (by omega) (by omega) h1
   have hg:BC H 8 env modBody (.nat (x%p)):=by
     apply bGateYes (j:=1) (c:=order) (w:=.empty) (n:=3) (m:=5)
     · exact hcmp
     · exact hrem
   exact body_call (bc_mono (show 8≤modCount 0 by decide) hg) rfl rfl
 | succ k ih=>
   let env:List Value:=[.nat p,.nat (k+1),.nat x,.nat y]
   have hmod:bits ((x+y)%p)≤B:=Nat.le_trans (bits_mono (Nat.le_of_lt (Nat.mod_lt _ hp))) hpb
   have hkb':bits k≤B:=Nat.le_trans (bits_mono (Nat.le_succ k)) hkb
   have hr:=ih y ((x+y)%p) hkb' hy hmod
   have hcmp:BC H 3 env (prim "modRec" "cmp" .compare (loc "modRec" "k" 1) (nat "modRec" "zero" 0)) (orderOf (k+1) 0):=
     bCmp (bLoc rfl) bLit (by omega) hzero
   have hdec:BC H 3 env (minusOne "modRec" "dec" (loc "modRec" "k1" 1)) (.nat k):=by
     have h:=bSub (s:=at_ "modRec" "decsub") (l:=loc "modRec" "k1" 1) (r:=nat "modRec" "decone" 1)
       (env:=env) (bLoc (by rfl)) bLit (by omega:bits (k+1)≤H) hone
     simpa [minusOne,prim,nat,loc] using h
   have hadd:BC H 3 env (prim "modRec" "sum" .add (loc "modRec" "x1" 2) (loc "modRec" "y2" 3)) (.nat (x+y)):=
     bAdd (bLoc rfl) (bLoc rfl) (by omega) (by omega)
   have hs:bits (x+y)≤H:=by have hh:=bitsSum hx hy;omega
   have hrem:BC H 7 env (rem "modRec" "next" (prim "modRec" "sum" .add (loc "modRec" "x1" 2) (loc "modRec" "y2" 3)) (loc "modRec" "p2" 0)) (.nat ((x+y)%p)):=
     bRem hadd (bLoc rfl) hs (by omega) h1
   have ha:BA H 12 env [loc "modRec" "p1" 0,minusOne "modRec" "dec" (loc "modRec" "k1" 1),loc "modRec" "y1" 3,
         rem "modRec" "next" (prim "modRec" "sum" .add (loc "modRec" "x1" 2) (loc "modRec" "y2" 3)) (loc "modRec" "p2" 0)]
       [.nat p,.nat k,.nat y,.nat ((x+y)%p)]:=
     bCons (bLoc rfl) (bCons hdec (bCons (bLoc rfl) (bCons hrem bNil)))
   have hcall:=bCall (s:=at_ "modRec" "again") ha hr
   have hg:BC H (3+(12+1+modCount k)) env modBody (.nat (modRec p k y ((x+y)%p))):=by
     apply bGateNo (j:=1) (j':=2) (c:=order) (w:=.empty) (n:=3) (m:=12+1+modCount k)
     · decide
     · exact hcmp
     · exact hcall
   have hbound:3+(12+1+modCount k)≤modCount (k+1):=by simp [modCount];omega
   exact body_call (bc_mono hbound hg) rfl rfl

#print axioms mod_budget
end Cover697
