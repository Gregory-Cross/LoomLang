import RamseyRaw
import RamseyThreshold
namespace LoomE4.RamseyGenerated
open _root_.Ramsey612
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
def redSearch (n s:Nat)(rs:List Nat):Nat:=_root_.Ramsey612.search rs n s 0 (2^n-1) 0 0
def blueSearch (n t:Nat)(rs:List Nat):Nat:=_root_.Ramsey612.search rs n t 0 (2^n-1) 0 1
def answer (n s t:Nat)(rs:List Nat):Value :=
 if redSearch n s rs=0 then
   if blueSearch n t rs=0 then yes else found 1 (blueSearch n t rs-1)
 else found 0 (redSearch n s rs-1)
theorem main_typed (n s t:Nat)(rs:List Nat)(hr:rs.length=n)(hs:0<s)(ht:0<t)
 (hv:program.value 5 [rowsV rs,.nat n,.nat 0]=some (.nat 1)):
 program.value 7 [input n s t rs]=some (answer n s t rs) := by
 have hred:=search_sem rs n s 0 (2^n-1) 0 0 hr
 have hblue:=search_sem rs n t 0 (2^n-1) 0 1 hr
 unfold rowsV at hv hred hblue
 rw [sem_main,frame_main]
 simp [input,rowsV,lengthEvent,getEvent,hr,eq_sem,lt_sem,eqV,ltV,guard_nat,hs,ht,hv,hred,hblue,
   shl_nat,one_shl,sub_nat,answer,redSearch,blueSearch,yes,found]
 split <;> try simp_all
 split <;> simp_all
theorem answer_sound (n s t:Nat)(rs:List Nat):
 (answer n s t rs=yes→Bad n s t rs) ∧
 (∀ w,answer n s t rs=found 0 w→∃ xs,Spoil n rs 0 s xs∧w=maskOf xs) ∧
 (∀ w,answer n s t rs=found 1 w→∃ xs,Spoil n rs 1 t xs∧w=maskOf xs) := by
 unfold answer
 by_cases hr:redSearch n s rs=0
 · by_cases hb:blueSearch n t rs=0
   · simp [hr,hb,yes,found]
     exact ⟨(no_spoiler rs n 0 s).1 hr,(no_spoiler rs n 1 t).1 hb⟩
   · simp only [hr,hb,ite_true,ite_false]
     refine ⟨?_,?_,?_⟩
     · intro h;simp [yes,found] at h
     · intro w h;simp [found] at h
     · intro w h
       have hw:blueSearch n t rs-1=w:=by simpa [found] using h
       obtain ⟨xs,hx,hmask⟩:=found_spoiler rs n 1 t hb
       exact ⟨xs,hx,by unfold blueSearch at hw;omega⟩
 · simp only [hr,ite_false]
   refine ⟨?_,?_,?_⟩
   · intro h;simp [yes,found] at h
   · intro w h
     have hw:redSearch n s rs-1=w:=by simpa [found] using h
     obtain ⟨xs,hx,hmask⟩:=found_spoiler rs n 0 s hr
     exact ⟨xs,hx,by unfold redSearch at hw;omega⟩
   · intro w h;simp [found] at h
#print axioms main_typed
#print axioms answer_sound
end LoomE4.RamseyGenerated
