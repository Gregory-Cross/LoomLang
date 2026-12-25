import Shelf.ProofTools
import LoomE3.Admission
import LoomE3.Programs.Lemmas
/-
Programs 01 to 05 of the shelf, with which a visitor begins. For each, on every input, right or wrong in kind: `answer`, `price`, and `whole`,
which says that an allowance covering the price gives this answer and is charged exactly the price, and that any other is refused.
`Behaves.any_run` in ProofTools.lean carries it over to runs under a schedule. `enters` says which inputs the edition lets in.
-/
namespace LoomE3

/-! ## 01: add 2 -/
namespace First01

def at_ (o : String) : Site := ⟨"main", o⟩
/-- main(x) = x + 2 -/
def body : Expr := .prim (at_ "sum") .add (.loc (at_ "left") 0) (.lit (at_ "right") (.nat 2))
def program : Program := ⟨[], [⟨"main", 1, .plain body⟩], 0⟩

/-- For a number the number plus 2, for anything else none. -/
def answer : Value → Value
  | .nat n => .nat (n + 2)
  | _ => .none

/-- Entry and two reads, 1 each, and the addition. -/
def price : Value → Pair
  | .nat n => ⟨3 + (addQuote n 2).work, bits (n + 2)⟩
  | _ => ⟨7, 0⟩

theorem whole (x : Value) : Returns program x (answer x) (price x) := by
  have h := program_returns_whole (P := program) (x := x) rfl rfl (computes_prim (computes_loc rfl) computes_lit)
  cases x with
  | nat n => exact h.cast (Pair.ext' (Nat.add_assoc 1 2 _).symm ((Nat.zero_add _).trans (Nat.zero_add _)))
  | _ => exact h

theorem enters (x : Value) : program.enters none x = x.ok program := by
  simp [Program.enters, show program.admitted = true by decide, show program.screened = true by decide, Program.scheduleOk]

end First01

/-! ## 02: the larger of a number and 6 -/
namespace First02

def at_ (o : String) : Site := ⟨"main", o⟩
/-- main(x) = case compare(x, 6) of order { 0 => 6 ; else => x } -/
def body : Expr := .caseOf (at_ "look") (.prim (at_ "test") .compare (.loc (at_ "a") 0) (.lit (at_ "b") (.nat 6))) order
  [(0, .lit (at_ "low") (.nat 6))] (some (.loc (at_ "rest") 0))
def program : Program := ⟨[], [⟨"main", 1, .plain body⟩], 0⟩

def answer : Value → Value
  | .nat n => .nat (max n 6)
  | _ => .none

/-- Entry and three reads, and the comparison. Without a number no branch is read. -/
def price : Value → Pair
  | .nat n => ⟨4 + (compareQuote n 6).work, 2⟩
  | _ => ⟨8, 0⟩

theorem whole (x : Value) : Returns program x (answer x) (price x) := by
  have hc {x} : Computes program [x] (.prim (at_ "test") .compare (.loc (at_ "a") 0) (.lit (at_ "b") (.nat 6))) _ _ :=
    computes_prim (computes_loc rfl) computes_lit
  cases x with
  | nat n =>
    have h : Computes program [.nat n] body (.nat (max n 6)) (⟨2, 0⟩ + (compareQuote n 6).price + ⟨1, 0⟩) := by
      by_cases h : n < 6
      · rw [Nat.max_eq_right (by omega)]
        exact computes_caseOf hc (by rw [primEvent, orderOf_lt h]; rfl) computes_lit
      · rw [Nat.max_eq_left (by omega)]
        exact computes_caseOf hc (by rcases Nat.lt_or_eq_of_le (Nat.le_of_not_lt h) with h | rfl; rw [primEvent, orderOf_gt h]; all_goals rfl) (computes_loc rfl)
    refine (program_returns_whole rfl rfl h).cast (Pair.ext' ?_ ?_)
    · simp [entryQuote, Quote.price, Quote.known, price]; omega
    · simp [entryQuote, Quote.price, Quote.known, price, compareQuote]; split <;> rfl
  | _ => exact program_returns_whole rfl rfl (computes_caseOf_outside hc rfl)

theorem enters (x : Value) : program.enters none x = x.ok program := by
  simp [Program.enters, show program.admitted = true by decide, show program.screened = true by decide, Program.scheduleOk]

end First02

/-! ## 03: 1 + 2 + … + n -/
namespace First03

def at_ (o : String) : Site := ⟨"sum", o⟩
def step : Expr := .prim (at_ "step") .add (.loc (at_ "head") 0)
  (.call (at_ "tail") 1 [.prim (at_ "dec") .sub (.loc (at_ "n2") 0) (.lit (at_ "one") (.nat 1))])
/-- sum(n) = case compare(n, 0) of order { 1 => 0 ; else => n + sum(n - 1) } -/
def body : Expr := .caseOf (at_ "look") (.prim (at_ "test") .compare (.loc (at_ "a") 0) (.lit (at_ "b") (.nat 0))) order
  [(1, .lit (at_ "done") (.nat 0))] (some step)
def program : Program := ⟨[], [⟨"main", 1, .plain (.call ⟨"main", "startSum"⟩ 1 [.loc ⟨"main", "n"⟩ 0])⟩, ⟨"sum", 1, .plain body⟩], 0⟩

/-- 1 + 2 + … + n. -/
def upTo (n : Nat) : Nat := n * (n + 1) / 2
def answer : Value → Value
  | .nat n => .nat (upTo n)
  | _ => .none

/-- What `sum` costs on n: the comparison with 0; if n isn't 0, the subtraction, the call and the addition; and the reads. -/
def sumPrice : Nat → Pair
  | 0 => ⟨3 + (compareQuote 0 0).work, 2⟩
  | n + 1 => ⟨6 + (compareQuote (n + 1) 0).work + (subQuote (n + 1) 1).work + (addQuote (n + 1) (upTo n)).work, 2 + bits n + bits (upTo (n + 1))⟩ + sumPrice n
def price : Value → Pair
  | .nat n => ⟨3, 0⟩ + sumPrice n
  | _ => ⟨8, 0⟩

theorem upTo_succ (n : Nat) : upTo (n + 1) = n + 1 + upTo n := by
  rw [upTo, upTo, show (n + 1) * (n + 1 + 1) = n * (n + 1) + (n + 1) * 2 by rw [Nat.mul_comm n, ← Nat.mul_add], Nat.add_mul_div_right _ _ (by omega), Nat.add_comm]

theorem sum_computes (n : Nat) : Computes program [.nat n] body (.nat (upTo n)) (sumPrice n) := by
  have test (n : Nat) := computes_compare (P := program) (env := [.nat n]) (x := n) (y := 0) (s := at_ "test") (computes_loc (s := at_ "a") (i := 0) rfl) (computes_lit (s := at_ "b"))
  induction n with
  | zero => exact computes_caseOf (test 0) rfl computes_lit
  | succ n ih =>
    have hs : Computes program [.nat (n + 1)] step (.nat (n + 1 + upTo n)) _ :=
      computes_add (computes_loc rfl) (computes_call (obtains_one (computes_sub (x := n + 1) (y := 1) (computes_loc rfl) computes_lit)) rfl rfl ih)
    rw [upTo_succ]
    refine (computes_caseOf (s := at_ "look") (test (n + 1)) rfl hs).cast (Pair.ext' ?_ ?_)
    all_goals simp only [sumPrice, Pair.add_W, Pair.add_C, localQuote, literalQuote, callQuote, Quote.price, Quote.known, upTo_succ]
    · omega
    · simp only [show (compareQuote (n + 1) 0).cons = 2 from compareQuote_cons .., subQuote, addQuote, Nat.add_sub_cancel]; omega

theorem whole (x : Value) : Returns program x (answer x) (price x) := by
  have hs {x v p} (h : Computes program [x] body v p) := program_returns_whole (P := program) (x := x) rfl rfl
    (computes_call (obtains_one (computes_loc rfl)) rfl rfl h)
  cases x with
  | nat n => exact (hs (sum_computes n)).cast (Pair.ext' (by simp [price, entryQuote, localQuote, callQuote, Quote.price, Quote.known]; omega)
      (by simp [price, entryQuote, localQuote, callQuote, Quote.price, Quote.known]))
  | _ => exact hs (computes_caseOf_outside (computes_prim (computes_loc rfl) computes_lit) rfl)

theorem enters (x : Value) : program.enters none x = x.ok program := by
  simp [Program.enters, show program.admitted = true by decide, show program.screened = true by decide, Program.scheduleOk]

end First03

/-! ## 04: the sum of a tuple -/
namespace First04

def at_ (o : String) : Site := ⟨"walk", o⟩
def test : Expr := .prim (at_ "test") .compare (.loc (at_ "idx") 1) (.len (at_ "size") (.loc (at_ "t1") 0))
def step : Expr := .prim (at_ "step") .add (.get (at_ "field") (.loc (at_ "t2") 0) (.loc (at_ "i2") 1))
  (.call (at_ "tail") 1 [.loc (at_ "t3") 0, .prim (at_ "inc") .add (.loc (at_ "i3") 1) (.lit (at_ "one") (.nat 1))])
/-- walk(t, i) = case compare(i, length t) of order { 1 => 0 ; else => t[i] + walk(t, i + 1) } -/
def body : Expr := .caseOf (at_ "look") test order [(1, .lit (at_ "done") (.nat 0))] (some step)
def program : Program := ⟨[], [⟨"main", 1, .plain (.call ⟨"main", "go"⟩ 1 [.loc ⟨"main", "tuple"⟩ 0, .lit ⟨"main", "idx"⟩ (.nat 0)])⟩,
  ⟨"walk", 2, .plain body⟩], 0⟩

/-- The fields added as Loom adds, from the last to the first; `answer_numbers` and `otherwise` say what comes out. -/
def added : List Value → Value
  | [] => .nat 0
  | v :: vs => (primEvent .add v (added vs)).2
def answer : Value → Value
  | .tuple vs => added vs
  | _ => .none

/-- What `walk` costs in a tuple of m fields from position i on, where these fields stand. -/
def walkPrice (m : Nat) : Nat → List Value → Pair
  | i, [] => ⟨4 + bits m + (compareQuote i m).work, bits m + 2⟩
  | i, v :: vs => ⟨11 + bits m + bits i + (compareQuote i m).work + (addQuote i 1).work, bits m + 2 + bits (i + 1)⟩ +
      (primEvent .add v (added vs)).1.price + walkPrice m (i + 1) vs
def price : Value → Pair
  | .tuple vs => ⟨4, 0⟩ + walkPrice vs.length 0 vs
  | x => ⟨10 + x.h, 0⟩

theorem walk_computes (all before rest : List Value) (h : all = before ++ rest) :
    Computes program [.tuple all, .nat before.length] body (added rest) (walkPrice all.length before.length rest) := by
  have ht : Computes program [.tuple all, .nat before.length] test _ _ :=
    computes_compare (computes_loc rfl) (computes_len (v := .tuple all) (computes_loc rfl))
  induction rest generalizing before with
  | nil =>
    rw [show all.length = before.length by simp [h], orderOf_eq] at ht
    refine (computes_caseOf (s := at_ "look") ht rfl (computes_lit (s := at_ "done"))).cast (Pair.ext' ?_ ?_)
    all_goals simp [walkPrice, show all.length = before.length by simp [h], localQuote, literalQuote, lengthEvent, Quote.price, Quote.known, show ∀ x y, (compareQuote x y).cons = 2 from compareQuote_cons]
    omega
  | cons v rest ih =>
    rw [orderOf_lt (by simp [h])] at ht
    have ih := ih (before ++ [v]) (by simp [h]) (computes_compare (computes_loc rfl) (computes_len (v := .tuple all) (computes_loc rfl)))
    rw [List.length_append] at ih
    have hs : Computes program [.tuple all, .nat before.length] step _ _ :=
      computes_prim (computes_get_inside (computes_loc rfl) (computes_loc rfl) (show all[before.length]? = some v by simp [h]))
        (computes_call (obtains_two (computes_loc rfl) (computes_add (computes_loc rfl) computes_lit)) rfl rfl ih)
    refine (computes_caseOf (s := at_ "look") ht rfl hs).cast (Pair.ext' ?_ ?_)
    all_goals simp [walkPrice, localQuote, literalQuote, callQuote, lengthEvent, Quote.price, Quote.known, show ∀ x y, (compareQuote x y).cons = 2 from compareQuote_cons,
      show ∀ x y, (addQuote x y).cons = bits (x + y) from fun _ _ => rfl]
    all_goals omega

theorem whole (x : Value) : Returns program x (answer x) (price x) := by
  have hs {x v p} (h : Computes program [x, .nat 0] body v p) := program_returns_whole (P := program) (x := x) rfl rfl
    (computes_call (obtains_two (computes_loc rfl) computes_lit) rfl rfl h)
  have hn {x} : Computes program [x, .nat 0] test _ _ := computes_prim (computes_loc rfl) (computes_len (computes_loc rfl))
  cases x with
  | tuple vs => exact (hs (walk_computes vs [] vs rfl)).cast (Pair.ext' (by simp [price, entryQuote, localQuote, literalQuote, callQuote, Quote.price, Quote.known]; omega)
      (by simp [price, entryQuote, localQuote, literalQuote, callQuote, Quote.price, Quote.known]))
  | nat n => exact (hs (computes_caseOf_outside hn rfl)).cast (Pair.ext' (show 1 + (1 + 1 + 1 + (1 + (1 + (bits n + 1)) + 3)) = 10 + bits n by omega) rfl)
  | case c j v => exact hs (computes_caseOf_outside hn rfl)

/-- For a tuple of numbers: their sum, each as often as it stands there, and 0 for the empty tuple. -/
theorem answer_numbers (ns : List Nat) : answer (.tuple (ns.map .nat)) = .nat ns.sum := by
  induction ns with
  | nil => rfl
  | cons n ns ih => simp only [answer] at ih; simp [answer, added, ih, primEvent]

/-- For everything else, a tuple with one field that is no number included: none. -/
theorem otherwise (x : Value) (h : ¬ ∃ ns : List Nat, x = .tuple (ns.map .nat)) : answer x = .none := by
  cases x with
  | tuple vs =>
    show added vs = .none
    induction vs with
    | nil => exact absurd ⟨[], rfl⟩ h
    | cons v vs ih =>
      by_cases hv : ∃ ns : List Nat, Value.tuple vs = .tuple (ns.map .nat)
      · obtain ⟨ns, e⟩ := hv
        cases v with
        | nat n => exact absurd ⟨n :: ns, by injection e with e; simp [e]⟩ h
        | _ => rfl
      · rw [added, ih hv]; cases v <;> rfl
  | _ => rfl

theorem enters (x : Value) : program.enters none x = x.ok program := by
  simp [Program.enters, show program.admitted = true by decide, show program.screened = true by decide, Program.scheduleOk]

end First04

/-! ## 05: the first rule that fits -/
namespace First05

/-- pick(option.1(v)) = v ; pick(other) = 0 -/
def rules : List Rule := [⟨[.con1 option 1 .var], .loc ⟨"pick", "found"⟩ 0⟩, ⟨[.var], .lit ⟨"pick", "nothing"⟩ (.nat 0)⟩]
def program : Program := ⟨[], [⟨"main", 1, .plain (.call ⟨"main", "go"⟩ 1 [.loc ⟨"main", "p"⟩ 0])⟩, ⟨"pick", 1, .ruled rules⟩], 0⟩

/-- What stands in `option.1`, and 0 for everything else. -/
def answer : Value → Value
  | .case c j v => if c = option ∧ j = 1 then v else .nat 0
  | _ => .nat 0

/-- The price is the same for every input: entry, the call and two reads. -/
theorem whole (x : Value) : Returns program x (answer x) ⟨4, 0⟩ := by
  have hs {x bs e v} (hm : firstMatch rules [x] = some (bs, e)) (h : Computes program bs e v ⟨1, 0⟩) : Returns program x v ⟨4, 0⟩ :=
    program_returns_whole rfl rfl (computes_call_ruled (obtains_one (computes_loc rfl)) rfl rfl hm h)
  cases x with
  | case c j v =>
    by_cases h : c = option ∧ j = 1
    · obtain ⟨rfl, rfl⟩ := h; exact hs rfl (computes_loc rfl)
    · rw [answer, ite_eq_right h]
      exact hs (show _ = some ([.case c j v], .lit ⟨"pick", "nothing"⟩ (.nat 0)) by
        simp [rules, firstMatch, fitHead, Pattern.fit, show ¬ (option = c ∧ 1 = j) from fun e => h ⟨e.1.symm, e.2.symm⟩]) computes_lit
  | _ => exact hs rfl computes_lit

theorem enters (x : Value) : program.enters none x = x.ok program := by
  simp [Program.enters, show program.admitted = true by decide, show program.screened = true by decide, Program.scheduleOk]

end First05

/-! The ten inputs of the shelf with their answers and prices, and one of a wrong kind for each program. -/
example : (First01.answer (.nat 3), First01.price (.nat 3)) = (.nat 5, ⟨32, 3⟩) ∧ First01.answer (.tuple [.nat 3]) = .none := ⟨rfl, rfl⟩
example : (First02.answer (.nat 2), First02.price (.nat 2)) = (.nat 6, ⟨29, 2⟩) ∧ (First02.answer (.nat 9), First02.price (.nat 9)) = (.nat 9, ⟨35, 2⟩) ∧
    First02.answer (.tuple []) = .none := ⟨rfl, rfl, rfl⟩
example : (First03.answer (.nat 0), First03.price (.nat 0)) = (.nat 0, ⟨30, 2⟩) ∧ (First03.answer (.nat 3), First03.price (.nat 3)) = (.nat 6, ⟨276, 18⟩) ∧
    First03.answer (.tuple []) = .none := ⟨rfl, rfl, rfl⟩
example : (First04.answer (.tuple []), First04.price (.tuple [])) = (.nat 0, ⟨33, 3⟩) ∧
    (First04.answer (.tuple [.nat 2, .nat 5, .nat 2]), First04.price (.tuple [.nat 2, .nat 5, .nat 2])) = (.nat 9, ⟨325, 30⟩) ∧
    First04.answer (.tuple [.nat 2, .tuple [], .nat 2]) = .none ∧ First04.answer (.nat 2) = .none := ⟨rfl, rfl, rfl, rfl⟩
example : First05.answer (.case option 1 (.nat 7)) = .nat 7 ∧ First05.answer .none = .nat 0 ∧ First05.answer (.case truth 1 (.nat 7)) = .nat 0 := ⟨rfl, rfl, rfl⟩

end LoomE3
