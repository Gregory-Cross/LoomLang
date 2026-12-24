import NetSem
namespace LoomE4.Net600
open _root_.Net600
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000

def cmpVal (c:_root_.Net600.Cmp):Value:=.tuple [.nat c.1,.nat c.2]
def netVal (cs:List _root_.Net600.Cmp):Value:=.tuple (cs.map cmpVal)
def question (n:Nat) (cs:List _root_.Net600.Cmp):Value:=.tuple [.nat n,netVal cs]
def yes:Value:=.case ⟨"sorting",2⟩ 0 (.tuple [])
def no (j:Nat):Value:=.case ⟨"sorting",2⟩ 1 (.nat j)
def invalid:Value:=.case ⟨"truth",2⟩ 0 (.tuple [])

theorem ebit_nat (a b:Nat):ebit (.nat a) (.nat b)=(if a=b then 1 else 0):=rfl
theorem lbit_nat (a b:Nat):lbit (.nat a) (.nat b)=(if a<b then 1 else 0):=rfl
theorem ebit_self_one (x:Value):ebit x x=1 ↔ ∃ a,x=.nat a := by cases x <;> simp [ebit]
theorem ebit_one (x y:Value):ebit x y=1 ↔ ∃ a b,x=.nat a∧y=.nat b∧a=b := by
  cases x <;> cases y <;> simp [ebit]
theorem lbit_one (x y:Value):lbit x y=1 ↔ ∃ a b,x=.nat a∧y=.nat b∧a<b := by
  cases x <;> cases y <;> simp [lbit]
theorem get_inside_nat (vs:List Value) (i:Nat) (hi:i<vs.length):
    (getEvent (.tuple vs) (.nat i)).2=vs[i] := by simp [get_nat,hi]

macro "body_raw" sem:ident fr:ident : tactic => `(tactic|
 (rw [$sem:ident,$fr:ident]; simp only [Option.bind_some,Option.bind_assoc,eq_sem,lt_sem,guard_nat,add_nat,sub_nat,shl_nat,shr_nat,bor_nat,band_nat,bxor_nat,one_shl]))
theorem valid_row_from (n:Nat) (vs:List Value) (k j:Nat) (hk:k≤j) (hj:j<vs.length)
    (h:program.value 10 [.nat n,.tuple vs,.nat vs.length,.nat k]=some (.nat 1)) :
    ∃ c:_root_.Net600.Cmp,vs[j]=cmpVal c∧c.1<c.2∧c.2<n := by
  have hkl:k<vs.length:=by omega
  have he:k≠vs.length:=by omega
  revert h
  body_raw sem_valid frame_valid
  simp only [ebit_nat,he,if_false,Nat.reduceEqDiff,if_true,Option.bind_some,get_inside_nat vs k hkl]
  intro h
  split at h
  · rename_i hlen
    have hrlen:∃ a b,vs[k]=.tuple [a,b]:=by
      obtain ⟨m,p,hm,hp,hmp⟩:=(ebit_one _ _).1 hlen
      simp only [Value.nat.injEq] at hp
      subst p m
      obtain ⟨zs,hr,hz⟩:=length_nat.1 hm
      rcases zs with _|⟨a,_|⟨b,_|⟨c,tail⟩⟩⟩ <;> simp_all
    obtain ⟨a,b,hab⟩:=hrlen
    rw [hab] at h
    change (if lbit a b=1 then if lbit b (.nat n)=1 then program.value 10 [.nat n,.tuple vs,.nat vs.length,.nat (k+1)] else some (.nat 0) else some (.nat 0))=some (.nat 1) at h
    by_cases hablt:lbit a b=1
    · rw [if_pos hablt] at h
      by_cases hbn:lbit b (.nat n)=1
      · rw [if_pos hbn] at h
        obtain ⟨i,j',ha,hb,hij⟩:= (lbit_one a b).1 hablt
        subst a b
        have hjn:j'<n:=by
          obtain ⟨u,v,hu,hv,hlt⟩:=(lbit_one _ _).1 hbn
          cases hu;cases hv; exact hlt
        by_cases hkj:k=j
        · subst j
          exact ⟨(i,j'),hab,hij,hjn⟩
        · exact valid_row_from n vs (k+1) j (by omega) hj h
      · simp [hbn] at h
    · simp [hablt] at h
  · simp at h
termination_by vs.length-k
decreasing_by omega

theorem list_cmps (n:Nat) (vs:List Value)
 (h:∀ i,(hi:i<vs.length)→∃ c:_root_.Net600.Cmp,vs[i]=cmpVal c∧c.1<c.2∧c.2<n):
 ∃ cs:List _root_.Net600.Cmp,vs=cs.map cmpVal∧_root_.Net600.valid n cs := by
 induction vs with
 | nil=>exact ⟨[],rfl,by simp [_root_.Net600.valid]⟩
 | cons a as ih=>
   obtain ⟨c,hc,hci,hcj⟩:=h 0 (by simp)
   change a=cmpVal c at hc
   obtain ⟨cs,he,hv⟩:=ih (fun i hi=>h (i+1) (by simp;omega))
   refine ⟨c::cs,by simp [hc,he],?_⟩
   intro d hd
   simp at hd
   rcases hd with rfl|hd
   · exact ⟨hci,hcj⟩
   · exact hv d hd

theorem valid_extract (n:Nat) (vs:List Value)
 (h:program.value 10 [.nat n,.tuple vs,.nat vs.length,.nat 0]=some (.nat 1)):
 ∃ cs, .tuple vs=netVal cs∧cs.length=vs.length∧_root_.Net600.valid n cs := by
 obtain ⟨cs,he,hv⟩:=list_cmps n vs (fun i hi=>valid_row_from n vs 0 i (Nat.zero_le _) hi h)
 refine ⟨cs,by rw [he];rfl,?_,hv⟩
 rw [he,List.length_map]
#print axioms valid_extract
end LoomE4.Net600
