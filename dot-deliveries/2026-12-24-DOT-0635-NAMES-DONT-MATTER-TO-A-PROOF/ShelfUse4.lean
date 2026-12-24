import Names4
import Prefix4
import Shelf4.Meaning
namespace LoomE4.ShelfUse635
open Names635 Prefix635
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000
def swap (a b x:String):String:=if x=a then b else if x=b then a else x
theorem swap_twice (a b:String)(h:a≠b)(x:String):swap a b (swap a b x)=x := by
 unfold swap
 by_cases ha:x=a
 · subst x;simp [h,Ne.symm h]
 · by_cases hb:x=b
   · subst x;simp [h,Ne.symm h]
   · simp [ha,hb]
theorem swap_inj (a b:String)(h:a≠b){x y:String}(he:swap a b x=swap a b y):x=y := by
 have hh:=congrArg (swap a b) he
 simpa [swap_twice a b h] using hh
def rename : Rename :=
 ⟨swap "main" "other",swap "sum" "total",swap_inj _ _ (by decide),swap_inj _ _ (by decide),rfl,rfl⟩
def aBody:Expr:=.prim ⟨"main","sum"⟩ .add (.loc ⟨"main","left"⟩ 0) (.lit ⟨"main","right"⟩ (.nat 2))
def aDef:Def:=⟨"main",1,.plain aBody⟩
def addP:Program:=⟨[],[aDef],0⟩
def maxBody:Expr:=.caseOf ⟨"main","look"⟩
 (.prim ⟨"main","test"⟩ .compare (.loc ⟨"main","a"⟩ 0) (.lit ⟨"main","b"⟩ (.nat 6)))
 order [(0,.lit ⟨"main","low"⟩ (.nat 6))] (some (.loc ⟨"main","rest"⟩ 0))
def maxDef:Def:=⟨"main",1,.plain maxBody⟩
def maxP:Program:=⟨[],[maxDef],0⟩
def extra:List Def:=[⟨"new1",1,.plain (.loc ⟨"new1","x"⟩ 0)⟩,⟨"new2",1,.plain (.call ⟨"new2","tail"⟩ 1 [.loc ⟨"new2","x"⟩ 0])⟩]
def addRenamed:Program:=program rename addP
def maxExtended:Program:=extend maxP extra
theorem add_val (n:Nat):addP.value 0 [.nat n]=some (.nat (n+2)) := by
 rw [value_plain (d:=aDef) rfl rfl]
 rfl
theorem max_val (n:Nat):maxP.value 0 [.nat n]=some (.nat (max n 6)) := by
 rw [value_plain (d:=maxDef) rfl rfl]
 simp [maxDef,maxBody,ev,evArms,evElse,primEvent,orderOf,order,Value.empty]
 by_cases h:n<6
 · have hl:n≤6:=by omega
   simp [show ¬6≤n by omega,Nat.max_eq_right hl]
 · by_cases he:n=6
   · subst n;simp
   · have hl:6≤n:=by omega
     simp [h,he,Nat.max_eq_left hl]
theorem add_before (n:Nat){σ k o v}(h:Runs addP σ (.nat n) k o)(hv:o.result=.returned v):v=.nat (n+2) :=
 Option.some.inj ((value_of_run h hv).symm.trans (add_val n))
theorem max_before (n:Nat){σ k o v}(h:Runs maxP σ (.nat n) k o)(hv:o.result=.returned v):v=.nat (max n 6) :=
 Option.some.inj ((value_of_run h hv).symm.trans (max_val n))
theorem add_after (n:Nat){σ k o v}(h:Runs addRenamed (schedule rename σ) (.nat n) k o)(hv:o.result=.returned v):v=.nat (n+2) := by
 obtain ⟨p,hp,he⟩:=runs_back rename h
 rw [he] at hv
 change ending rename p.result=.returned v at hv
 have hr:∀ e:End,ending rename e=.returned v→e=.returned v := by intro e h;cases e <;> cases h;rfl
 exact add_before n hp (hr _ hv)
theorem max_closed:Closed maxP := by simp [Closed,maxP,maxDef,maxBody,closed,closedArms,closedElse,closedBody]
theorem max_after (n:Nat){σ k o v}(h:Runs maxExtended σ (.nat n) k o)(hv:o.result=.returned v):v=.nat (max n 6) :=
 max_before n ((prefix_runs maxP extra max_closed σ (.nat n) k o).1 h) hv
#print axioms add_before
#print axioms add_after
#print axioms max_before
#print axioms max_after
end LoomE4.ShelfUse635
