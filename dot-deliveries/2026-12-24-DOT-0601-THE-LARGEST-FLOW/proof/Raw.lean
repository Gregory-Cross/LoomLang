import Shelf4.Flow.Meaning
namespace LoomE4.FlowShelf
open FlowGenerated
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
@[simp] theorem pick_flag (b:Bool)(y z:Option Value) : pick (flag b) y z=if b then y else z := by cases b <;> rfl
@[simp] theorem pick_one (y z:Option Value) : pick (.nat 1) y z=y := rfl
@[simp] theorem pick_zero (y z:Option Value) : pick (.nat 0) y z=z := rfl
@[simp] theorem sub_one_succ (n:Nat) : (primEvent .sub (.nat (n+1)) (.nat 1)).2=.nat n := rfl
@[simp] theorem plus_nat (a b:Nat) : plus (.nat a) (.nat b)=.nat (a+b) := rfl
@[simp] theorem get_tuple (xs:List Value)(i:Nat) : get (.tuple xs) i = (xs[i]?).getD .none := by
 unfold get getEvent
 cases h:xs[i]? <;> simp [h]
@[simp] theorem size_tuple (xs:List Value) : size (.tuple xs)=.nat xs.length := rfl
theorem eqV_yes {a b:Value} : eqV a b=.nat 1 ↔ ∃ x:Nat,a=.nat x ∧ b=.nat x := by
 cases a <;> cases b <;> simp [eqV,flag,Value.none,option,Value.empty]
 exact eq_comm
theorem ltV_yes {a b:Value} : ltV a b=.nat 1 ↔ ∃ x y:Nat,a=.nat x ∧ b=.nat y ∧ x<y := by
 cases a <;> cases b <;> simp [ltV,flag,Value.none,option,Value.empty]
theorem leV_yes {a b:Value} : leV a b=.nat 1 ↔ ∃ x y:Nat,a=.nat x ∧ b=.nat y ∧ x≤y := by
 cases a <;> cases b <;> simp [leV,flag,Value.none,option,Value.empty]
theorem pick_yes {x:Value}{y:Option Value} : pick x y (some (.nat 0))=some (.nat 1) ↔ x=.nat 1 ∧ y=some (.nat 1) := by
 cases x <;> simp [pick,Value.none,option,Value.empty]
 rename_i n
 split <;> simp_all
theorem size_nat {x:Value}{n:Nat} (h:size x=.nat n) : ∃ xs, x=.tuple xs ∧ xs.length=n := by
 cases x <;> simp [size,lengthEvent,Value.none,option,Value.empty] at h ⊢
 exact h
theorem edgeV_yes {e:Value}{n:Nat} :
 edgeV e (.nat n)=some (.nat 1) ↔ ∃ u v c f:Nat,e=.tuple [.nat u,.nat v,.nat c,.nat f] ∧ u<n ∧ v<n ∧ f≤c := by
 constructor
 · intro h
   simp only [edgeV,pick_yes] at h
   rcases h with ⟨ha,hb,hc,hd,_⟩
   obtain ⟨x,hsize,hx⟩:=eqV_yes.mp ha
   cases hx
   obtain ⟨xs,rfl,hl⟩:=size_nat hsize
   obtain ⟨u,_,hu,hn,hur⟩:=ltV_yes.mp hb
   cases hn
   obtain ⟨v,_,hv,hn,hvr⟩:=ltV_yes.mp hc
   cases hn
   obtain ⟨f,c,hf,hc,hfc⟩:=leV_yes.mp hd
   rcases xs with _|⟨a,_|⟨b,_|⟨c',_ |⟨d,rest⟩⟩⟩⟩ <;> simp at hl
   have hr:rest=[] := by simpa using hl
   subst rest
   simp at hu hv hf hc
   subst a b c' d
   exact ⟨u,v,c,f,rfl,hur,hvr,hfc⟩
 · rintro ⟨u,v,c,f,rfl,hu,hv,hf⟩
   simp [edgeV,eqV,ltV,leV,flag,hu,hv,hf]
def edgesR (E n:Value) : Nat→Option Value
 | 0=>some (.nat 1)
 | k+1=>(edgeV (get E k) n).bind fun v=>pick v (edgesR E n k) (some (.nat 0))
theorem allEdges_mean (E n:Value)(k:Nat): program.value 5 [E,.nat k,n]=edgesR E n k := by
 induction k with
 | zero=>rw [allEdges_value,body_allEdges];simp [ev_if,ev_loc,ev_call,ev_lit,evs,eq_mean,eqV,flag,edgesR]
 | succ k ih=>
   rw [allEdges_value,body_allEdges]
   simp [ev_if,ev_loc,ev_call,ev_let,ev_prim,ev_lit,ev_get,evs,eq_mean,eqV,flag,pick,edge_mean,ih,edgesR,get]
end LoomE4.FlowShelf
