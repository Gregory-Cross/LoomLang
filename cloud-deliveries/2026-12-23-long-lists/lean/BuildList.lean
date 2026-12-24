import LoomE3.Programs.Loop
/-
NOT RUN. No Lean was at hand when this was written, so nobody has seen it accepted. Only the numbers of `price` were
compared with runs of the reference evaluator (work/leanprice.py). It is meant for LoomE3/Programs/BuildList.lean.

The loop that builds the list 1, 2, …, n of nested pairs.

    main(n)       = build(n, list.0(⟨⟩))
    build(i, acc) = case get(⟨option.1(⟨⟩)⟩, i) of option { 1(_) => acc ; else => build(sub(i, 1), list.1(⟨i, acc⟩)) }

The test for zero is a `get` on a constant tuple with one member: inside at 0, none everywhere else.
-/
namespace LoomE3.BuildList

def list : Choice := ⟨"list", 2⟩
def nil : Value := .case list 0 .empty
def cons (x xs : Value) : Value := .case list 1 (.tuple [x, xs])
/-- The constant that only position 0 finds. -/
def gate : Value := .tuple [.case option 1 .empty]

def at_ (o : String) : Site := ⟨"build", o⟩

def step : Expr :=
  .call (at_ "again") 1 [.prim (at_ "less") .sub (.loc (at_ "i2") 0) (.lit (at_ "one") (.nat 1)),
    .cas (at_ "cons") list 1 (.tup (at_ "pair") [.loc (at_ "i3") 0, .loc (at_ "acc2") 1])]
/-- In the branch the binder of the payload stands before i and acc. -/
def body : Expr :=
  .caseOf (at_ "test") (.get (at_ "look") (.lit (at_ "gate") gate) (.loc (at_ "i1") 0)) option
    [(1, .loc (at_ "acc1") 2)] (some step)
def entry : Expr := .call ⟨"main", "go"⟩ 1 [.loc ⟨"main", "n"⟩ 0, .lit ⟨"main", "nil"⟩ nil]
def program : Program := ⟨[⟨"list", 2⟩], [⟨"main", 1, .plain entry⟩, ⟨"build", 2, .plain body⟩], 0⟩

theorem admitted : program.admitted = true := by decide

/-! ## What it computes -/

/-- a, a+1, …, a+m−1 as nested pairs. -/
def listFrom : Nat → Nat → Value
  | _, 0 => nil
  | a, m + 1 => cons (.nat a) (listFrom (a + 1) m)

/-- What has been built when turn j begins: the numbers above n − j. -/
def sofar (n : Nat) : Nat → Value
  | 0 => nil
  | j + 1 => cons (.nat (n - j)) (sofar n j)

theorem sofar_eq (n : Nat) : ∀ j, j ≤ n → sofar n j = listFrom (n - j + 1) j
  | 0, _ => rfl
  | j + 1, h => by
    rw [sofar, sofar_eq n j (by omega), listFrom, show n - (j + 1) + 1 = n - j by omega]

def env (n j : Nat) : List Value := [.nat (n - j), sofar n j]

/-! ## What it costs -/

def read : Pair := localQuote.price
def lit : Pair := literalQuote.price
/-- The test finds i ≠ 0: a get outside its tuple. -/
def testMiss (i : Nat) : Pair := lit + read + Quote.price (.known .getOutside (gate.h + (Value.nat i).h + 1) 0)
def testHit : Pair := lit + read + Quote.price (.known .getInside (2 + bits 0) 0)
def grow (i : Nat) (acc : Value) : Pair :=
  (read + lit + (subQuote i 1).price) +
    ((read + read) + (tupleQuote [.nat i, acc]).price + (caseQuote (.tuple [.nat i, acc])).price)
def cost (n j : Nat) : Pair := testMiss (n - j) + (grow (n - j) (sofar n j) + callQuote.price)

/-- One turn, for every j below n. No turn speaks of the others. -/
theorem turn (n j : Nat) (h : j < n) : Passes program (env n j) body (env n (j + 1)) body (cost n j) := by
  exact (passes_caseOf (computes_get_outside (vs := [.case option 1 .empty]) (n := n - j) computes_lit (computes_loc rfl)
      (by show 1 ≤ n - j; omega)) rfl).trans
    (passes_call (d := ⟨"build", 2, .plain body⟩) (obtains_two (computes_sub (computes_loc rfl) computes_lit)
      (computes_cas (computes_tup (obtains_two (computes_loc rfl) (computes_loc rfl))))) rfl rfl)

theorem last (n : Nat) : Computes program (env n n) body (sofar n n) (testHit + read) := by
  unfold env
  rw [Nat.sub_self]
  exact computes_caseOf (computes_get_inside (n := 0) computes_lit (computes_loc rfl) rfl) rfl (computes_loc rfl)

/-- Price of the whole run. -/
def price (n : Nat) : Pair :=
  entryQuote.price + ((read + lit + callQuote.price) + (upTo (cost n) n + (testHit + read)))

/-- THE RESULT AND ITS PRICE. For every n the program returns the list 1, …, n for exactly `price n`, with every allowance
that covers it, and with no other. -/
theorem correct (n : Nat) : Returns program (.nat n) (listFrom 1 n) (price n) := by
  have hs : sofar n n = listFrom 1 n := by rw [sofar_eq n n (Nat.le_refl n), Nat.sub_self]
  have h := loop (turn n) (last n)
  rw [hs] at h
  exact program_returns_whole rfl rfl
    ((passes_call (obtains_two (computes_loc rfl) computes_lit) rfl rfl).computes h)

/-! ## The price is linear in n but for the digits: what one would prove next -/

/-- Each member costs 5 cells for the pair and the case, and the digits of its predecessor. -/
theorem cost_C (n j : Nat) : (cost n j).C = 5 + bits (n - j - 1) := by
  simp only [cost, testMiss, grow, Pair.add_C, Quote.price, Quote.known, subQuote, tupleQuote, caseQuote, callQuote, localQuote,
    literalQuote, read, lit, List.length_cons, List.length_nil]
  omega

end LoomE3.BuildList
