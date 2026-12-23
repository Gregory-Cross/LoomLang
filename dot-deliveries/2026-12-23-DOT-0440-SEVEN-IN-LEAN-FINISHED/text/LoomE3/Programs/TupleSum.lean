import LoomE3.Programs.Lemmas
/-
The sum of a tuple of numbers of any length.

    sum(t)      = go(t, 0, 0)
    go(t, i, s) = case compare(i, length(t)) of order
                    { 0 => go(t, add(i, 1), add(s, get(t, i))) ; else => s }

`Programs/Sum.lean` adds the numbers up to n and reads no tuple; `Programs/Search.lean` walks a list made of cases.
Here the input is a tuple as a user writes it, read by position.
-/
namespace LoomE3.TupleSum

def at_ (o : String) : Site := ⟨"go", o⟩

/-- One more field: in the branch the binder of the payload stands before t, i, s. -/
def next : Expr :=
  .call (at_ "rec") 1 [.loc (at_ "t3") 1,
    .prim (at_ "up") .add (.loc (at_ "i2") 2) (.lit (at_ "one") (.nat 1)),
    .prim (at_ "add") .add (.loc (at_ "s1") 3) (.get (at_ "field") (.loc (at_ "t2") 1) (.loc (at_ "i3") 2))]

def body : Expr :=
  .caseOf (at_ "test") (.prim (at_ "cmp") .compare (.loc (at_ "i1") 1) (.len (at_ "len") (.loc (at_ "t1") 0))) order
    [(0, next)] (some (.loc (at_ "s2") 2))

def entry : Expr :=
  .call ⟨"sum", "call"⟩ 1 [.loc ⟨"sum", "t"⟩ 0, .lit ⟨"sum", "i0"⟩ (.nat 0), .lit ⟨"sum", "s0"⟩ (.nat 0)]

def program : Program := ⟨[], [⟨"sum", 1, .plain entry⟩, ⟨"go", 3, .plain body⟩], 0⟩

theorem admitted : program.admitted = true := by decide

def read : Pair := localQuote.price
def lit : Pair := literalQuote.price

/-- The answer of `add` on two values of any kind: none unless both are naturals. -/
def plus (s v : Value) : Value := (primEvent .add s v).2

/-- Price of the test at position i in a tuple of length m. -/
def testPrice (m i : Nat) : Pair :=
  read + (read + Quote.price (.known .lengthTuple (1 + bits m) (bits m))) + (compareQuote i m).price

/-- Price of the arguments of the next call and of the call. -/
def nextPrice (i : Nat) (s v : Value) : Pair :=
  read + ((read + lit + (addQuote i 1).price) +
    (read + (read + read + Quote.price (.known .getInside (2 + bits i) 0)) + (primEvent .add s v).1.price)) +
    callQuote.price

/-- Exact price of `go` with the fields `rest` still to come, from position i on, with s so far. -/
def goPrice (m : Nat) : List Value → Nat → Value → Pair
  | [], i, _ => testPrice m i + read
  | v :: rest, i, s => testPrice m i + (nextPrice i s v + goPrice m rest (i + 1) (plus s v))

/-- What `go` does on any values, numbers or not. -/
theorem go_computes (vs rest done : List Value) (s : Value) (h : vs = done ++ rest) :
    Computes program [.tuple vs, .nat done.length, s] body (rest.foldl plus s)
      (goPrice vs.length rest done.length s) := by
  have hlen : vs.length = done.length + rest.length := by rw [h, List.length_append]
  have ht : Computes program [.tuple vs, .nat done.length, s]
      (.prim (at_ "cmp") .compare (.loc (at_ "i1") 1) (.len (at_ "len") (.loc (at_ "t1") 0)))
      (orderOf done.length vs.length) (testPrice vs.length done.length) :=
    computes_compare (computes_loc rfl) (computes_len (v := .tuple vs) (computes_loc rfl))
  induction rest generalizing done s with
  | nil =>
    have e : done.length = vs.length := by rw [hlen]; rfl
    have ho : orderOf done.length vs.length = .case order 1 .empty := by simp [orderOf, e]
    rw [ho] at ht
    exact computes_caseOf ht rfl (computes_loc rfl)
  | cons v rest ih =>
    have hlt : done.length < vs.length := by rw [hlen, List.length_cons]; omega
    have ho : orderOf done.length vs.length = .case order 0 .empty := by simp [orderOf, hlt]
    rw [ho] at ht
    have hv : vs[done.length]? = some v := by rw [h]; simp
    have h' : vs = (done ++ [v]) ++ rest := by rw [h]; simp
    have hl' : (done ++ [v]).length = done.length + 1 := by simp
    have ih' := ih (done ++ [v]) (plus s v) h' (by rw [hl', hlen, List.length_cons]; omega)
      (computes_compare (computes_loc rfl) (computes_len (v := .tuple vs) (computes_loc rfl)))
    rw [hl'] at ih'
    refine computes_caseOf ht rfl ?_
    exact computes_call (obtains_cons (computes_loc rfl) (obtains_two (computes_add (computes_loc rfl) computes_lit)
      (computes_prim (computes_loc rfl) (computes_get_inside (computes_loc rfl) (computes_loc rfl) hv)))) rfl rfl ih'

/-- Price of the program on the tuple with these fields. -/
def fullPrice (vs : List Value) : Pair :=
  entryQuote.price + (read + (lit + lit) + callQuote.price + goPrice vs.length vs 0 (.nat 0))

/-- On every tuple, whatever its fields are. -/
theorem any_tuple (vs : List Value) :
    Returns program (.tuple vs) (vs.foldl plus (.nat 0)) (fullPrice vs) :=
  program_returns_whole rfl rfl
    (computes_call (obtains_cons (computes_loc rfl) (obtains_two computes_lit computes_lit)) rfl rfl
      (go_computes vs vs [] (.nat 0) rfl))

theorem foldl_nats (l : List Nat) (s : Nat) : (l.map Value.nat).foldl plus (.nat s) = .nat (s + l.sum) := by
  induction l generalizing s with
  | nil => simp
  | cons n l ih =>
    simp only [List.map_cons, List.foldl_cons, List.sum_cons]
    rw [show plus (.nat s) (.nat n) = .nat (s + n) from rfl, ih, Nat.add_assoc]

/-- The sum: on the tuple of the numbers in l, of any length, 0 included, the program returns their sum. For every
allowance that covers the price `fullPrice` it does so at exactly this price, and every other is cut. -/
theorem correct (l : List Nat) :
    Returns program (.tuple (l.map .nat)) (.nat l.sum) (fullPrice (l.map .nat)) := by
  have h := any_tuple (l.map .nat)
  rwa [foldl_nats, Nat.zero_add] at h

theorem plus_none_left (v : Value) : plus .none v = .none := by cases v <;> rfl

theorem foldl_none (vs : List Value) : vs.foldl plus .none = .none := by
  induction vs with
  | nil => rfl
  | cons v vs ih => rw [List.foldl_cons, plus_none_left, ih]

/-- If some field is no natural, the answer is none. -/
theorem not_all_numbers (vs : List Value) (hx : ∃ v ∈ vs, ∀ n, v ≠ .nat n) :
    Returns program (.tuple vs) .none (fullPrice vs) := by
  have key : ∀ (vs : List Value) (s : Value), (∃ v ∈ vs, ∀ n, v ≠ .nat n) → vs.foldl plus s = .none := by
    intro vs
    induction vs with
    | nil => rintro s ⟨v, hv, _⟩; cases hv
    | cons w vs ih =>
      rintro s ⟨v, hv, hn⟩
      rw [List.foldl_cons]
      rcases List.mem_cons.1 hv with rfl | hv
      · have : plus s v = .none := by
          cases v with
          | nat n => exact absurd rfl (hn n)
          | _ => cases s <;> rfl
        rw [this, foldl_none]
      · exact ih _ ⟨v, hv, hn⟩
  rw [← key vs (.nat 0) hx]; exact any_tuple vs

/-- On an input that is no tuple the answer is none, at the price (11 + h, 0), h its size in a header. As in
`Parity.not_a_number`, `not_all_numbers` and this speak also of inputs that the edition refuses before entry. -/
theorem not_a_tuple {x : Value} (hx : ∀ vs, x ≠ .tuple vs) :
    Returns program x .none ⟨11 + x.h, 0⟩ := by
  have h : Computes program [x, .nat 0, .nat 0] body .none ⟨6 + x.h, 0⟩ := by
    have h₁ := computes_prim (P := program) (env := [x, .nat 0, .nat 0]) (s := at_ "cmp") (op := .compare)
      (l := .loc (at_ "i1") 1) (r := .len (at_ "len") (.loc (at_ "t1") 0)) (computes_loc rfl)
      (computes_len (computes_loc rfl))
    have h₂ := computes_caseOf_outside (s := at_ "test") (c := order) (arms := [(0, next)])
      (els := some (.loc (at_ "s2") 2)) h₁
      (by cases x with
        | tuple vs => exact absurd rfl (hx vs)
        | _ => rfl)
    refine h₂.cast ?_
    cases x with
    | tuple vs => exact absurd rfl (hx vs)
    | nat n =>
      apply Pair.ext'
      · show 1 + (1 + (bits n + 1)) + (1 + 1 + 1) = 6 + bits n; omega
      · rfl
    | case c j v => rfl
  have h' : Computes program [x] entry .none ⟨10 + x.h, 0⟩ :=
    (computes_call (obtains_cons (computes_loc rfl) (obtains_two computes_lit computes_lit)) rfl rfl h).cast
      (Pair.ext' (by show 1 + (1 + 1) + 1 + (6 + x.h) = 10 + x.h; omega) rfl)
  have := program_returns_whole (P := program) rfl rfl h'
  rwa [show entryQuote.price + ⟨10 + x.h, 0⟩ = ⟨11 + x.h, 0⟩ from
    Pair.ext' (by show 1 + (10 + x.h) = 11 + x.h; omega) rfl] at this

/-! ## A bound that can be read -/

theorem bits_one : bits 1 = 1 := rfl

theorem testPrice_le {m i : Nat} (h : i ≤ m) :
    (testPrice m i).W ≤ 7 + 5 * bits m + 4 * bits (4 * bits m + 4) ∧ (testPrice m i).C = bits m + 2 := by
  have hb := bits_mono h
  constructor
  · have hp : pw (bits i) (bits m) ≤ bits (4 * bits m + 4) := bits_mono (by omega)
    have hc : (compareQuote i m).price.W ≤ bits i + bits m + 3 + 4 * pw (bits i) (bits m) + 1 + 2 * bits m := by
      simp only [compareQuote]
      split
      · simp only [Quote.price, Quote.known]; omega
      · simp only [Quote.price, Quote.known]; omega
    have h₀ : (testPrice m i).W = 1 + (1 + (1 + bits m)) + (compareQuote i m).price.W := rfl
    rw [h₀]; omega
  · have h₀ : (testPrice m i).C = 0 + (0 + bits m) + (compareQuote i m).price.C := rfl
    rw [h₀, compareQuote_cons]; omega

theorem nextPrice_le {m i s v S : Nat} (h : i < m) (hs : s + v ≤ S) :
    (nextPrice i (.nat s) (.nat v)).W ≤ 16 + 5 * bits m + 5 * bits S + 4 * bits (2 * bits m + 6) +
        4 * bits (4 * bits S + 4) ∧
      (nextPrice i (.nat s) (.nat v)).C ≤ bits m + bits S := by
  have h₁ := bits_mono (show i ≤ m by omega)
  have h₂ := bits_mono (show i + 1 ≤ m by omega)
  have h₃ := bits_mono (show s ≤ S by omega)
  have h₄ := bits_mono (show v ≤ S by omega)
  have h₅ := bits_mono hs
  have hm := bits_pos m
  constructor
  · have p₁ : pw (bits i) 1 ≤ bits (2 * bits m + 6) := bits_mono (by omega)
    have p₂ : pw (bits s) (bits v) ≤ bits (4 * bits S + 4) := bits_mono (by omega)
    have h₀ : (nextPrice i (.nat s) (.nat v)).W =
        1 + ((1 + 1 + (bits i + 1 + (max (bits i) 1 + 1) + 4 * pw (bits i) 1 + 2 * (max (bits i) 1 + 1))) +
          (1 + (1 + 1 + (2 + bits i)) +
            (bits s + bits v + (max (bits s) (bits v) + 1) + 4 * pw (bits s) (bits v) +
              2 * (max (bits s) (bits v) + 1)))) + 1 := rfl
    rw [h₀]; omega
  · have h₀ : (nextPrice i (.nat s) (.nat v)).C = 0 + ((0 + 0 + bits (i + 1)) + (0 + (0 + 0 + 0) + bits (s + v))) + 0 := rfl
    rw [h₀]; omega

/-- Work of one round at most, by the digits L of the length and B of the sum. -/
def roundWork (L B : Nat) : Nat :=
  23 + 10 * L + 5 * B + 4 * (bits (4 * L + 4) + bits (2 * L + 6) + bits (4 * B + 4))

theorem goPrice_le (m S : Nat) (l : List Nat) (i s : Nat) (hi : i + l.length ≤ m) (hs : s + l.sum ≤ S) :
    (goPrice m (l.map .nat) i (.nat s)).W ≤
        l.length * roundWork (bits m) (bits S) + (8 + 5 * bits m + 4 * bits (4 * bits m + 4)) ∧
      (goPrice m (l.map .nat) i (.nat s)).C ≤ l.length * (2 * bits m + bits S + 2) + (bits m + 2) := by
  induction l generalizing i s with
  | nil =>
    obtain ⟨hw, hc⟩ := testPrice_le (m := m) (i := i) (by omega)
    have h₁ : (goPrice m (([] : List Nat).map .nat) i (.nat s)).W = (testPrice m i).W + 1 := rfl
    have h₂ : (goPrice m (([] : List Nat).map .nat) i (.nat s)).C = (testPrice m i).C + 0 := rfl
    rw [h₁, h₂, List.length_nil]; omega
  | cons v l ih =>
    simp only [List.length_cons, List.sum_cons] at hi hs
    obtain ⟨hw, hc⟩ := testPrice_le (m := m) (i := i) (by omega)
    obtain ⟨nw, nc⟩ := nextPrice_le (m := m) (i := i) (s := s) (v := v) (S := S) (by omega) (by omega)
    obtain ⟨iw, ic⟩ := ih (i + 1) (s + v) (by omega) (by omega)
    have h₁ : (goPrice m ((v :: l).map .nat) i (.nat s)).W = (testPrice m i).W +
      ((nextPrice i (.nat s) (.nat v)).W + (goPrice m (l.map .nat) (i + 1) (.nat (s + v))).W) := rfl
    have h₂ : (goPrice m ((v :: l).map .nat) i (.nat s)).C = (testPrice m i).C +
      ((nextPrice i (.nat s) (.nat v)).C + (goPrice m (l.map .nat) (i + 1) (.nat (s + v))).C) := rfl
    rw [h₁, h₂, List.length_cons, Nat.succ_mul l.length, Nat.succ_mul l.length]
    simp only [roundWork] at *
    omega

/-- With m the length, S the sum, L and B their numbers of binary digits: the work is at most
m·(23 + 10L + 5B + 4(bits(4L+4) + bits(2L+6) + bits(4B+4))) + 13 + 5L + 4·bits(4L+4), and the construction
at most m·(2L + B + 2) + L + 2. -/
theorem price_bound (l : List Nat) :
    (fullPrice (l.map .nat)).W ≤ l.length * roundWork (bits l.length) (bits l.sum) +
        (13 + 5 * bits l.length + 4 * bits (4 * bits l.length + 4)) ∧
      (fullPrice (l.map .nat)).C ≤ l.length * (2 * bits l.length + bits l.sum + 2) + (bits l.length + 2) := by
  obtain ⟨hw, hc⟩ := goPrice_le l.length l.sum l 0 0 (by omega) (by omega)
  have h₁ : (fullPrice (l.map .nat)).W =
      1 + (1 + (1 + 1) + 1 + (goPrice (l.map Value.nat).length (l.map .nat) 0 (.nat 0)).W) := rfl
  have h₂ : (fullPrice (l.map .nat)).C =
      0 + (0 + (0 + 0) + 0 + (goPrice (l.map Value.nat).length (l.map .nat) 0 (.nat 0)).C) := rfl
  rw [h₁, h₂, List.length_map]; omega

/-- The price has construction in it, on every tuple. -/
theorem fullPrice_posC (vs : List Value) : 0 < (fullPrice vs).C := by
  have h : ∀ s, 0 < (goPrice vs.length vs 0 s).C := by
    intro s
    cases vs with
    | nil => have := (testPrice_le (Nat.le_refl 0)).2; show 0 < (testPrice 0 0).C + 0; omega
    | cons v vs =>
      have := (testPrice_le (m := (v :: vs).length) (i := 0) (Nat.zero_le _)).2
      show 0 < (testPrice (v :: vs).length 0).C + _; omega
  have h₂ : (fullPrice vs).C = 0 + (0 + (0 + 0) + 0 + (goPrice vs.length vs 0 (.nat 0)).C) := rfl
  have := h (.nat 0); omega

/-- One unit of work less than the price: cut, for want of work. -/
theorem workShort (l : List Nat) (o : Outcome) :
    Runs program none (.tuple (l.map .nat)) ⟨(fullPrice (l.map .nat)).W - 1, (fullPrice (l.map .nat)).C⟩ o →
      ∃ r, o.result = .cut r ∧ r.axis = .work := (correct l).one_work_less

/-- One unit of construction less than the price: cut, for want of construction. -/
theorem constructionShort (l : List Nat) (o : Outcome) :
    Runs program none (.tuple (l.map .nat)) ⟨(fullPrice (l.map .nat)).W, (fullPrice (l.map .nat)).C - 1⟩ o →
      ∃ r, o.result = .cut r ∧ r.axis = .construction := (correct l).one_construction_less (fullPrice_posC _)

/-- Every check before entry passes on every tuple of naturals. -/
theorem enters (l : List Nat) : program.enters none (.tuple (l.map .nat)) = true := by
  have hx : (Value.tuple (l.map .nat)).ok program = true := by
    rw [Value.ok, Value.allOk_iff]
    intro v hv
    obtain ⟨n, _, rfl⟩ := List.mem_map.1 hv
    rfl
  simp only [Program.enters, Bool.and_eq_true]
  exact ⟨⟨⟨admitted, hx⟩, by decide⟩, rfl⟩

/-- The claim about every tuple of naturals, of any length: the edition lets it in, and the program returns the sum. -/
theorem solves : Solves program (fun l : List Nat => .tuple (l.map .nat)) (fun l => .nat l.sum)
    (fun l => fullPrice (l.map .nat)) := ⟨⟨[]⟩, fun l => ⟨enters l, correct l⟩⟩

end LoomE3.TupleSum
