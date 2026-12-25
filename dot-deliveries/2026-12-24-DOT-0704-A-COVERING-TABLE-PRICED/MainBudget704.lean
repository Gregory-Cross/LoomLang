import Units697
namespace Cover697
open LoomE4 Cover693
set_option maxRecDepth 10000
set_option maxHeartbeats 3000000

theorem inp_budget {H i j a b M:Nat}{env:List Value}{s:String}{rs:List CoverFib690.Row}{v:Value}
 (hj:bits j≤H)(he:env[i]?=some (input a b M rs))
 (hv:[Value.nat a,.nat b,.nat M,rowsV rs][j]?=some v):
 BC H 3 env (inp s i j) v:=
 @bGet H 1 1 env (at_ "main" (s++"get")) (loc "main" (s++"input") i)
  (nat "main" (s++"index") j) [.nat a,.nat b,.nat M,rowsV rs] j v
  (@bLoc H env (at_ "main" (s++"input")) i (input a b M rs) he)
  (@bLit H env (at_ "main" (s++"index")) (.nat j)) hj hv

def mEnv (a b M:Nat)(rs:List CoverFib690.Row):List Value:=[input a b M rs]
def mTest:=prim "main" "cmpM" .compare (inp "M0" 0 2) (nat "main" "zero" 0)
def mAllArgs:List Expr:=[inp "a" 1 0,inp "b" 1 1,inp "M1" 1 2,inp "rows" 1 3,len "main" "len" (inp "rows2" 1 3)]
def mCovArgs:List Expr:=[inp "rows3" 2 3,len "main" "len1" (inp "rows4" 2 3),inp "M2" 2 2]
def mAllCall:=call "main" "allCall" 2 mAllArgs
def mCovCall:=call "main" "coverCall" 4 mCovArgs
def mBranch:=gate "main" "all" truth 1 mAllCall mCovCall (litN "main" "noAll")

theorem m_test (H a b M:Nat)(rs:List CoverFib690.Row)(hH:3≤H)(hM:bits M≤H):
 BC H 5 (mEnv a b M rs) mTest (orderOf M 0):=by
 let env:=mEnv a b M rs
 have h1:1≤H:=by omega
 have h2:bits 2≤H:=by change 2≤H;omega
 have hl:= @inp_budget H 0 2 a b M env "M0" rs (.nat M) h2 rfl rfl
 exact @bCmp H 3 1 env (at_ "main" "cmpM") (inp "M0" 0 2) (nat "main" "zero" 0) M 0 hl
   (@bLit H env (at_ "main" "zero") (.nat 0)) hM h1

theorem m_all_args (H a b M:Nat)(rs:List CoverFib690.Row)(hH:3≤H)(hL:bits rs.length≤H):
 BA H 16 (.empty::mEnv a b M rs) mAllArgs [.nat a,.nat b,.nat M,rowsV rs,.nat rs.length]:=by
 let env:=.empty::mEnv a b M rs
 have h1:1≤H:=by omega
 have h2:bits 2≤H:=by change 2≤H;omega
 have h3:bits 3≤H:=by change 2≤H;omega
 have ha:= @inp_budget H 1 0 a b M env "a" rs (.nat a) h1 rfl rfl
 have hb:= @inp_budget H 1 1 a b M env "b" rs (.nat b) h1 rfl rfl
 have hm:= @inp_budget H 1 2 a b M env "M1" rs (.nat M) h2 rfl rfl
 have hr:= @inp_budget H 1 3 a b M env "rows" rs (rowsV rs) h3 rfl rfl
 have hr2:= @inp_budget H 1 3 a b M env "rows2" rs (rowsV rs) h3 rfl rfl
 have hw:bits (rs.map rowV).length≤H:=by simpa only [List.length_map] using hL
 have hl:= @bLen H 3 env (at_ "main" "len") (inp "rows2" 1 3) (rs.map rowV) hr2 hw
 rw [List.length_map] at hl
 exact bCons ha (bCons hb (bCons hm (bCons hr (bCons hl (@bNil H env)))))

theorem m_cov_args (H a b M:Nat)(rs:List CoverFib690.Row)(hH:3≤H)(hL:bits rs.length≤H):
 BA H 10 (.empty::.empty::mEnv a b M rs) mCovArgs [rowsV rs,.nat rs.length,.nat M]:=by
 let env:=.empty::.empty::mEnv a b M rs
 have h2:bits 2≤H:=by change 2≤H;omega
 have h3:bits 3≤H:=by change 2≤H;omega
 have hr:= @inp_budget H 2 3 a b M env "rows3" rs (rowsV rs) h3 rfl rfl
 have hr2:= @inp_budget H 2 3 a b M env "rows4" rs (rowsV rs) h3 rfl rfl
 have hw:bits (rs.map rowV).length≤H:=by simpa only [List.length_map] using hL
 have hl:= @bLen H 3 env (at_ "main" "len1") (inp "rows4" 2 3) (rs.map rowV) hr2 hw
 rw [List.length_map] at hl
 have hm:= @inp_budget H 2 2 a b M env "M2" rs (.nat M) h2 rfl rfl
 exact bCons hr (bCons hl (bCons hm (@bNil H env)))

theorem main_budget_of (H K a b M:Nat)(rs:List CoverFib690.Row)
 (hH:3≤H)(hL:bits rs.length≤H)(hM:bits M≤H)
 (hall:BCall H (allCount K rs.length) 2 [.nat a,.nat b,.nat M,rowsV rs,.nat rs.length] (boolV (scanRows a b M rs rs.length)))
 (hcov:BCall H (coverCount rs.length M) 4 [rowsV rs,.nat rs.length,.nat M] (boolV (cover rs rs.length M))):
 BC H (mainCount K rs.length M) [input a b M rs] mainBody (boolV (generalCheck a b M rs)):=by
 let env:=mEnv a b M rs
 have ht:=m_test H a b M rs hH hM
 by_cases hpos:0<M
 · have hv:orderOf M 0=.case order 2 .empty:=by simp [orderOf,Nat.not_lt_zero,show M≠0 by omega]
   rw [hv] at ht
   have ha:=m_all_args H a b M rs hH hL
   have hc:= @bCall H 16 (allCount K rs.length) (.empty::env) (at_ "main" "allCall") 2 mAllArgs _ _ ha hall
   by_cases h:scanRows a b M rs rs.length=true
   · have he:boolV (scanRows a b M rs rs.length)=yes:=by simp [boolV,h]
     rw [he] at hc
     have hra:=m_cov_args H a b M rs hH hL
     have hr:= @bCall H 10 (coverCount rs.length M) (.empty::.empty::env) (at_ "main" "coverCall") 4 mCovArgs _ _ hra hcov
     have hg:= @bGateYes H (17+allCount K rs.length) (11+coverCount rs.length M) (.empty::env) "main" "all" truth 1 mAllCall mCovCall (litN "main" "noAll") .empty _ hc hr
     have hb:= @bGateYes H 5 (17+allCount K rs.length+(11+coverCount rs.length M)) env "main" "Mpos" order 2 mTest mBranch (litN "main" "noM") .empty _ ht hg
     have hcnt:5+(17+allCount K rs.length+(11+coverCount rs.length M))≤mainCount K rs.length M:=by unfold mainCount;omega
     have e:generalCheck a b M rs=cover rs rs.length M:=by simp [generalCheck,hpos,h]
     rw [e];exact bc_mono hcnt hb
   · have hf:scanRows a b M rs rs.length=false:=Bool.eq_false_iff.mpr h
     have he:boolV (scanRows a b M rs rs.length)=no:=by simp [boolV,hf]
     rw [he] at hc
     have hg:= @bGateNo H (17+allCount K rs.length) 1 (.empty::env) "main" "all" truth 1 0 mAllCall mCovCall (litN "main" "noAll") .empty no (by decide) hc (@bLit H (.empty::env) (at_ "main" "noAll") no)
     have hb:= @bGateYes H 5 (17+allCount K rs.length+1) env "main" "Mpos" order 2 mTest mBranch (litN "main" "noM") .empty no ht hg
     have hcnt:5+(17+allCount K rs.length+1)≤mainCount K rs.length M:=by unfold mainCount;omega
     have e:boolV (generalCheck a b M rs)=no:=by simp [generalCheck,hpos,hf,boolV]
     rw [e];exact bc_mono hcnt hb
 · have hz:M=0:=by omega
   subst M
   have hc:BC H 5 env mTest (.case order 1 .empty):=ht
   have hb:= @bGateNo H 5 1 env "main" "Mpos" order 2 1 mTest mBranch (litN "main" "noM") .empty no (by decide) hc (@bLit H env (at_ "main" "noM") no)
   have hcnt:6≤mainCount K rs.length 0:=by unfold mainCount;omega
   have e:boolV (generalCheck a b 0 rs)=no:=by simp [generalCheck,boolV]
   rw [e];exact bc_mono hcnt hb
#print axioms main_budget_of
end Cover697
