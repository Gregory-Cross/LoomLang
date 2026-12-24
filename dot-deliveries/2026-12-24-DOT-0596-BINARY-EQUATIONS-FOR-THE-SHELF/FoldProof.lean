import FoldProgram
import FoldMath
import RowsMath
namespace LoomE4.Rows596
open RowsMath
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000

def yesSat : Value := .case ⟨"linear",2⟩ 0 (.tuple [])
def yesUnsat : Value := .case ⟨"linear",2⟩ 1 (.tuple [])
def no : Value := tr 0
def nrows (rs:List Nat) : Value := .tuple (rs.map .nat)
def question (n:Nat) (rs:List Nat) (mode witness:Nat) : Value :=
  .tuple [.nat n,nrows rs,.nat mode,.nat witness]
def Valid (n:Nat) (rs:List Nat) : Prop := ∀ r∈rs,r<2^(n+1)

theorem eq_sem (x y:Value):program.value 0 [x,y]=ask 0 1 0 x y := by rw [eq_value,body_eq];reads;rfl
theorem le_sem (x y:Value):program.value 1 [x,y]=ask 1 1 0 x y := by rw [le_value,body_le];reads;rfl
theorem lt_sem (x y:Value):program.value 2 [x,y]=ask 1 0 0 x y := by rw [lt_value,body_lt];reads;rfl
theorem lt_ask {m n:Nat}:ask 1 0 0 (.nat m) (.nat n)=some (if m<n then tr 1 else tr 0) := by
  simp [ask,cmp_nat]; split <;> simp_all
theorem le_ask {m n:Nat}:ask 1 1 0 (.nat m) (.nat n)=some (if m≤n then tr 1 else tr 0) := by
  by_cases h:m<n
  · simp [ask,cmp_nat,h,Nat.le_of_lt h]
  · by_cases he:m=n
    · subst n;simp [ask,cmp_nat]
    · have hn:¬m≤n:=by omega
      simp [ask,cmp_nat,h,he,hn]
theorem band_nat (m n:Nat):(primEvent .band (.nat m) (.nat n)).2=.nat (m&&&n):=rfl
theorem bxor_nat (m n:Nat):(primEvent .bxor (.nat m) (.nat n)).2=.nat (m^^^n):=rfl
theorem shl_nat (m n:Nat):(primEvent .shl (.nat m) (.nat n)).2=.nat (m<<<n):=rfl
theorem shr_nat (m n:Nat):(primEvent .shr (.nat m) (.nat n)).2=.nat (m>>>n):=rfl
theorem shl_one (n:Nat):1<<<n=2^n := by rw [Nat.shiftLeft_eq];simp
theorem get_nrows (rs:List Nat) (i:Nat) (hi:i<rs.length) :
    (getEvent (nrows rs) (.nat i)).2=.nat (rs[i]'hi) := by
  apply get_inside
  simp [nrows,hi]

macro "pbody" h:ident b:ident : tactic => `(tactic|
  (rw [$h:ident,$b:ident]; reads; try simp only [eq_sem,le_sem,lt_sem]))
macro "pjudge" : tactic => `(tactic| simp only [is_cmp not_yes_none,is_if not_yes_none,is_bind,is_some,not_yes_no,yes_yes,
  eq_yes,lt_yes,le_yes,eq_no,lt_no,add_nat,Value.nat.injEq,exists_and_left,exists_eq_left',exists_eq_left,
  and_false,and_true,false_or,or_false,Option.bind_some,length_nat,Nat.le_add_left,Nat.zero_le,true_and])

theorem rows_each_from {G:Value} {m lim i:Nat} (h:Is Yes (program.value 3 [G,.nat m,.nat i,.nat lim])) :
    ∀ j,i≤j→j<m→∃ r,(getEvent G (.nat j)).2=.nat r∧r<lim := by
  intro j hij hj
  have hs : m≤i ∨ i<m∧(∃ r,(getEvent G (.nat i)).2=.nat r ∧ r<lim)∧
      Is Yes (program.value 3 [G,.nat m,.nat (i+1),.nat lim]) := by
    revert h
    pbody rowsValid_value body_rowsValid
    pjudge
    intro h
    exact h
  rcases hs with hi|⟨hi,hr,hn⟩
  · omega
  · by_cases hij':i=j
    · rwa [← hij']
    · exact rows_each_from hn j (by omega) hj
termination_by m-i
decreasing_by omega
theorem rows_each {G:Value} {m lim:Nat} (h:Is Yes (program.value 3 [G,.nat m,.nat 0,.nat lim])) :
    ∀ i,i<m→∃ r,(getEvent G (.nat i)).2=.nat r∧r<lim :=
  fun i hi=>rows_each_from h i (Nat.zero_le _) hi

theorem rows_extract {G:Value} {m lim:Nat} (hlen:(lengthEvent G).2=.nat m)
    (h:Is Yes (program.value 3 [G,.nat m,.nat 0,.nat lim])) :
    ∃ rs,G=nrows rs∧rs.length=m∧∀ r∈rs,r<lim := by
  obtain ⟨vs,rfl,hvs⟩:=length_nat.1 hlen
  obtain ⟨rs,rfl,hr⟩:=list_of (vs:=vs) (f:=.nat) (Q:=fun _ r=>r<lim) fun i hi=>by
    obtain ⟨r,hr,hq⟩:=rows_each h i (by omega)
    refine ⟨r,?_,hq⟩
    rw [get_nat] at hr
    cases hvs:vs[i]? <;> simp_all [Value.none,option]
  refine ⟨rs,rfl,by simpa using hvs,fun r hm=>?_⟩
  obtain ⟨i,hi⟩:=List.mem_iff_getElem?.1 hm
  exact hr i r hi

theorem fold_value (n s v z:Nat) (hs:0<s) (hb:Blocks s z v) (hz:z<2^n):
    program.value 4 [.nat n,.nat s,.nat v]=some (.nat (bitNat (parity n z))) := by
  pbody parityLoop_value body_parityLoop
  by_cases hh:s<n
  · simp [lt_ask,hh,onCase,tr,add_nat,bxor_nat,shr_nat]
    exact fold_value n (s+s) (v^^^(v>>>s)) z (by omega) (blocks_step hb) hz
  · simp [lt_ask,hh,onCase,tr,band_nat,blocks_final hb (by omega : n≤s) hz]
termination_by n-s
decreasing_by omega

theorem parity_exact (n v:Nat) (hv:v<2^n):
    program.value 4 [.nat n,.nat 1,.nat v]=some (.nat (bitNat (parity n v))) :=
  fold_value n 1 v v (by decide) (blocks_initial v) hv
theorem sat_step (rs:List Nat) (n x i:Nat) (hi:i<rs.length) (hx:x<2^n) :
    program.value 5 [nrows rs,.nat rs.length,.nat n,.nat x,.nat i] =
      if dot n rs[i] x=rs[i].testBit n then
        program.value 5 [nrows rs,.nat rs.length,.nat n,.nat x,.nat (i+1)] else some no := by
  pbody sat_value body_sat
  simp only [lt_ask,hi,ite_true,Option.bind_some,onCase,tr,Nat.reduceEqDiff,ite_false,get_nrows rs i hi,band_nat,shr_nat,add_nat]
  have hp:=parity_exact n (rs[i]&&&x) (Nat.and_lt_two_pow _ hx)
  rw [hp]
  simp only [Bool.false_xor,eq_sem,Option.bind_some,eq_ask,← bitNat_rhs,← dot_parity]
  by_cases he:dot n rs[i] x=rs[i].testBit n
  · simp [he,onCase,tr,no]
  · have hne:bitNat (dot n rs[i] x)≠bitNat (rs[i].testBit n):=fun h=>he (bitNat_inj h)
    simp [he,hne,onCase,tr,no]

theorem sat_from {rs:List Nat} {n x i:Nat} (hx:x<2^n)
    (h:program.value 5 [nrows rs,.nat rs.length,.nat n,.nat x,.nat i]=some yesSat) :
    ∀ j,i≤j→(hj:j<rs.length)→dot n rs[j] x=rs[j].testBit n := by
  intro j hij hj
  have hi:i<rs.length:=by omega
  rw [sat_step rs n x i hi hx] at h
  split at h
  · rename_i he
    by_cases hEq:i=j
    · subst j;exact he
    · exact sat_from hx h j (by omega) hj
  · simp [no,yesSat,tr] at h
termination_by rs.length-i
decreasing_by omega

theorem sat_sound {rs:List Nat} {n x:Nat}
    (h:program.value 5 [nrows rs,.nat rs.length,.nat n,.nat x,.nat 0]=some yesSat) (hx:x<2^n) :
    RowsMath.Solves n rs x := by
  refine ⟨hx,fun r hr=>?_⟩
  obtain ⟨j,hj⟩:=List.mem_iff_getElem?.1 hr
  have he:=List.getElem?_eq_some_iff.1 hj
  obtain ⟨hidx,hrj⟩:=he
  simpa only [hrj] using sat_from hx h j (Nat.zero_le _) hidx

theorem unsat_step (rs:List Nat) (n y i a:Nat) (hi:i<rs.length) :
    program.value 6 [nrows rs,.nat rs.length,.nat n,.nat y,.nat i,.nat a] =
      program.value 6 [nrows rs,.nat rs.length,.nat n,.nat (y>>>1),.nat (i+1),
        .nat (if y.testBit 0 then a^^^rs[i] else a)] := by
  pbody unsat_value body_unsat
  simp only [lt_ask,hi,ite_true,Option.bind_some,onCase,tr,Nat.reduceEqDiff,ite_false,get_nrows rs i hi,band_nat,shr_nat,bxor_nat,add_nat,eq_sem,eq_ask,← bitNat_low]
  cases hb:y.testBit 0 <;> simp [hb,bitNat,onCase,tr]

theorem unsat_end (rs:List Nat) (n y a:Nat) :
    program.value 6 [nrows rs,.nat rs.length,.nat n,.nat y,.nat rs.length,.nat a] =
      if a=2^n then some yesUnsat else some no := by
  pbody unsat_value body_unsat
  simp only [lt_ask,Nat.lt_irrefl,ite_false,Option.bind_some,onCase,tr,ite_true,shl_nat,shl_one,eq_sem,eq_ask]
  by_cases he:a=2^n <;> simp [he,onCase,tr,yesUnsat,no]

theorem unsat_from {rs:List Nat} {n y i a:Nat} (hi:i≤rs.length)
    (h:program.value 6 [nrows rs,.nat rs.length,.nat n,.nat y,.nat i,.nat a]=some yesUnsat) :
    (a^^^combine (rs.drop i) y)=2^n := by
  by_cases hlt:i<rs.length
  · rw [unsat_step rs n y i a hlt] at h
    have hh:=unsat_from (show i+1≤rs.length by omega) h
    rw [List.drop_eq_getElem_cons hlt,combine_step]
    cases hb:y.testBit 0 <;> simpa [hb] using hh
  · have he:i=rs.length:=by omega
    subst i
    rw [unsat_end] at h
    split at h
    · rename_i ha
      simpa [List.drop_length,combine] using ha
    · simp [no,yesUnsat,tr] at h
termination_by rs.length-i
decreasing_by omega

theorem unsat_sound {rs:List Nat} {n y:Nat}
    (h:program.value 6 [nrows rs,.nat rs.length,.nat n,.nat y,.nat 0,.nat 0]=some yesUnsat) :
    RowsMath.Inconsistent n rs := by
  apply contradiction_sound n rs y
  simpa using unsat_from (Nat.zero_le _) h

end LoomE4.Rows596
