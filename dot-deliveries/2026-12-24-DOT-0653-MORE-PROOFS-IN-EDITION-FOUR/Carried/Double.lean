import Shelf4.Reading
import Carried.ProofTools
/-
Program 06 of the shelf: is n = 2q? Its answer on every input, right or wrong in shape, and its price on two naturals.
-/
namespace LoomE4.ShelfDouble

def at_ (o : String) : Site := ⟨"main", o⟩
def yes : Value := .case truth 1 .empty
def no : Value := .case truth 0 .empty

/-- let n = p[0]; let q = p[1]; case compare(q + q, n) of order { 1 => truth.1 ; else truth.0 } -/
def look : Expr := .caseOf (at_ "look") (.prim (at_ "test") .compare (.prim (at_ "calc") .add (.loc (at_ "q1") 0) (.loc (at_ "q2") 0))
  (.loc (at_ "n1") 1)) order [(1, .lit (at_ "yes") yes)] (some (.lit (at_ "no") no))
def body : Expr := .letIn (at_ "n") (.get (at_ "readN") (.loc (at_ "p0") 0) (.lit (at_ "idx0") (.nat 0)))
  (.letIn (at_ "q") (.get (at_ "readQ") (.loc (at_ "p1") 1) (.lit (at_ "idx1") (.nat 1))) look)
def program : Program := ⟨[], [⟨"main", 1, .plain body⟩], 0⟩

/-- An input whose first two fields are the numbers n and q; further fields aren't looked at. -/
def input (n q : Nat) (more : List Value) : Value := .tuple (.nat n :: .nat q :: more)

/-- What the program returns on x: for two numbers whether n = 2q, and none if there aren't two. -/
def answer : Value → Value
  | .tuple (.nat n :: .nat q :: _) => if n = q + q then yes else no
  | _ => .none

/-- The value of the program on any input. -/
theorem value (x : Value) : program.value 0 [x] = some (answer x) := by
  rw [value_plain (e := body) rfl rfl, body, look]
  simp only [ev, evArms, evElse, List.getElem?_cons_zero, List.getElem?_cons_succ, Option.bind_some]
  have key (x y : Nat) : (match orderOf x y with
      | .case c' j v => if c' = order then if 1 = j then some yes else some no else some .none
      | _ => some .none) = some (if y = x then yes else no) := by
    unfold orderOf
    by_cases h : x < y
    · simp [h, show y ≠ x by omega]
    · by_cases h' : x = y
      · simp [h']
      · simp [h, h', show y ≠ x by omega]
  match x with
  | .nat _ | .case _ _ _ | .tuple [] | .tuple [.nat _] | .tuple [.tuple _] | .tuple [.case _ _ _] => rfl
  | .tuple (.nat n :: .nat q :: _) => exact key (q + q) n
  | .tuple (.tuple _ :: .nat _ :: _) | .tuple (.case _ _ _ :: .nat _ :: _) | .tuple (.nat _ :: .tuple _ :: _)
  | .tuple (.nat _ :: .case _ _ _ :: _) | .tuple (.tuple _ :: .tuple _ :: _) | .tuple (.tuple _ :: .case _ _ _ :: _)
  | .tuple (.case _ _ _ :: .tuple _ :: _) | .tuple (.case _ _ _ :: .case _ _ _ :: _) => rfl

/-- **Whatever run returned, with any allowance, under any schedule and on any input: the value is `answer x`.** -/
theorem answerRun {σ x k o v} (h : Runs program σ x k o) (hv : o.result = .returned v) : v = answer x := by
  have := (value x).symm.trans (value_of_run h hv)
  exact (Option.some.inj this).symm

/-- The yes means n = 2q. -/
theorem yes_iff (x : Value) : answer x = yes ↔ ∃ n q more, x = input n q more ∧ n = q + q := by
  constructor
  · intro h
    unfold answer at h
    split at h
    · split at h
      · exact ⟨_, _, _, rfl, by assumption⟩
      · simp [yes, no] at h
    · simp [yes, Value.none, option, truth] at h
  · rintro ⟨n, q, more, rfl, h⟩; exact ite_eq_left h

theorem doubleRun {σ x k o} (h : Runs program σ x k o) (hy : o.result = .returned yes) : ∃ n q more, x = input n q more ∧ n = q + q :=
  (yes_iff x).1 (answerRun h hy).symm

/-- The price on two numbers, by the digits of q, 2q and n. -/
def price (n q : Nat) : Pair :=
  let a := bits q
  let b := bits (q + q)
  let c := bits n
  ⟨15 + (5 * a + 3 + 4 * pw a a) + (b + c + 4 + 4 * pw b c + if b = c then 2 * max b c else 0), b + 2⟩

/-- With every allowance that covers the price the program returns whether n = 2q; below it the run is refused. -/
theorem whole (n q : Nat) (more : List Value) : Returns program (input n q more) (if n = q + q then yes else no) (price n q) := by
  have h : Computes program [input n q more] body (if q + q = n then yes else no) _ :=
    computes_let (computes_get_inside (computes_loc rfl) computes_lit rfl)
      (computes_let (computes_get_inside (computes_loc rfl) computes_lit rfl)
        (ProofTools.compareEQ (computes_add (computes_loc rfl) (computes_loc rfl)) (computes_loc rfl)
          (fun _ => computes_lit) (fun _ => computes_lit)))
  have h := program_returns_whole rfl rfl h
  simp only [eq_comm (a := q + q)] at h
  refine cast (congrArg _ (Pair.ext' ?_ ?_)) h
  · simp only [Pair.add_W, entryQuote, localQuote, literalQuote, addQuote, compareQuote, Quote.price, Quote.known, price, ite_self]
    split <;> simp [show bits 0 = 1 from rfl, show bits 1 = 1 from rfl] <;> omega
  · simp only [Pair.add_C, entryQuote, localQuote, literalQuote, addQuote, compareQuote, Quote.price, Quote.known, price, ite_self]
    split <;> simp <;> omega

/-- The edition lets the program in exactly with the inputs whose cases are `option`, `order` and `truth`. -/
theorem enters_double (x : Value) : program.enters none x = x.ok program := by
  simp [Program.enters, show program.admitted = true by decide, show program.screened = true by decide, Program.scheduleOk]

/-! Each definition once true, once false, and the two inputs of the shelf with its answers and prices. -/
example : Returns program (input 6 3 []) yes ⟨80, 5⟩ := whole 6 3 []
example : Returns program (input 6 2 []) no ⟨80, 5⟩ := whole 6 2 []
example : answer (.tuple [.nat 6]) = .none ∧ answer (.nat 6) = .none ∧ answer (.tuple [.nat 6, yes]) = .none := ⟨rfl, rfl, rfl⟩
example : program.enters none (input 6 3 []) = true ∧ program.enters none (input 6 3 [.case ⟨"prime", 1⟩ 0 .empty]) = false := by decide

end LoomE4.ShelfDouble
