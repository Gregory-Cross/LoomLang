import LoomE3.Admission
import LoomE3.Rules
/-
Search in a list: the first position of x in a list of naturals, by a definition with rules.

    choice list has 2 cases            -- list.0(⟨⟩) is the empty list, list.1(⟨head, tail⟩) the others
    find(p) = go(get(p, 0), get(p, 1), 0)
    go(x, list.0, i)    => none
    go(x, list.1(c), i) => case compare(x, get(c, 0)) of order
                             { 1 => option.1(i) ; else => go(x, get(c, 1), add(i, 1)) }
-/
namespace LoomE3.Search

def list : Choice := ⟨"list", 2⟩

def at_ (o : String) : Site := ⟨"go", o⟩

/-- The else of the second rule: go on with the tail. -/
def next : Expr :=
  .call (at_ "rec") 1 [.loc (at_ "x2") 0,
      .get (at_ "tail") (.loc (at_ "c2") 1) (.lit (at_ "n1") (.nat 1)),
      .prim (at_ "next") .add (.loc (at_ "i2") 2) (.lit (at_ "n2") (.nat 1))]

/-- Body of the second rule. Its variables are x, c, i. -/
def body : Expr :=
  .caseOf (at_ "t") (.prim (at_ "cmp") .compare (.loc (at_ "x1") 0)
      (.get (at_ "head") (.loc (at_ "c1") 1) (.lit (at_ "n0") (.nat 0)))) order
    [(1, .cas (at_ "found") option 1 (.loc (at_ "i1") 3))]
    (some next)

def rules : List Rule :=
  [⟨[.var, .con0 list 0, .var], .lit (at_ "none") .none⟩,
   ⟨[.var, .con1 list 1 .var, .var], body⟩]

def entry : Expr :=
  .call ⟨"find", "call"⟩ 1
    [.get ⟨"find", "g0"⟩ (.loc ⟨"find", "p0"⟩ 0) (.lit ⟨"find", "i0"⟩ (.nat 0)),
     .get ⟨"find", "g1"⟩ (.loc ⟨"find", "p1"⟩ 0) (.lit ⟨"find", "i1"⟩ (.nat 1)),
     .lit ⟨"find", "zero"⟩ (.nat 0)]

def program : Program := ⟨[list], [⟨"find", 1, .plain entry⟩, ⟨"go", 3, .ruled rules⟩], 0⟩

theorem admitted : program.admitted = true := by decide

/-- A list of naturals as a value of the language. -/
def encode : List Nat → Value
  | [] => .case list 0 .empty
  | n :: l => .case list 1 (.tuple [.nat n, encode l])

/-- `none`, or `option.1(i)`. -/
def answer : Option Nat → Value
  | none => .none
  | some i => .case option 1 (.nat i)

/-- First position of x in l, counted from i. -/
def firstFrom (x : Nat) : List Nat → Nat → Option Nat
  | [], _ => none
  | n :: l, i => if x = n then some i else firstFrom x l (i + 1)

theorem firstFrom_eq (x : Nat) (l : List Nat) (i : Nat) :
    firstFrom x l i = (l.idxOf? x).map (· + i) := by
  induction l generalizing i with
  | nil => rfl
  | cons n l ih =>
    simp only [firstFrom, List.idxOf?_cons]
    by_cases h : x = n
    · subst h; simp
    · have h' : ¬ (n == x) = true := by simpa using fun e : n = x => h e.symm
      rw [ite_eq_right h, ite_eq_right h', ih, Option.map_map]
      congr 1; funext j; simp only [Function.comp]; omega

def read : Pair := localQuote.price
def lit : Pair := literalQuote.price
/-- Price of reading position 0 or 1 of a tuple held by a local. -/
def field (i : Nat) : Pair := read + lit + Quote.price (.known .getInside (2 + bits i) 0)

/-- Exact price of what the rules do on x, l, i after the call is paid. -/
def price (x : Nat) : List Nat → Nat → Pair
  | [], _ => lit
  | n :: l, i => read + field 0 + (compareQuote x n).price +
      if x = n then read + (caseQuote (.nat i)).price
      else read + (field 1 + (read + lit + (addQuote i 1).price)) + callQuote.price + price x l (i + 1)

/-- The rule that is selected, and what it computes. -/
theorem computes (x : Nat) (l : List Nat) (i : Nat) :
    ∃ bs e, firstMatch rules [.nat x, encode l, .nat i] = some (bs, e) ∧
      Computes program bs e (answer (firstFrom x l i)) (price x l i) := by
  induction l generalizing i with
  | nil => exact ⟨_, _, rfl, computes_lit⟩
  | cons n l ih =>
    refine ⟨[.nat x, .tuple [.nat n, encode l], .nat i], body, rfl, ?_⟩
    have h : Computes program [.nat x, .tuple [.nat n, encode l], .nat i]
        (.prim (at_ "cmp") .compare (.loc (at_ "x1") 0)
          (.get (at_ "head") (.loc (at_ "c1") 1) (.lit (at_ "n0") (.nat 0)))) (orderOf x n)
        (read + field 0 + (compareQuote x n).price) :=
      computes_compare (computes_loc rfl) (computes_get_inside (computes_loc rfl) computes_lit rfl)
    simp only [firstFrom, price]
    by_cases hx : x = n
    · subst hx
      rw [ite_eq_left rfl, ite_eq_left rfl]
      rw [show orderOf x x = .case order 1 .empty by simp [orderOf]] at h
      exact computes_caseOf h rfl (computes_cas (computes_loc rfl))
    · rw [ite_eq_right hx, ite_eq_right hx]
      obtain ⟨bs, e, hm, hc⟩ := ih (i + 1)
      have hsel : analyse [.nat x, .tuple [.nat n, encode l], .nat i] order
          [(1, .cas (at_ "found") option 1 (.loc (at_ "i1") 3))]
          (some next)
          (orderOf x n) = some (.eval [.nat x, .tuple [.nat n, encode l], .nat i] next) := by
        simp only [orderOf, ite_eq_right hx]
        split <;> rfl
      exact computes_caseOf h hsel
        (computes_call_ruled (obtains_cons (computes_loc rfl)
          (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl)
            (computes_add (computes_loc rfl) computes_lit))) rfl rfl hm hc)

/-- Price of the entry's body. -/
def entryPrice (x : Nat) (l : List Nat) : Pair :=
  field 0 + (field 1 + lit) + callQuote.price + price x l 0

/-- On ⟨x, l⟩ the program returns the first position of x in l, counted from zero, or none if x does
not occur, at an exact price. -/
theorem correct (x : Nat) (l : List Nat) :
    Price program none (.tuple [.nat x, encode l]) (entryQuote.price + entryPrice x l) ∧
    ∀ k o, Runs program none (.tuple [.nat x, encode l]) k o → entryQuote.price + entryPrice x l ≤ k →
      o.result = .returned (answer (l.idxOf? x)) ∧ total o.trace = entryQuote.price + entryPrice x l := by
  refine program_returns rfl rfl ?_
  obtain ⟨bs, e, hm, hc⟩ := computes x l 0
  rw [firstFrom_eq, show (l.idxOf? x).map (· + 0) = l.idxOf? x by simp] at hc
  exact computes_call_ruled (obtains_cons (computes_get_inside (computes_loc rfl) computes_lit rfl)
    (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl) computes_lit)) rfl rfl hm hc

/-- What is not a list matches no rule: the run fails at `go`, with its three arguments. -/
theorem fails_on_a_number (x n : Nat) :
    Fails program [.tuple [.nat x, .nat n]] entry 1 [.nat x, .nat n, .nat 0]
      (field 0 + (field 1 + lit) + callQuote.price) :=
  fails_call (obtains_cons (computes_get_inside (computes_loc rfl) computes_lit rfl)
    (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl) computes_lit)) rfl rfl rfl

/-- The same as a statement on the run, for every allowance. -/
theorem fails_whole (x n : Nat) : Behaves program none (.tuple [.nat x, .nat n]) (.failed 1 [.nat x, .nat n, .nat 0])
    (entryQuote.price + (field 0 + (field 1 + lit) + callQuote.price)) :=
  program_fails_whole rfl rfl (fails_on_a_number x n)

theorem encode_ok (l : List Nat) : (encode l).ok program = true := by
  induction l with
  | nil => rfl
  | cons n l ih => simp only [encode, Value.ok, Value.allOk, ih]; rfl

/-- The claim about every natural and every list, with what happens below the price and with the checks before entry. -/
theorem solves : Solves program (fun q : Nat × List Nat => .tuple [.nat q.1, encode q.2])
    (fun q => answer (q.2.idxOf? q.1)) (fun q => entryQuote.price + entryPrice q.1 q.2) :=
  ⟨⟨(0, [])⟩, fun q => ⟨by
      simp only [Program.enters, Bool.and_eq_true]
      exact ⟨⟨⟨admitted, by simp only [Value.ok, Value.allOk, encode_ok]; rfl⟩, by decide⟩, rfl⟩,
    returns_of_price (correct q.1 q.2)⟩⟩

end LoomE3.Search
