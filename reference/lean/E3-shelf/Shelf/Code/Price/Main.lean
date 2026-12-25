import Shelf.Code.Price.Plain
import Shelf.Code.Price.WordProof
/- The whole body of program 13, with all its endings. -/
set_option linter.all false
namespace LoomE3.CodeAllowance
open Bounds ShelfCode
set_option maxRecDepth 100000
set_option maxHeartbeats 100000000

def mainBill (B m n:Nat):Pair:=
  sumB 104 u+sumB 6 (gB B)+sumB 5 (lB B)+sumB 2 ⟨3,2⟩+
  sumB 16 (eqBill B)+matrixBill B m n+wordProofBill B m n+plainBill B n m

def mainInput (n d:Nat)(G:List (List Nat))(coef wd:List Nat)(W:List (List Nat)):Value:=
  .tuple [.nat n,rowsV G,.nat d,.nat 0,.tuple [rowV coef,rowV wd],rowsV W]

theorem bad_lt_call (B:Nat)(hB:1≤B):
    BCall program 2 [.nat 0,noV] Value.none (eqBill B):=by
  have l:BExpr program [.nat 0,noV] (.loc ⟨"lt","s2"⟩ 0) (.nat 0) u:=loc_bound rfl
  have r:BExpr program [.nat 0,noV] (.loc ⟨"lt","s3"⟩ 1) noV u:=loc_bound rfl
  have hq:(primEvent .compare (.nat 0) noV).1.price≤qB B:=by
    simp [primEvent,noV,wrongQuote,Quote.price,Quote.known,Value.h,qB,Pair.le_def,bits]
    omega
  have h:BExpr program [.nat 0,noV] (.prim ⟨"lt","s1"⟩ .compare (.loc ⟨"lt","s2"⟩ 0) (.loc ⟨"lt","s3"⟩ 1)) Value.none (u+u+qB B):=
    BExpr.prim (s:=⟨"lt","s1"⟩) (op:=.compare) l r hq
  refine ⟨ltDef,ltBody,[.nat 0,noV],rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
  unfold ltBody
  refine BExpr.weaken (BExpr.outside h (by rfl)) ?_
  simp [u,qB,eqBill,cmpBill,Pair.le_def]

def mainOracle (B m n:Nat)(w r:Value):Oracle:=fun f vs=>
  if f=0 then match vs with
  | [.nat a,.nat b]=>some (.case truth (if a=b then 1 else 0) .empty,eqBill B)
  | _=>none
  else if f=1 then match vs with
  | [.nat a,.nat b]=>some (.case truth (if a≤b then 1 else 0) .empty,eqBill B)
  | _=>none
  else if f=2 then match vs with
  | [.nat a,.nat b]=>some (.case truth (if a<b then 1 else 0) .empty,eqBill B)
  | [.nat 0,_]=>some (Value.none,eqBill B)
  | _=>none
  else if f=8 then some (yes,matrixBill B m n)
  else if f=13 then some (w,wordProofBill B m n)
  else if f=19 then some (r,plainBill B n m)
  else none

-- The oracle is not an axiom: every reached invocation is discharged by the source BCall below.
theorem main_call_bound (B m n d:Nat)(G W:List (List Nat))(coef wd:List Nat)
 (hGl:G.length=m)(hG:∀ xs∈G,xs.length=n ∧ ∀ x∈xs,x<2)
 (hc:coef.length=m)(hBits:∀ x∈coef,x<2)(hw:wd.length=n)(hwBits:∀ x∈wd,x<2)
 (hwl:W.length=2^m)(hWrows:∀ xs∈W,xs.length=n ∧ ∀ x∈xs,x<2)
 (hm:bits m≤B)(hn:bits n≤B)(hd:bits d≤B)(hW:bits (2^m)≤B)(h6:bits 6≤B):
 ∃ v,BExpr program [mainInput n d G coef wd W] checkBody v (mainBill B m n):=by
 have hB:1≤B:=by
   have h:bits 6=3:=by decide
   omega
 have hB2:2≤B:=by
   have h:bits 6=3:=by decide
   omega
 have h0:bits 0≤B:=hB
 have h1:bits 1≤B:=hB
 have h3:bits 3≤B:=hB2
 have h2:bits 2≤B:=Nat.le_trans (bits_mono (by decide : 2≤6)) h6
 have h4:bits 4≤B:=Nat.le_trans (bits_mono (by decide : 4≤6)) h6
 have h5:bits 5≤B:=Nat.le_trans (bits_mono (by decide : 5≤6)) h6
 have matH:=matrix_call G hGl hG hm hn hB
 obtain ⟨w,hword,wordH⟩:=wordProof_call G coef wd hGl hG hc hBits hw hwBits hm hn hB2
 obtain ⟨r,hr,plainH⟩:=plain_call B n d m W G
   (fun x hx=>⟨(hWrows x hx).1,fun b hb=>by have h:=(hWrows x hx).2 b hb;omega⟩)
   (fun x hx=>⟨(hG x hx).1,fun b hb=>by have h:=(hG x hx).2 b hb;omega⟩)
   hwl hGl hW hm hn hd hB
 have ee66:=eq_call h6 h6
 have le0n:=le_call h0 hn
 have le0m:=le_call h0 hm
 have le0d:=le_call h0 hd
 have le03:=le_call h0 h3
 have ee03:=eq_call h0 h3
 have lt0d:=lt_call h0 hd
 have ee01:=eq_call h0 h1
 have ee00:=eq_call h0 h0
 have bad:=bad_lt_call B hB
 let o:=mainOracle B m n w r
 by_cases hd0:d=0
 · refine ⟨no,?_⟩
   apply from_eval (t:=tariff B) (o:=o) (fuel:=160)
   · simp [mainInput,checkBody,eval,args,analyse,findArm,order,truth,Value.empty,no,yes,yesV,
       fixed,emit,cons,outArgs,seq,loc_tariff,lit_tariff,call_tariff,get_tariff,len_tariff,
       getEvent,lengthEvent,rowsV,rowV,cRowsV,hGl,app,nil,o,mainOracle,hd0] <;> rfl
   · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
     repeat' first | exact leR _ | (simpa [rowsV,truth,Value.empty,yesV,no,yes,hd0] using matH) | (simpa [truth,Value.empty,hd0] using ee66) | (simpa [truth,Value.empty,hd0] using le0n) | (simpa [truth,Value.empty,hd0] using le0m) | (simpa [truth,Value.empty,hd0] using le0d) | (simpa [truth,Value.empty,hd0] using le03) | (simpa [truth,Value.empty,hd0] using ee03) | (simpa [truth,Value.empty,hd0] using lt0d) | exact True.intro | apply And.intro
     all_goals first | trivial | (simp [Quote.price,Quote.known,gB,lB,Pair.le_def] <;> omega) | (trace_state; omega)
   · rfl
   · simp [seq,emit,cons,outArgs,fixed,app,nil,mainBill,sumB,u,Pair.le_def] <;> omega
 · have hdp:0<d:=by omega
   rcases hword with hno|⟨z,hz,hzv⟩
   · subst w
     refine ⟨Value.none,?_⟩
     apply from_eval (t:=tariff B) (o:=o) (fuel:=160)
     · simp [mainInput,checkBody,eval,args,analyse,findArm,order,truth,Value.empty,Value.none,option,no,noV,yes,yesV,
         fixed,emit,cons,outArgs,seq,loc_tariff,lit_tariff,call_tariff,get_tariff,len_tariff,
         getEvent,lengthEvent,rowsV,rowV,cRowsV,hGl,app,nil,o,mainOracle,hdp] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | (simpa [rowsV,truth,Value.empty,yesV,no,yes] using matH) | (simpa [truth,Value.empty] using ee66) | (simpa [truth,Value.empty] using le0n) | (simpa [truth,Value.empty] using le0m) | (simpa [truth,Value.empty] using le0d) | (simpa [truth,Value.empty] using le03) | (simpa [truth,Value.empty] using ee03) | (simpa [truth,Value.empty,hdp] using lt0d) | (simpa [truth,Value.empty,noV,cRowsV,rowsV,Value.none,option] using wordH) | (simpa [truth,Value.empty,noV,Value.none,option] using bad) | exact True.intro | apply And.intro
       all_goals first | trivial | (simp [Quote.price,Quote.known,gB,lB,Pair.le_def] <;> omega) | (trace_state; omega)
     · rfl
     · simp [seq,emit,cons,outArgs,fixed,app,nil,mainBill,sumB,u,Pair.le_def] <;> omega
   · subst w
     have hzB:bits z≤B:=Nat.le_trans (bits_mono hz) hn
     have lt0z:=lt_call h0 hzB
     have eezd:=eq_call hzB hd
     by_cases hz0:z=0
     · rw [hz0] at wordH
       refine ⟨no,?_⟩
       apply from_eval (t:=tariff B) (o:=o) (fuel:=160)
       · simp [mainInput,checkBody,eval,args,analyse,findArm,order,truth,Value.empty,no,yes,yesV,
           fixed,emit,cons,outArgs,seq,loc_tariff,lit_tariff,call_tariff,get_tariff,len_tariff,
           getEvent,lengthEvent,rowsV,rowV,cRowsV,hGl,app,nil,o,mainOracle,hdp,hz0] <;> rfl
       · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
         repeat' first | exact leR _ | (simpa [rowsV,truth,Value.empty,yesV,no,yes] using matH) | (simpa [truth,Value.empty] using ee66) | (simpa [truth,Value.empty] using le0n) | (simpa [truth,Value.empty] using le0m) | (simpa [truth,Value.empty] using le0d) | (simpa [truth,Value.empty] using le03) | (simpa [truth,Value.empty] using ee03) | (simpa [truth,Value.empty,hdp] using lt0d) | (simpa [truth,Value.empty,cRowsV,rowsV,rowV,hz0] using wordH) | (simpa [truth,Value.empty,hz0] using lt0z) | exact True.intro | apply And.intro
         all_goals first | trivial | (simp [Quote.price,Quote.known,gB,lB,Pair.le_def] <;> omega) | (trace_state; omega)
       · rfl
       · simp [seq,emit,cons,outArgs,fixed,app,nil,mainBill,sumB,u,Pair.le_def] <;> omega
     · have hzp:0<z:=by omega
       by_cases hzd:z=d
       · rw [hzd] at wordH
         refine ⟨r,?_⟩
         apply from_eval (t:=tariff B) (o:=o) (fuel:=160)
         · simp [mainInput,checkBody,eval,args,analyse,findArm,order,truth,Value.empty,no,yes,yesV,
             fixed,emit,cons,outArgs,seq,loc_tariff,lit_tariff,call_tariff,get_tariff,len_tariff,
             getEvent,lengthEvent,rowsV,rowV,cRowsV,hGl,app,nil,o,mainOracle,hdp,hzp,hzd] <;> rfl
         · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
           repeat' first | exact leR _ | (simpa [rowsV,truth,Value.empty,yesV,no,yes] using matH) | (simpa [truth,Value.empty] using ee66) | (simpa [truth,Value.empty] using le0n) | (simpa [truth,Value.empty] using le0m) | (simpa [truth,Value.empty] using le0d) | (simpa [truth,Value.empty] using le03) | (simpa [truth,Value.empty] using ee03) | (simpa [truth,Value.empty,hdp] using lt0d) | (simpa [truth,Value.empty,cRowsV,rowsV,rowV,hzd] using wordH) | (simpa [truth,Value.empty,hzp,hzd] using lt0z) | (simpa [truth,Value.empty] using ee01) | (simpa [truth,Value.empty,hzd] using eezd) | (simpa [truth,Value.empty] using ee00) | (simpa [rowsV,truth,Value.empty,hzd] using plainH) | exact True.intro | apply And.intro
           all_goals first | trivial | (simp [Quote.price,Quote.known,gB,lB,Pair.le_def] <;> omega) | (trace_state; omega)
         · rfl
         · simp [seq,emit,cons,outArgs,fixed,app,nil,mainBill,sumB,u,Pair.le_def] <;> omega
       · refine ⟨no,?_⟩
         apply from_eval (t:=tariff B) (o:=o) (fuel:=160)
         · simp [mainInput,checkBody,eval,args,analyse,findArm,order,truth,Value.empty,no,yes,yesV,
             fixed,emit,cons,outArgs,seq,loc_tariff,lit_tariff,call_tariff,get_tariff,len_tariff,
             getEvent,lengthEvent,rowsV,rowV,cRowsV,hGl,app,nil,o,mainOracle,hdp,hzp,hzd] <;> rfl
         · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
           repeat' first | exact leR _ | (simpa [rowsV,truth,Value.empty,yesV,no,yes] using matH) | (simpa [truth,Value.empty] using ee66) | (simpa [truth,Value.empty] using le0n) | (simpa [truth,Value.empty] using le0m) | (simpa [truth,Value.empty] using le0d) | (simpa [truth,Value.empty] using le03) | (simpa [truth,Value.empty] using ee03) | (simpa [truth,Value.empty,hdp] using lt0d) | (simpa [truth,Value.empty,cRowsV,rowsV] using wordH) | (simpa [truth,Value.empty,hzp] using lt0z) | (simpa [truth,Value.empty] using ee01) | (simpa [truth,Value.empty,hzd] using eezd) | exact True.intro | apply And.intro
           all_goals first | trivial | (simp [Quote.price,Quote.known,gB,lB,Pair.le_def] <;> omega) | (trace_state; omega)
         · rfl
         · simp [seq,emit,cons,outArgs,fixed,app,nil,mainBill,sumB,u,Pair.le_def] <;> omega

end LoomE3.CodeAllowance
