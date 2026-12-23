import LoomE3.Names.Paid
import LoomE3.Width
import LoomE3.Edition3.Record

/- Candidate extension at the already-obtained operands boundary.
No replacement of the peer evaluator's syntax, admission or old proofs.
The formation ledger below has one list per Commit, not one event per formation. -/
namespace LoomE3.Names.SevenTail

inductive Extra where | mul | divmod deriving DecidableEq, Repr
inductive Tag where
  | mulNatural | mulWrong | divZero | divShort | divFunded | divWrong
  deriving DecidableEq, Repr

structure Invoice where
  tag : Tag
  W : Nat
  C : Nat
  lo : Nat
  hi : Nat
deriving DecidableEq, Repr

-- These are mathematical functions, not actual digit access or host resource bounds.
def mulInvoice (x y : Nat) : Invoice :=
  let a := bits x
  let b := bits y
  let R := a + b
  ⟨.mulNatural, a+b+R+8*pw a b+2*(a*b+R), bits (x*y),
    if min a b = 1 then 1 else a+b-1,
    if min a b = 1 then max a b else R⟩

def divInvoice (x y : Nat) : Invoice :=
  let a := bits x
  let b := bits y
  let R := a+4
  let B := b+1
  let K := a-b+1
  if y = 0 then ⟨.divZero,a+b+3+1,3,3,3⟩
  else if a < b then ⟨.divShort,a+b+R+8*pw a b+2*R,R,R,R⟩
  else ⟨.divFunded,a+b+R+B+8*pw a b+(2*B+2*K*(3*B+1)+2*b+3),
    3+bits (x/y)+bits (x%y), if b=1 then R else 5,R⟩

def invoice : Extra → Value → Value → Invoice
  | .mul, .nat x, .nat y => mulInvoice x y
  | .divmod, .nat x, .nat y => divInvoice x y
  | .mul, x, y => ⟨.mulWrong,x.h+y.h+1,0,0,0⟩
  | .divmod, x, y => ⟨.divWrong,x.h+y.h+1,0,0,0⟩

-- A compact descriptor of an ordered digit range, not a host read trace.
structure Range where
  pos : Nat
  first : Nat
  last : Nat
  sweep : String
deriving Repr

def mulReads (x y c : Nat) (emit : Bool) : List Range :=
  [⟨1,0,(if emit then min (bits x) c else bits x)-1,"column"⟩,
   ⟨2,0,(if emit then min (bits y) c else bits y)-1,"column"⟩]

def divReads (x y : Nat) (emit : Bool) : List Range :=
  if y = 0 then []
  else if bits x < bits y then
    if emit then [⟨1,bits x-1,0,"remainder-emission"⟩] else []
  else
    [⟨1,bits x-1,0,"dividend"⟩,⟨2,bits y-1,0,"compare"⟩] ++
    (if x/y > 0 then [⟨2,0,bits y-1,"subtract"⟩] else [])

-- Formation plan is a list of key builders, with names computed in role order.
-- The pair is formed only after its two children; no temporary event is visible.
abbrev Formation := Key × Name
structure Result where
  value : NValue
  forms : List Formation
  next : Nat
deriving Repr

def product (n x y : Nat) : Result :=
  ⟨.nat (.formed n) (x*y), [(.nat (x*y), .formed n)], n+1⟩

def division (n : Nat) (a : Name) (x y : Nat) : Result :=
  if y = 0 then
    ⟨.tuple (.formed n) [.nat (.doc .zero) 0,.nat a x],
      [(.tuple [.doc .zero,a],.formed n)],n+1⟩
  else
    let q := x/y
    let r := x%y
    ⟨.tuple (.formed (n+2)) [.nat (.formed n) q,.nat (.formed (n+1)) r],
      [(.nat q,.formed n),(.nat r,.formed (n+1)),(.tuple [.formed n,.formed (n+1)],.formed (n+2))],n+3⟩

def formResult (D : Catalogue) (n : Nat) : Extra → NValue → NValue → Result
  | .mul,.nat _ x,.nat _ y => product n x y
  | .divmod,.nat a x,.nat _ y => division n a x y
  | _,_,_ => ⟨D.dress .none,[],n⟩

def serial (n k : Nat) : List Name := (List.range k).map fun i => .formed (n+i)

-- a statement replacing the one-name-per-event invariant, independently of the number of values.
theorem list_counter (D : Catalogue) (n : Nat) (op : Extra) (x y : NValue) :
    let r := formResult D n op x y
    r.next = n + r.forms.length := by
  cases op <;> cases x <;> cases y <;>
    simp [formResult, product, division] <;> split <;> simp_all

theorem list_serial (D : Catalogue) (n : Nat) (op : Extra) (x y : NValue) :
    let r := formResult D n op x y
    r.forms.map Prod.snd = serial n r.forms.length := by
  cases op <;> cases x <;> cases y <;>
    simp [formResult, product, division, serial, List.range_succ] <;>
    split <;> simp_all [serial, List.range_succ]

theorem list_cost (D : Catalogue) (n : Nat) (op : Extra) (x y : NValue) :
    ((formResult D n op x y).forms.map fun f => f.1.cost).sum =
    (invoice op x.erase y.erase).C := by
  cases op <;> cases x <;> cases y <;>
    simp [formResult, invoice, NValue.erase, product, division, mulInvoice, divInvoice, Key.cost] 
  rename_i a x b y
  by_cases hy : y = 0
  · simp [hy]
  · simp [hy]
    split
    · rename_i hxy
      have hh := compare_width hxy
      rw [Nat.div_eq_of_lt hh, Nat.mod_eq_of_lt hh]
      simp [bits]
      omega
    · change bits (x/y) + (bits (x%y) + 3) = 3 + bits (x/y) + bits (x%y)
      omega

theorem product_value (n x y : Nat) : (product n x y).value.erase = .nat (x*y) := rfl
theorem positive_division_value (n x y : Nat) (a : Name) (hy : y ≠ 0) :
    (division n a x y).value.erase = .tuple [.nat (x/y),.nat (x%y)] := by
  simp [division, hy, NValue.erase, eraseAll]
theorem zero_division_value (n x : Nat) (a : Name) :
    (division n a x 0).value.erase = .tuple [.nat 0,.nat x] := rfl

theorem div_math (x y : Nat) (hy : 0 < y) :
    x = (x/y)*y + x%y ∧ x%y < y := by
  constructor
  · have h := Nat.mod_add_div x y
    rw [Nat.mul_comm] at h
    omega
  · exact Nat.mod_lt x hy

-- The ordered new events form a flat journal. Empty lists are real paid events.
def journal : List (List Formation) → List Formation := List.flatten

theorem journal_append (xs : List (List Formation)) (f : List Formation) :
    journal (xs ++ [f]) = journal xs ++ f := by
  simp [journal]

-- Local transaction with exact primary stop ordering, no change until Commit.
inductive Marker where | normal | beforeQuote | hold | commit deriving DecidableEq, Repr
inductive Status where | returned | work | construction | beforeQuote | hold | commit deriving DecidableEq, Repr
structure Transaction where
  status : Status
  available : Pair
  formed : List Formation
  next : Nat
  value : Option NValue
  paid : Bool
deriving Repr

def transact (D : Catalogue) (op : Extra) (x y : NValue) (n : Nat) (b : Pair) (m : Marker) : Transaction :=
  if m = .beforeQuote then ⟨.beforeQuote,b,[],n,none,false⟩
  else
    let q := invoice op x.erase y.erase
    if b.W < q.W then ⟨.work,b,[],n,none,false⟩
    else if b.C < q.C then ⟨.construction,b,[],n,none,false⟩
    else if m = .hold then ⟨.hold,b,[],n,none,false⟩
    else
      let r := formResult D n op x y
      ⟨if m = .commit then .commit else .returned,
       ⟨b.W-q.W,b.C-q.C⟩,r.forms,r.next,
       if m = .commit then none else some r.value,true⟩

theorem transaction_numbered (D : Catalogue) (op : Extra) (x y : NValue) (n : Nat) (b : Pair) (m : Marker) :
    let t := transact D op x y n b m
    t.next = n + t.formed.length ∧ t.formed.map Prod.snd = serial n t.formed.length := by
  by_cases h₁ : m = .beforeQuote
  · simp [transact, h₁, serial]
  by_cases h₂ : b.W < (invoice op x.erase y.erase).W
  · simp [transact, h₁, h₂, serial]
  by_cases h₃ : b.C < (invoice op x.erase y.erase).C
  · simp [transact, h₁, h₂, h₃, serial]
  by_cases h₄ : m = .hold
  · simp [transact, h₁, h₂, h₃, h₄, serial]
  simp only [transact, h₁, h₂, h₃, h₄, if_false]
  exact ⟨list_counter D n op x y, list_serial D n op x y⟩

theorem unpaid_unchanged (D : Catalogue) (op : Extra) (x y : NValue) (n : Nat) (b : Pair) (m : Marker)
  (h : (transact D op x y n b m).paid = false) :
    let t := transact D op x y n b m
    t.available = b ∧ t.next = n ∧ t.formed = [] := by
  by_cases h₁ : m = .beforeQuote
  · simp [transact, h₁]
  by_cases h₂ : b.W < (invoice op x.erase y.erase).W
  · simp [transact, h₁, h₂]
  by_cases h₃ : b.C < (invoice op x.erase y.erase).C
  · simp [transact, h₁, h₂, h₃]
  by_cases h₄ : m = .hold
  · simp [transact, h₁, h₂, h₃, h₄]
  simp [transact, h₁, h₂, h₃, h₄] at h

theorem serial_fresh {n k i : Nat} (h : Name.formed i ∈ serial n k) : n ≤ i ∧ i < n+k := by
  simp only [serial, List.mem_map, List.mem_range] at h
  obtain ⟨j,hj,he⟩ := h
  injection he with hi
  omega

theorem historical_fresh {D : Catalogue} {op : Extra} {x y : NValue} {n i : Nat} {b : Pair} {m : Marker}
    (hprior : i < n) : Name.formed i ∉ (transact D op x y n b m).formed.map Prod.snd := by
  intro hm
  rw [(transaction_numbered D op x y n b m).2] at hm
  have h := serial_fresh hm
  omega

-- Old outcome translation stays the actual peer theorem (no changed definition).
#check LoomE3.Edition3.same_record
#check LoomE3.Edition3.same_entry
end LoomE3.Names.SevenTail
