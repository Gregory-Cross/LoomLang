import Shelf4.Flow.Raw
namespace LoomE4.FlowShelf
open FlowGenerated
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
def noV : Option Value := some (.nat 0)
def yesV : Option Value := some (.nat 1)
noncomputable def verifyR (n s t E m cut v:Value) : Option Value :=
 (program.value 5 [E,m,n]).bind fun x=>pick x
 ((program.value 9 [E,m,n,s,t,v]).bind fun y=>pick y
   ((program.value 6 [E,m,cut,.nat 0]).bind fun z=>pick (eqV z v) yesV noV) noV) noV
theorem verify_mean (n s t E m cut v:Value) :
 program.value 10 [n,s,t,E,m,cut,v]=verifyR n s t E m cut v := by
 rw [verify_value,body_verify]
 simp only [ev_if,ev_loc,ev_call,ev_lit,evs,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,eq_mean,verifyR,yesV,noV]
 cases h:program.value 6 [E,m,cut,.nat 0] <;> simp [h,eq_mean]
noncomputable def mainArgs (n s t E m cut v:Value) : Option Value :=
 pick (ltV s n)
 (pick (ltV t n)
  ((pick (eqV s t) noV yesV).bind fun d=>pick d
   (pick (eqV v v)
    (pick (eqV m m)
     (pick (ltV cut (shift (.nat 1) n))
      (pick (eqV (digit cut s) (.nat 1))
       (pick (eqV (digit cut t) (.nat 0)) (program.value 10 [n,s,t,E,m,cut,v]) noV) noV) noV) noV) noV) noV) noV) noV
noncomputable def mainR (x:Value) : Option Value :=
 pick (eqV (size x) (.nat 6))
  (mainArgs (get x 0) (get x 1) (get x 2) (get x 3) (size (get x 3)) (get x 4) (get x 5)) noV
theorem pick_neq (a b:Value)(y z:Option Value) :
 pick (primEvent .bxor (eqV a b) (.nat 1)).2 y z=
 (pick (eqV a b) noV yesV).bind (fun d=>pick d y z) := by
 cases a <;> cases b <;> simp [eqV,flag,pick,noV,yesV,Value.none,option,Value.empty,primEvent]
 rename_i a b
 by_cases h:a=b <;> simp [h,pick]
theorem main_mean (x:Value) : program.value 11 [x]=mainR x := by
 rw [main_value,body_main]
 simp only [ev_if,ev_loc,ev_call,ev_lit,ev_let,ev_len,ev_get,ev_prim,evs,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,eq_mean,lt_mean,bit_mean,mainR,mainArgs,pick_neq,noV,yesV,size,get,shift]
theorem mainArgs_shape {n s t E m c v:Value}
 (h:mainArgs n s t E m c v=yesV) :
 ∃ N S T C V M:Nat,n=.nat N ∧ s=.nat S ∧ t=.nat T ∧ c=.nat C ∧ v=.nat V ∧ m=.nat M ∧
 S<N ∧ T<N ∧ S≠T ∧ C < (1 <<< N) ∧ digit (.nat C) (.nat S)=.nat 1 ∧ digit (.nat C) (.nat T)=.nat 0 ∧
 program.value 10 [.nat N,.nat S,.nat T,E,.nat M,.nat C,.nat V]=yesV := by
 unfold mainArgs at h
 simp only [yesV,noV,pick_yes,Option.bind_some] at h
 obtain ⟨hS,hT,h⟩:=h
 obtain ⟨S,N,rfl,rfl,hSr⟩:=ltV_yes.mp hS
 obtain ⟨T,_,rfl,hn,hTr⟩:=ltV_yes.mp hT
 cases hn
 by_cases he:S=T
 · have hv:eqV (.nat S) (.nat T)=.nat 1:=by simp [eqV,flag,he]
   rw [hv] at h
   simp [pick] at h
 · have hv:eqV (.nat S) (.nat T)=.nat 0:=by simp [eqV,flag,he]
   rw [hv] at h
   simp only [pick_zero,Option.bind_some,pick_one,pick_yes] at h
   obtain ⟨hv,hm,hc,hs,ht,hp⟩:=h
   obtain ⟨V,rfl,_⟩:=eqV_yes.mp hv
   obtain ⟨M,rfl,_⟩:=eqV_yes.mp hm
   obtain ⟨C,X,rfl,hX,hC⟩:=ltV_yes.mp hc
   have hx:X=(1 <<< N) := by change (.nat (1 <<< N):Value)=.nat X at hX; exact Value.nat.inj hX.symm
   subst X
   obtain ⟨a,ha,h1⟩:=eqV_yes.mp hs
   cases h1
   obtain ⟨b,hb,h0⟩:=eqV_yes.mp ht
   cases h0
   exact ⟨N,S,T,C,V,M,rfl,rfl,rfl,rfl,rfl,rfl,hSr,hTr,he,hC,ha,hb,hp⟩
theorem main_shape {x:Value}(h:program.value 11 [x]=yesV):
 ∃ n s t c v:Nat,∃ es:List Value,
 x=.tuple [.nat n,.nat s,.nat t,.tuple es,.nat c,.nat v] ∧
 s<n ∧ t<n ∧ s≠t ∧ c < (1 <<< n) ∧ digit (.nat c) (.nat s)=.nat 1 ∧ digit (.nat c) (.nat t)=.nat 0 ∧
 program.value 10 [.nat n,.nat s,.nat t,.tuple es,.nat es.length,.nat c,.nat v]=yesV := by
 rw [main_mean,mainR] at h
 simp only [yesV,noV,pick_yes] at h
 obtain ⟨hx,h⟩:=h
 obtain ⟨k,hx,hk⟩:=eqV_yes.mp hx
 cases hk
 obtain ⟨xs,rfl,hl⟩:=size_nat hx
 rcases xs with _|⟨a,_|⟨b,_|⟨d,_|⟨E,_|⟨C,_|⟨V,rest⟩⟩⟩⟩⟩⟩ <;> simp at hl
 subst rest
 change mainArgs a b d E (size E) C V=yesV at h
 have hh:=mainArgs_shape h
 obtain ⟨n,s,t,c,v,m,ha,hb,hd,hC,hV,hsize,hs,ht,hst,hcut,hbitS,hbitT,hp⟩:=hh
 obtain ⟨es,rfl,hm⟩:=size_nat hsize
 refine ⟨n,s,t,c,v,es,?_,hs,ht,hst,hcut,hbitS,hbitT,?_⟩
 · rw [ha,hb,hd,hC,hV]
 · simpa [hm] using hp
end LoomE4.FlowShelf
