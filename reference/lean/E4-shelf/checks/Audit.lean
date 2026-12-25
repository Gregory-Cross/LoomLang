import Lean.Elab.Command
import Shelf4
import Shelf4.Network.Pins
import LoomE4.Decode
import Shelf.Pell.ShelfAudit
/-
Run by checks/check.py, for whoever wants to know what the theorems say: each main theorem says what is written here, and the programs of the
theorems are those of the files in data (edition 4) and examples (edition 3), compared whole: definitions, sites, literals, choices, entry.
White space in those files doesn't matter. This file reads its signs as the proof files leave them, so it is no guard: that is
../../E3/checks/fingerprints.py, which takes from here the names under `named` and looks for axioms too.
-/
open Lean Elab Command LoomE4
namespace ShelfAudit       -- so that a proof file may call something of its own `same3`

def named : List Name := [
  /- 01 to 05 -/ `LoomE4.First01.whole, `LoomE4.First01.enters, `LoomE4.First02.whole, `LoomE4.First02.enters, `LoomE4.First03.whole, `LoomE4.First03.enters,
    `LoomE4.First04.whole, `LoomE4.First04.answer_numbers, `LoomE4.First04.otherwise, `LoomE4.First04.enters, `LoomE4.First05.whole, `LoomE4.First05.enters,
  /- any program of edition 3 -/ `LoomE3.same_runs, `LoomE3.Behaves.carry, `LoomE3.Returns.carry, `LoomE3.returned_back, `LoomE3.enters_on4,
  /- 08 -/ `LoomE4.ShelfPrime.primeRun, `LoomE4.ShelfPrime.yes_iff_good, `LoomE4.ShelfPrime.accepts, `LoomE4.ShelfPrime.enters_prime,
    `LoomE4.ShelfPrime.enters_good, `LoomE4.ShelfPrime.returns7, `LoomE4.ShelfPrime.refuses7, `BothEditions.same_yes,
    `LoomE4.Cost.enough, `LoomE4.Cost.enough_good, `LoomE4.Cost.bound7, `LoomE4.Cost.whole_returns,
  /- 10 -/ `LoomE4.ShelfPell.smallestRun, `LoomE4.ShelfPell.positive_iff, `LoomE4.ShelfPell.acceptsLeast, `LoomE4.ShelfPell.entersPell,
    `LoomE4.ShelfPell.price2, `LoomE4.ShelfPell.refusesSecond, `PellBoth.same_yes,
  /- 13 -/ `LoomE4.ShelfCode.distanceRun, `LoomE4.ShelfCode.enters_code, `LoomE4.ShelfCode.newXorBits_compute, `LoomE3.ShelfCode.oldXorBits_compute,
    `LoomE4.xorBits_compute, `LoomE4.ShelfCode.sample_yes, `LoomE4.ShelfCode.sample_no, `CodeBoth.same_yes,
  /- 16 -/ `LoomE4.ProthShelf.prothRun, `LoomE4.ProthShelf.yes_iff_good, `LoomE4.ProthShelf.Price.allowance_returns, `LoomE4.ProthShelf.Price.allowance_unique,
    `LoomE4.ProthShelf.Price.exactGoodPrice,
  /- 17 -/ `LoomE4.ShelfRows.rowsRun, `LoomE4.ShelfRows.sat_any_iff, `LoomE4.ShelfRows.unsat_any_iff, `LoomE4.ShelfRows.unsat_certificate_iff,
    `RowsMath.inconsistent_has_combination, `LoomE4.ShelfRows.sat_any_return, `LoomE4.ShelfRows.unsat_any_return, `LoomE4.ShelfRows.Price.mainSatReturns,
    `LoomE4.ShelfRows.Price.mainUnsatReturns, `LoomE4.ShelfRows.Price.enough_sat, `LoomE4.ShelfRows.Price.enough_unsat,
  /- 18 -/ `LoomE4.Network.check_run_sound, `LoomE4.Network.typed_returns, `LoomE4.Network.malformed_no_claim, `LoomE4.Network.zeroOne,
    `LoomE4.Network.Pins.yes_iff, `LoomE4.Network.Pins.no_iff, `LoomE4.Network.Pins.only_two,
  /- 19 -/ `LoomE4.ShelfCount.countRun, `LoomE4.ShelfCount.countReturns, `LoomE4.ShelfCount.entersCount,
  /- 20 -/ `LoomE4.ShelfGraph.graphRun, `LoomE4.ShelfGraph.graphReturns, `LoomE4.ShelfGraph.returns42, `Textbook.graph42, `Textbook.ramsey55,
  /- 21 -/ `LoomE4.Colours.coloursRun, `LoomE4.Colours.yes_iff_good, `LoomE4.Colours.returns, `LoomE4.Colours.enters, `LoomE4.Colours.evidence_iff,
    `LoomE4.Colours.nevada_least,
  /- 22 -/ `LoomE4.Circuits.circuitsRun, `LoomE4.Circuits.answered, `LoomE4.Circuits.yes_iff, `LoomE4.Circuits.raw_returns, `LoomE4.Circuits.invalid_iff, `LoomE4.Circuits.enters,
  /- any program -/ `BothEditions.lower_lift, `BothEditions.lift_lower, `LoomE4.value_plain, `LoomE4.value_ruled, `LoomE4.value_of_run,
    `LoomE4.returns_of_value, `LoomE4.value_iff_run]

/-! Are the statements below read at all? This one is false, and Lean must say so. -/
/--
error: Tactic `decide` proved that the proposition
  1 = 2
is false
-/
#guard_msgs in
example : 1 = 2 := by decide

/-! The statements once more, so that none can be weakened unseen, and what the definitions of this folder mean that they name. Not here: those of ../E4. -/

/-! 01 to 05, in the words of edition 4. `on4` writes a program of edition 3 as one of edition 4, and it is compared at the end with what
edition 4's reader makes of the shelf's file. Of the prices that go on from field to field or from n to n − 1 the audit of ../E3-shelf says what they are. -/
theorem read_as {P : Program} {x v w : Value} {p q : Pair} (h : Returns P x v p) (hv : v = w) (hp : p = q) : Returns P x w q := hv ▸ hp ▸ h
example (x : Value) : Returns LoomE3.First01.program.on4 x (match x with | .nat n => .nat (n + 2) | _ => .case ⟨"option", 2⟩ 0 (.tuple []))
    (match x with
      | .nat n => ⟨5 + bits n + 3 * (max (bits n) 2 + 1) + 4 * bits (2 * (bits n + 2 + 2)), bits (n + 2)⟩
      | _ => ⟨7, 0⟩) := by
  cases x with
  | nat n =>
    have e : (LoomE3.First01.price (.nat n)).on4 = ⟨5 + bits n + 3 * (max (bits n) 2 + 1) + 4 * bits (2 * (bits n + 2 + 2)), bits (n + 2)⟩ :=
      Pair.ext' (show 3 + (addQuote n 2).work = _ by simp only [addQuote, pw, show bits 2 = 2 from rfl]; omega) rfl
    exact read_as (First01.whole (.nat n)) rfl e
  | _ => exact First01.whole _
example (x : Value) : Returns LoomE3.First02.program.on4 x (match x with | .nat n => .nat (if n < 6 then 6 else n) | _ => .case ⟨"option", 2⟩ 0 (.tuple []))
    (match x with
      | .nat n => ⟨11 + bits n + 4 * bits (2 * (bits n + 3 + 2)) + (if bits n = 3 then 6 else 0), 2⟩
      | _ => ⟨8, 0⟩) := by
  cases x with
  | nat n =>
    have e : (LoomE3.First02.price (.nat n)).on4 = ⟨11 + bits n + 4 * bits (2 * (bits n + 3 + 2)) + (if bits n = 3 then 6 else 0), 2⟩ :=
      Pair.ext' (show 4 + (LoomE3.compareQuote n 6).work = 11 + LoomE3.bits n + 4 * LoomE3.bits (2 * (LoomE3.bits n + 3 + 2)) + (if LoomE3.bits n = 3 then 6 else 0) by
        simp only [LoomE3.compareQuote, LoomE3.pw, show LoomE3.bits 6 = 3 from rfl]; split <;> simp [LoomE3.Quote.known] <;> omega) rfl
    exact read_as (First02.whole (.nat n)) (congrArg Value.nat (show max n 6 = if n < 6 then 6 else n by split <;> omega)) e
  | _ => exact First02.whole _
example (x : Value) : Returns LoomE3.First03.program.on4 x (match x with | .nat n => .nat (n * (n + 1) / 2) | _ => .case ⟨"option", 2⟩ 0 (.tuple []))
    (match x with | .nat n => ⟨3 + (LoomE3.First03.sumPrice n).W, 0 + (LoomE3.First03.sumPrice n).C⟩ | _ => ⟨8, 0⟩) := by cases x <;> exact First03.whole _
example (ns : List Nat) : Returns LoomE3.First04.program.on4 (.tuple (ns.map .nat)) (.nat ns.sum) (LoomE3.First04.price (.tuple (ns.map .nat))).on4 := by
  have h := First04.whole (.tuple (ns.map .nat))
  rwa [First04.answer_numbers, BothEditions.lower_tuple, List.map_map] at h
example (x : Value) (h : ¬ ∃ ns : List Nat, x = .tuple (ns.map .nat)) :
    Returns LoomE3.First04.program.on4 x (.case ⟨"option", 2⟩ 0 (.tuple [])) (LoomE3.First04.price (BothEditions.lower x)).on4 :=
  show Returns _ x .none _ from First04.otherwise x h ▸ First04.whole x
example (x : Value) : Returns LoomE3.First05.program.on4 x (match x with | .case c j v => if c = ⟨"option", 2⟩ ∧ j = 1 then v else .nat 0 | _ => .nat 0) ⟨4, 0⟩ := by
  cases x with
  | case c j v =>
    have e : (BothEditions.choiceBack c = LoomE3.option ∧ j = 1) ↔ (c = ⟨"option", 2⟩ ∧ j = 1) := by cases c; simp [BothEditions.choiceBack, LoomE3.option]
    refine read_as (First05.whole (.case c j v)) ?_ rfl
    simp only [BothEditions.lower, LoomE3.First05.answer, e]
    split
    · exact BothEditions.lift_lower v
    · rfl
  | _ => exact First05.whole _
example (x : Value) : LoomE3.First01.program.on4.enters none x = x.ok LoomE3.First01.program.on4 ∧ LoomE3.First02.program.on4.enters none x = x.ok LoomE3.First02.program.on4 ∧
    LoomE3.First03.program.on4.enters none x = x.ok LoomE3.First03.program.on4 ∧ LoomE3.First04.program.on4.enters none x = x.ok LoomE3.First04.program.on4 ∧
    LoomE3.First05.program.on4.enters none x = x.ok LoomE3.First05.program.on4 := ⟨First01.enters x, First02.enters x, First03.enters x, First04.enters x, First05.enters x⟩

/-! Any program of edition 3: every run, the behaviour with every allowance, and back from a returned value. -/
example (P : LoomE3.Program) (σ : LoomE3.Schedule) (x : LoomE3.Value) (k : LoomE3.Pair) (o : LoomE3.Outcome) (h : LoomE3.Runs P σ x k o) :
    Runs P.on4 (σ.map LoomE3.Interrupt.on4) (BothEditions.lift x) ⟨k.W, k.C⟩ ⟨o.result.on4, ⟨o.bal.W, o.bal.C⟩, o.trace.map LoomE3.Event.on4⟩ := LoomE3.same_runs h
example (e : LoomE3.Event) (v : LoomE3.Value) (f : Nat) (vs : List LoomE3.Value) (r : LoomE3.Refusal) :
    e.on4 = ⟨⟨e.site.definition, e.site.occurrence⟩, e.visit, e.row.on4, e.work, e.cons⟩ ∧ (LoomE3.End.returned v).on4 = .returned (BothEditions.lift v) ∧
    (LoomE3.End.failed f vs).on4 = .failed f (vs.map BothEditions.lift) ∧ (LoomE3.End.cut r).on4 = .cut r.on4 := ⟨rfl, rfl, rfl, rfl⟩
example (P : LoomE3.Program) (x : LoomE3.Value) (e : LoomE3.End) (p : LoomE3.Pair) (h : LoomE3.Behaves P none x e p) (k : Pair) :
    ∃ o, Runs P.on4 none (BothEditions.lift x) k o ∧ (∀ o', Runs P.on4 none (BothEditions.lift x) k o' → o' = o) ∧
      ((⟨p.W, p.C⟩ : Pair) ≤ k → o.result = e.on4 ∧ total o.trace = ⟨p.W, p.C⟩ ∧ k = ⟨p.W, p.C⟩ + o.bal) ∧
      (¬ (⟨p.W, p.C⟩ : Pair) ≤ k → ∃ r, o.result = .cut r ∧ ((r.axis = .work ∧ k.W < p.W) ∨ (r.axis = .construction ∧ k.C < p.C))) := h.carry k
example (P : LoomE3.Program) (σ : Schedule) (y w : Value) (k : Pair) (o : Outcome) (h : Runs P.on4 σ y k o) (hr : o.result = .returned w) :
    ∃ k₀ o₀, LoomE3.Runs P none (BothEditions.lower y) k₀ o₀ ∧ o₀.result = .returned (BothEditions.lower w) := LoomE3.returned_back h hr
example (P : LoomE3.Program) (σ : LoomE3.Schedule) (x : LoomE3.Value) :
    (P.on4.admitted && (BothEditions.lift x).ok P.on4 && P.on4.screened && P.on4.scheduleOk (σ.map LoomE3.Interrupt.on4)) =
      (P.admitted && x.ok P && P.screened && P.scheduleOk σ) := LoomE3.enters_on4 P σ x
example (P : LoomE3.Program) : P.on4.declared = P.declared.map (fun c => ⟨c.name, c.count⟩) ∧ P.on4.entry = P.entry ∧ P.on4.defs.map (·.arity) = P.defs.map (·.arity) :=
  ⟨rfl, rfl, by simp [LoomE3.Program.on4, LoomE3.Def.on4]⟩

/-! 08 -/
section
open LoomE4.ShelfPrime LoomE3.ShelfPrime
example (σ : Schedule) (v : Value) (k : Pair) (o : Outcome) (h : Runs LoomE4.ShelfPrime.program σ v k o)
    (hy : o.result = .returned (.case ⟨"prime", 1⟩ 0 (.tuple []))) :
    ∃ (n : Nat) (c : Value), v = .tuple [.nat n, .case ⟨"claim", 3⟩ 0 c] ∧
       2 ≤ n ∧ ∀ d : Nat, d ∣ n → d = 1 ∨ d = n :=
  LoomE4.ShelfPrime.primeRun σ v k o h hy
example (v : Value) : (∃ σ k o, Runs LoomE4.ShelfPrime.program σ v k o ∧ o.result = .returned LoomE4.ShelfPrime.yes) ↔
    ∃ n c, v = LoomE4.ShelfPrime.question n c ∧ LoomE4.ShelfPrime.Good n c := LoomE4.ShelfPrime.yes_iff_good v
example (n : Nat) (c : Value) (h : LoomE4.ShelfPrime.Good n c) :
    ∃ p : Pair, Returns LoomE4.ShelfPrime.program (LoomE4.ShelfPrime.question n c) LoomE4.ShelfPrime.yes p :=
  LoomE4.ShelfPrime.accepts h
example (x:LoomE3.Value) :
 (∃ σ k o, LoomE3.Runs LoomE3.ShelfPrime.program σ x k o ∧ o.result=.returned LoomE3.ShelfPrime.yes) ↔
 (∃ σ k o, LoomE4.Runs LoomE4.ShelfPrime.program σ (BothEditions.lift x) k o ∧ o.result=.returned LoomE4.ShelfPrime.yes) :=
  BothEditions.same_yes x
/-- What a right certificate is: these two forms, whose conditions are here, and no third. -/
example (n : Nat) (c : Value) : LoomE4.ShelfPrime.Good n c ↔ n = 2 ∧ c = .case ⟨"pcert", 2⟩ 0 (.tuple []) ∨
    ∃ (g : Nat) (fs : List Value), c = .case ⟨"pcert", 2⟩ 1 (.tuple [.nat g, .tuple fs]) ∧ 2 < n ∧ 1 < g ∧ g < n ∧ 0 < fs.length ∧
      LoomE4.ShelfPrime.GoodRows n g fs 0 1 1 ∧ g ^ (n - 1) % n = 1 :=
  ⟨fun h => by cases h with | leaf => exact .inl ⟨rfl,rfl⟩ | node h1 h2 h3 h4 h5 h6 => exact .inr ⟨_,_,rfl,h1,h2,h3,h4,h5,h6⟩,
   fun h => by rcases h with ⟨rfl,rfl⟩ | ⟨g,fs,rfl,h1,h2,h3,h4,h5,h6⟩; exact .leaf; exact .node h1 h2 h3 h4 h5 h6⟩
example (n g : Nat) (fs : List Value) (i prev acc : Nat) :
    LoomE4.ShelfPrime.GoodRows n g fs i prev acc ↔ i = fs.length ∧ acc = n - 1 ∨
      ∃ (q k t : Nat) (c : Value), fs[i]? = some (.tuple [.nat q,.nat k,.nat t,c]) ∧ prev < q ∧ 0 < k ∧ q*t=n-1 ∧
      g^t%n≠1 ∧ LoomE4.ShelfPrime.Good q c ∧ acc*q^k≤n-1 ∧ LoomE4.ShelfPrime.GoodRows n g fs (i+1) q (acc*q^k) :=
  ⟨fun h => by cases h with | done => exact .inl ⟨rfl,rfl⟩ | next h1 h2 h3 h4 h5 h6 h7 h8 => exact .inr ⟨_,_,_,_,h1,h2,h3,h4,h5,h6,h7,h8⟩,
   fun h => by rcases h with ⟨rfl,rfl⟩ | ⟨q,k,t,c,h1,h2,h3,h4,h5,h6,h7,h8⟩; exact .done; exact .next h1 h2 h3 h4 h5 h6 h7 h8⟩
example (n:Nat) (c:Value) (h:LoomE4.ShelfPrime.Good n c) :
    LoomE4.ShelfPrime.program.enters none (LoomE4.ShelfPrime.question n c)=true := LoomE4.ShelfPrime.enters_good h
example (x : LoomE4.Value) : LoomE4.ShelfPrime.program.enters none x = x.ok LoomE4.ShelfPrime.program := LoomE4.ShelfPrime.enters_prime x
example : Returns LoomE4.ShelfPrime.program (LoomE4.ShelfPrime.question 7 LoomE4.ShelfPrime.cert7) LoomE4.ShelfPrime.yes ⟨5734,383⟩ := LoomE4.ShelfPrime.returns7
example : Returns LoomE4.ShelfPrime.program (LoomE4.ShelfPrime.question 7 LoomE4.ShelfPrime.wrong7) (.case truth 0 .empty) ⟨819,61⟩ :=
  LoomE4.ShelfPrime.refuses7
end

/-! 08, what the check may cost: the theorem, and then the formula, down to numbers of digits. -/
section
open LoomE4.Cost
example (x : Value) (hx : x.ok LoomE4.ShelfPrime.program = true) (k : Pair) (hk : bound x ≤ k) :
    ∃ v o, Runs LoomE4.ShelfPrime.program none x k o ∧ (∀ o', Runs LoomE4.ShelfPrime.program none x k o' → o' = o) ∧ o.result = .returned v ∧
      total o.trace ≤ bound x ∧ k = total o.trace + o.bal ∧ (v = .case ⟨"prime", 1⟩ 0 (.tuple []) ↔
        ∃ (n : Nat) (c : Value), x = .tuple [.nat n, .case ⟨"claim", 3⟩ 0 c] ∧ LoomE4.ShelfPrime.Good n c) := enough x hx k hk
example (n : Nat) (c : Value) (h : LoomE4.ShelfPrime.Good n c) (k : Pair) (hk : bound (.tuple [.nat n, .case ⟨"claim", 3⟩ 0 c]) ≤ k) :
    ∃ o, Runs LoomE4.ShelfPrime.program none (.tuple [.nat n, .case ⟨"claim", 3⟩ 0 c]) k o ∧ o.result = .returned (.case ⟨"prime", 1⟩ 0 (.tuple [])) :=
  enough_good h k hk
example (a : Value) : bound a =
    let s := size a
    let c := components s.D
    let b := if s.route=0 then c.check0 else if s.route=1 then c.check1 else c.check2
    b+times s.counts.leaves c.leaf+times s.counts.internals c.internal+times s.counts.rows c.row := rfl
example (d : Nat) : components d =
    let t := tariffs d
    let r := t.read
    let g := t.get
    let l := t.length
    let c := t.compare
    let e : Pair := ⟨t.productCompare.W-c.W,0⟩
    let m := times 2 r + t.mul
    let mm := times 4 r + t.mul + t.divmod + g
    let pb := times 20 r + times 3 c + t.band + t.shr
    let pe := times 3 r + c
    let p := times 5 r + times d (pb + times 2 mm) + pe
    let tb := times 15 r + times 2 c + e + t.sub
    let te := times 4 r + c
    let q := times d (tb + m) + te
    let rb := times 74 r + times 14 c + e + times 5 g + t.add + l
    let re := times 5 r + times 2 c
    let pl := times 13 r + times 4 c + l
    let pi := times 50 r + times 10 c + times 2 g + t.sub + times 2 l
    ⟨times 16 r+l+times 2 g+times 2 c,
     times 46 r+times 2 l+times 11 c+e+times 4 g+m,
     times 16 r+times 2 l+times 3 c+times 2 g,
     pl,pi+re+p,rb+m+p+q,
     m,mm,p,q,pb,pe,tb,te,rb,re,pl,pi⟩ := rfl
example (d : Nat) : tariffs d =
    let p := bits (2*(2*d+2))
    let p' := bits (2*(3*d+2))
    let compareW := 4*d+4+4*p
    ⟨⟨1,0⟩,⟨d+2,0⟩,⟨d+1,d⟩,⟨compareW,2⟩,⟨max compareW (3*d+4+4*p'),2⟩,
      ⟨5*d+2+4*p,d⟩,⟨5*d+3+4*p,d⟩,⟨d*d+10*d+8*p,2*d⟩,
      ⟨d*d+14*d+13+8*p',2*d+4⟩,⟨3*d+2+4*bits (2*(d+2)),d⟩,
      ⟨d+4+4*bits (2*(d+3)),1⟩⟩ := rfl
example (n : Nat) (k : Nat) (a : Pair) : times k a = ⟨k * a.W, k * a.C⟩ ∧ bits n = if n = 0 then 1 else n.log2 + 1 := ⟨rfl, rfl⟩
example (n j : Nat) (c : Choice) (v : Value) (vs : List Value) : width (.nat n) = bits n ∧ width (.case c j v) = width v ∧
    width (.tuple vs) = max (bits vs.length) (widths vs) ∧ widths [] = 1 ∧ widths (v :: vs) = max (width v) (widths vs) :=
  ⟨by rw [width], by rw [width], by rw [width], by rw [widths], by rw [widths]⟩
example (a b c v : Value) (vs : List Value) (j : Nat) (ch : Choice) :
    certSize (.case ch j v) = (if ch = ⟨"pcert", 2⟩ ∧ j = 1 then cadd ⟨0, 1, 0⟩ (payloadSize v) else ⟨1, 0, 0⟩) ∧
    payloadSize (.tuple [a, .tuple vs]) = rowsSize vs ∧ rowsSize [] = ⟨0, 0, 0⟩ ∧ rowsSize (v :: vs) = cadd (rowSize v) (rowsSize vs) ∧
    rowSize (.tuple [a, b, c, v]) = cadd ⟨0, 0, 1⟩ (certSize v) :=
  ⟨by rw [certSize]; rfl, by rw [payloadSize], by rw [rowsSize]; rfl, by rw [rowsSize], by rw [rowSize]; rfl⟩
/-- Everything else: a leaf, a node without rows, a row without a certificate. -/
example (v : Value) : ((∀ j c w, v ≠ .case j c w) → certSize v = ⟨1, 0, 0⟩) ∧ ((∀ a vs, v ≠ .tuple [a, .tuple vs]) → payloadSize v = ⟨0, 0, 0⟩) ∧
    ((∀ a b c w, v ≠ .tuple [a, b, c, w]) → rowSize v = ⟨0, 0, 1⟩) :=
  ⟨fun h => by unfold certSize; split <;> first | rfl | exact absurd rfl (h _ _ _), fun h => by unfold payloadSize; split <;> first | rfl | exact absurd rfl (h _ _),
    fun h => by unfold rowSize; split <;> first | rfl | exact absurd rfl (h _ _ _ _)⟩
example (a b : Counts) : cadd a b = ⟨a.leaves + b.leaves, a.internals + b.internals, a.rows + b.rows⟩ := rfl
example (n : Value) (c : Value) : (size (.tuple [n, .case ⟨"claim", 3⟩ 0 c])) = ⟨max 3 (width (.tuple [n, .case ⟨"claim", 3⟩ 0 c])), 0, certSize c⟩ := rfl
example : bound (.tuple [.nat 7, .case ⟨"claim", 3⟩ 0 LoomE4.ShelfPrime.cert7]) = ⟨14301, 978⟩ := bound7.1
end

/-! 10 -/
section
open LoomE3.Pell LoomE3.Pell501 LoomE4.ShelfPell
example (v:Value) (σ:Schedule) (k:Pair) (o:Outcome) (hr:Runs program σ v k o)
    (hy:o.result=.returned (.case ⟨"pell",3⟩ 0 .empty)) :
    ∃ d a0 x y rs, v=inputV d a0 x y rs ∧ floorBound d a0 ∧ checkedRows d a0 (LoomE3.Pell.start a0) rs ∧
    0<x ∧ 0<y ∧ x*x=d*y*y+1 ∧ ∀ X Y:Nat, 0<Y → X*X=d*Y*Y+1 → y≤Y ∧ x≤X :=
  smallestRun v hr hy
example (d a0 x y:Nat) (rs:List LoomE3.Pell501.Row) :
    inputV d a0 x y rs=.tuple [.nat d,.nat x,.nat y,.nat 0,.nat a0,.tuple (rs.map fun r=>.tuple [.nat r.1,.nat r.2.1,.nat r.2.2])] := rfl
example (d a0:Nat) : floorBound d a0 ↔ a0*a0<d ∧ d<(a0+1)*(a0+1) := Iff.rfl
example (d a0 x y:Nat) (rs:List LoomE3.Pell501.Row) (hf:floorBound d a0)
    (hc:checkedRows d a0 (LoomE3.Pell.start a0) rs) (hy:0<y) (hs:x*x=d*y*y+1)
    (hl:∀X Y:Nat,0<Y→X*X=d*Y*Y+1→y≤Y∧x≤X) :
    ∃ p, Returns program (inputV d a0 x y rs) (.case ⟨"pell",3⟩ 0 .empty) p :=
  acceptsLeast d a0 x y rs hf hc hy hs hl
example (v:Value) : program.value program.entry [v]=some yes ↔
    ∃ d a0 x y rs, v=inputV d a0 x y rs ∧ 0<a0 ∧ floorBound d a0 ∧ checkedRows d a0 (LoomE3.Pell.start a0) rs ∧ answer d a0 rs.length=(x,y) :=
  positive_iff v
example (v:LoomE3.Value) :
    (∃ σ k o, LoomE3.Runs LoomE3.Shelf10.shelf σ v k o ∧ o.result=.returned (.case ⟨"pell", 3⟩ 0 .empty)) ↔
    (∃ σ k o, LoomE4.Runs LoomE4.ShelfPell.program σ (BothEditions.lift v) k o ∧ o.result=.returned LoomE4.ShelfPell.yes) :=
  PellBoth.same_yes v
example (d a0:Nat) (u:LoomE3.Pell.State) : checkedRows d a0 u [] ↔ False := Iff.rfl
example (d a0:Nat) (u:LoomE3.Pell.State) (r:LoomE3.Pell501.Row) :
    checkedRows d a0 u [r] ↔ rowOK d a0 u r ∧ r=(a0,1,2*a0) := Iff.rfl
example (d a0:Nat) (u:LoomE3.Pell.State) (r r':LoomE3.Pell501.Row) (rs:List LoomE3.Pell501.Row) :
    checkedRows d a0 u (r::r'::rs) ↔ rowOK d a0 u r ∧ 1<r.2.1 ∧ checkedRows d a0 (next d a0 u) (r'::rs) := Iff.rfl
example (d a0 m z a:Nat) (u:LoomE3.Pell.State) :
    rowOK d a0 u (m,z,a) ↔
    m≤a0 ∧ 0<z ∧ 0<a ∧ m+u.m=u.a*u.z ∧ d=m*m+u.z*z ∧ a*z≤a0+m ∧ a0+m<(a+1)*z := Iff.rfl
example (d a0:Nat) (rs:List LoomE3.Pell501.Row) (h:floorBound d a0)
    (hc:checkedRows d a0 (LoomE3.Pell.start a0) rs) :
    0<rs.length ∧ data (state d a0 rs.length)=(a0,1,2*a0) ∧
    ∀ i,0<i → i<rs.length → (state d a0 i).z≠1 :=
  checkedComplete d a0 rs h hc
example (d a0 x y:Nat) (rs:List LoomE3.Pell501.Row) :
    LoomE4.ShelfPell.program.enters none (LoomE4.ShelfPell.inputV d a0 x y rs)=true :=
  LoomE4.ShelfPell.entersPell d a0 x y rs
example : Returns LoomE4.ShelfPell.program (LoomE4.ShelfPell.inputV 2 1 3 2 [(1,1,2)]) LoomE4.ShelfPell.yes ⟨2355,140⟩ := LoomE4.ShelfPell.price2
example : Returns LoomE4.ShelfPell.program (LoomE4.ShelfPell.inputV 2 1 17 12 [(1,1,2)]) (.case truth 0 .empty) ⟨2311,136⟩ :=
  LoomE4.ShelfPell.refusesSecond
end

/-! 13. The words are those of ../E3-shelf, written out. -/
example (σ : LoomE4.Schedule) (v : LoomE4.Value) (k : LoomE4.Pair) (o : LoomE4.Outcome) (h : LoomE4.Runs LoomE4.ShelfCode.program σ v k o)
    (hy : o.result = .returned (.case ⟨"code", 4⟩ 0 (.tuple []))) :
    ∃ (n : Nat) (G : List (List Nat)) (d : Nat) (w l : LoomE4.Value),
      v = .tuple [.nat n, .tuple (G.map fun r => .tuple (r.map .nat)), .nat d, .nat 0, w, l] ∧
      (∀ r ∈ G, r.length = n ∧ ∀ b ∈ r, b = 0 ∨ b = 1) ∧
      (∃ S T, LoomE3.ShelfCode.word n G S ≠ LoomE3.ShelfCode.word n G T ∧ LoomE3.ShelfCode.distance (LoomE3.ShelfCode.word n G S) (LoomE3.ShelfCode.word n G T) = d) ∧
      ∀ S T, LoomE3.ShelfCode.word n G S ≠ LoomE3.ShelfCode.word n G T → d ≤ LoomE3.ShelfCode.distance (LoomE3.ShelfCode.word n G S) (LoomE3.ShelfCode.word n G T) :=
  LoomE4.ShelfCode.distanceRun σ v k o h hy
example (n : Nat) (G : List (List Nat)) (S : Nat → Bool) : LoomE3.ShelfCode.word n G S = (List.range n).map fun i =>
    ((List.range G.length).map fun r => if S r then ((G[r]?.getD [])[i]?).getD 0 else 0).sum % 2 := rfl
example (x y : List Nat) : LoomE3.ShelfCode.distance x y = ((List.range x.length).filter fun i => (x[i]?).getD 0 ≠ (y[i]?).getD 0).length := rfl
example (x : LoomE4.Value) : LoomE4.ShelfCode.program.enters none x = x.ok LoomE4.ShelfCode.program := LoomE4.ShelfCode.enters_code x

/-- The same inputs get a yes on both editions, each with some allowance and some schedule. -/
example (v : LoomE3.Value) :
    (∃ σ k o, LoomE3.Runs LoomE3.ShelfCode.program σ v k o ∧ o.result = .returned (.case ⟨"code", 4⟩ 0 (.tuple []))) ↔
    ∃ σ k o, LoomE4.Runs LoomE4.ShelfCode.program σ (BothEditions.lift v) k o ∧ o.result = .returned (.case ⟨"code", 4⟩ 0 (.tuple [])) := CodeBoth.same_yes v
/-- What one exclusive or of two bits costs in the two programs, as definition 3 of each, without the call and its arguments. -/
example (a b : Nat) (ha : a < 2) (hb : b < 2) :
    (∃ e, LoomE4.ShelfCode.program.defs[3]? = some ⟨"xor", 2, .plain e⟩ ∧ LoomE4.Computes LoomE4.ShelfCode.program [.nat a, .nat b] e (.nat ((a + b) % 2)) ⟨23, 1⟩) ∧
    ∃ e, LoomE3.ShelfCode.program.defs[3]? = some ⟨"xor", 2, .plain e⟩ ∧ LoomE3.Computes LoomE3.ShelfCode.program [.nat a, .nat b] e (.nat ((a + b) % 2)) ⟨31, 2⟩ :=
  ⟨⟨_, rfl, LoomE4.ShelfCode.newXorBits_compute a b ha hb⟩, _, rfl, LoomE3.ShelfCode.oldXorBits_compute a b ha hb⟩
example : LoomE4.Returns LoomE4.ShelfCode.program (.tuple [.nat 3, .tuple [.tuple [.nat 1, .nat 1, .nat 1]], .nat 3, .nat 0,
      .tuple [.tuple [.nat 1], .tuple [.nat 1, .nat 1, .nat 1]], .tuple [.tuple [.nat 0, .nat 0, .nat 0], .tuple [.nat 1, .nat 1, .nat 1]]])
    (.case ⟨"code", 4⟩ 0 (.tuple [])) ⟨4067, 250⟩ := LoomE4.ShelfCode.sample_yes

/-! Any program: what a price is, and how a value of edition 3 is written as one of edition 4. -/
example (P:Program) (x v:Value) (p k:Pair) (h:Returns P x v p) (hk:p≤k) :
    ∃ o,Runs P none x k o ∧ (∀ o',Runs P none x k o'→o'=o) ∧
      o.result=.returned v ∧ total o.trace=p ∧ k=p+o.bal := by
  obtain ⟨o,ho,hu,he,_⟩:=h k
  exact ⟨o,ho,hu,he hk⟩
example (P:Program) (x v:Value) (p k:Pair) (h:Returns P x v p) (hk:¬p≤k) :
    ∃ o, Runs P none x k o ∧ ∃ r,o.result=.cut r ∧
       ((r.axis=.work ∧ k.W<p.W) ∨ (r.axis=.construction ∧ k.C<p.C)) := by
  obtain ⟨o,ho,_,_,he⟩:=h k
  exact ⟨o,ho,he hk⟩
example (P:Program) (x v v':Value) (p p':Pair) (h:Returns P x v p) (h':Returns P x v' p') :
    v=v' ∧ p=p' := Returns.unique h h'
example (a b:Pair) : a≤b ↔ a.W≤b.W ∧ a.C≤b.C := Iff.rfl
example (v:LoomE3.Value) : BothEditions.lower (BothEditions.lift v)=v := BothEditions.lower_lift v
example (v:LoomE4.Value) : BothEditions.lift (BothEditions.lower v)=v := BothEditions.lift_lower v
example (n:Nat) : BothEditions.lift (.nat n)=.nat n := BothEditions.lift_nat n
example (vs:List LoomE3.Value) : BothEditions.lift (.tuple vs)=.tuple (vs.map BothEditions.lift) := BothEditions.lift_tuple vs
example (c:LoomE3.Choice) (j:Nat) (v:LoomE3.Value) :
    BothEditions.lift (.case c j v)=.case ⟨c.name,c.count⟩ j (BothEditions.lift v) := BothEditions.lift_case c j v
example (w : LoomE4.Value) : ∃ v, BothEditions.lift v = w := BothEditions.lift_surj w

/-! 16. One half power shows that n = k·2^e + 1 is prime. -/
section
open LoomE4.ProthShelf LoomE4.ProthShelf.Price
example {x : Value} {σ : Schedule} {k : Pair} {o : Outcome} (h : Runs ProthGenerated.program σ x k o) (hr : o.result = .returned (.nat 1)) :
    ∃ n c e a : Nat, x = .tuple [.nat n, .nat c, .nat e, .nat a] ∧ Good n c e a ∧ 2 ≤ n ∧ ∀ d : Nat, d ∣ n → d = 1 ∨ d = n :=
  prothRun h hr
example (n k e a : Nat) : Good n k e a ↔
    0 < e ∧ 0 < k ∧ k % 2 = 1 ∧ k < 2 ^ e ∧ n = k * 2 ^ e + 1 ∧ 1 ≤ a ∧ a < n ∧ a ^ ((n - 1) / 2) % n = n - 1 := Iff.rfl
example (x : Value) : (∃ σ k o, Runs ProthGenerated.program σ x k o ∧ o.result = .returned (.nat 1)) ↔
    ∃ n c e a : Nat, x = .tuple [.nat n, .nat c, .nat e, .nat a] ∧ Good n c e a := yes_iff_good x
-- The allowance is a formula for every value, and it is exact: no other price returns.
example (x : Value) : ∃ v, Returns ProthGenerated.program x v (allowance x) := allowance_returns x
example {x v : Value} {p : Pair} (h : Returns ProthGenerated.program x v p) : p = allowance x := allowance_unique h
example {n k e a : Nat} (h : Good n k e a) :
    Returns ProthGenerated.program (.tuple [.nat n, .nat k, .nat e, .nat a]) (.nat 1) (certificatePrice n k e a) := exactGoodPrice h
example (n k e a : Nat) : allowance (.tuple [.nat n, .nat k, .nat e, .nat a]) = certificatePrice n k e a := rfl
-- Neither empty nor everything: 17 = 1·2^4 + 1 with a = 3 is a right certificate, a = 2 is not, and their prices are those of the page.
example : Good 17 1 4 3 := by unfold Good; decide
example : ¬ Good 17 1 4 2 := by unfold Good; decide
example : certificatePrice 17 1 4 3 = ⟨2376, 167⟩ := by decide +kernel
example : allowance (.tuple [.nat 17, .nat 1, .nat 4, .nat 2]) = ⟨2289, 151⟩ := by decide +kernel
end

/-! 17. A row is a number: digit j (j < n) is the coefficient of x_j, digit n the right side. Everything in sums, division and remainder:
digit i of a is a / 2^i % 2, a row holds at x if the digits that both have below n are as many, modulo 2, as its digit n says, and the rows
that w marks give 0 = 1 if at every place below n an even number of them has a 1, and at place n an odd number. -/
section
open LoomE4.ShelfRows LoomE4.ShelfRows.Price
def rowsInput (n : Nat) (rs : List Nat) (kind w : Nat) : Value := .tuple [.nat n, .tuple (rs.map .nat), .nat kind, .nat w]
def holds (n r x : Nat) : Prop := ((List.range n).map fun i => r / 2 ^ i % 2 * (x / 2 ^ i % 2)).sum % 2 = r / 2 ^ n % 2
def marks (rs : List Nat) (w i : Nat) : Nat := ((List.range rs.length).map fun j => w / 2 ^ j % 2 * (rs[j]?.getD 0 / 2 ^ i % 2)).sum
def contradict (n : Nat) (rs : List Nat) (w : Nat) : Prop := (∀ i, i < n → marks rs w i % 2 = 0) ∧ marks rs w n % 2 = 1
theorem holds_dot (n r x : Nat) : RowsMath.dot n r x = r.testBit n ↔ holds n r x := RowsMath.row_plain n r x
theorem contradict_combine {n : Nat} {rs : List Nat} (hv : ∀ r ∈ rs, r < 2 ^ (n + 1)) (w : Nat) : RowsMath.combine rs w = 2 ^ n ↔ contradict n rs w :=
  RowsMath.combine_plain n rs hv w
-- The words aren't empty: x + y = 1 at x = 1, y = 0 and not at 0, 0; the three rows of the shelf's second input and not the first two of them.
example : holds 2 7 1 ∧ ¬ holds 2 7 0 := by unfold holds; decide
example : contradict 3 [11, 14, 13] 7 ∧ ¬ contradict 3 [11, 14, 13] 3 := by unfold contradict marks; decide

/-- The first yes, both ways: some run on v returns it exactly if v is a right question and w solves every row. -/
example (v : Value) : (∃ σ k o, Runs LoomE4.ShelfRows.program σ v k o ∧ o.result = .returned (.case ⟨"linear", 2⟩ 0 (.tuple []))) ↔
    ∃ (n : Nat) (rs : List Nat) (w : Nat), v = rowsInput n rs 0 w ∧ (∀ r ∈ rs, r < 2 ^ (n + 1)) ∧ w < 2 ^ n ∧ ∀ r ∈ rs, holds n r w := by
  simp only [← holds_dot]; exact sat_any_iff v
/-- The second yes, both ways: the marked rows give 0 = 1. -/
example (v : Value) : (∃ σ k o, Runs LoomE4.ShelfRows.program σ v k o ∧ o.result = .returned (.case ⟨"linear", 2⟩ 1 (.tuple []))) ↔
    ∃ (n : Nat) (rs : List Nat) (w : Nat), v = rowsInput n rs 1 w ∧ (∀ r ∈ rs, r < 2 ^ (n + 1)) ∧ w < 2 ^ rs.length ∧ contradict n rs w := by
  refine (unsat_any_iff v).trans ⟨?_, ?_⟩ <;> rintro ⟨n, rs, w, h, hv, hw, hc⟩
  · exact ⟨n, rs, w, h, hv, hw, (contradict_combine hv w).1 hc⟩
  · exact ⟨n, rs, w, h, hv, hw, (contradict_combine hv w).2 hc⟩
/-- What the second yes is good for, and that it can always be had: no x solves the rows exactly if some choice of them gives 0 = 1. -/
example (n : Nat) (rs : List Nat) (hv : ∀ r ∈ rs, r < 2 ^ (n + 1)) :
    (¬ ∃ x, x < 2 ^ n ∧ ∀ r ∈ rs, holds n r x) ↔ ∃ w, w < 2 ^ rs.length ∧ contradict n rs w := by
  simp only [← holds_dot, ← contradict_combine hv]
  exact ⟨RowsMath.inconsistent_has_combination n rs hv, fun ⟨w, _, h⟩ => RowsMath.contradiction_sound n rs w h⟩
/-- On a right question a run that returns, returns the yes or `truth.0(⟨⟩)`, by w alone. -/
example (n : Nat) (rs : List Nat) (w : Nat) (hv : ∀ r ∈ rs, r < 2 ^ (n + 1)) (hw : w < 2 ^ n) {σ : Schedule} {k : Pair} {o : Outcome} {v : Value}
    (h : Runs LoomE4.ShelfRows.program σ (rowsInput n rs 0 w) k o) (hr : o.result = .returned v) :
    (v = .case ⟨"linear", 2⟩ 0 (.tuple []) ∧ ∀ r ∈ rs, holds n r w) ∨ (v = .case ⟨"truth", 2⟩ 0 (.tuple []) ∧ ¬ ∀ r ∈ rs, holds n r w) := by
  have h' := sat_any_return n rs w hv hw h hr
  simp only [← holds_dot]
  by_cases hs : RowsMath.Solves n rs w
  · exact .inl ⟨by rw [h', ite_eq_left hs]; rfl, hs.2⟩
  · exact .inr ⟨by rw [h', ite_eq_right hs]; rfl, fun hh => hs ⟨hw, hh⟩⟩
example (n : Nat) (rs : List Nat) (w : Nat) (hv : ∀ r ∈ rs, r < 2 ^ (n + 1)) (hw : w < 2 ^ rs.length) {σ : Schedule} {k : Pair} {o : Outcome} {v : Value}
    (h : Runs LoomE4.ShelfRows.program σ (rowsInput n rs 1 w) k o) (hr : o.result = .returned v) :
    (v = .case ⟨"linear", 2⟩ 1 (.tuple []) ∧ contradict n rs w) ∨ (v = .case ⟨"truth", 2⟩ 0 (.tuple []) ∧ ¬ contradict n rs w) := by
  have h' := unsat_any_return n rs w hv hw h hr
  simp only [← contradict_combine hv]
  by_cases hs : RowsMath.combine rs w = 2 ^ n
  · exact .inl ⟨by rw [h', ite_eq_left hs]; rfl, hs⟩
  · exact .inr ⟨by rw [h', ite_eq_right hs]; rfl, hs⟩

/-- An allowance that is always enough, for right and wrong w alike. b is any number with n ≤ 2^b. -/
def always (n m b : Nat) : Nat := 128 * (n + m + 10) * (4 + (m + 1) * (b + 6))
theorem always_grant (n m b : Nat) : grant n m b = ⟨always n m b, always n m b⟩ := by
  have h : 512 * (n + m + 10) + (m + 1) * (256 * (n + m + 10) + 384 * (n + m + 10) + (b + 1) * (128 * (n + m + 10))) = always n m b := by
    unfold always; generalize n + m + 10 = D; generalize m + 1 = M; grind
  simp only [grant, h]
example (n : Nat) (rs : List Nat) (w b : Nat) (hv : ∀ r ∈ rs, r < 2 ^ (n + 1)) (hw : w < 2 ^ n) (hb : n ≤ 2 ^ b) (k : Pair)
    (hk : always n rs.length b ≤ k.W ∧ always n rs.length b ≤ k.C) :
    ∃ o v, Runs LoomE4.ShelfRows.program none (rowsInput n rs 0 w) k o ∧ (∀ o', Runs LoomE4.ShelfRows.program none (rowsInput n rs 0 w) k o' → o' = o) ∧ o.result = .returned v :=
  let ⟨o, h1, h2, h3, _⟩ := enough_sat n rs w b hv hw hb k (always_grant n rs.length b ▸ hk); ⟨o, _, h1, h2, h3⟩
example (n : Nat) (rs : List Nat) (w b : Nat) (hv : ∀ r ∈ rs, r < 2 ^ (n + 1)) (hw : w < 2 ^ rs.length) (k : Pair)
    (hk : always n rs.length b ≤ k.W ∧ always n rs.length b ≤ k.C) :
    ∃ o v, Runs LoomE4.ShelfRows.program none (rowsInput n rs 1 w) k o ∧ (∀ o', Runs LoomE4.ShelfRows.program none (rowsInput n rs 1 w) k o' → o' = o) ∧ o.result = .returned v :=
  let ⟨o, h1, h2, h3, _⟩ := enough_unsat n rs w b hv hw k (always_grant n rs.length b ▸ hk); ⟨o, _, h1, h2, h3⟩
/-- The exact price of the shelf's two inputs, from the formulas `mainSatPrice` and `mainUnsatPrice`, which hold for every right question. -/
example : Returns LoomE4.ShelfRows.program (rowsInput 3 [11, 6, 13] 0 1) (.case ⟨"linear", 2⟩ 0 (.tuple [])) ⟨2029, 124⟩ := by
  have h := mainSatReturns 3 [11, 6, 13] 1 (by unfold Valid; decide) (by decide)
  rw [ite_eq_left (by decide)] at h; exact (by decide +kernel : entryQuote.price + mainSatPrice 3 [11, 6, 13] 1 = ⟨2029, 124⟩) ▸ h
example : Returns LoomE4.ShelfRows.program (rowsInput 3 [11, 14, 13] 1 7) (.case ⟨"linear", 2⟩ 1 (.tuple [])) ⟨1379, 93⟩ := by
  have h := mainUnsatReturns 3 [11, 14, 13] 7 (by unfold Valid; decide) (by decide)
  rw [ite_eq_left (by decide)] at h; exact (by decide +kernel : entryQuote.price + mainUnsatPrice 3 [11, 14, 13] 7 = ⟨1379, 93⟩) ▸ h
end

/-! 18 is in Shelf4/Network/Pins.lean, which `checks/check.py` builds before this file. -/

/-! 19. The list ps is named by what is in it: every prime below n, once. -/
section
open LoomE4.ShelfCount
example (σ : Schedule) (x : Value) (k : Pair) (o : Outcome) (v : Value) (h : Runs LoomE4.ShelfCount.program σ x k o) (hv : o.result = .returned v) :
    (∃ (n : Nat) (ps : List Nat), x = .nat n ∧ v = .nat ps.length ∧ ps.Nodup ∧ ∀ q, q ∈ ps ↔ q < n ∧ 2 ≤ q ∧ ∀ d : Nat, d ∣ q → d = 1 ∨ d = q) ∨
    ((∀ n, x ≠ .nat n) ∧ v = .case ⟨"option", 2⟩ 0 (.tuple [])) := by
  rcases countRun σ x k o v h hv with ⟨n, hx, hv⟩ | h
  · exact .inl ⟨n, _, hx, hv, Count.primesBelow_nodup n, fun _ => Count.mem_primesBelow⟩
  · exact .inr h
example (n : Nat) : ∃ (p : Pair) (ps : List Nat), Returns LoomE4.ShelfCount.program (.nat n) (.nat ps.length) p ∧
    ps.Nodup ∧ ∀ q, q ∈ ps ↔ q < n ∧ 2 ≤ q ∧ ∀ d : Nat, d ∣ q → d = 1 ∨ d = q :=
  let ⟨p, h⟩ := countReturns n; ⟨p, _, h, Count.primesBelow_nodup n, fun _ => Count.mem_primesBelow⟩
example (n : Nat) : LoomE4.ShelfCount.program.enters none (.nat n) = true := entersCount n
end

/-! 20. The points of a graph are 0 to n − 1. Row i is a number, and i is joined to j if its digit j is 1. -/
section
open LoomE4.ShelfGraph RamseyMath
example (rs : List Nat) (i j : Nat) : adj rs i j = (rs[i]?.getD 0).testBit j := rfl
example (n : Nat) (rs : List Nat) : Graph n rs ↔ rs.length = n ∧ ∀ i, i < n → rs[i]?.getD 0 < 2 ^ n ∧ adj rs i i = false ∧ ∀ j, j < n → adj rs i j = adj rs j i := Iff.rfl
example : maskOf [] = 0 := rfl
example (i : Nat) (xs : List Nat) : maskOf (i :: xs) = 2 ^ i ||| maskOf xs := rfl
/-- The yes: there are no s points of which each two are joined, and no t points of which no two are. -/
example (σ : Schedule) (v : Value) (k : Pair) (o : Outcome) (h : Runs LoomE4.ShelfGraph.program σ v k o) (hr : o.result = .returned (.case ⟨"ramsey", 3⟩ 0 (.tuple []))) :
    ∃ (n s t : Nat) (rs : List Nat), v = .tuple [.nat n, .nat s, .nat t, .tuple (rs.map .nat)] ∧ 0 < s ∧ 0 < t ∧ Graph n rs ∧
      (¬ ∃ xs : List Nat, xs.length = s ∧ (∀ x ∈ xs, x < n) ∧ xs.Pairwise fun a b => a < b ∧ adj rs a b = true) ∧
      ¬ ∃ xs : List Nat, xs.length = t ∧ (∀ x ∈ xs, x < n) ∧ xs.Pairwise fun a b => a < b ∧ adj rs a b = false :=
  let ⟨n, s, t, rs, hv, hs, ht, hg, h0, _⟩ := graphRun h hr (.inl rfl); ⟨n, s, t, rs, hv, hs, ht, hg, (h0 rfl).1, (h0 rfl).2⟩
example (σ : Schedule) (v : Value) (k : Pair) (o : Outcome) (w : Nat) (h : Runs LoomE4.ShelfGraph.program σ v k o) (hr : o.result = .returned (.case ⟨"ramsey", 3⟩ 1 (.nat w))) :
    ∃ (n s t : Nat) (rs xs : List Nat), v = .tuple [.nat n, .nat s, .nat t, .tuple (rs.map .nat)] ∧ Graph n rs ∧ w = maskOf xs ∧
      xs.length = s ∧ (∀ x ∈ xs, x < n) ∧ xs.Pairwise fun a b => a < b ∧ adj rs a b = true :=
  let ⟨n, s, t, rs, hv, _, _, hg, _, h1, _⟩ := graphRun h hr (.inr ⟨0, w, by decide, rfl⟩); let ⟨xs, hx, e⟩ := h1 w rfl; ⟨n, s, t, rs, xs, hv, hg, e, hx⟩
example (σ : Schedule) (v : Value) (k : Pair) (o : Outcome) (w : Nat) (h : Runs LoomE4.ShelfGraph.program σ v k o) (hr : o.result = .returned (.case ⟨"ramsey", 3⟩ 2 (.nat w))) :
    ∃ (n s t : Nat) (rs xs : List Nat), v = .tuple [.nat n, .nat s, .nat t, .tuple (rs.map .nat)] ∧ Graph n rs ∧ w = maskOf xs ∧
      xs.length = t ∧ (∀ x ∈ xs, x < n) ∧ xs.Pairwise fun a b => a < b ∧ adj rs a b = false :=
  let ⟨n, s, t, rs, hv, _, _, hg, _, _, h2⟩ := graphRun h hr (.inr ⟨1, w, by decide, rfl⟩); let ⟨xs, hx, e⟩ := h2 w rfl; ⟨n, s, t, rs, xs, hv, hg, e, hx⟩
/-- The other way round, for every graph: without a schedule there is an answer, and it is the yes exactly if there are no such points. -/
example (n s t : Nat) (rs : List Nat) (hg : Graph n rs) (hs : 0 < s) (ht : 0 < t) :
    ∃ (a : Value) (p : Pair), Returns LoomE4.ShelfGraph.program (.tuple [.nat n, .nat s, .nat t, .tuple (rs.map .nat)]) a p ∧
      (a = .case ⟨"ramsey", 3⟩ 0 (.tuple []) ↔
        (¬ ∃ xs : List Nat, xs.length = s ∧ (∀ x ∈ xs, x < n) ∧ xs.Pairwise fun a b => a < b ∧ adj rs a b = true) ∧
        ¬ ∃ xs : List Nat, xs.length = t ∧ (∀ x ∈ xs, x < n) ∧ xs.Pairwise fun a b => a < b ∧ adj rs a b = false) :=
  let ⟨a, p, h, _, e⟩ := graphReturns n s t rs hg hs ht; ⟨a, p, h, e⟩
/-- The graph of the page gets the yes; and with no word of Loom, for any relation J that goes both ways: five points all joined or all apart need 43 points. -/
example : ∃ p, Returns LoomE4.ShelfGraph.program (.tuple [.nat 42, .nat 5, .nat 5, .tuple (rows42.map .nat)]) (.case ⟨"ramsey", 3⟩ 0 (.tuple [])) p := returns42
example (n : Nat) (h : ∀ J : Fin n → Fin n → Prop, (∀ a b, J a b → J b a) →
    (∃ f : Fin 5 → Fin n, (∀ a b, a ≠ b → f a ≠ f b) ∧ ∀ a b, a ≠ b → J (f a) (f b)) ∨
    ∃ f : Fin 5 → Fin n, (∀ a b, a ≠ b → f a ≠ f b) ∧ ∀ a b, a ≠ b → ¬ J (f a) (f b)) : 43 ≤ n := Textbook.graph42 n h
end

/-! 21. The digits of the rows say who is joined: digit j of row i, counted from the low end and from 0. -/
section
open LoomE4.Colours
/-- Row i, 0 beyond the end. -/
def joined (rows : List Nat) (i j : Nat) : Prop := (rows[i]?.getD 0).testBit j = true
def coloursInput (n k : Nat) (rows c q : List Nat) : Value :=
  .tuple [.nat n, .nat k, .tuple (rows.map .nat), .tuple (c.map .nat), .tuple (q.map .nat)]
example (σ : Schedule) (x : Value) (a : Pair) (o : Outcome) (h : Runs LoomE4.Colours.program σ x a o) (hr : o.result = .returned (.nat 1)) :
    ∃ n k rows c q, x = coloursInput n k rows c q ∧
      (rows.length = n ∧ (∀ i j, joined rows i j → i < n ∧ j < n) ∧ (∀ i, ¬ joined rows i i) ∧ ∀ i j, joined rows i j → joined rows j i) ∧
      (∃ f : Nat → Nat, (∀ i, i < n → f i < k) ∧ ∀ i j, joined rows i j → f i ≠ f j) ∧
      ∀ l, l < k → ¬ ∃ f : Nat → Nat, (∀ i, i < n → f i < l) ∧ ∀ i j, joined rows i j → f i ≠ f j :=
  let ⟨n, k, rows, c, q, hx, _, hg, hl⟩ := coloursRun h hr; ⟨n, k, rows, c, q, hx, hg, hl⟩
/-- Every input gets a number from 1 to 5, and 1 exactly for right evidence. -/
example (x : Value) : ∃ c p, Returns LoomE4.Colours.program x (.nat c) p ∧ 1 ≤ c ∧ c ≤ 5 ∧ (c = 1 ↔ ∃ n k rows c q, x = coloursInput n k rows c q ∧
      (rows.length = n ∧ (∀ i j, joined rows i j → i < n ∧ j < n) ∧ (∀ i, ¬ joined rows i i) ∧ ∀ i j, joined rows i j → joined rows j i) ∧
      c.length = n ∧ ((∀ i, i < n → c[i]?.getD 0 < k) ∧ ∀ i j, joined rows i j → c[i]?.getD 0 ≠ c[j]?.getD 0) ∧
      q.length = k ∧ (∀ a, a ∈ q → a < n) ∧ q.Pairwise fun a b => a < b ∧ joined rows a b) := returns x
example (n k : Nat) (rows c q : List Nat) : LoomE4.Colours.program.enters none (coloursInput n k rows c q) = true := enters n k rows c q
/-- For a graph there is right evidence exactly if k colours are enough and some k points are all joined. -/
example (n k : Nat) (rows : List Nat)
    (hg : rows.length = n ∧ (∀ i j, joined rows i j → i < n ∧ j < n) ∧ (∀ i, ¬ joined rows i i) ∧ ∀ i j, joined rows i j → joined rows j i) :
    (∃ c q : List Nat, (rows.length = n ∧ (∀ i j, joined rows i j → i < n ∧ j < n) ∧ (∀ i, ¬ joined rows i i) ∧ ∀ i j, joined rows i j → joined rows j i) ∧
      c.length = n ∧ ((∀ i, i < n → c[i]?.getD 0 < k) ∧ ∀ i j, joined rows i j → c[i]?.getD 0 ≠ c[j]?.getD 0) ∧
      q.length = k ∧ (∀ a, a ∈ q → a < n) ∧ q.Pairwise fun a b => a < b ∧ joined rows a b) ↔
    (∃ f : Nat → Nat, (∀ i, i < n → f i < k) ∧ ∀ i j, joined rows i j → f i ≠ f j) ∧
      ∃ q : List Nat, q.length = k ∧ (∀ a, a ∈ q → a < n) ∧ q.Pairwise fun a b => a < b ∧ joined rows a b := evidence_iff hg
/-- The rows of the shelf's second input: four colours are enough, fewer aren't, and no four points are all joined. -/
example : (∃ f : Nat → Nat, (∀ i, i < 6 → f i < 4) ∧ ∀ i j, joined [62, 37, 11, 21, 41, 19] i j → f i ≠ f j) ∧
    (∀ l, l < 4 → ¬ ∃ f : Nat → Nat, (∀ i, i < 6 → f i < l) ∧ ∀ i j, joined [62, 37, 11, 21, 41, 19] i j → f i ≠ f j) ∧
    ¬ ∃ q : List Nat, q.length = 4 ∧ (∀ a, a ∈ q → a < 6) ∧ q.Pairwise fun a b => a < b ∧ joined [62, 37, 11, 21, 41, 19] a b :=
  ⟨nevada_least.2.1.1, nevada_least.2.1.2, fun h => let ⟨c, q, h⟩ := (evidence_iff nevada_least.1).2 ⟨nevada_least.2.1.1, h⟩; nevada_least.2.2 c q h⟩
end

/-! 22. What a circuit says, written once more: each gate adds one line behind the lines so far. -/
section
open LoomE4.Circuits
def gate (op : Nat) (a b : Bool) : Bool := match op with | 0 => a && b | 1 => a || b | 2 => a != b | _ => !a
def linesAfter : List Bool → List (Nat × Nat × Nat) → List Bool
  | lines, [] => lines
  | lines, (op, a, b) :: gs => linesAfter (lines ++ [gate op (lines[a]?.getD false) (lines[b]?.getD false)]) gs
/-- The last line, if input line i carries x i. -/
def says (n : Nat) (x : Nat → Bool) (gs : List (Nat × Nat × Nat)) : Bool := (linesAfter ((List.range n).map x) gs).getLast?.getD false
/-- From the k-th line on: each gate is and, or, xor or not, reads lines before its own, and a not reads one line. -/
def right : Nat → List (Nat × Nat × Nat) → Prop
  | _, [] => True
  | k, (op, a, b) :: gs => (op < 4 ∧ a < k ∧ b < k ∧ (op = 3 → a = b)) ∧ right (k + 1) gs
def circuitsInput (n : Nat) (a b : List (Nat × Nat × Nat)) : Value :=
  .tuple [.nat n, .tuple (a.map fun g => .tuple [.nat g.1, .nat g.2.1, .nat g.2.2]), .tuple (b.map fun g => .tuple [.nat g.1, .nat g.2.1, .nat g.2.2])]
def plain (g : Gate) : Nat × Nat × Nat := (g.op, g.a, g.b)
theorem right_plain (k : Nat) (gs : List Gate) (h : validAt k gs) : right k (gs.map plain) := by
  induction gs generalizing k with
  | nil => trivial
  | cons g gs ih => exact ⟨h.1, ih _ h.2⟩
theorem read_front (lines : List Bool) (i : Nat) (h : i < lines.length) : readLine false lines.reverse i = lines[i]?.getD false := by
  simp only [readLine, List.getD_eq_getElem?_getD, List.length_reverse]
  rw [List.getElem?_reverse (by omega), show lines.length - 1 - (lines.length - 1 - i) = i by omega]
theorem lines_plain (gs : List Gate) (lines : List Bool) (h : validAt lines.length gs) :
    boolRun lines.reverse gs = (linesAfter lines (gs.map plain)).reverse := by
  induction gs generalizing lines with
  | nil => rfl
  | cons g gs ih =>
    have e : boolStep g lines.reverse = (lines ++ [gate g.op (lines[g.a]?.getD false) (lines[g.b]?.getD false)]).reverse := by
      rw [boolStep, read_front _ _ h.1.2.1, read_front _ _ h.1.2.2.1, List.reverse_append]
      have := h.1.1
      unfold boolOp gate
      split <;> rename_i he
      · simp [he]
      · split <;> rename_i h1
        · simp [h1]
        · split <;> rename_i h2
          · simp [h2]
          · have : g.op = 3 := by omega
            simp [this]
    rw [boolRun, e, ih _ (by simpa using h.2)]; rfl
theorem says_plain (n : Nat) (x : Nat → Bool) (gs : List Gate) (h : validAt n gs) : lastLine n x gs = says n x (gs.map plain) := by
  rw [lastLine, says, lines_plain _ _ (by simpa using h), List.headD_eq_head?_getD, List.head?_reverse]
theorem input_plain (n : Nat) (a b : List Gate) : question n a b = circuitsInput n (a.map plain) (b.map plain) := by
  simp [question, gatesVal, circuitsInput, gateVal, plain, Function.comp_def]
example (σ : Schedule) (x w : Value) (k : Pair) (o : Outcome) (h : Runs LoomE4.Circuits.program σ x k o) (hr : o.result = .returned w)
    (hw : w = .case ⟨"circuit", 2⟩ 0 (.tuple []) ∨ ∃ j, w = .case ⟨"circuit", 2⟩ 1 (.nat j)) :
    ∃ n a b, x = circuitsInput n a b ∧ 0 < n ∧ right n a ∧ right n b ∧
      ((w = .case ⟨"circuit", 2⟩ 0 (.tuple []) ∧ ∀ v : Nat → Bool, says n v a = says n v b) ∨
        ∃ j, w = .case ⟨"circuit", 2⟩ 1 (.nat j) ∧ j < 2 ^ n ∧ says n (fun i => j.testBit i) a ≠ says n (fun i => j.testBit i) b) := by
  obtain ⟨n, a, b, hx, hn, ha, hb, hs⟩ := circuitsRun h hr hw
  refine ⟨n, a.map plain, b.map plain, hx.trans (input_plain n a b), hn, right_plain n a ha, right_plain n b hb, ?_⟩
  simp only [← says_plain n _ a ha, ← says_plain n _ b hb]
  exact hs
example (n : Nat) (a b : List Gate) (hn : 0 < n) (ha : validAt n a) (hb : validAt n b) :
    ∃ w p, Returns LoomE4.Circuits.program (question n a b) w p ∧ (w = .case ⟨"circuit", 2⟩ 0 (.tuple []) ∨ ∃ j, w = .case ⟨"circuit", 2⟩ 1 (.nat j)) :=
  answered n a b hn ha hb
/-- Exactly the right questions on two circuits that agree on every input can get the yes. -/
example (n : Nat) (a b : List Gate) : (∃ σ k o, Runs LoomE4.Circuits.program σ (question n a b) k o ∧ o.result = .returned (.case ⟨"circuit", 2⟩ 0 (.tuple []))) ↔
    0 < n ∧ validAt n a ∧ validAt n b ∧ ∀ v : Nat → Bool, says n v (a.map plain) = says n v (b.map plain) := by
  constructor
  · intro h
    obtain ⟨m, c, d, hx, hn, hc, hd, h⟩ := (yes_iff _).1 h
    have inj : ∀ {x y : List Gate}, gatesVal x = gatesVal y → x = y := by
      intro x y hxy
      have := congrArg (fun v => match v with | .tuple vs => vs | _ => []) hxy
      exact List.map_inj_right (fun g g' e => by cases g; cases g'; simpa [gateVal] using e) |>.1 this
    simp only [question, Value.tuple.injEq, List.cons.injEq, Value.nat.injEq, and_true] at hx
    obtain ⟨rfl, ha, hb⟩ := hx
    obtain rfl := inj ha; obtain rfl := inj hb
    exact ⟨hn, hc, hd, fun v => by rw [← says_plain n v a hc, ← says_plain n v b hd]; exact h v⟩
  · rintro ⟨hn, ha, hb, h⟩
    exact (yes_iff _).2 ⟨n, a, b, rfl, hn, ha, hb, fun v => by rw [says_plain n v a ha, says_plain n v b hb]; exact h v⟩
/-- Whatever isn't a right question gets the third answer. -/
example (x : Value) (h : ¬ ∃ n a b, x = circuitsInput n a b ∧ 0 < n ∧ right n a ∧ right n b) :
    ∃ p, Returns LoomE4.Circuits.program x (.case ⟨"truth", 2⟩ 0 (.tuple [])) p := by
  obtain ⟨w, p, hp⟩ := raw_returns x
  obtain ⟨o, ho, _, hr, _⟩ := hp p
  have hw := value_of_run ho (hr ⟨Nat.le_refl _, Nat.le_refl _⟩).1
  have : w = invalid := (invalid_iff x w hw).2 fun ⟨n, a, b, hx, hn, ha, hb⟩ =>
    h ⟨n, a.map plain, b.map plain, hx.trans (input_plain n a b), hn, right_plain n a ha, right_plain n b hb⟩
  rw [this] at hp; exact ⟨p, hp⟩
example (n : Nat) (a b : List Gate) : LoomE4.Circuits.program.enters none (question n a b) = true := enters n a b
end

/-! The programs -/

open LoomE4.Decode in
/-- Reads a file of the shelf with the operations of edition 4. -/
def loadShelf (text : String) : R LoomE4.Program := do
  let top ← (← read text).members "shelf"
  let program ← (← get "shelf" top "program").members "program"
  let entryName ← (← get "program" program "entry").string "entry"
  let defs ← (← (← get "program" program "definitions").members "definitions").mapM fun (n,d) => defDoc n d
  let some idx := defs.findIdx? (·.name == entryName) | bad "entry"
  let pool ← (← (← get "shelf" top "pool").members "pool").mapM fun (r,e) => do return (r,← entry e)
  let (_,values) ← (pool.forM fun (r, _) => discard (build pool [] r)).run []
  let decl ← declarations (← get "shelf" top "declarations")
  let ctx : Ctx := ⟨[option,order,truth]++decl,pool,values,defs,true,true⟩
  let (resolved, st) ← (defs.mapM (definition ctx)).run {}
  if !st.grounds.isEmpty then bad s!"grounds: {st.grounds}"
  pure ⟨decl, resolved, idx⟩

/-- Is the file in data the program of edition 4 that the theorems speak of? -/
def same4 (file : String) (wanted : LoomE4.Program) : CommandElabM Unit := do
  let p ← match loadShelf (← IO.FS.readFile s!"data/{file}.json") with
    | .ok p => pure p
    | .error e => throwError "{file} can't be read: {e}"
  -- The instances are named, and `=` is no `==`, so that none of this folder can stand in for them.
  unless decide ((@repr _ LoomE4.instReprProgram p).pretty = (@repr _ LoomE4.instReprProgram wanted).pretty) do throwError "{file} is another program than that of the theorems"
  logInfo m!"program: data/{file} is that of the theorems, {p.defs.length} definitions"

/-- Is the file of the shelf the program of edition 3 that the comparisons speak of? -/
def same3 (file : String) (wanted : LoomE3.Program) : CommandElabM Unit := do
  let p ← match LoomE3.Shelf10.loadShelf (← IO.FS.readFile s!"../../../examples/{file}/program.json") with
    | .ok p => pure p
    | .error e => throwError "{file} can't be read: {e}"
  unless decide ((@repr _ LoomE3.instReprProgram p).pretty = (@repr _ LoomE3.instReprProgram wanted).pretty) do throwError "{file} is another program than that of the theorems"
  logInfo m!"program: {file} is that of the theorems, {p.defs.length} definitions"

/-- Is the shelf's file the program of edition 3, and read for edition 4 what `on4` makes of that? -/
def sameBoth (file : String) (P : LoomE3.Program) : CommandElabM Unit := do
  same3 file P
  let p ← match loadShelf (← IO.FS.readFile s!"../../../examples/{file}/program.json") with
    | .ok p => pure p
    | .error e => throwError "{file} can't be read for edition 4: {e}"
  unless decide ((@repr _ LoomE4.instReprProgram p).pretty = (@repr _ LoomE4.instReprProgram P.on4).pretty) do throwError "{file} is another program on edition 4 than that of the theorems"
  logInfo m!"program: {file} is that of the theorems on both editions"

run_cmd do
  sameBoth "01-add-and-budget" LoomE3.First01.program
  sameBoth "02-larger-number" LoomE3.First02.program
  sameBoth "03-recursive-sum" LoomE3.First03.program
  sameBoth "04-tuple-sum" LoomE3.First04.program
  sameBoth "05-first-rule" LoomE3.First05.program
  same4 "08-prime-proof-tree" LoomE4.ShelfPrime.program
  same4 "10-pell-least-solution" LoomE4.ShelfPell.program
  same4 "13-code-distance" LoomE4.ShelfCode.program
  same4 "16-proth-prime" ProthGenerated.program
  same4 "17-binary-equations" LoomE4.ShelfRows.program
  same4 "18-sorting-network" LoomE4.Network.program
  same4 "19-primes-below" LoomE4.ShelfCount.program
  same4 "20-ramsey-graph" LoomE4.ShelfGraph.program
  same4 "21-colours" LoomE4.Colours.program
  same4 "22-circuits" LoomE4.Circuits.program
  same3 "08-prime-proof-tree" LoomE3.ShelfPrime.program
  same3 "10-pell-least-solution" LoomE3.Shelf10.shelf
  same3 "13-code-distance" LoomE3.ShelfCode.program

-- 13 is the program of edition 3, written out by Lean, with its fourth definition exchanged.
run_cmd do
  let write3 (d : LoomE3.Def) := (@repr _ LoomE3.instReprDef d).pretty.replace "LoomE3." "LoomE4."
  let write4 (d : LoomE4.Def) := (@repr _ LoomE4.instReprDef d).pretty
  let xor : LoomE4.Def := ⟨"xor", 2, .plain (.prim ⟨"xor", "s0"⟩ .bxor (.loc ⟨"xor", "s1"⟩ 0) (.loc ⟨"xor", "s2"⟩ 1))⟩
  let P := LoomE3.ShelfCode.program
  let Q := LoomE4.ShelfCode.program
  let wanted := (P.defs.map write3).set 3 (write4 xor)
  unless decide (Q.defs.map write4 = wanted) && decide (Q.entry = P.entry) && decide (Q.declared.map (fun c => (c.name, c.count)) = P.declared.map (fun c => (c.name, c.count))) do
    throwError "another program than that of edition 3 with xor exchanged"
  logInfo m!"one definition: 13 differs from the program of edition 3 in xor only"
