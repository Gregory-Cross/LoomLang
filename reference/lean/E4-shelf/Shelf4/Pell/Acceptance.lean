import Shelf4.Pell.Loop
import Shelf4.Pell.Shape
import Shelf4.Pell.Main
import Shelf4.Pell.Invariant
/-
Program 10 of edition 4: exactly which inputs get the yes, and that x and y are then the least solution (`smallestRun`).
-/
namespace LoomE4.ShelfPell
open LoomE3.Pell LoomE3.Pell501
set_option maxRecDepth 30000
set_option maxHeartbeats 2000000
set_option linter.unusedSimpArgs false
theorem finish_iff_answer (d a0 i x y mode:Nat) :
    program.value 3 [.nat x,.nat y,.nat (state d a0 i).p,.nat (state d a0 i).q,.nat (1-i%2),.nat mode] = some yes ↔
    mode=0 ∧ answer d a0 (i+1)=(x,y) := by
  rw [finish_yes,answer,parityNext,Nat.add_sub_cancel]
  split <;> simp [Nat.two_mul,Nat.add_mul] <;> omega

theorem loopSound (d a0 x y mode:Nat) (per:List Value) (i:Nat)
    (hf:floorBound d a0) (hi:i<per.length)
    (h:program.value 4 (stateArgs d a0 x y mode per i)=some yes) :
    mode=0 ∧ ∃ rs:List LoomE3.Pell501.Row, per.drop i=rs.map pv ∧ checkedRows d a0 (state d a0 i) rs ∧ answer d a0 per.length=(x,y) := by
  rcases hb:before d a0 i with ⟨p2,p1,q2,q1⟩
  have hconv:=convergentUpdate d a0 i
  rw [hb] at hconv
  simp only at hconv
  simp only [stateArgs,hb] at h
  obtain ⟨⟨m,z,a⟩,hr⟩:=loop_shape d a0 per i _ _ _ p2 p1 q2 q1 (i%2) mode x y hi h
  rw [loop_typed d a0 per i _ _ _ p2 p1 q2 q1 (i%2) mode x y m z a hr] at h
  unfold loopStepValue at h
  split at h
  · rename_i hrow
    have hrow':rowOK d a0 (state d a0 i) (m,z,a):=hrow
    have hhead:per[i]=pv (m,z,a):=by rw [List.getElem?_eq_getElem hi] at hr; simpa using hr
    split at h
    · rename_i hlast
      split at h
      · rename_i hfinal
        rw [hconv.1,hconv.2] at h
        obtain ⟨hmode,hans⟩:=(finish_iff_answer d a0 i x y mode).1 h
        refine ⟨hmode,[(m,z,a)],?_,?_,by rwa [hlast] at hans⟩
        · rw [List.drop_eq_getElem_cons hi,hhead,hlast,List.drop_length]; rfl
        · exact ⟨hrow',by simp [hfinal.1,hfinal.2.1,hfinal.2.2]⟩
      · simp [yes,no,truth,Value.empty] at h
    · rename_i hlast
      split at h
      · rename_i hz
        have hnext:=stateArgs_step d a0 x y mode per i m z a hf hrow'
        rw [hb] at hnext
        rw [hnext] at h
        obtain ⟨hmode,rs,hrest,hrows,hans⟩:=loopSound d a0 x y mode per (i+1) hf (by omega) h
        refine ⟨hmode,(m,z,a)::rs,?_,?_,hans⟩
        · rw [List.drop_eq_getElem_cons hi,hhead,hrest]; rfl
        · cases rs with
          | nil => exact False.elim hrows
          | cons r rs => exact ⟨hrow',hz,hrows⟩
      · simp [yes,no,truth,Value.empty] at h
  · simp [yes,no,truth,Value.empty] at h
termination_by per.length-i

theorem loopComplete (d a0 x y:Nat) (per:List Value) (i:Nat)
    (hf:floorBound d a0) (hi:i<per.length) (rs:List LoomE3.Pell501.Row)
    (hrest:per.drop i=rs.map pv) (hrows:checkedRows d a0 (state d a0 i) rs)
    (hans:answer d a0 per.length=(x,y)) :
    program.value 4 (stateArgs d a0 x y 0 per i)=some yes := by
  rcases hb:before d a0 i with ⟨p2,p1,q2,q1⟩
  have hconv:=convergentUpdate d a0 i
  rw [hb] at hconv
  simp only at hconv
  simp only [stateArgs,hb]
  cases rs with
  | nil => exact False.elim hrows
  | cons r rs =>
    rcases r with ⟨m,z,a⟩
    rw [List.drop_eq_getElem_cons hi,List.map_cons,List.cons.injEq] at hrest
    obtain ⟨hhead,hrest⟩:=hrest
    have hr:per[i]?=some (pv (m,z,a)):=by rw [List.getElem?_eq_getElem hi,hhead]
    rw [loop_typed d a0 per i _ _ _ p2 p1 q2 q1 (i%2) 0 x y m z a hr]
    unfold loopStepValue
    cases rs with
    | nil =>
      obtain ⟨hrow,hfin⟩:=hrows
      have hrow':rowCheck d a0 (state d a0 i).m (state d a0 i).z (state d a0 i).a m z a:=hrow
      have hlast:i+1=per.length:=by have hh:=congrArg List.length hrest; simp at hh; omega
      have hfin':m=a0 ∧ z=1 ∧ a=2*a0:=by simpa using hfin
      rw [ite_eq_left hrow',ite_eq_left hlast,ite_eq_left hfin',hconv.1,hconv.2]
      apply (finish_iff_answer d a0 i x y 0).2
      exact ⟨rfl,by rwa [hlast]⟩
    | cons r rs =>
      obtain ⟨hrow,hz,hcheck⟩:=hrows
      have hrow':rowCheck d a0 (state d a0 i).m (state d a0 i).z (state d a0 i).a m z a:=hrow
      have hnext:i+1<per.length:=by have hh:=congrArg List.length hrest; simp at hh; omega
      rw [ite_eq_left hrow',ite_eq_right (by omega : i+1≠per.length),ite_eq_left hz]
      have he:=stateArgs_step d a0 x y 0 per i m z a hf hrow
      rw [hb] at he
      rw [he]
      exact loopComplete d a0 x y per (i+1) hf hnext (r::rs) hrest hcheck hans
termination_by per.length-i

theorem positive_iff (v:Value) :
    program.value program.entry [v]=some yes ↔
    ∃ d a0 x y rs, v=inputV d a0 x y rs ∧ 0<a0 ∧ floorBound d a0 ∧ checkedRows d a0 (LoomE3.Pell.start a0) rs ∧ answer d a0 rs.length=(x,y) := by
  change program.value 5 [v]=_ ↔ _
  constructor
  · intro h
    obtain ⟨d,x,y,mode,a0,per,rfl⟩:=main_shape v h
    rw [main_typed,mainModel] at h
    split at h
    · rename_i hmain
      obtain ⟨_,ha0,hfloor,hper⟩:=hmain
      rw [←before_zero d a0 x y mode per] at h
      obtain ⟨rfl,rs,hper',hrows,hans⟩:=loopSound d a0 x y mode per 0 hfloor hper h
      simp only [List.drop_zero] at hper'
      refine ⟨d,a0,x,y,rs,?_,ha0,hfloor,hrows,?_⟩
      · simp [inputV,hper']
      · simpa [hper'] using hans
    · simp [yes,no,truth,Value.empty] at h
  · rintro ⟨d,a0,x,y,rs,rfl,ha0,hfloor,hrows,hans⟩
    have hlen:0<rs.length:=(checkedComplete d a0 rs hfloor hrows).1
    rw [inputV,main_typed,mainModel,ite_eq_left ⟨by omega,ha0,hfloor,by simpa using hlen⟩]
    rw [←before_zero d a0 x y 0 (rs.map pv)]
    exact loopComplete d a0 x y (rs.map pv) 0 hfloor (by simpa using hlen) rs (by simp) hrows (by simpa using hans)
theorem smallestRun (v:Value) {σ:Schedule} {k:Pair} {o:Outcome} (hr:Runs program σ v k o) (hy:o.result=.returned yes) :
    ∃ d a0 x y rs, v=inputV d a0 x y rs ∧ floorBound d a0 ∧ checkedRows d a0 (LoomE3.Pell.start a0) rs ∧
    0<x ∧ 0<y ∧ x*x=d*y*y+1 ∧ ∀ X Y:Nat, 0<Y → X*X=d*Y*Y+1 → y≤Y ∧ x≤X := by
  obtain ⟨d,a0,x,y,rs,hv,_,hf,hc,ha⟩:=(positive_iff v).1 (value_of_run hr hy)
  exact ⟨d,a0,x,y,rs,hv,hf,hc,checkedAnswerSmallest d a0 x y rs hf hc ha⟩
theorem acceptsAnswer (d a0 x y:Nat) (rs:List LoomE3.Pell501.Row) (ha0:0<a0) (hf:floorBound d a0)
    (hc:checkedRows d a0 (LoomE3.Pell.start a0) rs) (ha:answer d a0 rs.length=(x,y)) :
    ∃ p, Returns program (inputV d a0 x y rs) yes p :=
  returns_of_value ((positive_iff _).2 ⟨d,a0,x,y,rs,rfl,ha0,hf,hc,ha⟩)
end LoomE4.ShelfPell
