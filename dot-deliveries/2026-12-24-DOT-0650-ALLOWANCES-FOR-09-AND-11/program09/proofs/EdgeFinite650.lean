import EdgeForward650
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxRecDepth 50000
set_option maxHeartbeats 50000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false


def finiteEdgeBill (B:Nat):Pair:=bill B 42 0 0 6 9 0 0 0+forwardBill B+backwardBill B+scale 4 (scalarBill B)+ineqBill B

theorem atP_mem650 (xs:List (Nat×Nat))(i:Nat)(hi:i<xs.length):atP xs i∈xs:=by
 unfold atP;rw [List.getElem?_eq_getElem hi];exact List.getElem_mem hi

theorem finiteEdge_call (B n M:Nat)(e:Edges.Edge)(S T:List Nat)(P:List (Nat×Nat))
 (he:EndpointOK n M e)(hs:S.length=n)(ht:T.length=n)(hp:P.length=n)
 (hS:∀ x∈S,bits x≤B)(hT:∀ x∈T,bits x≤B)(hP:∀ x∈P,x.1≤M ∧ x.2≤M)
 (hn:bits n≤B)(hM:bits (3*M)≤B)(hB:bits 6≤B):
 ∃ w,boolOut w ∧ BCall program 10 [evv e,nv S,nv T,pvs P] w (finiteEdgeBill B):=by
 obtain ⟨hu,huN,hv,hvN,ha,hb⟩:=he
 have hb1:1≤B:=by
  have h:bits 6=3:=by decide
  omega
 have h2:=hsmall (by decide : 2≤6) hB
 have huB:=hsmall huN hn
 have hvB:=hsmall hvN hn
 have hui:e.u-1<n:=by omega
 have hvi:e.v-1<n:=by omega
 have huiB:=hsmall (Nat.sub_le e.u 1) huB
 have hviB:=hsmall (Nat.sub_le e.v 1) hvB
 let su:=atN S (e.u-1)
 let sv:=atN S (e.v-1)
 let tu:=atN T (e.u-1)
 let tv:=atN T (e.v-1)
 let pu:=atP P (e.u-1)
 let pV:=atP P (e.v-1)
 have hsu:=hS su (atN_mem S _ (by omega))
 have hsv:=hS sv (atN_mem S _ (by omega))
 have htu:=hT tu (atN_mem T _ (by omega))
 have htv:=hT tv (atN_mem T _ (by omega))
 have hpu:=hP pu (atP_mem650 P _ (by omega))
 have hpv:=hP pV (atP_mem650 P _ (by omega))
 have hgetSU:getEvent (.tuple (S.map Value.nat)) (.nat (e.u-1))=(.known .getInside (2+bits (e.u-1)) 0,.nat su):=getN S _ (by omega)
 have hgetSV:getEvent (.tuple (S.map Value.nat)) (.nat (e.v-1))=(.known .getInside (2+bits (e.v-1)) 0,.nat sv):=getN S _ (by omega)
 have hgetTU:getEvent (.tuple (T.map Value.nat)) (.nat (e.u-1))=(.known .getInside (2+bits (e.u-1)) 0,.nat tu):=getN T _ (by omega)
 have hgetTV:getEvent (.tuple (T.map Value.nat)) (.nat (e.v-1))=(.known .getInside (2+bits (e.v-1)) 0,.nat tv):=getN T _ (by omega)
 have hgetPU:getEvent (.tuple (P.map pv)) (.nat (e.u-1))=(.known .getInside (2+bits (e.u-1)) 0,pv pu):=getP P _ (by omega)
 have hgetPV:getEvent (.tuple (P.map pv)) (.nat (e.v-1))=(.known .getInside (2+bits (e.v-1)) 0,pv pV):=getP P _ (by omega)
 have hsi:e.u-1<S.length:=by omega
 have hsvi:e.v-1<S.length:=by omega
 have hti:e.u-1<T.length:=by omega
 have htvI:e.v-1<T.length:=by omega
 have hpi:e.u-1<P.length:=by omega
 have hpvi:e.v-1<P.length:=by omega
 have hsuRaw:S[e.u-1]'hsi=su:=by simp [su,atN,List.getElem?_eq_getElem hsi]
 have hsvRaw:S[e.v-1]'hsvi=sv:=by simp [sv,atN,List.getElem?_eq_getElem hsvi]
 have htuRaw:T[e.u-1]'hti=tu:=by simp [tu,atN,List.getElem?_eq_getElem hti]
 have htvRaw:T[e.v-1]'htvI=tv:=by simp [tv,atN,List.getElem?_eq_getElem htvI]
 have hpuRaw:P[e.u-1]'hpi=pu:=by simp [pu,atP,List.getElem?_eq_getElem hpi]
 have hpvRaw:P[e.v-1]'hpvi=pV:=by simp [pV,atP,List.getElem?_eq_getElem hpvi]
 have hEqS:=eq_call hsu (show bits 1≤B from hb1)
 have hEqSV:=eq_call hsv (show bits 1≤B from hb1)
 have hEqT:=eq_call htu (show bits 1≤B from hb1)
 have hEqV:=eq_call htv (show bits 1≤B from hb1)
 obtain ⟨fw,hfw,hF⟩:=forward_call B n e.u e.v S hs hS hu huN hv hvN hn hB
 obtain ⟨bw,hbw,hBack⟩:=backward_call B n e.u e.v T ht hT hu huN hv hvN hn hB
 obtain ⟨iv,hiv,hI⟩:=ineq_call B M pu pV (e.a,e.b) hpu hpv ⟨ha,hb⟩ hM hB
 let o:Oracle:=fun f vs=>if f=11 then some (fw,forwardBill B) else if f=0 then some (bw,backwardBill B) else if f=12 then some (iv,ineqBill B) else oracleScalar B f vs
 rcases hfw with hfw|hfw
 all_goals
  first
  | (have heq : fw=no := hfw; refine ⟨no,Or.inr rfl,?_⟩)
  | (rcases hbw with hbw|hbw <;> first
    | (have heq : bw=no := hbw; refine ⟨no,Or.inr rfl,?_⟩)
    | (by_cases hsu':su=1 <;> first
      | (have hne : su≠1 := hsu'; refine ⟨yes,Or.inl rfl,?_⟩)
      | (by_cases htu':tu=1 <;> first
        | (have hne : tu≠1 := htu'; refine ⟨yes,Or.inl rfl,?_⟩)
        | (by_cases hsv':sv=1 <;> first
          | (have hne : sv≠1 := hsv'; refine ⟨yes,Or.inl rfl,?_⟩)
          | (by_cases htv':tv=1 <;> first
            | (have hne : tv≠1 := htv'; refine ⟨yes,Or.inl rfl,?_⟩)
            | refine ⟨iv,hiv,?_⟩)))))
 all_goals
   apply from_call (e:=finiteEdgeBody) rfl
   apply from_eval (t:=tariff B) (o:=o) (fuel:=130)
   · simp [finiteEdgeBody,eval,args,primEvent,analyse,findArm,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,app,nil,seq,loc_tariff,lit_tariff,call_tariff,sub_tariff,get_tariff,nv,pvs,evv,pv,hgetSU,hgetSV,hgetTU,hgetTV,hgetPU,hgetPV,getEvent,List.getElem?_eq_getElem hsi,List.getElem?_eq_getElem hsvi,List.getElem?_eq_getElem hti,List.getElem?_eq_getElem htvI,List.getElem?_eq_getElem hpi,List.getElem?_eq_getElem hpvi,hsuRaw,hsvRaw,htuRaw,htvRaw,hpuRaw,hpvRaw,oracleScalar,o, *] <;> rfl
   · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
     repeat' first | exact leR _ | exact sub_bound huB hb1 | exact sub_bound hvB hb1 | exact get_inside_bound hb1 | exact get_inside_bound h2 | exact get_inside_bound huiB | exact get_inside_bound hviB | (simpa [flag,yes,no,truth,Value.empty, *] using hEqS) | (simpa [flag,yes,no,truth,Value.empty, *] using hEqSV) | (simpa [flag,yes,no,truth,Value.empty, *] using hEqT) | (simpa [flag,yes,no,truth,Value.empty, *] using hEqV) | (simpa [nv,yes,no,truth,Value.empty, *] using hF) | (simpa [nv,yes,no,truth,Value.empty, *] using hBack) | (simpa [pv,yes,no,truth,Value.empty, *] using hI) | exact True.intro | apply And.intro
   · rfl
   · simp [seq,emit,cons,outArgs,fixed,app,nil,finiteEdgeBill,forwardBill,backwardBill,ineqBill,bill,scalarBill,scale,U,Q,A,LoomE3.Walk650.S,J,L,T3,F,Pair.le_def] <;> omega

def finiteStep (B:Nat):Pair:=bill B 16 1 1 0 1 0 0 0+finiteEdgeBill B
def edgesFiniteBill (B k:Nat):Pair:=splitBill k (finiteStep B) (edgeEnd B)


theorem edgesFinite_call (B n M i:Nat)(G:List Edges.Edge)(S T:List Nat)(P:List (Nat×Nat))
 (hG:∀ e∈G,EndpointOK n M e)(hs:S.length=n)(ht:T.length=n)(hp:P.length=n)
 (hS:∀ x∈S,bits x≤B)(hT:∀ x∈T,bits x≤B)(hP:∀ x∈P,x.1≤M ∧ x.2≤M)
 (hi:i≤G.length)(hm:bits G.length≤B)(hn:bits n≤B)(hM:bits (3*M)≤B)(hB:bits 6≤B):
 ∃ w,boolOut w ∧ BCall program 5 [gv G,.nat G.length,.nat i,nv S,nv T,pvs P] w (edgesFiniteBill B (G.length-i)):=by
 have hb1:1≤B:=by
  have h:bits 6=3:=by decide
  omega
 induction hh:G.length-i generalizing i with
 | zero =>
   have he:i=G.length:=by omega
   subst i
   refine ⟨yes,Or.inl rfl,?_⟩
   apply from_call (e:=edgesFiniteBody) rfl
   apply from_eval (t:=tariff B) (o:=oracleScalar B) (fuel:=50)
   · simp [edgesFiniteBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,yes,fixed,emit,cons,outArgs,seq,cmp_tariff,loc_tariff,lit_tariff] <;> rfl
   · simp only [checks_cons,checks_nil,Ask.ok];exact ⟨leR _,leR _,cmp_bound hm hm,leR _,trivial⟩
   · rfl
   · simp [edgesFiniteBill,split_zero,edgeEnd,bill,scale,U,Q,A,LoomE3.Walk650.S,J,L,T3,F,Pair.le_def] <;> omega
 | succ k ih=>
   have hlt:i<G.length:=by omega
   have hk:G.length-(i+1)=k:=by omega
   have hcur:bits i≤B:=hsmall hi hm
   have hnext:bits (i+1)≤B:=hsmall (by omega) hm
   let e:=atE G i
   have he:=hG e (atE_mem G i hlt)
   obtain ⟨w,hw,hcall⟩:=finiteEdge_call B n M e S T P he hs ht hp hS hT hP hn hM hB
   have hg:getEvent (.tuple (G.map evv)) (.nat i)=(.known .getInside (2+bits i) 0,evv e):=getE G i hlt
   obtain ⟨v,hv,hr⟩:=ih (i+1) (by omega) hk
   let o:Oracle:=fun f vs=>if f=10 then some (w,finiteEdgeBill B) else if f=5 then some (v,edgesFiniteBill B k) else oracleScalar B f vs
   rcases hw with hw|hw <;> first
    | (have hyes : w=yes := hw; refine ⟨v,hv,?_⟩)
    | refine ⟨no,Or.inr rfl,?_⟩
   all_goals
    apply from_call (e:=edgesFiniteBody) rfl
    apply from_eval (t:=tariff B) (o:=o) (fuel:=90)
    · simp [edgesFiniteBody,eval,args,primEvent,orderOf,analyse,findArm,order,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,app,nil,seq,cmp_tariff,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,hg,gv,evv,pv,getEvent,nv,oracleScalar,o,hlt,hw] <;> rfl
    · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
      repeat' first | exact leR _ | exact cmp_bound hcur hm | exact add_bound hcur hb1 hnext | exact get_inside_bound hcur | exact get_inside_bound hb1 | (simpa [yes,no,truth,Value.empty,hw,nv,evv,pv,e,atE,List.getElem?_eq_getElem hlt] using hcall) | (simpa [gv,nv,pvs] using hr) | exact True.intro | apply And.intro
    · rfl
    · simp only [seq,emit,cons,outArgs,fixed,app,nil,edgesFiniteBill]
      rw [split_succ];simp [finiteStep,finiteEdgeBill,forwardBill,backwardBill,ineqBill,bill,scalarBill,scale,U,Q,A,LoomE3.Walk650.S,J,L,T3,F,Pair.le_def] <;> omega

#print axioms finiteEdge_call
#print axioms edgesFinite_call
end LoomE3.Walk650
