import LoomE4.Rules
/-
Program 07 of the shelf: a − b if b isn't larger, and otherwise a failure. Its ending and its exact price on every input, right or wrong in shape.
The statement is `whole`, and `everyRun` for a run with any allowance and under any schedule.
-/
namespace LoomE4.ShelfDifference

def at_ (s : String) : Site := ⟨"main",s⟩
def mt (s : String) : Site := ⟨"minus",s⟩
def readA : Expr := .get (at_ "a1") (.loc (at_ "p1") 0) (.lit (at_ "i0") (.nat 0))
def readB : Expr := .get (at_ "b1") (.loc (at_ "p2") 1) (.lit (at_ "i1") (.nat 1))
def test : Expr := .prim (at_ "test") .compare (.loc (at_ "a3") 1) (.loc (at_ "b3") 0)
def args : List Expr := [test,.loc (at_ "a4") 1,.loc (at_ "b4") 0]
def ask : Expr := .call (at_ "ask") 1 args
def body : Expr := .letIn (at_ "a") readA (.letIn (at_ "b") readB ask)
def equalBody : Expr := .lit (mt "same") (.nat 0)
def greaterBody : Expr := .prim (mt "less") .sub (.loc (mt "m") 0) (.loc (mt "n") 1)
def rules : List Rule := [⟨[.con0 order 1,.var,.var],equalBody⟩,⟨[.con0 order 2,.var,.var],greaterBody⟩]
def program : Program := ⟨[],[⟨"main",1,.plain body⟩,⟨"minus",3,.ruled rules⟩],0⟩

/-- The first two fields, none where there is none. -/
def a (x : Value) : Value := (getEvent x (.nat 0)).2
def b (x : Value) : Value := (getEvent x (.nat 1)).2
/-- The comparison of two values, and the arguments with which `minus` is called. -/
def cmp (a b : Value) : Value := (primEvent .compare a b).2
def request (a b : Value) : List Value := [cmp a b,a,b]
/-- How the program ends on x: with a − b for two numbers a ≥ b, and otherwise in the failure of `minus`, definition 1, which has no rule for it. -/
def answer (x : Value) : End :=
  match a x, b x with
  | .nat m, .nat n => if n ≤ m then .returned (.nat (m - n)) else .failed 1 (request (a x) (b x))
  | _, _ => .failed 1 (request (a x) (b x))

def ga (x : Value) : Pair := (⟨2,0⟩ : Pair) + (getEvent x (.nat 0)).1.price
def gb (x : Value) : Pair := (⟨2,0⟩ : Pair) + (getEvent x (.nat 1)).1.price
def ac (a b : Value) : Pair := (⟨2,0⟩ : Pair) + (primEvent .compare a b).1.price + ⟨2,0⟩
/-- What a rule of `minus` costs, if one fits. -/
def tail (a b : Value) : Pair :=
  match a,b with
  | .nat m,.nat n =>
    if m = n then ⟨1,0⟩
    else if n < m then (⟨2,0⟩ : Pair) + (primEvent .sub a b).1.price
    else ⟨0,0⟩
  | _,_ => ⟨0,0⟩
/-- The price on x, whatever the ending. -/
def price (x : Value) : Pair :=
  (⟨10,0⟩ : Pair) + (getEvent x (.nat 0)).1.price + (getEvent x (.nat 1)).1.price +
    (primEvent .compare (a x) (b x)).1.price + tail (a x) (b x)

theorem readA_computes (x : Value) : Computes program [x] readA (a x) (ga x) := by
  exact computes_get (computes_loc rfl) computes_lit

theorem readB_computes (x : Value) : Computes program [a x,x] readB (b x) (gb x) := by
  exact computes_get (computes_loc rfl) computes_lit

theorem arguments (a b x : Value) : Obtains program [b,a,x] args (request a b) (ac a b) := by
  exact obtains_cons (computes_prim (computes_loc rfl) (computes_loc rfl))
    (obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl) obtains_nil))

theorem same_match (m n : Nat) (h : m = n) :
    firstMatch rules (request (.nat m) (.nat n)) = some ([.nat m,.nat n],equalBody) := by
  subst n
  simp [rules, request, cmp, primEvent, orderOf, firstMatch, fitHead, Pattern.fit,Value.empty]

theorem greater_match (m n : Nat) (h : n < m) :
    firstMatch rules (request (.nat m) (.nat n)) = some ([.nat m,.nat n],greaterBody) := by
  simp [rules, request, cmp, primEvent, orderOf, firstMatch, fitHead, Pattern.fit,Value.empty,
    show ¬ m < n by omega, show m ≠ n by omega]

theorem less_match (m n : Nat) (h : m < n) :
    firstMatch rules (request (.nat m) (.nat n)) = none := by
  simp [rules, request, cmp, primEvent, orderOf, firstMatch, fitHead, Pattern.fit,Value.empty,h]

theorem wrong_match (a b : Value) (h : ¬ ∃ m n, a = .nat m ∧ b = .nat n) :
    firstMatch rules (request a b) = none := by
  cases a <;> cases b <;> simp_all [rules,request,cmp,primEvent,firstMatch,fitHead,Pattern.fit,Value.none,Value.empty,option,order]

theorem price_eq (x : Value) :
    entryQuote.price + (ga x + (gb x + (ac (a x) (b x) + callQuote.price + tail (a x) (b x)))) = price x := by
  apply Pair.ext' <;> simp [ga,gb,ac,price,entryQuote,callQuote,Quote.price,Quote.known] <;> omega

theorem price_zero_tail (x : Value) (h : tail (a x) (b x) = ⟨0,0⟩) :
    entryQuote.price + (ga x + (gb x + (ac (a x) (b x) + callQuote.price))) = price x := by
  rw [← price_eq, h]
  apply Pair.ext' <;> simp

theorem program_same (x : Value) (m n : Nat) (ha : a x = .nat m) (hb : b x = .nat n) (h : m = n) :
    Behaves program none x (answer x) (price x) := by
  have ar := arguments (a x) (b x) x
  have hm : firstMatch rules (request (a x) (b x)) = some ([.nat m,.nat n],equalBody) := by
    rw [ha,hb]; exact same_match m n h
  have hcall : Computes program [b x,a x,x] ask (.nat 0)
      (ac (a x) (b x) + callQuote.price + literalQuote.price) :=
    computes_call_ruled ar rfl rfl hm computes_lit
  have hp := program_returns_whole (P := program) (x := x) rfl rfl
    (computes_let (readA_computes x) (computes_let (readB_computes x) hcall))
  have ht : tail (a x) (b x) = literalQuote.price := by simp [tail,ha,hb,h,literalQuote,Quote.price,Quote.known]
  have he : answer x = .returned (.nat 0) := by simp [answer,ha,hb,h]
  rw [he, ← price_eq, ht]
  exact hp

theorem program_greater (x : Value) (m n : Nat) (ha : a x = .nat m) (hb : b x = .nat n) (h : n < m) :
    Behaves program none x (answer x) (price x) := by
  have hm : firstMatch rules (request (a x) (b x)) = some ([.nat m,.nat n],greaterBody) := by
    rw [ha,hb]; exact greater_match m n h
  have hg : Computes program [.nat m,.nat n] greaterBody (.nat (m-n))
      ((⟨2,0⟩ : Pair) + (primEvent .sub (.nat m) (.nat n)).1.price) :=
    computes_prim (computes_loc rfl) (computes_loc rfl)
  have hc := computes_call_ruled (s := at_ "ask") (arguments (a x) (b x) x) (f := 1) rfl rfl hm hg
  have hp := program_returns_whole (P := program) (x := x) rfl rfl
    (computes_let (readA_computes x) (computes_let (readB_computes x) hc))
  have ht : tail (a x) (b x) = (⟨2,0⟩ : Pair) + (primEvent .sub (.nat m) (.nat n)).1.price := by
    simp [tail,ha,hb,h,show m ≠ n by omega]
  have he : answer x = .returned (.nat (m-n)) := by simp [answer,ha,hb,show n ≤ m by omega]
  rw [he,← price_eq,ht]
  exact hp

theorem program_failed (x : Value)
    (hm : firstMatch rules (request (a x) (b x)) = none)
    (ht : tail (a x) (b x) = ⟨0,0⟩)
    (he : answer x = .failed 1 (request (a x) (b x))) :
    Behaves program none x (answer x) (price x) := by
  have hc : Fails program [b x,a x,x] ask 1 (request (a x) (b x))
      (ac (a x) (b x)+callQuote.price) := fails_call (arguments (a x) (b x) x) rfl rfl hm
  have hp := program_fails_whole (P := program) (x := x) rfl rfl
    (fails_let_right (readA_computes x) (fails_let_right (readB_computes x) hc))
  rw [he,← price_zero_tail x ht]
  exact hp

/-- **On every input, with no schedule: an allowance that covers `price x` ends in `answer x` and is charged `price x`; with any other the run is refused.** -/
theorem whole (x : Value) : Behaves program none x (answer x) (price x) := by
  cases ha : a x <;> cases hb : b x
  case nat.nat m n =>
    by_cases he : m = n
    · exact program_same x m n ha hb he
    by_cases hg : n < m
    · exact program_greater x m n ha hb hg
    have hl : m < n := by omega
    apply program_failed x
    · rw [ha,hb]; exact less_match m n hl
    · simp [tail,ha,hb,he,hg]
    · simp [answer,ha,hb,show ¬ n ≤ m by omega]
  all_goals
    apply program_failed x
    · apply wrong_match; simp [ha,hb]
    · simp [tail,ha,hb]
    · simp [answer,ha,hb]

/-- **Any run, with any allowance and under any schedule: it ends in `answer x` and paid `price x`, or the allowance didn't cover that, or it was interrupted.** -/
theorem everyRun {x σ k o} (h : Runs program σ x k o) :
    (price x ≤ k ∧ o.result = answer x ∧ total o.trace = price x ∧ k = price x + o.bal) ∨
    (¬ price x ≤ k ∧ ∃ r, o.result = .cut r) ∨ ∃ i out, o.result = .interrupted i out := by
  rcases runs_without_schedule h with hi | h'
  · exact .inr (.inr hi)
  obtain ⟨o',_,hu,h₁,h₂⟩ := whole x k
  obtain rfl := hu o h'
  by_cases hk : price x ≤ k
  · exact .inl ⟨hk,h₁ hk⟩
  · obtain ⟨r,hr,_⟩ := h₂ hk
    exact .inr (.inl ⟨hk,r,hr⟩)

/-- The edition lets the program in exactly with the inputs whose cases are `option`, `order` and `truth`. -/
theorem enters_difference (x : Value) : program.enters none x = x.ok program := by
  simp [Program.enters, show program.admitted = true by decide, show program.screened = true by decide, Program.scheduleOk]

/-- The price on two numbers, by the digits of m, n and m − n. Further fields aren't looked at. -/
theorem price_numbers (m n : Nat) (more : List Value) : price (.tuple (.nat m :: .nat n :: more)) =
    let c := bits m
    let d := bits n
    ⟨20 + c + d + 4 * pw c d + (if c = d then 2 * max c d else 0) + (if n < m then 4 + 2 * c + d + 4 * pw c d + 2 * max c d else if m = n then 1 else 0),
      2 + if n < m then bits (m - n) else 0⟩ := by
  have h0 : bits 0 = 1 := rfl
  have h1 : bits 1 = 1 := rfl
  simp only [price, tail, a, b, getEvent, primEvent, compareQuote, subQuote, List.getElem?_cons_zero, List.getElem?_cons_succ]
  apply Pair.ext' <;> (repeat' split) <;> simp_all [Quote.price, Quote.known] <;> omega

theorem answer_numbers (m n : Nat) (more : List Value) : answer (.tuple (.nat m :: .nat n :: more)) =
    if n ≤ m then .returned (.nat (m - n)) else .failed 1 [.case order 0 .empty, .nat m, .nat n] := by
  show (if n ≤ m then _ else End.failed 1 [orderOf m n, _, _]) = _
  split
  · rfl
  · rw [orderOf, ite_eq_left (by omega)]; rfl

/-- On any other x: the failure, with none for the comparison, and what is paid until then. `get` and `compare` have their own prices for a wrong kind. -/
theorem otherwise (x : Value) (h : ¬ ∃ m n, a x = .nat m ∧ b x = .nat n) :
    answer x = .failed 1 [.none, a x, b x] ∧
    price x = ⟨11 + (getEvent x (.nat 0)).1.work + (getEvent x (.nat 1)).1.work + (a x).h + (b x).h, 0⟩ := by
  have free (i : Value) : (getEvent x i).1.cons = 0 := by
    unfold getEvent; split
    · split <;> rfl
    · rfl
  simp only [answer, price, request, LoomE4.ShelfDifference.cmp]
  revert h
  cases a x <;> cases b x <;> intro h <;> first
    | exact absurd ⟨_, _, rfl, rfl⟩ h
    | (refine ⟨rfl, ?_⟩; apply Pair.ext' <;> simp [primEvent, wrongQuote, Quote.price, Quote.known, tail, free] <;> omega)

/-! The two inputs of the shelf with its endings and prices; an equal pair; and inputs that aren't two numbers. -/
example : answer (.tuple [.nat 5, .nat 3]) = .returned (.nat 2) ∧ price (.tuple [.nat 5, .nat 3]) = ⟨75, 4⟩ := ⟨rfl, rfl⟩
example : answer (.tuple [.nat 3, .nat 5]) = .failed 1 [.case order 0 .empty, .nat 3, .nat 5] ∧ price (.tuple [.nat 3, .nat 5]) = ⟨41, 2⟩ := ⟨rfl, rfl⟩
example : answer (.tuple [.nat 5, .nat 5]) = .returned (.nat 0) ∧ price (.tuple [.nat 5, .nat 5]) = ⟨53, 2⟩ := ⟨rfl, rfl⟩
example : answer (.tuple [.nat 5]) = .failed 1 [.none, .nat 5, .none] ∧ price (.tuple [.nat 5]) = ⟨21, 0⟩ := ⟨rfl, rfl⟩
example : answer (.nat 5) = .failed 1 [.none, .none, .none] ∧ price (.nat 5) = ⟨23, 0⟩ := ⟨rfl, rfl⟩
example : program.enters none (.tuple [.nat 5, .nat 3]) = true ∧ program.enters none (.tuple [.nat 5, .case ⟨"prime", 1⟩ 0 .empty]) = false := by decide

end LoomE4.ShelfDifference
