import LoomE3.Programs.ProofTools
import LoomE3.Programs.Search
namespace LoomE3.Increasing
open ProofTools
def r (s : String) : Site := ⟨"run",s⟩
def f (s : String) : Site := ⟨"first",s⟩
def yes : Value := .case truth 1 .empty
def no : Value := .case truth 0 .empty
def advance : Expr :=
 .call (r "again") 2 [readField (r "next") (r "cell2") (r "zero2") 2 0,
                     readField (r "tail") (r "cell3") (r "one") 2 1]
def body : Expr :=
 .caseOf (r "test") (.prim (r "cmp") .compare (.loc (r "prev") 0)
  (readField (r "head") (r "cell") (r "zero") 1 0)) order [(0,advance)] (some (.lit (r "no") no))
def rules : List Rule :=
 [⟨[.var,.con0 Search.list 0], .lit (r "yes") yes⟩,⟨[.var,.con1 Search.list 1 .var],body⟩]
def firstBody : Expr :=
 .call (f "go") 2 [readField (f "head") (f "cell") (f "zero") 0 0,
                  readField (f "tail") (f "cell2") (f "one") 0 1]
def firstRules : List Rule :=
 [⟨[.con0 Search.list 0],.lit (f "yes") yes⟩,⟨[.con1 Search.list 1 .var],firstBody⟩]
def entry : Expr := .call ⟨"main","call"⟩ 1 [.loc ⟨"main","arg"⟩ 0]
def program : Program :=
 ⟨[Search.list],[⟨"main",1,.plain entry⟩,⟨"first",1,.ruled firstRules⟩,⟨"run",2,.ruled rules⟩],0⟩
theorem admitted : program.admitted = true := by decide
def answerFrom (x : Nat) : List Nat → Value
 | [] => yes
 | y::ys => if x < y then answerFrom y ys else no
def answer : List Nat → Value
 | [] => yes
 | x::xs => answerFrom x xs
def priceFrom (x : Nat) : List Nat → Pair
 | [] => literalQuote.price
 | y::ys => localQuote.price + fieldPrice 0 + (compareQuote x y).price +
    if x < y then fieldPrice 0 + fieldPrice 1 + callQuote.price + priceFrom y ys else literalQuote.price
def bodyPrice : List Nat → Pair
 | [] => literalQuote.price
 | x::xs => fieldPrice 0 + fieldPrice 1 + callQuote.price + priceFrom x xs
def price (xs : List Nat) : Pair := entryQuote.price + (localQuote.price + callQuote.price + bodyPrice xs)
theorem step (x : Nat) (xs : List Nat) :
 RuleResult program rules [.nat x,Search.encode xs] (answerFrom x xs) (priceFrom x xs) := by
 induction xs generalizing x with
 | nil => exact ⟨_,_,rfl,computes_lit⟩
 | cons y ys ih =>
   refine ⟨_,_,rfl,?_⟩
   exact compareLT (computes_loc rfl) (field rfl rfl)
     (fun _ => ruled (obtains_two (field rfl rfl) (field rfl rfl)) rfl rfl (ih y))
     (fun _ => computes_lit)
theorem first (xs : List Nat) :
 RuleResult program firstRules [Search.encode xs] (answer xs) (bodyPrice xs) := by
 cases xs with
 | nil => exact ⟨_,_,rfl,computes_lit⟩
 | cons x xs =>
   exact ⟨_,_,rfl,ruled (obtains_two (field rfl rfl) (field rfl rfl)) rfl rfl (step x xs)⟩
theorem correct (xs : List Nat) :
 Returns program (Search.encode xs) (answer xs) (price xs) :=
 program_returns_whole rfl rfl (ruled (obtains_one (computes_loc rfl)) rfl rfl (first xs))
/-- Adjacent strictness is the mathematical invariant, independent of price. -/
def StrictFrom (a : Nat) : List Nat → Prop
 | [] => True
 | b::bs => a < b ∧ StrictFrom b bs
def StrictList : List Nat → Prop
 | [] => True
 | a::as => StrictFrom a as
theorem from_iff (x : Nat) (xs : List Nat) : answerFrom x xs = yes ↔ StrictFrom x xs := by
 induction xs generalizing x with
 | nil => simp [answerFrom,StrictFrom]
 | cons y ys ih =>
   simp only [answerFrom,StrictFrom]
   by_cases h : x < y
   · simp [h,ih]
   · simp [h,no,yes]
theorem answer_iff (xs : List Nat) : answer xs = yes ↔ StrictList xs := by
 cases xs with
 | nil => simp [answer,StrictList]
 | cons x xs => exact from_iff x xs
theorem from_all (x : Nat) (xs : List Nat) (h : StrictFrom x xs) :
    ∀ y ∈ xs, x < y := by
  induction xs generalizing x with
  | nil => simp
  | cons y ys ih =>
    intro z hz
    simp only [StrictFrom] at h
    simp only [List.mem_cons] at hz
    rcases hz with rfl | hz
    · exact h.1
    · exact Nat.lt_trans h.1 (ih y h.2 z hz)
theorem pairwise_iff (xs : List Nat) :
    StrictList xs ↔ xs.Pairwise (· < ·) := by
  induction xs with
  | nil => simp [StrictList]
  | cons x xs ih =>
    rw [List.pairwise_cons]
    constructor
    · intro h
      refine ⟨from_all x xs h, ih.mp ?_⟩
      cases xs with
      | nil => trivial
      | cons y ys => exact h.2
    · rintro ⟨ha,hb⟩
      cases xs with
      | nil => trivial
      | cons y ys =>
        exact ⟨ha y (by simp),ih.mpr hb⟩
theorem exact_spec (xs : List Nat) :
    answer xs = yes ↔ xs.Pairwise (· < ·) :=
    (answer_iff xs).trans (pairwise_iff xs)
theorem encode_ok (xs : List Nat) : (Search.encode xs).ok program = true := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp only [Search.encode, Value.ok, Value.allOk, ih]; rfl
theorem enters (xs : List Nat) : program.enters none (Search.encode xs) = true := by
  simp only [Program.enters, Bool.and_eq_true]
  exact ⟨⟨⟨admitted, encode_ok xs⟩, by decide⟩, rfl⟩
#print axioms correct
#print axioms exact_spec
#print axioms enters
end LoomE3.Increasing
