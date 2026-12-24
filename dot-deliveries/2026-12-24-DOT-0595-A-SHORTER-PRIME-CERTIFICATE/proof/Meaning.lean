import Shelf4.Proth.Program
import Shelf4.Prime.Arithmetic
namespace LoomE4.ProthShelf
open LoomE4 ProthGenerated
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false

theorem mul_mean (a b:Nat) : program.value 0 [.nat a,.nat b]=some (.nat (a*b)) := by
  rw [mul_value,body_mul];rfl

theorem mmul_mean (a b n:Nat) : program.value 1 [.nat a,.nat b,.nat n]=some (.nat (a*b%n)) := by
  rw [mmul_value,body_mmul];rfl

theorem powbin_mean (g e n acc:Nat) (hn:1<n) (ha:acc<n) :
    program.value 3 [.nat g,.nat e,.nat n,.nat acc] = some (.nat (acc*g^e%n)) := by
  rw [powbin_value,body_powbin]
  read
  simp only [cmp_nat,shr_nat,and_nat,Nat.shiftRight_eq_div_pow,Nat.pow_one,Nat.and_one_is_mod,mmul_mean,Option.bind_some]
  by_cases he:e=0
  · subst e; simp [Nat.mod_eq_of_lt ha]
  · by_cases he1:e=1
    · subst e; simp [Nat.pow_one]
    · have h0:¬e<0:=by omega
      have h1:¬e<1:=by omega
      have hpar:¬e%2<0:=by omega
      simp only [h0,he,he1,h1,hpar,ite_false]
      rcases Nat.mod_two_eq_zero_or_one e with H | H
      · rw [H]; simp only [ite_true]
        rw [powbin_mean _ (e/2) n acc hn ha,ShelfPrime.powbin_even _ _ _ _ H]
      · rw [H]; simp only [Nat.reduceEqDiff,ite_false]
        rw [powbin_mean _ (e/2) n (acc*g%n) hn (Nat.mod_lt _ (by omega)),ShelfPrime.powbin_odd _ _ _ _ H]
termination_by e

theorem pow_mean (g e n:Nat) (hn:1<n) :
    program.value 2 [.nat g,.nat e,.nat n]=some (.nat (g^e%n)) := by
  rw [pow_value,body_pow]
  read
  rw [powbin_mean g e n 1 hn hn]
  simp

def flag : Bool → Value | true=>.nat 1 | false=>.nat 0
def eqB : Value→Value→Bool
  | .nat a,.nat b=>a==b
  | _,_=>false
def ltB : Value→Value→Bool
  | .nat a,.nat b=>decide (a<b)
  | _,_=>false
def get (x:Value)(i:Nat):Value := (getEvent x (.nat i)).2
def size (x:Value):Value := (lengthEvent x).2
@[simp] theorem band_flag (a b:Bool) : (primEvent .band (flag a) (flag b)).2=flag (a&&b) := by cases a <;> cases b <;> rfl

theorem eq_mean (a b:Value) : program.value 6 [a,b] = some (flag (eqB a b)) := by
  rw [eq_value,body_eq]
  simp only [ev,evs,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ]
  rw [eqResult_value,body_eqResult]
  cases a <;> cases b <;> simp [primEvent,orderOf,order,firstMatch,fitHead,Pattern.fit,Value.none,Value.empty,option,eqB,flag,ev]
  rename_i a b
  by_cases h:a=b
  · subst b; simp [flag,ev]
  · have hb : (a==b)=false := by simpa [beq_iff_eq] using h
    by_cases hl:a<b <;> simp [hl,h,hb,flag,ev]

theorem lt_mean (a b:Value) : program.value 7 [a,b] = some (flag (ltB a b)) := by
  rw [lt_value,body_lt]
  simp only [ev,evs,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ]
  rw [ltResult_value,body_ltResult]
  cases a <;> cases b <;> simp [primEvent,orderOf,order,firstMatch,fitHead,Pattern.fit,Value.none,Value.empty,option,ltB,flag,ev]
  rename_i a b
  by_cases h:a=b
  · subst b; simp [flag,ev]
  · by_cases hl:a<b <;> simp [hl,h,flag,ev]

def gateOK (n k e a F:Nat) : Bool :=
  decide (0<e) && (decide (0<k) && ((k%2==1) && (decide (k<F) &&
  ((n==k*F+1) && (decide (0<a) && decide (a<n))))))

def witnessOK (n a:Nat) : Bool := a^((n-1)/2)%n == n-1

theorem strong_mean (n a:Nat)(hn:1<n) :
    program.value 8 [.nat n,.nat a]=some (flag (witnessOK n a)) := by
  rw [strong_value,body_strong]
  simp [ev,evs,sub_nat,shr_nat,Nat.shiftRight_eq_div_pow,Nat.pow_one,pow_mean _ _ _ hn,eq_mean,witnessOK,eqB]

theorem gate_mean (n k e a F:Nat) :
    program.value 9 [.nat n,.nat k,.nat e,.nat a,.nat F]=
      some (flag (if gateOK n k e a F then witnessOK n a else false)) := by
  rw [gate_value,body_gate]
  simp only [ev,evs,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,
    eq_mean,lt_mean,band_flag,and_nat,Nat.and_one_is_mod,mul_nat,add_nat,eqB,ltB]
  have hg : (decide (0<e) && (decide (0<k) && ((k%2==1) && (decide (k<F) &&
      ((n==k*F+1) && (decide (0<a) && decide (a<n))))))) = gateOK n k e a F := rfl
  rw [hg]
  cases h:gateOK n k e a F with
  | false => simp [flag,primEvent,orderOf,order,evArms,evElse,ev,evs,h]
  | true =>
    have hh := h
    simp [gateOK,Bool.and_eq_true] at hh
    have hpos : 0<k*F := Nat.mul_pos hh.2.1 (by omega)
    have hn : 1<n := by omega
    simp [flag,primEvent,orderOf,order,evArms,evElse,ev,evs,h,strong_mean _ _ hn]


theorem verify_mean (n k e a:Nat) :
    program.value 10 [.nat n,.nat k,.nat e,.nat a] =
      some (flag (if gateOK n k e a (2^e) then witnessOK n a else false)) := by
  rw [verify_value,body_verify]
  simp [ev,evs,shl_nat,Nat.shiftLeft_eq,gate_mean]

def shape (x:Value) : Bool :=
  eqB (size x) (.nat 4) && (eqB (get x 0) (get x 0) &&
  (eqB (get x 1) (get x 1) && (eqB (get x 2) (get x 2) && eqB (get x 3) (get x 3))))

theorem check_step (x:Value) : program.value 11 [x] =
    if shape x then program.value 10 [get x 0,get x 1,get x 2,get x 3] else some (.nat 0) := by
  rw [check_value,body_check]
  simp only [ev,evs,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,eq_mean,band_flag]
  have hg : (eqB (lengthEvent x).2 (.nat 4) &&
    (eqB (getEvent x (.nat 0)).2 (getEvent x (.nat 0)).2 &&
    (eqB (getEvent x (.nat 1)).2 (getEvent x (.nat 1)).2 &&
    (eqB (getEvent x (.nat 2)).2 (getEvent x (.nat 2)).2 &&
      eqB (getEvent x (.nat 3)).2 (getEvent x (.nat 3)).2)))) = shape x := rfl
  rw [hg]
  cases h:shape x <;> simp [h,flag,primEvent,orderOf,order,evArms,evElse,ev,evs,get]

def input (n k e a:Nat):Value := .tuple [.nat n,.nat k,.nat e,.nat a]

theorem shape_iff (x:Value) : shape x=true ↔ ∃ n k e a:Nat,x=input n k e a := by
  constructor
  · intro h
    cases x with
    | nat n => simp [shape,size,lengthEvent,eqB,Value.none] at h
    | case c j v => simp [shape,size,lengthEvent,eqB,Value.none] at h
    | tuple vs =>
      have h' := h
      simp only [shape,Bool.and_eq_true] at h'
      have hl:vs.length=4 := by simpa [size,lengthEvent,eqB] using h'.1
      cases vs with
      | nil => simp at hl
      | cons x xs =>
        cases xs with
        | nil => simp at hl
        | cons y ys =>
          cases ys with
          | nil => simp at hl
          | cons z zs =>
            cases zs with
            | nil => simp at hl
            | cons w ws =>
              have hw:ws=[] := by simpa using hl
              subst ws
              cases x <;> cases y <;> cases z <;> cases w <;>
                simp [shape,size,get,lengthEvent,getEvent,eqB,input] at h ⊢
  · rintro ⟨n,k,e,a,rfl⟩
    simp [shape,size,get,lengthEvent,getEvent,eqB,input]

def Good (n k e a:Nat):Prop :=
  0<e ∧ 0<k ∧ k%2=1 ∧ k<2^e ∧ n=k*2^e+1 ∧ 1≤a ∧ a<n ∧ a^((n-1)/2)%n=n-1

theorem good_bool (n k e a:Nat) :
  (gateOK n k e a (2^e) && witnessOK n a)=true ↔ Good n k e a := by
  simp [gateOK,witnessOK,Good,Bool.and_eq_true, Nat.one_le_iff_ne_zero, Nat.pos_iff_ne_zero, and_assoc]

theorem typed_mean (n k e a:Nat) :
    program.value 11 [input n k e a]=some (flag (gateOK n k e a (2^e) && witnessOK n a)) := by
  rw [check_step]
  have hs : shape (input n k e a)=true := (shape_iff _).2 ⟨n,k,e,a,rfl⟩
  simp only [hs,ite_true]
  change program.value 10 [.nat n,.nat k,.nat e,.nat a]=_
  rw [verify_mean]
  cases gateOK n k e a (2^e) <;> rfl

theorem value_yes (x:Value) : program.value 11 [x]=some (.nat 1) ↔
    ∃ n k e a:Nat, x=input n k e a ∧ Good n k e a := by
  constructor
  · intro h
    by_cases hs:shape x=true
    · obtain ⟨n,k,e,a,rfl⟩ := (shape_iff x).1 hs
      rw [typed_mean] at h
      have hb:(gateOK n k e a (2^e)&&witnessOK n a)=true := by
        cases h' : (gateOK n k e a (2^e)&&witnessOK n a) <;> simp [flag,h'] at h ⊢
      exact ⟨n,k,e,a,rfl,(good_bool _ _ _ _).1 hb⟩
    · rw [check_step] at h
      simp [hs] at h
  · rintro ⟨n,k,e,a,rfl,h⟩
    rw [typed_mean,(good_bool _ _ _ _).2 h]
    rfl

end LoomE4.ProthShelf
