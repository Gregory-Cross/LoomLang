import PackedProgram
namespace LoomE4.PackedShelf
open LoomE4 PackedGenerated
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false

def flag : Bool → Value | true => .nat 1 | false => .nat 0
@[simp] theorem flag_false : flag false=.nat 0 := rfl
@[simp] theorem flag_true : flag true=.nat 1 := rfl
def eqB : Value→Value→Bool
  | .nat a,.nat b => a==b
  | _,_ => false

def getV (x : Value) (i : Nat) : Value := (getEvent x (.nat i)).2
def size (x : Value) : Value := (lengthEvent x).2
theorem getV_def (x : Value) (i : Nat) : getV x i=(getEvent x (.nat i)).2 := rfl

theorem eqResult_mean (a b : Value) :
  program.value 0 [(primEvent .compare a b).2]=some (flag (eqB a b)) := by
  rw [eqResult_value,body_eqResult]
  cases a <;> cases b <;> simp [primEvent,orderOf,order,firstMatch,fitHead,Pattern.fit,Value.none,Value.empty,option,eqB,flag,ev]
  rename_i a b
  by_cases h:a=b
  · subst b; simp [flag,ev]
  · have hb : (a==b)=false := by simpa [beq_iff_eq] using h
    by_cases hl:a<b <;> simp [hl,h,hb,flag,ev]

theorem flag_nat (b : Bool) : flag b = .nat (if b then 1 else 0) := by cases b <;> rfl
def digit (x i : Nat) : Nat := (x >>> i) &&& 1

theorem bit_mean (x i : Nat) : program.value 2 [.nat x,.nat i] = some (.nat (digit x i)) := by
  rw [bit_value,body_bit];rfl

theorem digit_eq (x i : Nat) : digit x i = if x.testBit i then 1 else 0 := by
  simp only [digit,Nat.and_one_is_mod,Nat.shiftRight_eq_div_pow,Nat.testBit_eq_decide_div_mod_eq]
  by_cases h : x/2^i%2=1
  · simp [h]
  · have h' : x/2^i%2=0 := by have := Nat.mod_lt (x/2^i) (by decide : 0<2); omega
    simp [h']
@[simp] theorem eqResult_order0 : program.value 0 [.case order 0 .empty]=some (.nat 0) := by rw [eqResult_value,body_eqResult];rfl
@[simp] theorem eqResult_order1 : program.value 0 [.case order 1 .empty]=some (.nat 1) := by rw [eqResult_value,body_eqResult];rfl
@[simp] theorem eqResult_order2 : program.value 0 [.case order 2 .empty]=some (.nat 0) := by rw [eqResult_value,body_eqResult];rfl
@[simp] theorem eqResult_order0_explicit : program.value 0 [.case ⟨"order",3⟩ 0 .empty]=some (.nat 0) := eqResult_order0
@[simp] theorem eqResult_order1_explicit : program.value 0 [.case ⟨"order",3⟩ 1 .empty]=some (.nat 1) := eqResult_order1
@[simp] theorem eqResult_order2_explicit : program.value 0 [.case ⟨"order",3⟩ 2 .empty]=some (.nat 0) := eqResult_order2
@[simp] theorem compare_one_one : (primEvent .compare (.nat 1) (.nat 1)).2=.case order 1 .empty := rfl
@[simp] theorem compare_zero_one : (primEvent .compare (.nat 0) (.nat 1)).2=.case order 0 .empty := rfl
@[simp] theorem compare_one_zero : (primEvent .compare (.nat 1) (.nat 0)).2=.case order 2 .empty := rfl
@[simp] theorem compare_zero_zero : (primEvent .compare (.nat 0) (.nat 0)).2=.case order 1 .empty := rfl
@[simp] theorem bxor_flags (a b : Bool) : (primEvent .bxor (flag a) (flag b)).2=flag (a != b) := by cases a<;>cases b<;>rfl
@[simp] theorem eq_flag_zero (b : Bool) : eqB (flag b) (.nat 0) = !b := by cases b<;>rfl
@[simp] theorem eq_flag_one (b : Bool) : eqB (flag b) (.nat 1) = b := by cases b<;>rfl
@[simp] theorem shr_tuple (xs : List Value) (r : Nat) : (primEvent .shr (.tuple xs) (.nat r)).2=.none := rfl
@[simp] theorem shr_case (c : Choice) (j : Nat) (x : Value) (r : Nat) : (primEvent .shr (.case c j x) (.nat r)).2=.none := rfl
@[simp] theorem band_val (x y : Nat) : (primEvent .band (.nat x) (.nat y)).2 = .nat (x&&&y) := rfl
@[simp] theorem bor_val (x y : Nat) : (primEvent .bor (.nat x) (.nat y)).2 = .nat (x|||y) := rfl
@[simp] theorem bxor_val (x y : Nat) : (primEvent .bxor (.nat x) (.nat y)).2 = .nat (x^^^y) := rfl
@[simp] theorem shr_val (x y : Nat) : (primEvent .shr (.nat x) (.nat y)).2 = .nat (x>>>y) := rfl
@[simp] theorem shl_val (x y : Nat) : (primEvent .shl (.nat x) (.nat y)).2 = .nat (x<<<y) := rfl
theorem cmp_nat (x y : Nat) : (primEvent .compare (.nat x) (.nat y)).2 = .case order (if x<y then 0 else if x=y then 1 else 2) .empty := rfl
@[simp] theorem cmp_zero_succ (x : Nat) : (primEvent .compare (.nat (x+1)) (.nat 0)).2=.case order 2 .empty := by
  simp [primEvent,orderOf,order,show ¬x+1<0 by omega,show x+1≠0 by omega]
@[simp] theorem sub_one_succ (x : Nat) : (primEvent .sub (.nat (x+1)) (.nat 1)).2=.nat x := rfl
@[simp] theorem flag_cmp_one (b : Bool) : (primEvent .compare (flag b) (.nat 1)).2=.case order (if b then 1 else 0) .empty := by cases b <;> rfl
@[simp] theorem bor_flags (a b : Bool) : (primEvent .bor (flag a) (flag b)).2=flag (a||b) := by cases a<;>cases b<;>rfl
@[simp] theorem digit_val (x i : Nat) : (.nat (digit x i) : Value)=flag (x.testBit i) := by
  rw [digit_eq]; cases x.testBit i <;> rfl
@[simp] theorem eqB_none_left (v : Value) : eqB .none v=false := by cases v<;>rfl
@[simp] theorem eqB_none_right (v : Value) : eqB v .none=false := by cases v<;>rfl
@[simp] theorem eqB_tuple_left (xs : List Value) (v : Value) : eqB (.tuple xs) v=false := by cases v<;>rfl
@[simp] theorem eqB_case_left (c : Choice) (j : Nat) (w v : Value) : eqB (.case c j w) v=false := by cases v<;>rfl
@[simp] theorem eq_nat_flag (a b : Nat) : eqB (.nat a) (.nat b)=decide (a=b) := by
  by_cases h:a=b <;> simp [eqB,h]

/-- Exact content model of the actual descending loop, including wrong-kind row/mate. -/
def rawLoop (r : Nat) (G M : Value) (A B : Nat) : Nat → Nat → Bool
  | 0,used => decide (B&&&used=B)
  | i+1,used =>
    match getV G i,getV M i with
    | .nat row,.nat m =>
      if row>>>r=0 && (A.testBit i || decide (row&&&B=row)) then
        if m<r then
          if row.testBit m && !used.testBit m && (A.testBit i != B.testBit m) then
            rawLoop r G M A B i (used||| (1<<<m))
          else false
        else if m=r then
          if A.testBit i then false else rawLoop r G M A B i used
        else false
      else false
    | _,_ => false

theorem loop_mean (r : Nat) (G M : Value) (A B k used : Nat) :
  program.value 3 [.nat r,G,M,.nat A,.nat B,.nat k,.nat used] =
    some (flag (rawLoop r G M A B k used)) := by
  induction k generalizing used with
  | zero =>
    rw [loop_value,body_loop]
    simp [ev,evs,evArms,evElse,eqResult_mean,rawLoop,order]
  | succ i ih =>
    rw [loop_value,body_loop]
    simp only [ev,evs,evArms,evElse,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,
      cmp_zero_succ,sub_one_succ,order,reduceIte,reduceCtorEq,not_false_eq_true,bit_mean]
    simp only [←getV_def]
    generalize hg : getV G i = row
    generalize hm : getV M i = m
    cases row <;> cases m <;> simp [rawLoop,hg,hm,eqResult_mean,bit_mean,ev,evs,evArms,evElse,order,ih]
    case nat.nat row m =>
      rw [cmp_nat m r]
      by_cases hl : m<r <;> by_cases he : m=r
      · omega
      · simp [hl,he,order,eqResult_mean,ih]
        by_cases hs : row>>>r=0 <;> by_cases hc : row&&&B=row <;>
          cases ha : A.testBit i <;> cases hb : B.testBit m <;> cases hm' : row.testBit m <;>
          cases hu : used.testBit m <;> simp [hs,hc,ha,hb,hm',hu,flag,eqResult_mean,ih,order]
      · simp [hl,he,order,eqResult_mean,ih]
        by_cases hs : row>>>r=0 <;> by_cases hc : row&&&B=row <;>
          cases ha : A.testBit i <;> simp [hs,hc,ha,flag,ih]
      · simp [hl,he,order,flag]

