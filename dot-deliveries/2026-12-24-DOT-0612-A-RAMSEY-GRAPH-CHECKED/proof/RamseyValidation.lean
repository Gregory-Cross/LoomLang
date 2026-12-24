import RamseySem
namespace LoomE4.RamseyGenerated
open _root_.Ramsey612
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
theorem sym_yes (rs:List Nat)(n i j:Nat)(hr:rs.length=n)(hi:i<n):
 program.value 4 [rowsV rs,.nat n,.nat i,.nat j]=some (.nat 1) ↔
 ∀ q,j≤q→q<n→adj rs i q=adj rs q i := by
 frame612 sem_sym frame_sym
 by_cases hj:j<n
 · simp only [hj,ite_true,Option.bind_some,Nat.reduceEqDiff,get_row rs i (by omega),get_row rs j (by omega),bit_sem,eq_sem,eqV,guard_nat]
   by_cases he:adj rs i j=adj rs j i
   · have he':bitNat ((read rs i).testBit j)=bitNat ((read rs j).testBit i):=congrArg bitNat he
     simp only [he',ite_true,Option.bind_some,Nat.reduceEqDiff,add_nat]
     rw [sym_yes rs n i (j+1) hr hi]
     constructor
     · intro h q hq hn
       by_cases hq':q=j
       · subst q;exact he
       · exact h q (by omega) hn
     · intro h q hq hn;exact h q (by omega) hn
   · have he':bitNat ((read rs i).testBit j)≠bitNat ((read rs j).testBit i):=fun h=>he ((bitNat_inj _ _).mp h)
     simp only [he',ite_false,Nat.reduceEqDiff]
     constructor
     · intro h;cases h
     · intro h;exact False.elim (he (h j (by omega) hj))
 · simp only [hj,ite_false,Nat.reduceEqDiff,Option.bind_some]
   constructor
   · intro _ q hq hn;omega
   · intro _;trivial
termination_by n-j
decreasing_by all_goals omega

theorem guard_one (v:Value)(a:Option Value):
 onOrder 1 (primEvent .compare v (.nat 1)).2 (fun _=>a) (some (.nat 0))=some (.nat 1) ↔
 v=.nat 1∧a=some (.nat 1) := by
 cases v with
 | nat n => rw [guard_nat];by_cases h:n=1 <;> simp [h]
 | tuple vs => simp [onOrder,primEvent,Value.none,option]
 | case c j v => simp [onOrder,primEvent,Value.none,option]
theorem ltV_one (a b:Value):ltV a b=.nat 1 ↔ ∃ x y:Nat,a=.nat x∧b=.nat y∧x<y := by
 cases a <;> cases b <;> simp [ltV,Value.none,option]
theorem bind_one {a:Option Value}{f:Value→Option Value}:
 a.bind f=some (.nat 1) ↔ ∃ v,a=some v∧f v=some (.nat 1) := by
 cases a <;> simp
theorem raw_row_each (vs:List Value)(n i:Nat)(hr:vs.length=n)
 (h:program.value 5 [.tuple vs,.nat n,.nat i]=some (.nat 1)) :
 ∀ q,i≤q→q<n→∃ r:Nat,vs[q]?=some (.nat r) ∧ r<2^n := by
 intro q hi hq
 have hn:i<n:=by omega
 rw [sem_validRows,frame_validRows] at h
 have hlt:ltV (.nat i) (.nat n)=.nat 1:=by simp [ltV,hn]
 simp only [Option.bind_some,Option.bind_assoc,eq_sem,lt_sem,hlt,guard_nat,ite_true,shl_nat,one_shl,add_nat,guard_one,ltV_one,bind_one] at h
 obtain ⟨⟨r,z,hget,hz,hw⟩,_,_,_,_,_,_,hrec⟩:=h
 cases hz
 by_cases he:q=i
 · subst q
   have hi':i<vs.length:=by omega
   simp [get_nat,List.getElem?_eq_getElem hi'] at hget
   exact ⟨r,by simpa [List.getElem?_eq_getElem hi'] using hget,hw⟩
 · exact raw_row_each vs n (i+1) hr hrec q (by omega) hq
termination_by n-i
decreasing_by all_goals omega
theorem diagEq (r i:Nat):
 eqV (.nat (bitNat (r.testBit i))) (.nat 0)=.nat 1 ↔ r.testBit i=false := by
 cases h:r.testBit i <;> simp [eqV,bitNat,h]
theorem valid_typed (rs:List Nat)(n i:Nat)(hr:rs.length=n):
 program.value 5 [rowsV rs,.nat n,.nat i]=some (.nat 1) ↔
 ∀ q,i≤q→q<n→read rs q<2^n ∧ adj rs q q=false ∧ ∀ j,j<n→adj rs q j=adj rs j q := by
 rw [sem_validRows,frame_validRows]
 by_cases hi:i<n
 · have hlt:ltV (.nat i) (.nat n)=.nat 1:=by simp [ltV,hi]
   simp only [Option.bind_some,Option.bind_assoc,eq_sem,lt_sem,hlt,guard_nat,ite_true,shl_nat,one_shl,add_nat,guard_one,bind_one,get_row rs i (by omega),bit_sem,diagEq]
   have hwiff:ltV (.nat (read rs i)) (.nat (2^n))=.nat 1 ↔ read rs i<2^n:=by simp [ltV]
   rw [hwiff]
   constructor
   · rintro ⟨hw,hd,v,hsv,rfl,hrec⟩
     have hsym:=(sym_yes rs n i 0 hr hi).1 hsv
     have htail:=(valid_typed rs n (i+1) hr).1 hrec
     intro q hq hn
     by_cases he:q=i
     · subst q
       exact ⟨hw,hd,fun j hj=>hsym j (by omega) hj⟩
     · exact htail q (by omega) hn
   · intro h
     obtain ⟨hw,hd,hs⟩:=h i (by omega) hi
     refine ⟨hw,hd,.nat 1,(sym_yes rs n i 0 hr hi).2 (fun j _ hj=>hs j hj),rfl,?_⟩
     exact (valid_typed rs n (i+1) hr).2 (fun q hq hn=>h q (by omega) hn)
 · simp only [Option.bind_some,Option.bind_assoc,eq_sem,lt_sem,ltV,guard_nat,hi,ite_false,Nat.reduceEqDiff]
   exact ⟨fun _ q hq hn=>False.elim (by omega),fun _=>trivial⟩
termination_by n-i
decreasing_by all_goals omega
theorem nat_list (vs:List Value)(h:∀ a∈vs,∃ r:Nat,a=.nat r):∃ rs:List Nat,vs=rs.map Value.nat := by
 induction vs with
 | nil=>exact ⟨[],rfl⟩
 | cons a vs ih=>
   obtain ⟨r,rfl⟩:=h a (by simp)
   obtain ⟨rs,he⟩:=ih (fun a ha=>h a (by simp [ha]))
   exact ⟨r::rs,by simp [he]⟩
theorem valid_raw (vs:List Value) (n:Nat) (hLen:vs.length=n)
 (h:program.value 5 [.tuple vs,.nat n,.nat 0]=some (.nat 1)) :
 ∃ rs:List Nat, .tuple vs=rowsV rs ∧ Ramsey612.Graph n rs := by
 have hh:∀ a∈vs,∃ r:Nat,a=.nat r := by
   intro a ha
   obtain ⟨i,hi,hget⟩:=List.mem_iff_getElem.mp ha
   obtain ⟨r,hr,_⟩:=raw_row_each vs n 0 hLen h i (by omega) (by omega)
   rw [List.getElem?_eq_getElem hi,hget] at hr
   exact ⟨r,Option.some.inj hr⟩
 obtain ⟨rs,rfl⟩:=nat_list vs hh
 have hl:rs.length=n:=by simpa using hLen
 exact ⟨rs,rfl,hl,fun i hi=>(valid_typed rs n 0 hl).1 h i (by omega) hi⟩
theorem valid_complete (rs:List Nat)(n:Nat)(h:Ramsey612.Graph n rs):
 program.value 5 [rowsV rs,.nat n,.nat 0]=some (.nat 1) :=
 (valid_typed rs n 0 h.1).2 (fun q _ hq=>h.2 q hq)
#print axioms valid_raw
#print axioms valid_complete
end LoomE4.RamseyGenerated
