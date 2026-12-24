import NetProgram
import MaskMath
import Network
namespace LoomE4.Net600
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
open _root_.Net600
open Mask600
def ebit (a b:Value):Nat := match a,b with | .nat a,.nat b=>if a=b then 1 else 0 | _,_=>0
def lbit (a b:Value):Nat := match a,b with | .nat a,.nat b=>if a<b then 1 else 0 | _,_=>0
theorem eq_sem (x y:Value):program.value 2 [x,y]=some (.nat (ebit x y)) := by
  rw [sem_eq,frame_eq]
  simp only [Option.bind_some,val_eqResult,rules_eqResult,firstMatch,fitHead]
  cases x <;> cases y <;> try rfl
  rename_i a b
  by_cases h:a<b
  · simp [primEvent,orderOf,order,Value.empty,Pattern.fit,fitHead,firstMatch,ev,ebit,h,Nat.ne_of_lt h]
  · by_cases he:a=b <;> simp [primEvent,orderOf,order,Value.empty,Pattern.fit,fitHead,firstMatch,ev,ebit,h,he]
theorem lt_sem (x y:Value):program.value 3 [x,y]=some (.nat (lbit x y)) := by
  rw [sem_lt,frame_lt]
  simp only [Option.bind_some,val_ltResult,rules_ltResult,firstMatch,fitHead]
  cases x <;> cases y <;> try rfl
  rename_i a b
  by_cases h:a<b
  · simp [primEvent,orderOf,order,Value.empty,Pattern.fit,fitHead,firstMatch,ev,lbit,h]
  · by_cases he:a=b <;> simp [primEvent,orderOf,order,Value.empty,Pattern.fit,fitHead,firstMatch,ev,lbit,h,he]
theorem guard_nat (a:Nat) (yes no:Option Value):
  onOrder (primEvent .compare (.nat a) (.nat 1)).2 (fun _=>yes) no = if a=1 then yes else no := by
  by_cases h:a<1
  · simp [primEvent,orderOf,order,onOrder,h,Nat.ne_of_lt h]
  · by_cases he:a=1 <;> simp [primEvent,orderOf,order,onOrder,h,he]

theorem shl_nat (a b:Nat):(primEvent .shl (.nat a) (.nat b)).2=.nat (a<<<b):=rfl
theorem shr_nat (a b:Nat):(primEvent .shr (.nat a) (.nat b)).2=.nat (a>>>b):=rfl
theorem bor_nat (a b:Nat):(primEvent .bor (.nat a) (.nat b)).2=.nat (a|||b):=rfl
theorem band_nat (a b:Nat):(primEvent .band (.nat a) (.nat b)).2=.nat (a&&&b):=rfl
theorem bxor_nat (a b:Nat):(primEvent .bxor (.nat a) (.nat b)).2=.nat (a^^^b):=rfl
theorem one_shl (n:Nat):1<<<n=2^n:=by rw [Nat.shiftLeft_eq];simp
macro "body" sem:ident fr:ident : tactic => `(tactic|
 (rw [$sem:ident,$fr:ident]; simp only [Option.bind_some,Option.bind_assoc,eq_sem,lt_sem,guard_nat,ebit,lbit,add_nat,sub_nat,shl_nat,shr_nat,bor_nat,band_nat,bxor_nat,one_shl]))
theorem repeat_sem (N span v:Nat) (hs:0<span):
    program.value 4 [.nat v,.nat span,.nat N] = some (.nat (Mask600.repeatMask N span v)) := by
  body sem_repeat frame_repeat
  rw [Mask600.repeatMask]
  by_cases h:span<N
  · simp [h,hs]
    exact repeat_sem N (span+span) (v|||(v<<<span)) (by omega)
  · simp [h]
termination_by N-span
decreasing_by omega

theorem column_sem (n i:Nat):
    program.value 5 [.nat (2^i),.nat (2^n)] = some (.nat (Mask600.makeColumn n i)) := by
  body sem_column frame_column
  exact repeat_sem _ _ _ (by have h:=Nat.two_pow_pos i;omega)

def linked : List Nat→Value
 | []=>.tuple []
 | x::xs=>.tuple [.nat x,linked xs]
def starts (n:Nat):List Nat := (List.range n).map (Mask600.makeColumn n)

theorem linked_head (x:Nat) (xs:List Nat):(getEvent (linked (x::xs)) (.nat 0)).2=.nat x:=rfl
theorem linked_tail (x:Nat) (xs:List Nat):(getEvent (linked (x::xs)) (.nat 1)).2=linked xs:=rfl
theorem build_sem (N n:Nat) (xs:List Nat):
    program.value 6 [.nat n,.nat (2^N),linked xs] =
      some (linked ((List.range n).map (Mask600.makeColumn N) ++ xs)) := by
  induction n generalizing xs with
  | zero=>
    body sem_build frame_build
    simp [linked]
  | succ n ih=>
    body sem_build frame_build
    simp only [Nat.succ_ne_zero,if_false,Nat.reduceEqDiff,Option.bind_some,Nat.add_sub_cancel]
    rw [column_sem N n]
    simp only [Option.bind_some]
    rw [show Value.tuple [.nat (Mask600.makeColumn N n),linked xs]=linked (Mask600.makeColumn N n::xs) by rfl,ih]
    simp [List.range_succ,List.map_append,List.append_assoc]

theorem at_sem (xs:List Nat) (i:Nat) (hi:i<xs.length):
    program.value 7 [linked xs,.nat i]=some (.nat (_root_.Net600.read xs i)) := by
  induction xs generalizing i with
  | nil=>simp at hi
  | cons x xs ih=>
    cases i with
    | zero=>body sem_at frame_at; simp [linked_head,_root_.Net600.read]
    | succ i=>
      body sem_at frame_at
      simp only [Nat.succ_ne_zero,if_false,Nat.reduceEqDiff,Option.bind_some,Nat.add_sub_cancel,linked_tail]
      exact ih i (by simpa using hi)
theorem put_sem (xs:List Nat) (i v:Nat) (hi:i<xs.length):
    program.value 8 [linked xs,.nat i,.nat v]=some (linked (xs.set i v)) := by
  induction xs generalizing i with
  | nil=>simp at hi
  | cons x xs ih=>
    cases i with
    | zero=>body sem_put frame_put; simp only [if_pos rfl,ite_true,Option.bind_some,linked_tail]; rfl
    | succ i=>
      body sem_put frame_put
      simp only [Nat.succ_ne_zero,if_false,Nat.reduceEqDiff,Option.bind_some,Nat.add_sub_cancel,linked_tail,linked_head]
      rw [ih i (by simpa using hi)]
      rfl

theorem step_sem (xs:List Nat) (i j:Nat) (hi:i<xs.length) (hj:j<xs.length):
    program.value 9 [linked xs,.nat i,.nat j] =
      some (linked (_root_.Net600.stepPacked (i,j) xs)) := by
  body sem_step frame_step
  rw [at_sem xs i hi]
  simp only [Option.bind_some]
  rw [at_sem xs j hj]
  simp only [Option.bind_some,band_nat,bor_nat]
  rw [put_sem xs i _ hi]
  simp only [Option.bind_some]
  rw [put_sem _ j _ (by simpa using hj)]
  rfl
#print axioms repeat_sem
#print axioms build_sem
#print axioms step_sem
end LoomE4.Net600
