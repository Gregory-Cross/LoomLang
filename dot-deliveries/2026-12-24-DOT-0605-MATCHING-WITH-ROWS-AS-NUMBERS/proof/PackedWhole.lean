import PackedMeaning
import MatchingForm605
namespace LoomE4.PackedShelf
open LoomE4 PackedGenerated
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false

theorem size_def (x : Value) : size x=(lengthEvent x).2 := rfl
@[simp] theorem size_nat (x : Nat) : size (.nat x)=.none := rfl
@[simp] theorem size_case (c : Choice) (j : Nat) (x : Value) : size (.case c j x)=.none := rfl
@[simp] theorem size_tuple (xs : List Value) : size (.tuple xs)=.nat xs.length := rfl
@[simp] theorem eqB_tuple_right (v : Value) (xs : List Value) : eqB v (.tuple xs)=false := by cases v<;>rfl
@[simp] theorem eqB_case_right (v : Value) (c : Choice) (j : Nat) (x : Value) : eqB v (.case c j x)=false := by cases v<;>rfl
@[simp] theorem getV_in (xs : List Value) (i : Nat) (h : i<xs.length) : getV (.tuple xs) i=xs[i] := by
  simp [getV,getEvent,List.getElem?_eq_getElem,h]

def rawMain (x : Value) : Bool :=
  if eqB (size x) (.nat 6) then
    match getV x 0,getV x 1,getV x 2,getV x 3,getV x 4,getV x 5 with
    | .nat l,.nat r,.tuple G,.tuple M,.nat A,.nat B =>
      decide (G.length=l) && decide (M.length=l) && decide (A>>>l=0) && decide (B>>>r=0) &&
      rawLoop r (.tuple G) (.tuple M) A B l 0
    | _,_,_,_,_,_ => false
  else false

theorem fields6 (xs : List Value) (h:xs.length=6) :
    ∃ a b c d e f,xs=[a,b,c,d,e,f] := by
  cases xs with
  | nil=>simp at h
  | cons a xs=>cases xs with
    | nil=>simp at h
    | cons b xs=>cases xs with
      | nil=>simp at h
      | cons c xs=>cases xs with
        | nil=>simp at h
        | cons d xs=>cases xs with
          | nil=>simp at h
          | cons e xs=>cases xs with
            | nil=>simp at h
            | cons f xs=>
              have hz:xs.length=0:=by simp only [List.length_cons] at h;omega
              obtain rfl:=List.length_eq_zero_iff.1 hz
              exact ⟨a,b,c,d,e,f,rfl⟩

theorem main_mean (x : Value) :
  program.value 4 [x]=some (flag (rawMain x)) := by
  rw [main_value,body_main]
  simp only [ev,evs,evArms,evElse,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,
    ←getV_def,←size_def,eqResult_mean,flag_cmp_one,order,reduceIte,reduceCtorEq,not_false_eq_true]
  cases x with
  | nat n => simp [rawMain]
  | case c j v => simp [rawMain]
  | tuple xs =>
    by_cases h : xs.length=6
    · obtain ⟨a,b,c,d,e,f,rfl⟩:=fields6 xs h
      simp only [size_tuple,List.length_cons,List.length_nil,Nat.reduceAdd,eq_nat_flag,decide_true,ite_true,
        getV_in]
      -- shape guards are evaluated in written order; eliminate the wrong-kind cases early.
      simp [rawMain,getV,getEvent,eqResult_mean,ev,evs,evArms,evElse,order]
      cases a <;> cases c <;> simp [eqB, lengthEvent,Value.none,rawMain,flag,ev,evs,evArms,evElse,order]
      all_goals cases d <;> simp [eqB,lengthEvent,Value.none,flag,ev,evs,evArms,evElse,order]
      all_goals cases b <;> simp [eqB,Value.none,flag,ev,evs,evArms,evElse,order]
      all_goals cases e <;> simp [eqB,Value.none,flag,ev,evs,evArms,evElse,order]
      all_goals cases f <;> simp [eqB,Value.none,flag,ev,evs,evArms,evElse,order,loop_mean]
      all_goals simp [Value.none,option,eqB] at *
      case nat.tuple.tuple.nat.nat.nat l gs ms r A B =>
        by_cases hG:gs.length=l <;> by_cases hM:ms.length=l <;> by_cases hA:A>>>l=0 <;> by_cases hB:B>>>r=0 <;>
          simp [hG,hM,hA,hB,flag]
    · simp [rawMain,h]

#print axioms loop_mean
end LoomE4.PackedShelf
