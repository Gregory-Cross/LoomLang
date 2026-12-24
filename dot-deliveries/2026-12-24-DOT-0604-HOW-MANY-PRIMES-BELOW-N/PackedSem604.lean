import PackedProgram604
import FoldSpec604
namespace LoomE4.Packed604
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000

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
theorem mul_nat (a b:Nat):(primEvent .mul (.nat a) (.nat b)).2=.nat (a*b):=rfl
theorem one_shl (n:Nat):1<<<n=2^n:=by rw [Nat.shiftLeft_eq];simp
macro "body604" sem:ident fr:ident : tactic => `(tactic|
 (rw [$sem:ident,$fr:ident]; simp only [Option.bind_some,Option.bind_assoc,eq_sem,lt_sem,guard_nat,ebit,lbit,add_nat,sub_nat,shl_nat,shr_nat,bor_nat,band_nat,bxor_nat,mul_nat,one_shl]))

theorem repeat_sem (N span v:Nat) (hs:0<span):
    program.value 4 [.nat v,.nat span,.nat N] = some (.nat (Periodic604.repeatMask v span N)) := by
  body604 sem_repeat frame_repeat
  rw [Periodic604.repeatMask]
  by_cases h:span<N
  · simp [h,hs]
    exact repeat_sem N (span+span) (v|||(v<<<span)) (by omega)
  · simp [h]
termination_by N-span
decreasing_by omega

theorem strike_sem (N p:Nat) (hp:0<p):
    program.value 5 [.nat p,.nat N,.nat (2^N-1)] = some (.nat (Periodic604.strike p N)) := by
  body604 sem_strike frame_strike
  rw [repeat_sem N p 1 hp]
  rfl

theorem fold_sem (N h z:Nat) (hh:0<h):
    program.value 7 [.nat z,.nat h,.nat N]=some (.nat (Fold604.fold z h N)) := by
  body604 sem_fold frame_fold
  rw [Fold604.fold]
  by_cases hc:h<N
  · simp only [hc,if_true,Nat.reduceEqDiff,Option.bind_some,and_true,hh,ite_true]
    rw [repeat_sem N (h+h) (2^h-1) (by omega)]
    simp only [Option.bind_some,band_nat,shr_nat,add_nat]
    exact fold_sem N (h+h) _ (by omega)
  · simp [hc]
termination_by N-h
decreasing_by omega

theorem check_nat (N:Nat):program.value 9 [.nat N]=program.value 8 [.nat N] := by
  body604 sem_check frame_check
  simp

theorem admitted604:program.admitted=true:=by decide +kernel
theorem screened604:program.screened=true:=by decide +kernel
#print axioms repeat_sem
#print axioms strike_sem
#print axioms fold_sem
#print axioms admitted604
#print axioms screened604
end LoomE4.Packed604
