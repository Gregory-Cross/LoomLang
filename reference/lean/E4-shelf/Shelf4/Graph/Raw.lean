import Shelf4.Graph.Search
namespace LoomE4.ShelfGraph
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
def invalid :Value := .case ⟨"truth",2⟩ 0 (.tuple [])
def yes:Value:=.case ⟨"ramsey",3⟩ 0 (.tuple [])
def found (mode w:Nat):Value:=.case ⟨"ramsey",3⟩ (mode+1) (.nat w)
def IsAnswer (v:Value):Prop:=v=yes∨∃ mode w, mode≤1∧v=found mode w
theorem ans_not_none : ¬IsAnswer .none := by
 simp [IsAnswer,yes,found,Value.none,option]
theorem ans_not_invalid : ¬IsAnswer invalid := by
 simp [IsAnswer,yes,found,invalid]
theorem is_guard {S:Value→Prop} (hn:¬S .none) (hi:¬S invalid) (v:Value) (a:Option Value):
 Is S (onOrder 1 (primEvent .compare v (.nat 1)).2 (fun _=>a) (some (.case ⟨"truth",2⟩ 0 (.tuple [])))) ↔
 v=.nat 1∧Is S a := by
 cases v with
 | nat n=>
   rw [guard_nat]
   by_cases h:n=1 <;> simp [h,is_some,hi,←show invalid=.case ⟨"truth",2⟩ 0 (.tuple []) by rfl]
 | tuple xs=>
   simp [onOrder,primEvent,is_some,Value.none,option]
   exact hn
 | case c j p=>
   simp [onOrder,primEvent,is_some,Value.none,option]
   exact hn
theorem eqV_yes (x y:Value):eqV x y=.nat 1↔∃ n:Nat,x=.nat n∧y=.nat n := by
 cases x <;> cases y <;> simp [eqV,Value.none,option]
 exact eq_comm
theorem ltV_yes (x y:Value):ltV x y=.nat 1↔∃ m n:Nat,x=.nat m∧y=.nat n∧m<n := by
 cases x <;> cases y <;> simp [ltV,Value.none,option]
theorem raw_prefix (v:Value) (h:Is IsAnswer (program.value 7 [v])):
 ∃ n s t vs, v=.tuple [.nat n,.nat s,.nat t,.tuple vs] ∧ 0<s ∧ 0<t ∧ vs.length=n ∧
 program.value 5 [.tuple vs,.nat n,.nat 0]=some (.nat 1) := by
 rw [sem_main,frame_main] at h
 change Is IsAnswer _ at h
 simp only [Option.bind_some,Option.bind_assoc,eq_sem,lt_sem,is_guard ans_not_none ans_not_invalid,eqV_yes,ltV_yes,is_bind,is_some,
   Value.nat.injEq, length_nat, exists_and_left,exists_eq_left',exists_eq_left, and_true, true_and] at h
 rcases h with ⟨⟨len,⟨xs,rfl,hxs⟩,hlen⟩,⟨n,⟨vs,hvs,hvn⟩,hn⟩,⟨s,hs,hsp⟩,⟨t,ht,htp⟩,w,hh,rfl,_⟩
 have hz:xs.length=4:=by omega
 obtain ⟨a,b,c,d,rfl⟩:∃ a b c d,xs=[a,b,c,d] := by
   rcases xs with _|⟨a,_|⟨b,_|⟨c,_|⟨d,_|⟨e,rest⟩⟩⟩⟩⟩ <;> simp at hz ⊢
 simp only [getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ] at hn hs ht hvs hh
 subst a b c d
 exact ⟨n,s,t,vs,rfl,hsp,htp,hvn,hh⟩
end LoomE4.ShelfGraph
