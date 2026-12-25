import Units697
namespace Cover697
open LoomE4 Cover693
set_option maxRecDepth 100000
set_option maxHeartbeats 1000000

def modEnv (p k x y:Nat):List Value:=[.nat p,.nat k,.nat x,.nat y]

theorem mod_base_body (H p x y:Nat)(h1:1≤H)(hp:bits p≤H)(hx:bits x≤H):
 BC H 8 (modEnv p 0 x y) modBody (.nat (x%p)):=by
 let env:=modEnv p 0 x y
 let l:=loc "modRec" "k" 1
 let r:=nat "modRec" "zero" 0
 have hz:bits 0≤H:=h1
 have hl:BC H 1 env l (.nat 0):=@bLoc H env (at_ "modRec" "k") 1 (.nat 0) rfl
 have hr:BC H 1 env r (.nat 0):=@bLit H env (at_ "modRec" "zero") (.nat 0)
 have hcmp:BC H 3 env (prim "modRec" "cmp" .compare l r) (orderOf 0 0):=
   @bCmp H 1 1 env (at_ "modRec" "cmp") l r 0 0 hl hr hz hz
 have hx0:BC H 1 (.empty::env) (loc "modRec" "x0" 3) (.nat x):=
   @bLoc H (.empty::env) (at_ "modRec" "x0") 3 (.nat x) rfl
 have hp0:BC H 1 (.empty::env) (loc "modRec" "p0" 1) (.nat p):=
   @bLoc H (.empty::env) (at_ "modRec" "p0") 1 (.nat p) rfl
 have hm:BC H 5 (.empty::env) (rem "modRec" "end" (loc "modRec" "x0" 3) (loc "modRec" "p0" 1)) (.nat (x%p)):=
   @bRem H 1 1 (.empty::env) "modRec" "end" (loc "modRec" "x0" 3) (loc "modRec" "p0" 1) x p hx0 hp0 hx hp h1
 unfold modBody
 exact @bGateYes H 3 5 env "modRec" "base" order 1 (prim "modRec" "cmp" .compare l r) _ _ .empty (.nat (x%p)) hcmp hm

theorem mod_step_args (H p k x y:Nat)(h1:1≤H)(hp:bits p≤H)(hk:bits (k+1)≤H)(hx:bits x≤H)(hy:bits y≤H)(hs:bits (x+y)≤H):
 BA H 12 (modEnv p (k+1) x y)
 [loc "modRec" "p1" 0,minusOne "modRec" "dec" (loc "modRec" "k1" 1),loc "modRec" "y1" 3,
      rem "modRec" "next" (prim "modRec" "sum" .add (loc "modRec" "x1" 2) (loc "modRec" "y2" 3)) (loc "modRec" "p2" 0)]
 [.nat p,.nat k,.nat y,.nat ((x+y)%p)]:=by
 let env:=modEnv p (k+1) x y
 have hOne:bits 1≤H:=h1
 have hP:BC H 1 env (loc "modRec" "p1" 0) (.nat p):=@bLoc H env (at_ "modRec" "p1") 0 (.nat p) rfl
 have hK:BC H 1 env (loc "modRec" "k1" 1) (.nat (k+1)):=@bLoc H env (at_ "modRec" "k1") 1 (.nat (k+1)) rfl
 have hL:BC H 1 env (nat "modRec" "decone" 1) (.nat 1):=@bLit H env (at_ "modRec" "decone") (.nat 1)
 have hd:BC H 3 env (minusOne "modRec" "dec" (loc "modRec" "k1" 1)) (.nat k):=by
   simpa [minusOne,prim,nat,loc,Nat.add_sub_cancel] using (@bSub H 1 1 env (at_ "modRec" "decsub") (loc "modRec" "k1" 1) (nat "modRec" "decone" 1) (k+1) 1 hK hL hk hOne)
 have hY:BC H 1 env (loc "modRec" "y1" 3) (.nat y):=@bLoc H env (at_ "modRec" "y1") 3 (.nat y) rfl
 have hX:BC H 1 env (loc "modRec" "x1" 2) (.nat x):=@bLoc H env (at_ "modRec" "x1") 2 (.nat x) rfl
 have hY2:BC H 1 env (loc "modRec" "y2" 3) (.nat y):=@bLoc H env (at_ "modRec" "y2") 3 (.nat y) rfl
 have hsum:BC H 3 env (prim "modRec" "sum" .add (loc "modRec" "x1" 2) (loc "modRec" "y2" 3)) (.nat (x+y)):=
    @bAdd H 1 1 env (at_ "modRec" "sum") (loc "modRec" "x1" 2) (loc "modRec" "y2" 3) x y hX hY2 hx hy
 have hp2:BC H 1 env (loc "modRec" "p2" 0) (.nat p):=@bLoc H env (at_ "modRec" "p2") 0 (.nat p) rfl
 have hm:BC H 7 env (rem "modRec" "next" (prim "modRec" "sum" .add (loc "modRec" "x1" 2) (loc "modRec" "y2" 3)) (loc "modRec" "p2" 0)) (.nat ((x+y)%p)):=
   @bRem H 3 1 env "modRec" "next" (prim "modRec" "sum" .add (loc "modRec" "x1" 2) (loc "modRec" "y2" 3)) (loc "modRec" "p2" 0) (x+y) p hsum hp2 hs hp h1
 have hargs:=bCons (H:=H) (n:=7) (m:=0) hm (bNil (H:=H) (env:=env))
 have ha:=bCons (n:=1) (m:=7) hY hargs
 have hb:=bCons (n:=3) (m:=8) hd ha
 exact bCons (n:=1) (m:=11) hP hb

theorem mod_step_body (H p k x y:Nat)(h1:1≤H)(hk:bits (k+1)≤H)(hp:bits p≤H)(hx:bits x≤H)(hy:bits y≤H)(hs:bits (x+y)≤H)
 (hr:BCall H (modCount k) 0 [.nat p,.nat k,.nat y,.nat ((x+y)%p)] (.nat (modRec p k y ((x+y)%p)))):
 BC H (16+modCount k) (modEnv p (k+1) x y) modBody (.nat (modRec p (k+1) x y)):=by
 let env:=modEnv p (k+1) x y
 have hz:bits 0≤H:=h1
 have hK:BC H 1 env (loc "modRec" "k" 1) (.nat (k+1)):=@bLoc H env (at_ "modRec" "k") 1 (.nat (k+1)) rfl
 have hZero:BC H 1 env (nat "modRec" "zero" 0) (.nat 0):=@bLit H env (at_ "modRec" "zero") (.nat 0)
 have hcmp:BC H 3 env (prim "modRec" "cmp" .compare (loc "modRec" "k" 1) (nat "modRec" "zero" 0)) (.case order 2 .empty):=by
   have h:= @bCmp H 1 1 env (at_ "modRec" "cmp") (loc "modRec" "k" 1) (nat "modRec" "zero" 0) (k+1) 0 hK hZero hk hz
   simpa [prim,orderOf,show k+1≠0 by omega] using h
 have hargs:=mod_step_args H p k x y h1 hp hk hx hy hs
 have hcall:=bCall (n:=12) (m:=modCount k) (s:=at_ "modRec" "again") hargs hr
 have hG:BC H (3+(12+1+modCount k)) env modBody (.nat (modRec p k y ((x+y)%p))):=by
   unfold modBody
   exact @bGateNo H 3 (12+1+modCount k) env "modRec" "base" order 1 2 _ _ _ .empty _ (by decide) hcmp hcall
 exact bc_mono (show 3+(12+1+modCount k)≤16+modCount k by omega) hG

theorem mod_budget (B p k x y :Nat)(hB:1≤B)(hp:0<p)(hpb:bits p≤B)(hkb:bits k≤B)(hx:bits x≤B)(hy:bits y≤B):
 BCall (B+2) (modCount k) 0 [.nat p,.nat k,.nat x,.nat y] (.nat (modRec p k x y)):=by
 induction k generalizing x y with
 | zero=>
   have hg:=mod_base_body (B+2) p x y (by omega) (by omega) (by omega)
   exact body_call (bc_mono (show 8≤modCount 0 by decide) hg) rfl rfl
 | succ k ih=>
   have hmod:bits ((x+y)%p)≤B:=Nat.le_trans (Cover693.bits_mono (Nat.le_of_lt (Nat.mod_lt _ hp))) hpb
   have hkb':bits k≤B:=Nat.le_trans (Cover693.bits_mono (Nat.le_succ k)) hkb
   have hr:=ih y ((x+y)%p) hkb' hy hmod
   have hs:bits (x+y)≤B+2:=by have hh:=bitsSum hx hy;omega
   have hg:=mod_step_body (B+2) p k x y (by omega) (by omega) (by omega) (by omega) (by omega) hs hr
   have hn:16+modCount k≤modCount (k+1):=by simp [modCount];omega
   exact body_call (bc_mono hn hg) rfl rfl

#print axioms mod_budget
end Cover697
