import Carried.Table.TablePrice
namespace LoomE4.TableShelf
open LoomE4
set_option maxRecDepth 10000
set_option linter.unusedSimpArgs false
def rawZeros : Nat → Value → Value
  | 0,t => t
  | n+1,t => rawZeros n (.tuple [t,t,t,t])

theorem zeros_nat (n : Nat) (t : Value) : program.value 1 [.nat n,t]=some (rawZeros n t) := by
  induction n generalizing t with
  | zero =>
    rw [zeros_value,body_zeros];rfl
  | succ n ih =>
    rw [zeros_value,body_zeros]
    simp only [ev,evs,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,primEvent,orderOf,order,
      show ¬ n+1 < 0 by omega,show n+1≠0 by omega,ite_false,ite_true,evArms,evElse]
    simp [rawZeros,ih]

theorem zeros_not_nat (n : Value) (t : Value) (h : ∀ m, n≠.nat m) :
    program.value 1 [n,t] = some .none := by
  rw [zeros_value,body_zeros]
  cases n with
  | nat m => exact (h m rfl).elim
  | case c j v => rfl
  | tuple vs => rfl

theorem writes_end (t : Value) : program.value 2 [t,cell 0 .empty]=some t := by
  rw [writes_value,body_writes];rfl
theorem reads_end (t a : Value) : program.value 3 [t,cell 0 .empty,a]=some a := by
  rw [reads_value,body_reads];rfl

theorem writes_cell (t p : Value) :
    program.value 2 [t,cell 1 p] = (rawChange t (get p 0) (get p 1)).bind (fun w=>program.value 2 [w,get p 2]) := by
  rw [writes_value,body_writes]
  have h : Pattern.fit (.con0 ⟨"list",2⟩ 0) (cell 1 p)=none := noCon0 (by decide) p
  simp only [firstMatch,fitHead_badSecond _ _ _ _ _ _ h]
  simp [cell,fitHead,Pattern.fit,ev,evs,get,change_raw]
  cases rawChange t ((getEvent p (.nat 0)).2) ((getEvent p (.nat 1)).2) <;> rfl

theorem reads_cell (t p a : Value) :
    program.value 3 [t,cell 1 p,a] = (rawRead t (get p 0)).bind (fun w=>program.value 3 [t,get p 1,(primEvent .add a w).2]) := by
  rw [reads_value,body_reads]
  have h : Pattern.fit (.con0 ⟨"list",2⟩ 0) (cell 1 p)=none := noCon0 (by decide) p
  simp only [firstMatch,fitHead_badSecond _ _ _ _ _ _ h]
  simp [cell,fitHead,Pattern.fit,ev,evs,get,read_raw]
  cases rawRead t ((getEvent p (.nat 0)).2) <;> rfl

theorem noListFit (ls t a : Value)
    (h0 : Pattern.fit (.con0 ⟨"list",2⟩ 0) ls=none)
    (h1 : Pattern.fit (.con1 ⟨"list",2⟩ 1 .var) ls=none) :
    program.value 2 [t,ls]=none ∧ program.value 3 [t,ls,a]=none := by
  rw [writes_value,body_writes,reads_value,body_reads]
  simp only [firstMatch,fitHead_badSecond _ _ _ _ _ _ h0,fitHead_badSecond _ _ _ _ _ _ h1,Option.bind_none,and_self]
theorem noList_none (t a : Value) :
    program.value 2 [t,.none]=none ∧ program.value 3 [t,.none,a]=none := by
  apply noListFit <;> rfl

def rawWrites (t : Value) : Value → Option Value
  | .case c 0 p => if c=⟨"list",2⟩ ∧ isEmpty p then some t else none
  | .case c 1 (.tuple (k::v::rs::_more)) =>
    if c=⟨"list",2⟩ then (rawChange t k v).bind fun w=>rawWrites w rs else none
  | _ => none

def rawReads (t a : Value) : Value → Option Value
  | .case c 0 p => if c=⟨"list",2⟩ ∧ isEmpty p then some a else none
  | .case c 1 (.tuple (k::rs::_more)) =>
    if c=⟨"list",2⟩ then (rawRead t k).bind fun v=>rawReads t (primEvent .add a v).2 rs else none
  | _=>none

-- A malformed list payload may obtain .none; it cannot turn that into a successful list tail.
theorem get_short (p : Value) (i : Nat) (h : ∀ xs, p = .tuple xs → xs.length≤i) : get p i = .none := by
  cases p with
  | nat n => rfl
  | case c j v => rfl
  | tuple xs =>
    have hh : xs[i]?=none := List.getElem?_eq_none (h xs rfl)
    simp [get,getEvent,hh]

theorem writes_short (t p : Value) (h : get p 2=.none) : program.value 2 [t,cell 1 p] = none := by
  rw [writes_cell,h]; cases rawChange t (get p 0) (get p 1) with
  | none=>rfl
  | some w=>exact (noList_none w .empty).1
theorem reads_short (t p a : Value) (h : get p 1=.none) : program.value 3 [t,cell 1 p,a] = none := by
  rw [reads_cell,h]; cases rawRead t (get p 0) with
  | none=>rfl
  | some w=>exact (noList_none t ((primEvent .add a w).2)).2

theorem main_raw_step (x : Value) :
  program.value 0 [x] =
    (program.value 1 [get x 0,leaf (.nat 0)]).bind (fun t =>
      (program.value 2 [t,get x 1]).bind (fun u => program.value 3 [u,get x 2,.nat 0])) := by
  rw [main_value,body_main]
  simp [ev,evs,get,leaf]
  cases program.value 1 [(getEvent x (.nat 0)).2,.case ⟨"leaf",1⟩ 0 (.nat 0)] with
  | none => rfl
  | some t => simp only [Option.bind_some]; cases program.value 2 [t,(getEvent x (.nat 1)).2] <;> rfl

end LoomE4.TableShelf
