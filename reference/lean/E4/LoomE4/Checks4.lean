import LoomE4.Checks
import LoomE4.Programs.Halves
import LoomE4.Programs.Euclid
import LoomE4.Edition3.Record
import LoomE4.Digits
import LoomE4.DivisionRange
import LoomE4.Steps
import LoomE4.LongDivision
import LoomE4.LongProduct
import LoomE4.Names.Compare
import LoomE4.Names.Memory
/-
Small cases of the later operations, decided when this is built, and the theorems on them and on names word for word, so that a statement
that says less can't slip in. The cases of edition 3 (`Checks.lean`) hold here too.
-/
namespace LoomE4.Checks

-- the later operations: prices reckoned by hand from table E4-b of the page
def row (op : PrimOp) (x y : Nat) : Nat × Nat × Nat × Nat := let q := (primEvent op (n x) (n y)).1; (q.work, q.cons, q.lo, q.hi)
def out (op : PrimOp) (x y : Nat) : Option Nat := match (primEvent op (n x) (n y)).2 with | .nat z => some z | _ => none
-- 5 and 3: a = 3, b = 2, R = 2, p = bits(14) = 4, so 3 + 2 + 2 + 16 + 3; 101 and 011 is 001; or 111; xor 110
example : row .band 5 3 = (26, 1, 1, 2) ∧ out .band 5 3 = some 1 := by decide
example : row .bor 5 3 = (28, 3, 3, 3) ∧ out .bor 5 3 = some 7 := by decide
example : row .bxor 5 3 = (28, 3, 3, 3) ∧ out .bxor 5 3 = some 6 := by decide
-- equal widths: and keeps the leading digit, xor loses it. 6 and 7: a = b = 3, R = 3, p = bits(16) = 5, so 3 + 3 + 3 + 20 + 4
example : row .band 6 7 = (33, 3, 3, 3) ∧ row .bxor 6 7 = (33, 1, 1, 2) ∧ out .bxor 6 7 = some 1 := by decide
-- 1 shl 1: a = b = 1, U = 1, R = 2, p = bits(8) = 4, so 1 + 1 + 2 + 16 + 3. 5 shl 2: a = 3, b = 2, U = 3, R = 6, p = bits(16) = 5
example : row .shl 1 1 = (23, 2, 1, 2) ∧ out .shl 1 1 = some 2 := by decide
example : row .shl 5 2 = (3 + 2 + 6 + 20 + 8, 5, 5, 6) ∧ out .shl 5 2 = some 20 := by decide
-- 1 shl 2: the possible widths are 1 + 2 to 1 + 3, without the 1 of a 0
example : row .shl 1 2 = (1 + 2 + 4 + 16 + 6, 3, 3, 4) ∧ out .shl 1 2 = some 4 := by decide
-- 0 shl 2, a row of its own: R = 1, p = bits(6) = 3, so 1 + 2 + 1 + 12 + 1; and by 1000, which has 10 digits
example : row .shl 0 2 = (17, 1, 1, 1) ∧ out .shl 0 2 = some 0 ∧ row .shl 0 1000 = (25, 1, 1, 1) := by decide
example : (shlQuote 0 0).row = .shlZero ∧ (shlQuote 1 0).row = .shlNatural := by decide
example (y : Nat) : primEvent .shl (.nat 0) (.nat y) = (.known .shlZero (bits y + 15) 1, .nat 0) := shl_zero y
example {x y W : Nat} (hx : x ≠ 0) (h : bits W + 2 ≤ bits y) : W < 2 ^ (bits y - 1) ∧ 2 ^ (bits y - 1) < (shlQuote x y).work := shl_certified hx h
example {P : Program} {σ : Schedule} {x : Value} {k : Pair} {o : Outcome} {r : Refusal} (h : Runs P σ x k o) (hr : o.result = .cut r) (hc : r.certified = true) :
    ∃ n y, n ≠ 0 ∧ r.operands = [.nat n, .nat y] ∧ r.work = (shlQuote n y).work ∧
      r.before.W < 2 ^ (bits y - 1) ∧ 2 ^ (bits y - 1) < r.work := certified_stop h hr hc
-- the certificate is a matter of the row: with W = 1 an amount of 3 digits is enough for it with 1, and not with 0
example : [1, 0].map (fun x => let q := shlQuote x 4
    (⟨⟨"d", "o"⟩, 1, [q.row], .work, q.work, q.lo, q.hi, ⟨1, 0⟩, [n x, n 4]⟩ : Refusal).certified) = [true, false] := by decide
-- 22 shr 3, near: a = 5, b = 2 ≤ bits(5), L = 2, R = 3, p = bits(14) = 4, so 5 + 2 + 3 + 16 + 5. 1 shr 2, far: 1 + 2 + 1 + 12 + 1
example : row .shr 22 3 = (31, 2, 2, 3) ∧ out .shr 22 3 = some 2 := by decide
example : row .shr 1 2 = (17, 1, 1, 1) ∧ out .shr 1 2 = some 0 := by decide
-- 5 times 6: a = b = 3, R = 6, p = bits(16) = 5, so 3 + 3 + 6 + (6 + 40) + (9 + 12); 30 has 5 digits
example : row .mul 5 6 = (79, 5, 5, 6) ∧ out .mul 5 6 = some 30 := by decide
example : row .mul 2 2 = (56, 3, 3, 4) ∧ row .mul 3 3 = (56, 4, 3, 4) ∧ row .mul 0 6 = (3 + 1 + 4 + (4 + 32) + (3 + 8), 1, 1, 3) ∧ row .mul 12 5 = (87, 6, 6, 7) := by decide
example (x y : Nat) : (primEvent .mul (n x) (n y)).2 = n (x * y) ∧ (primEvent .mul (n x) (n y)).1.cons = bits (x * y) := ⟨rfl, rfl⟩
-- 7 divided by 3: a = 3, b = 2, B = 3, K = 2, R = 7, p = 4, so 3 + 2 + 7 + (3 + 2 + 32) + (3 + 8 + 2 + 7); by 7 and 1 as well
-- 3 by 7: a = 2, b = 3, R = 6, p = 4, so 2 + 3 + 6 + 32 and the R steps
def div (x y : Nat) : Nat × Nat × Nat × Nat × Row := let q := (primEvent .divmod (n x) (n y)).1; (q.work, q.cons, q.lo, q.hi, q.row)
example : div 7 3 = (69, 6, 5, 7, .divmodFunded) ∧ div 7 7 = (77, 5, 5, 7, .divmodFunded) ∧ div 7 1 = (67, 7, 7, 7, .divmodFunded) := by decide
example : div 3 7 = (49, 6, 6, 6, .divmodShort) ∧ div 7 0 = (8, 3, 3, 3, .divmodZero) := by decide
-- the numbers that the page itself works out
-- SOURCE compiler/m2/editions/E4/EDITION.md: "2·2 costs [56,3] and 3·3 costs [56,4]. 12·5 costs [87,6]. 1 ÷ 2 costs [45,5], and 13 `and` 6, which is 4, costs [34,3]."
example : div 1 2 = (45, 5, 5, 5, .divmodShort) ∧ row .band 13 6 = (34, 3, 1, 3) ∧ out .band 13 6 = some 4 := by decide
-- SOURCE compiler/m2/editions/E4/EDITION.md: "so w = 4+2+8+46+25 = 85. q = 4 and r = 1, so c = 3+3+1 = 7."
example : div 13 3 = (85, 7, 6, 8, .divmodFunded) := by decide
-- the sharper lower bound: 5 only if the widths are equal or one apart; with b = 1 there is one construction
example : [(4, 4), (8, 4), (16, 4), (255, 2), (255, 1)].map (fun q => (div q.1 q.2).2.2.1) = [5, 5, 6, 10, 12] := by decide
-- the one hole: with 3 digits by 2 the construction 7 doesn't occur, and 5 and 6 do
example : ([4, 5, 6, 7].flatMap fun x => [2, 3].map fun y => (div x y).2.1).all (fun c => c = 5 ∨ c = 6) = true := by decide
example : (primEvent .divmod (n 7) (n 3)).2 = .tuple [n 2, n 1] ∧ (primEvent .divmod (n 7) (n 0)).2 = .tuple [n 0, n 7] := ⟨rfl, rfl⟩
example (x y : Nat) (h : 0 < y) : ∃ q r, (primEvent .divmod (n x) (n y)).2 = .tuple [n q, n r] ∧ x = y * q + r ∧ r < y :=
  ⟨x / y, x % y, rfl, (divmod_right x y).2.1, ((divmod_right x y).2.2.1 h).1⟩
example (x : Nat) : (primEvent .divmod (n x) (n 0)).2 = .tuple [n 0, n x] := by show divmodOf x 0 = _; simp [divmodOf, n]
example (a b : Nat) : Returns Euclid.program (.tuple [n a, n b]) (n (Nat.gcd a b)) (Euclid.fullPrice a b) := (Euclid.solves.2 (a, b)).2
-- names: a division makes three values in one event, quotient, remainder, tuple; one by zero makes the tuple alone, over the standing zero
section
open Names
def pairOf : NControl → Option (Name × List Name) | .ret (.tuple a vs) => some (a, vs.map NValue.name) | _ => none
def D0 : Catalogue := ⟨[(.nat 7, .label "seven"), (.nat 0, .zero)]⟩
def commitOf (x y : Nat) := (primEffect D0 .divmod (.nat (.doc (.label "seven")) x) (.nat (.formed 4) y)).commit newRule 5
example : (commitOf 7 3).1.made = [(.nat 2, .formed 5), (.nat 1, .formed 6), (.tuple [.formed 5, .formed 6], .formed 7)] ∧
    pairOf (commitOf 7 3).2.1 = some (.formed 7, [.formed 5, .formed 6]) ∧ (commitOf 7 3).2.2 = 8 := by decide
example : (commitOf 7 0).1.made = [(.tuple [.doc .zero, .doc (.label "seven")], .formed 5)] ∧
    pairOf (commitOf 7 0).2.1 = some (.formed 5, [.doc .zero, .doc (.label "seven")]) ∧ (commitOf 7 0).2.2 = 6 := by decide
end
-- a wrong kind costs the headers and one, forms nothing and gives none
example : [PrimOp.band, .bor, .bxor, .shl, .shr, .mul, .divmod].map (fun op => (primEvent op (.tuple []) (n 5)).1.price) = List.replicate 7 ⟨5, 0⟩ := by decide
example : Halves.fullPrice 22 = ⟨20 + 4 + 4 * (4 + 5) + 15, 8⟩ := by decide
example (k : Nat) : Returns Halves.program (n k) (.tuple [n (k / 2), n (k % 2)]) (Halves.fullPrice k) := (Halves.solves.2 k).2
-- The theorems on names and on what a value costs, word for word: without a second place, one that says less would go unnoticed.
section
open Names
example (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    (newRun D P σ x k).names = ((newRun D P σ x k).trace.map fun x => formedBy x.base.row).sum + 1 := counter_counts D P σ x k
example (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    ∀ e ∈ (newRun D P σ x k).trace, e.act.made.length = formedBy e.base.row := event_forms_its_row D P σ x k
example (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) (i : Nat) (key : Key) (a : Name)
    (h : ((newRun D P σ x k).trace.reverse.flatMap fun e => e.act.made)[i]? = some (key, a)) : a = .formed (i + 1) := kth_value_formed D P σ x k i key a h
example (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    let t := (newRun D P σ x k).trace
    (∀ e ∈ t, e.base.cons = (e.act.made.map fun v => v.1.cost).sum) ∧
      ((t.reverse.flatMap fun e => e.act.made).map fun v => v.1.cost).sum = paidC t := construction_is_cost D P σ x k
example (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) {later earlier : List NEvent} {e : NEvent}
    (h : (newRun D P σ x k).trace = later ++ e :: earlier) {j : Nat} {key : Key} {a : Name} (hj : e.act.made[j]? = some (key, a)) :
    a = .formed ((earlier.reverse.flatMap fun e => e.act.made).length + j + 1) := event_numbers D P σ x k h hj
example (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) {later earlier : List NEvent} {e : NEvent}
    (h : (newRun D P σ x k).trace = later ++ e :: earlier) (h3 : formedBy e.base.row = 3) :
    let m := (earlier.reverse.flatMap fun e => e.act.made).length
    ∃ q r, e.act = .divided q r (.formed (m + 1)) (.formed (m + 2)) (.formed (m + 3)) ∧ e.base.cons = 3 + bits q + bits r := division_event D P σ x k h h3
example {D : Catalogue} {P : Program} {σ : Schedule} {x : Value} {k : Pair} {t : List NEvent}
    {vs : List NValue} (h : Moment D P σ x k t vs) {m n : Nat} (hu : ∃ v ∈ vs, NValue.nat (.formed m) n ∈ v.parts) :
    (∃ e ∈ t, (.nat n, .formed m) ∈ e.act.made ∧ e.base.cons = (e.act.made.map fun v => v.1.cost).sum) ∧
      bits n ≤ paidC t ∧ bits n ≤ k.C := made_number_paid h hu
example {D : Catalogue} {P : Program} {σ : Schedule} {x : Value} {k : Pair} {t : List NEvent}
    {vs us : List NValue} (h : Moment D P σ x k t vs)
    (hu : ∀ u ∈ us, (∃ v ∈ vs, u ∈ v.parts) ∧ ∃ m, u.name = .formed m) (hd : (us.map NValue.name).Nodup) :
    (us.map fun u => u.key.cost).sum ≤ paidC t ∧ (us.map fun u => u.key.cost).sum ≤ k.C := held_cost_paid h hu hd
example {P : Program} {x : Value} {σ : Schedule} {k : Pair} (hD : Good D P x)
    {t t' : List NEvent} {vs vs' : List NValue} (h : Moment D P σ x k t vs) (h' : Moment D P σ x k t' vs')
    {u u' : NValue} (hu : ∃ v ∈ vs, u ∈ v.parts) (hu' : ∃ v ∈ vs', u' ∈ v.parts) (he : u.name = u'.name) : u = u' := one_name_one_value hD h h' hu hu' he
example {D : Catalogue} {P : Program} {σ : Schedule} {c d : NConfig Nat} (h : c.core = d.core) :
    let o := nrun newRule D P σ c
    let o' := nrun newRule D P σ d
    o.result = o'.result ∧ o.bal = o'.bal ∧ o.names = o'.names ∧
      ∃ new, o.trace = new ++ c.trace ∧ o'.trace = new ++ d.trace := core_decides h
example {D : Catalogue} {P : Program} {σ : Schedule} {m n : Nat} {c c' : NConfig Nat}
    (hd : Dead m c) (hm : m < c.names) (h : after newRule D P σ n c = some c') :
    Dead m c' ∧ ∃ new, c'.trace = new ++ c.trace ∧ ∀ x ∈ new, ¬ x.mentions m := dead_stays_dead hd hm h
example {D : Catalogue} {P : Program} {σ : Schedule} {m : Nat} {c : NConfig Nat}
    (hd : Dead m c) (hm : m < c.names) :
    let o := nrun newRule D P σ c
    (∀ v ∈ o.result.holders, Name.formed m ∉ v.names) ∧
    (∀ r ops, o.result = .cut r ops → Name.formed m ∉ ops) ∧
    ∃ new, o.trace = new ++ c.trace ∧ ∀ x ∈ new, ¬ x.mentions m := dead_at_end hd hm
example (D : Catalogue) (P : Program) (σ : Schedule) (x : Value) (k : Pair) :
    let o := oldRun D P σ x k
    let n := newRun D P σ x k
    o.trace.map NEvent.base = n.trace.map NEvent.base ∧
    ledger k o.trace.reverse = ledger k n.trace.reverse ∧
    o.bal = n.bal ∧
    o.result = n.result.rename (oldName D P σ x k) ∧
    (∀ d, oldName D P σ x k (.doc d) = .doc d) ∧
    o.erase = n.erase ∧ n.erase = outcome P σ x k := two_ways_one_run D P σ x k
example (x y : Nat) :
    divmodOf x y = .tuple [.nat (x / y), .nat (x % y)] ∧ x = y * (x / y) + x % y ∧
      (0 < y → x % y < y ∧ ∀ q r, x = y * q + r → r < y → q = x / y ∧ r = x % y) ∧ (y = 0 → x / y = 0 ∧ x % y = x) := divmod_right x y
example (x y : Nat) : (divmodQuote x y).cons = if y = 0 then 3 else 3 + bits (x / y) + bits (x % y) := divmod_cons x y
-- an event that divides mentions the numbers of its three values, and of its operands, and no other
def division : NEvent := ⟨⟨⟨"d", "o"⟩, 1, .divmodFunded, 69, 6⟩, [.doc (.label "seven"), .formed 4], .divided 2 1 (.formed 5) (.formed 6) (.formed 7)⟩
example : [4, 5, 6, 7].all (fun m => .formed m ∈ division.operands ∨ .formed m ∈ division.act.made.map (·.2)) := by decide
example : division.mentions 4 ∧ division.mentions 5 ∧ division.mentions 6 ∧ division.mentions 7 ∧ ¬ division.mentions 3 ∧ ¬ division.mentions 8 := by
  simp [NEvent.mentions, division]
-- a program that divides wants the standing zero installed, under its own name; then its names are in order, also if the pool has no zero
def halve : Program := one (.prim s .divmod (.loc s 0) (.loc s 0))
def five (z : List (Value × DocName)) : Catalogue := ⟨(.nat 5, .label "five") :: z⟩
example : (five [(.nat 0, .zero)]).good halve (n 5) = true ∧ (five []).good halve (n 5) = false := by decide
end
-- the digits read: 7 by 3 (a = 3, b = 2); 6 and 3 meet in 2, whose leading place is 1; 12 and 10 differ first at place 2
example : digits .divmod 7 3 = ⟨some [⟨false, 2, 0, .dividend⟩, ⟨true, 0, 1, .divisor⟩], some []⟩ ∧ digits .mul 5 6 = ⟨some (columns 3 3), some []⟩ ∧
    digits .divmod 3 7 = ⟨none, some [⟨false, 1, 0, .remainder⟩]⟩ ∧ digits .divmod 7 0 = ⟨none, none⟩ := by decide
example : digits .shl 1 5 = ⟨some [⟨true, 2, 0, .amount⟩], some [⟨false, 0, 0, .copy⟩]⟩ ∧ digits .shl 0 5 = ⟨none, some []⟩ := by decide
example : digits .band 6 3 = ⟨some [⟨false, 1, 1, .column⟩, ⟨true, 1, 1, .column⟩], some [⟨false, 0, 1, .column⟩, ⟨true, 0, 1, .column⟩]⟩ ∧
    digits .compare 12 10 = ⟨none, some [⟨false, 3, 2, .compare⟩, ⟨true, 3, 2, .compare⟩]⟩ := by decide
example (op : PrimOp) (x y : Nat) : ∀ r ∈ (digits op x y).all, ∀ i, r.has i → i < bits (r.of x y) := digits_inside op x y
example (op : PrimOp) {x y x' y' : Nat} (hx : bits x = bits x') (hy : bits y = bits y') (zx : x = 0 ↔ x' = 0)
    (zy : y = 0 ↔ y' = 0) (h : ∀ r ∈ (digits op x y).all, ∀ i, r.has i → (r.of x y).testBit i = (r.of x' y').testBit i) :
    (primEvent op (.nat x) (.nat y)).1 = (primEvent op (.nat x') (.nat y')).1 ∧
      (op ≠ .divmod ∨ y ≠ 0 → (primEvent op (.nat x) (.nat y)).2 = (primEvent op (.nat x') (.nat y')).2) := digits_enough op hx hy zx zy h
-- the steps of 3 by 7, and the size pass of a result 1 with room for 3 digits
example : shortSteps 2 = [.remainder 1, .remainder 0, .quotient, .head, .slot false, .slot true] ∧ sizePass 1 3 = [2, 1, 0] ∧ sizePass 5 3 = [2] := by decide
-- the steps of a division with a = 2 and b = 1, written out; and 13 by 3 carried out: the quotient is 100, the remainder 1
section
open LongDivision
example : schedule 2 1 = [.load 1, .load 0, .column 1 0, .column 1 1, .quotient 1, .column 0 0, .column 0 1, .quotient 0, .remainder 0] ++
    [.copyQ 1, .copyQ 0, .copyR 0, .head, .slot false, .slot true] := by decide
example : (follow 2 3 13 3 (schedule 4 2) (fresh (fun _ => true) (fun _ => true) true true true)).hand.notes = ⟨3, 1,
    [.quotient 2 true, .quotient 1 false, .quotient 0 false, .remainder 0 true, .head, .slot false, .slot true]⟩ := by decide
example {n d : Nat} (hd : 0 < d) (h : bits d ≤ bits n) (buffer store : Nat → Bool) (sign carry kept : Bool) :
    let a := bits n
    let b := bits d
    let l := schedule a b
    let N := (follow b (a - b + 1) n d l (fresh buffer store sign carry kept)).hand.notes
    N.widthQ = bits (n / d) ∧ N.widthR = bits (n % d) ∧
    N.cells = quotientCells (n / d) ++ remainderCells (n % d) ++ [.head, .slot false, .slot true] ∧
    numberQ N.cells = n / d ∧ numberR N.cells = n % d ∧ N.cells.length = (divmodQuote n d).cons ∧
    l.length = (b + 1) + (a - b + 1) * ((b + 1) + 1) + b + (a + 4) ∧
    (divmodQuote n d).work = a + b + (a + 4) + ((b + 1) + (a - b + 1) + 8 * pw a b) + l.length := division_steps hd h buffer store sign carry kept
example {n d : Nat} (hd : 0 < d) (h : bits d ≤ bits n) (M : Machine) (hq : M.hand.notes.widthQ = 0) :
    let b := bits d
    let K := bits n - b + 1
    let M' := follow b K n d (sizeSteps b K) M
    (∀ k, k < K → M'.store k = (n / d).testBit k) ∧ (∀ i, i < b → M'.buffer i = (n % d).testBit i) ∧
      M'.hand.notes = ⟨bits (n / d), bits (n % d), M.hand.notes.cells⟩ := size_pass_keeps hd h M hq
example {n d : Nat} (hd : 0 < d) (h : bits d ≤ bits n) (M : Machine) (k : Nat) (hk : k ≤ bits n - bits d + 1) :
    let K := bits n - bits d + 1
    let s := signed (bits d) (follow (bits d) K n d (loads (bits d) ++ roundsTo (bits d) K k) M).buffer
    s < d ∧ -(d : Int) ≤ s := buffer_enough hd h M k hk
example (a b : Nat) : ∀ t ∈ schedule a b, ∀ i, (t.spot = some (.buffer i) → i < b + 1) ∧ (t.spot = some (.store i) → i < a - b + 1) :=
  schedule_spots a b
end
-- the steps of a product of two numbers of two digits, and 3·3 carried out: 1001
section
open LongProduct
example : schedule 2 2 = [.add 0 0, .close 0, .add 0 1, .add 1 0, .close 1, .add 1 1, .close 2, .close 3] ++
    [.copy 3, .copy 2, .copy 1, .copy 0] := by decide
example : (follow 3 3 (schedule 2 2) (LongProduct.fresh fun _ => true)).hand = ⟨0, 4, [(3, true), (2, false), (1, false), (0, true)]⟩ := by decide
example (x y : Nat) (store : Nat → Bool) :
    let a := bits x
    let b := bits y
    let R := a + b
    let l := schedule a b
    let h := (follow x y l (LongProduct.fresh store)).hand
    h.width = bits (x * y) ∧ h.cells = ((List.range (bits (x * y))).reverse.map fun k => (k, (x * y).testBit k)) ∧
    number h.cells = x * y ∧ h.cells.length = (mulQuote x y).cons ∧
    l.length = a * b + 2 * R ∧ (mulQuote x y).work = a + b + R + (R + 8 * pw a b) + l.length := product_steps x y store
end
example {a b : Nat} (hb : 2 ≤ b) (hab : b ≤ a) (c : Nat) : (∃ x y, bits x = a ∧ bits y = b ∧ 3 + bits (x / y) + bits (x % y) = c) ↔
      max 5 (a - b + 4) ≤ c ∧ c ≤ a + 4 ∧ ¬ (a = 3 ∧ b = 2 ∧ c = 7) := div_exact hb hab c
-- nothing old has changed, word for word, and which programs that is about
example (P : Edition3.Program) (σ : Schedule) (x : Value) (k : Pair) (o : Outcome) :
    Runs P.up σ x k o ↔ ∃ o₀, Edition3.Runs P σ x k o₀ ∧ o₀.up = o := Edition3.same_runs P σ x k o
example (P : Edition3.Program) (σ : Schedule) (x : Value) : P.up.enters σ x = P.enters σ x ∧ P.up.inA3a = P.inA3a := Edition3.same_entry P σ x
example (D : Names.Catalogue) (P : Edition3.Program) (σ : Schedule) (x : Value) (k : Pair) :
    ∃ o, Edition3.NEnds Names.newRule D P σ (Edition3.nstart D 1 x k) o ∧
      (∀ o', Edition3.NEnds Names.newRule D P σ (Edition3.nstart D 1 x k) o' → o' = o) ∧ Names.newRun D P.up σ x k = o.up :=
  Edition3.same_record D P σ x k
example (P : Edition3.Program) (σ : Schedule) (x : Value) (k : Pair) (o : Edition3.Outcome) :
    Runs P.up σ x k o.up ↔ Edition3.Runs P σ x k o := Edition3.same_run P σ x k o
example (P Q : Edition3.Program) (h : P.up = Q.up) : P = Q := Edition3.Program.up_inj h
example {S : Type} (R : Names.Rule S) (m : S) (D : Names.Catalogue) (P : Edition3.Program) (σ : Schedule) (x : Value) (k : Pair) (o : Edition3.NOutcome S) :
    Edition3.NEnds R D P σ (Edition3.nstart D m x k) o ↔ Names.nrun R D P.up σ (Names.nstart D m x k) = o.up := Edition3.same_record_any_rule ..
example (P : Program) (h : Edition3.oldProgram P = true) : ∃ P₀ : Edition3.Program, P₀.up = P := Edition3.up_onto P h
example : [Sum.program, Gcd.program, Search.program, Parity.program, TupleSum.program].map Edition3.oldProgram = List.replicate 5 true := by decide
example : Edition3.oldProgram Halves.program = false ∧ Edition3.oldProgram Euclid.program = false := by decide

end LoomE4.Checks
