import Lean.Elab.Command
import Shelf
/-
Run by checks/check.py, for whoever wants to know what the theorems say: each main theorem says what is written here, and the fourteen programs
of the theorems are those of the shelf's files, compared whole: definitions, sites, literals, choices, entry. White space in those files
doesn't matter. This file reads its signs as the proof files leave them, so it is no guard: that is ../../E3/checks/fingerprints.py, which
takes from here the names under `named` and looks for axioms too.
-/
open Lean Elab Command LoomE3
namespace ShelfAudit       -- so that a proof file may call something of its own `same`

def named : List Name := [
  /- 01 to 05 -/ `LoomE3.First01.whole, `LoomE3.First01.enters, `LoomE3.First02.whole, `LoomE3.First02.enters, `LoomE3.First03.whole, `LoomE3.First03.enters,
    `LoomE3.First04.whole, `LoomE3.First04.answer_numbers, `LoomE3.First04.otherwise, `LoomE3.First04.enters, `LoomE3.First05.whole, `LoomE3.First05.enters,
  /- 06 -/ `LoomE3.ShelfDouble.answerRun, `LoomE3.ShelfDouble.doubleRun, `LoomE3.ShelfDouble.whole, `LoomE3.ShelfDouble.enters_double,
  /- 07 -/ `LoomE3.ShelfDifference.whole, `LoomE3.ShelfDifference.everyRun, `LoomE3.ShelfDifference.price_numbers,
    `LoomE3.ShelfDifference.answer_numbers, `LoomE3.ShelfDifference.otherwise, `LoomE3.ShelfDifference.enters_difference,
  /- 08 -/ `LoomE3.ShelfPrime.lucas, `LoomE3.ShelfPrime.primeRun, `LoomE3.ShelfPrime.yes_iff_good, `LoomE3.ShelfPrime.accepts,
    `LoomE3.ShelfPrime.enters_prime, `LoomE3.ShelfPrime.enters_good,
  /- 09 -/ `LoomE3.ShortestShelf.shelfShortestRun, `LoomE3.ShortestShelf.shelfNoPathRun, `LoomE3.ShortestShelf.shelfNegativeRun,
    `LoomE3.ShortestShelf.graphTrichotomy, `LoomE3.ShelfProved.enters_finite, `LoomE3.ShelfProved.enters_noPath, `LoomE3.ShelfProved.enters_negative,
    `LoomE3.WalkAllowance.enough,
  /- 10 -/ `LoomE3.ShelfProved.smallestRun, `LoomE3.ShelfPell.smallest, `LoomE3.ShelfPell.acceptsLeast, `LoomE3.ShelfProved.enters_pell,
    `LoomE3.ShelfPell.everyRun, `LoomE3.ShelfPell.yes_iff,
  /- 11 -/ `LoomE3.ShelfPlanar.rotationRun, `LoomE3.ShelfPlanar.enters_planar, `LoomE3.ShelfPlanar.Rotation.one_step,
  /- 12 -/ `LoomE3.ShelfPoly.irreducibleRun, `LoomE3.ShelfPoly.yes_iff_good, `LoomE3.ShelfPoly.accepts, `LoomE3.ShelfPoly.enters_poly,
    `LoomE3.ShelfPoly.Irreducible.scaled, `LoomE3.ShelfPoly.productRun, `LoomE3.ShelfPoly.product_iff, `LoomE3.ShelfPoly.product_exists,
  /- 13 -/ `LoomE3.ShelfCode.distanceRun, `LoomE3.ShelfCode.enters_code, `LoomE3.ShelfCode.least_pos, `LoomE3.CodeAllowance.enough,
  /- 14 -/ `LoomE3.TableShelf.typedReturns, `LoomE3.TableShelf.typedAnyReturn, `LoomE3.TableShelf.whole_outside, `LoomE3.TableShelf.ordinaryReturned,
    `LoomE3.TableShelf.returned_iff, `LoomE3.TableShelf.enters_table, `LoomE3.TableShelf.store_then_look, `LoomE3.TableShelf.outside,
    `LoomE3.TableShelf.prices, `LoomE3.TableShelf.read_raw_any, `LoomE3.TableShelf.change_raw_any,
  /- a program changed -/ `LoomE3.run_before, `LoomE3.returns_after, `LoomE3.run_before_choice, `LoomE3.Renaming.runs_named,
  /- any program -/ `LoomE3.value_plain, `LoomE3.value_ruled, `LoomE3.value_of_run, `LoomE3.returns_of_value, `LoomE3.value_iff_run,
    `LoomE3.Behaves.any_run]

/-! Are the statements below read at all? This one is false, and Lean must say so. -/
/--
error: Tactic `decide` proved that the proposition
  1 = 2
is false
-/
#guard_msgs in
example : 1 = 2 := by decide

/-! The statements once more, so that none can be weakened unseen, and what the definitions of this folder mean that they name. Not here: those of ../E3. -/

/-! 01 to 05. `Returns` is written out below under "any program". A number has `bits` binary digits, 0 has one. -/
example (n : Nat) : bits n = if n < 2 then 1 else n.log2 + 1 := by
  unfold bits; match n with | 0 => rfl | 1 => rfl | n + 2 => simp [show ¬ n + 2 < 2 by omega]
example (x : Value) : Returns First01.program x (match x with | .nat n => .nat (n + 2) | _ => .case ⟨"option", 2⟩ 0 (.tuple []))
    (match x with
      | .nat n => ⟨5 + bits n + 3 * (max (bits n) 2 + 1) + 4 * bits (2 * (bits n + 2 + 2)), bits (n + 2)⟩
      | _ => ⟨7, 0⟩) := by
  cases x with
  | nat n => exact (First01.whole (.nat n)).cast (Pair.ext' (by simp only [First01.price, addQuote, pw, show bits 2 = 2 from rfl]; omega) rfl)
  | _ => exact First01.whole _
example (x : Value) : Returns First02.program x (match x with | .nat n => .nat (if n < 6 then 6 else n) | _ => .case ⟨"option", 2⟩ 0 (.tuple []))
    (match x with
      | .nat n => ⟨11 + bits n + 4 * bits (2 * (bits n + 3 + 2)) + (if bits n = 3 then 6 else 0), 2⟩
      | _ => ⟨8, 0⟩) := by
  cases x with
  | nat n =>
    show Returns _ _ (.nat (if n < 6 then 6 else n)) _
    rw [show (if n < 6 then 6 else n) = max n 6 by split <;> omega]
    refine (First02.whole (.nat n)).cast (Pair.ext' ?_ rfl)
    simp only [First02.price, compareQuote, pw, show bits 6 = 3 from rfl]; split <;> simp [Quote.known] <;> omega
  | _ => exact First02.whole _
example (x : Value) : Returns First03.program x (match x with | .nat n => .nat (n * (n + 1) / 2) | _ => .case ⟨"option", 2⟩ 0 (.tuple []))
    (match x with | .nat n => ⟨3, 0⟩ + First03.sumPrice n | _ => ⟨8, 0⟩) := by cases x <;> exact First03.whole _
/-- With a the digits of n + 1 and s those of the sum so far, 1 + 2 + … + n. -/
example (n a s : Nat) (ha : a = bits (n + 1)) (hs : s = bits (n * (n + 1) / 2)) : First03.sumPrice 0 = ⟨27, 2⟩ ∧ First03.sumPrice (n + 1) =
    ⟨17 + 6 * a + s + 3 * max a s + 8 * bits (2 * (a + 1 + 2)) + 4 * bits (2 * (a + s + 2)) + (if a = 1 then 2 else 0),
      2 + bits n + bits ((n + 1) * (n + 2) / 2)⟩ + First03.sumPrice n := by
  subst ha hs
  have := bits_pos (n + 1)
  refine ⟨rfl, congrArg (· + _) (Pair.ext' ?_ rfl)⟩
  simp only [compareQuote, subQuote, addQuote, pw, First03.upTo, show bits 0 = 1 from rfl, show bits 1 = 1 from rfl]
  split <;> simp only [Quote.known] <;> omega
example (ns : List Nat) : Returns First04.program (.tuple (ns.map .nat)) (.nat ns.sum) (First04.price (.tuple (ns.map .nat))) :=
  First04.answer_numbers ns ▸ First04.whole _
example (x : Value) (h : ¬ ∃ ns : List Nat, x = .tuple (ns.map .nat)) : Returns First04.program x (.case ⟨"option", 2⟩ 0 (.tuple [])) (First04.price x) :=
  show Returns _ x .none _ from First04.otherwise x h ▸ First04.whole x
/-- m is the number of fields; `added` says what the fields from here on give, a number or none. -/
example (vs : List Value) (x v : Value) (m i : Nat) (hx : ∀ vs, x ≠ .tuple vs) :
    First04.price (.tuple vs) = ⟨4, 0⟩ + First04.walkPrice vs.length 0 vs ∧ First04.price x = ⟨10 + x.h, 0⟩ ∧
    First04.walkPrice m i [] = ⟨4 + bits m + (compareQuote i m).work, bits m + 2⟩ ∧
    First04.walkPrice m i (v :: vs) = ⟨11 + bits m + bits i + (compareQuote i m).work + (addQuote i 1).work, bits m + 2 + bits (i + 1)⟩ +
      (primEvent .add v (First04.added vs)).1.price + First04.walkPrice m (i + 1) vs ∧
    First04.added [] = .nat 0 ∧ First04.added (v :: vs) = (primEvent .add v (First04.added vs)).2 :=
  ⟨rfl, by cases x with | tuple vs => exact absurd rfl (hx vs) | _ => rfl, rfl, rfl, rfl, rfl⟩
example (x : Value) : Returns First05.program x (match x with | .case c j v => if c = ⟨"option", 2⟩ ∧ j = 1 then v else .nat 0 | _ => .nat 0) ⟨4, 0⟩ := by
  cases x <;> exact First05.whole _
example (x : Value) : First01.program.enters none x = x.ok First01.program ∧ First02.program.enters none x = x.ok First02.program ∧
    First03.program.enters none x = x.ok First03.program ∧ First04.program.enters none x = x.ok First04.program ∧
    First05.program.enters none x = x.ok First05.program := ⟨First01.enters x, First02.enters x, First03.enters x, First04.enters x, First05.enters x⟩

/-! 06 -/
example (σ : Schedule) (x : Value) (k : Pair) (o : Outcome) (v : Value) (h : Runs ShelfDouble.program σ x k o) (hv : o.result = .returned v) :
    v = ShelfDouble.answer x := ShelfDouble.answerRun h hv
example (n q : Nat) (more : List Value) : ShelfDouble.answer (.tuple (.nat n :: .nat q :: more)) =
    if n = q + q then .case ⟨"truth", 2⟩ 1 (.tuple []) else .case ⟨"truth", 2⟩ 0 (.tuple []) := rfl
example (n q : Nat) (more : List Value) : Returns ShelfDouble.program (.tuple (.nat n :: .nat q :: more))
    (if n = q + q then ShelfDouble.yes else ShelfDouble.no) (ShelfDouble.price n q) := ShelfDouble.whole n q more
example (σ : Schedule) (x : Value) (k : Pair) (o : Outcome) (h : Runs ShelfDouble.program σ x k o)
    (hy : o.result = .returned (.case ⟨"truth", 2⟩ 1 (.tuple []))) :
    ∃ (n q : Nat) (more : List Value), x = .tuple (.nat n :: .nat q :: more) ∧ n = q + q := ShelfDouble.doubleRun h hy
example (x : Value) (h : ∀ (n q : Nat) (more : List Value), x ≠ .tuple (.nat n :: .nat q :: more)) : ShelfDouble.answer x = .case ⟨"option", 2⟩ 0 (.tuple []) := by
  unfold ShelfDouble.answer; split
  · exact absurd rfl (h _ _ _)
  · rfl
example (x : Value) : ShelfDouble.program.enters none x = x.ok ShelfDouble.program := ShelfDouble.enters_double x
/-! 07. The last two examples say what `answer` and `price` are, on two numbers and on all else. -/
section
open ShelfDifference
example (σ : Schedule) (x : Value) (k : Pair) (o : Outcome) (h : Runs ShelfDifference.program σ x k o) :
    (price x ≤ k ∧ o.result = answer x ∧ total o.trace = price x ∧ k = price x + o.bal) ∨
    (¬ price x ≤ k ∧ ∃ r, o.result = .cut r) ∨ ∃ i out, o.result = .interrupted i out := everyRun h
example (x : Value) (k : Pair) : ∃ o, Runs ShelfDifference.program none x k o ∧ (∀ o', Runs ShelfDifference.program none x k o' → o' = o) ∧
    (price x ≤ k → o.result = answer x ∧ total o.trace = price x ∧ k = price x + o.bal) ∧
    (¬ price x ≤ k → ∃ r, o.result = .cut r ∧ ((r.axis = .work ∧ k.W < (price x).W) ∨ (r.axis = .construction ∧ k.C < (price x).C))) := whole x k
example (x : Value) : ShelfDifference.program.enters none x = x.ok ShelfDifference.program := enters_difference x
example (m n : Nat) (more : List Value) : answer (.tuple (.nat m :: .nat n :: more)) =
      (if n ≤ m then .returned (.nat (m - n)) else .failed 1 [.case ⟨"order", 3⟩ 0 (.tuple []), .nat m, .nat n]) ∧
    price (.tuple (.nat m :: .nat n :: more)) = ⟨20 + bits m + bits n + 4 * bits (2 * (bits m + bits n + 2)) + (if bits m = bits n then 2 * max (bits m) (bits n) else 0) +
      (if n < m then 4 + 2 * bits m + bits n + 4 * bits (2 * (bits m + bits n + 2)) + 2 * max (bits m) (bits n) else if m = n then 1 else 0),
      2 + if n < m then bits (m - n) else 0⟩ := ⟨answer_numbers m n more, price_numbers m n more⟩
/-- With v and w for the first two fields, none where there is none: if one of them is no number, the failure has none, v and w. -/
example (x v w : Value) (hv : v = (getEvent x (.nat 0)).2) (hw : w = (getEvent x (.nat 1)).2) (h : ¬ ∃ m n, v = .nat m ∧ w = .nat n) :
    answer x = .failed 1 [.case ⟨"option", 2⟩ 0 (.tuple []), v, w] ∧
    price x = ⟨11 + (getEvent x (.nat 0)).1.work + (getEvent x (.nat 1)).1.work + v.h + w.h, 0⟩ :=
  by subst hv hw; exact otherwise x h
end
/-! 08 -/
example (σ : Schedule) (v : Value) (k : Pair) (o : Outcome) (h : Runs ShelfPrime.program σ v k o)
    (hy : o.result = .returned (.case ⟨"prime", 1⟩ 0 (.tuple []))) :
    ∃ (n : Nat) (c : Value), v = .tuple [.nat n, .case ⟨"claim", 3⟩ 0 c] ∧ 2 ≤ n ∧ ∀ d : Nat, d ∣ n → d = 1 ∨ d = n :=
  ShelfPrime.primeRun σ v k o h hy
example (v : Value) : (∃ σ k o, Runs ShelfPrime.program σ v k o ∧ o.result = .returned ShelfPrime.yes) ↔
    ∃ n c, v = ShelfPrime.question n c ∧ ShelfPrime.Good n c := ShelfPrime.yes_iff_good v
example (n : Nat) (c : Value) (h : ShelfPrime.Good n c) : ∃ p : Pair, Returns ShelfPrime.program (ShelfPrime.question n c) ShelfPrime.yes p := ShelfPrime.accepts h
example (n : Nat) (c : Value) (h : ShelfPrime.Good n c) : ShelfPrime.program.enters none (ShelfPrime.question n c) = true := ShelfPrime.enters_good h
example (x : Value) : ShelfPrime.program.enters none x = x.ok ShelfPrime.program := ShelfPrime.enters_prime x
/-- What a right certificate is: these two forms, whose conditions are here, and no third. -/
example (n : Nat) (c : Value) : ShelfPrime.Good n c ↔ n = 2 ∧ c = .case ⟨"pcert", 2⟩ 0 (.tuple []) ∨
    ∃ (g : Nat) (fs : List Value), c = .case ⟨"pcert", 2⟩ 1 (.tuple [.nat g, .tuple fs]) ∧ 2 < n ∧ 1 < g ∧ g < n ∧ 0 < fs.length ∧
      ShelfPrime.GoodRows n g fs 0 1 1 ∧ g ^ (n - 1) % n = 1 :=
  ⟨fun h => by cases h with | leaf => exact .inl ⟨rfl, rfl⟩ | node h1 h2 h3 h4 h5 h6 => exact .inr ⟨_, _, rfl, h1, h2, h3, h4, h5, h6⟩,
    fun h => by rcases h with ⟨rfl, rfl⟩ | ⟨g, fs, rfl, h1, h2, h3, h4, h5, h6⟩; exact .leaf; exact .node h1 h2 h3 h4 h5 h6⟩
example (n g : Nat) (fs : List Value) (i prev acc : Nat) : ShelfPrime.GoodRows n g fs i prev acc ↔ i = fs.length ∧ acc = n - 1 ∨
    ∃ (q k t : Nat) (c : Value), fs[i]? = some (.tuple [.nat q, .nat k, .nat t, c]) ∧ prev < q ∧ 0 < k ∧ q * t = n - 1 ∧ g ^ t % n ≠ 1 ∧
      ShelfPrime.Good q c ∧ acc * q ^ k ≤ n - 1 ∧ ShelfPrime.GoodRows n g fs (i + 1) q (acc * q ^ k) :=
  ⟨fun h => by cases h with | done => exact .inl ⟨rfl, rfl⟩ | next h1 h2 h3 h4 h5 h6 h7 h8 => exact .inr ⟨_, _, _, _, h1, h2, h3, h4, h5, h6, h7, h8⟩,
    fun h => by rcases h with ⟨rfl, rfl⟩ | ⟨q, k, t, c, h1, h2, h3, h4, h5, h6, h7, h8⟩; exact .done; exact .next h1 h2 h3 h4 h5 h6 h7 h8⟩

/-! 09 -/
section
open CertifiedWalk ShortestShelf
example (q : Input) (a b : Nat) (σ : Schedule) (k : Pair) (o : Outcome) (hr : Runs program σ q.encode k o)
    (hy : o.result = .returned (finiteResult a b)) : Walk q.edges q.s q.t q.path ∧ cost q.path = (a : Int) - (b : Int) ∧
    ∀ other, Walk q.edges q.s q.t other → cost q.path ≤ cost other := shelfShortestRun q a b hr hy
example (q : Input) (σ : Schedule) (k : Pair) (o : Outcome) (hr : Runs program σ (encodeCert q (noPathCert q)) k o)
    (hy : o.result = .returned noPathResult) : ¬ ∃ es, Walk q.edges q.s q.t es := shelfNoPathRun q hr hy
example (q : Input) (v : Nat) (pre cyc post : List Nat) (σ : Schedule) (k : Pair) (o : Outcome)
    (hr : Runs program σ (encodeCert q (negativeCert v pre cyc post)) k o) (hy : o.result = .returned unboundedResult) :
    ∀ B : Int, ∃ ws, Walk q.edges q.s q.t ws ∧ cost ws < B := shelfNegativeRun q v pre cyc post hr hy
example (G : List Edges.Edge) (n s t : Nat) (hs : 1 ≤ s ∧ s ≤ n) (ht : 1 ≤ t ∧ t ≤ n) (hg : G.all (Edges.Edge.good n) = true) :
    (finiteAnswer G n s t ∧ ¬ noPathAnswer G n s t ∧ ¬ negativeAnswer G n s t) ∨
    (noPathAnswer G n s t ∧ ¬ finiteAnswer G n s t ∧ ¬ negativeAnswer G n s t) ∨
    (negativeAnswer G n s t ∧ ¬ finiteAnswer G n s t ∧ ¬ noPathAnswer G n s t) := graphTrichotomy G n s t hs ht hg
example (q : Input) : program.enters none q.encode = true := ShelfProved.enters_finite q
example (q : Input) : program.enters none (encodeCert q (noPathCert q)) = true := ShelfProved.enters_noPath q
example (q : Input) (v : Nat) (pre cyc post : List Nat) : program.enters none (encodeCert q (negativeCert v pre cyc post)) = true :=
  ShelfProved.enters_negative q v pre cyc post
example (n : Nat) (e : Edges.Edge) : Edges.Edge.good n e = true ↔ (1 ≤ e.u ∧ e.u ≤ n) ∧ (1 ≤ e.v ∧ e.v ≤ n) ∧ (e.a = 0 ∨ e.b = 0) := Edges.Edge.good_iff
/-- The inputs: ⟨n, s, t, edges, certificate⟩ with a certificate of each kind. -/
example (n s t : Nat) (G : List Edges.Edge) (S T : List Nat) (P : List (Nat × Nat)) (ids : List Nat) : Input.encode ⟨n, s, t, G, S, T, P, ids⟩ =
    .tuple [.nat n, .nat s, .nat t, .tuple (G.map fun e => .tuple [.nat e.u, .nat e.v, .tuple [.nat e.a, .nat e.b]]),
      .tuple [.nat 0, .tuple (S.map .nat), .tuple (T.map .nat), .tuple (P.map fun x => .tuple [.nat x.1, .nat x.2]), .tuple (ids.map .nat)]] := rfl
example (q : Input) (c : Value) : encodeCert q c =
    .tuple [.nat q.n, .nat q.s, .nat q.t, .tuple (q.G.map fun e => .tuple [.nat e.u, .nat e.v, .tuple [.nat e.a, .nat e.b]]), c] := rfl
example (q : Input) : noPathCert q = .tuple [.nat 1, .tuple (q.S.map .nat)] := rfl
example (v : Nat) (pre cyc post : List Nat) : negativeCert v pre cyc post =
    .tuple [.nat 2, .nat v, .tuple (pre.map .nat), .tuple (cyc.map .nat), .tuple (post.map .nat)] := rfl
example (a b : Nat) : finiteResult a b = .case ⟨"shortest", 1⟩ 0 (.tuple [.nat a, .nat b]) ∧ noPathResult = .case ⟨"no-path", 1⟩ 0 (.tuple []) ∧
    unboundedResult = .case ⟨"unbounded", 1⟩ 0 (.tuple []) := ⟨rfl, rfl, rfl⟩
/-- The graph and the path that the statements speak of, a walk, and its cost. -/
example (q : Input) : q.edges = q.G.map (fun e => ⟨e.u, e.v, (e.a : Int) - (e.b : Int)⟩) ∧ q.path = q.ids.filterMap (fun i => q.edges[i - 1]?) := ⟨rfl, rfl⟩
example (G : List CertifiedWalk.Edge) (s t : Nat) (es : List CertifiedWalk.Edge) : Walk G s t es ↔
    s = t ∧ es = [] ∨ ∃ e rest, es = e :: rest ∧ e ∈ G ∧ s = e.u ∧ Walk G e.v t rest :=
  ⟨fun h => by cases h with | nil => exact .inl ⟨rfl, rfl⟩ | cons h1 h2 => exact .inr ⟨_, _, rfl, h1, rfl, h2⟩,
    fun h => by rcases h with ⟨rfl, rfl⟩ | ⟨e, rest, rfl, h1, rfl, h2⟩; exact .nil _; exact .cons h1 h2⟩
example (e : CertifiedWalk.Edge) (es : List CertifiedWalk.Edge) : cost [] = 0 ∧ cost (e :: es) = e.w + cost es := ⟨rfl, rfl⟩
/-- An answer of each kind: some certificate, on this graph, gets it from the program. -/
example (G : List Edges.Edge) (n s t : Nat) : (finiteAnswer G n s t ↔ ∃ (q : Input) (a b : Nat), (q.G = G ∧ q.n = n ∧ q.s = s ∧ q.t = t) ∧
      ∃ p, Returns program q.encode (finiteResult a b) p) ∧
    (noPathAnswer G n s t ↔ ∃ q : Input, (q.G = G ∧ q.n = n ∧ q.s = s ∧ q.t = t) ∧ ∃ p, Returns program (encodeCert q (noPathCert q)) noPathResult p) ∧
    (negativeAnswer G n s t ↔ ∃ (q : Input) (v : Nat) (pre cyc post : List Nat), (q.G = G ∧ q.n = n ∧ q.s = s ∧ q.t = t) ∧
      ∃ p, Returns program (encodeCert q (negativeCert v pre cyc post)) unboundedResult p) := ⟨.rfl, .rfl, .rfl⟩
/-- How much is enough for 09: any certificate of one of the three forms, right or not, with p edges named in it and no number above M. -/
example (n m p M s t : Nat) (G : List Edges.Edge) (c x : Value) (B k : Nat) (hB : B = bits (max 6 (max m ((p + 3) * M)))) (hk : k = 9 * m + 3 * n + 2 * p + 10)
    (hs : 1 ≤ s ∧ s ≤ n) (ht : 1 ≤ t ∧ t ≤ n) (hn : 1 ≤ n ∧ n ≤ M) (hm : G.length = m)
    (hG : ∀ e ∈ G, 1 ≤ e.u ∧ e.u ≤ n ∧ 1 ≤ e.v ∧ e.v ≤ n ∧ e.a ≤ M ∧ e.b ≤ M ∧ (e.a = 0 ∨ e.b = 0)) (hx : x = .tuple [.nat n, .nat s, .nat t, .tuple (G.map fun e => .tuple [.nat e.u, .nat e.v, .tuple [.nat e.a, .nat e.b]]), c])
    (hc : (∃ (S T : List Nat) (P : List (Nat × Nat)) (path : List Nat), S.length = n ∧ T.length = n ∧ P.length = n ∧ (∀ i ∈ S, i ≤ M) ∧ (∀ i ∈ T, i ≤ M) ∧
          (∀ i ∈ P, i.1 ≤ M ∧ i.2 ≤ M) ∧ (∀ i ∈ path, i ≤ M) ∧ p = path.length ∧
          c = .tuple [.nat 0, .tuple (S.map .nat), .tuple (T.map .nat), .tuple (P.map fun i => .tuple [.nat i.1, .nat i.2]), .tuple (path.map .nat)]) ∨
        (∃ S : List Nat, S.length = n ∧ (∀ i ∈ S, i ≤ M) ∧ p = 0 ∧ c = .tuple [.nat 1, .tuple (S.map .nat)]) ∨
        (∃ (v : Nat) (pre cyc post : List Nat), v ≤ M ∧ (∀ i ∈ pre, i ≤ M) ∧ (∀ i ∈ cyc, i ≤ M) ∧ (∀ i ∈ post, i ≤ M) ∧ p = pre.length + cyc.length + post.length ∧
          c = .tuple [.nat 2, .nat v, .tuple (pre.map .nat), .tuple (cyc.map .nat), .tuple (post.map .nat)]))
    (a : Pair) (hW : k * (25 * B + 18 * bits (4 * B + 4) + 55) ≤ a.W) (hC : k * (2 * B + 6) ≤ a.C) :
    ∃ o v, Runs program none x a o ∧ (∀ o', Runs program none x a o' → o' = o) ∧ o.result = .returned v := by
  have f : WalkAllowance.Formed n M c p := by
    rcases hc with ⟨S, T, P, path, h1, h2, h3, h4, h5, h6, h7, rfl, rfl⟩ | ⟨S, h1, h2, rfl, rfl⟩ | ⟨v, pre, cyc, post, h1, h2, h3, h4, rfl, rfl⟩
    · exact .distance S T P path ⟨h1, h2, h3, h4, h5, h6, h7⟩
    · exact .noWalk S ⟨h1, h2⟩
    · exact .noLeast v pre cyc post ⟨h1, h2, h3, h4⟩
  subst hk hB hx hm
  obtain ⟨o, v, h1, h2, h3, _⟩ := WalkAllowance.enough hn.2 ⟨hn.1, hs.1, hs.2, ht.1, ht.2, hG⟩ f (k := a) ⟨hW, hC⟩
  exact ⟨o, v, h1, h2, h3⟩
/-- The numbers on the page of 09. -/
example : WalkAllowance.allowance 2 1 1 2 = ⟨6615, 378⟩ := by decide
end

/-! 10. The second is the statement of the first proof of this program, which spoke of a run with the exact price. -/
section
open Shelf10 Pell Pell501
example (d a0 x y : Nat) (rs : List Pell501.Row) (σ : Schedule) (k : Pair) (o : Outcome) (hr : Runs shelf σ (inputV d a0 x y rs) k o)
    (hy : o.result = .returned (.case ⟨"pell", 3⟩ 0 .empty)) :
    0 < x ∧ 0 < y ∧ x * x = d * y * y + 1 ∧ ∀ X Y : Nat, 0 < Y → X * X = d * Y * Y + 1 → y ≤ Y ∧ x ≤ X := ShelfProved.smallestRun d a0 x y rs hr hy
example (d a0 x y : Nat) (rs : List Pell501.Row) (p : Pair) (observed : Returns shelf (inputV d a0 x y rs) (.case ⟨"pell", 3⟩ 0 .empty) p) :
    0 < x ∧ 0 < y ∧ x * x = d * y * y + 1 ∧ ∀ X Y : Nat, 0 < Y → X * X = d * Y * Y + 1 → y ≤ Y ∧ x ≤ X :=
  let ⟨_, h, _, hs, _⟩ := observed p; ShelfPell.smallest d a0 x y rs h (hs ⟨Nat.le_refl _, Nat.le_refl _⟩).1
/-- On any input: the form and the right rows are conclusions here. -/
example (v : Value) (σ : Schedule) (k : Pair) (o : Outcome) (hr : Runs shelf σ v k o) (hy : o.result = .returned (.case ⟨"pell", 3⟩ 0 .empty)) :
    ∃ (d a0 x y : Nat) (rs : List Pell501.Row), v = inputV d a0 x y rs ∧ floorBound d a0 ∧ checkedRows d a0 (Pell.start a0) rs ∧
      0 < x ∧ 0 < y ∧ x * x = d * y * y + 1 ∧ ∀ X Y : Nat, 0 < Y → X * X = d * Y * Y + 1 → y ≤ Y ∧ x ≤ X := ShelfPell.everyRun v hr hy
example (d a0 x y : Nat) (rs : List Pell501.Row) (h : floorBound d a0) (hc : checkedRows d a0 (Pell.start a0) rs)
    (hy : 0 < y) (hs : x * x = d * y * y + 1) (hl : ∀ X Y : Nat, 0 < Y → X * X = d * Y * Y + 1 → y ≤ Y ∧ x ≤ X) :
    ∃ p, Returns shelf (inputV d a0 x y rs) (.case ⟨"pell", 3⟩ 0 .empty) p := ShelfPell.acceptsLeast d a0 x y rs h hc hy hs hl
example (v : Value) : shelf.value 6 [v] = some (.case ⟨"pell", 3⟩ 0 .empty) ↔
    ∃ d a0 x y rs, v = inputV d a0 x y rs ∧ floorBound d a0 ∧ checkedRows d a0 (Pell.start a0) rs ∧ answer d a0 rs.length = (x, y) := ShelfPell.yes_iff v
example (d a0 : Nat) : floorBound d a0 ↔ a0 * a0 < d ∧ d < (a0 + 1) * (a0 + 1) := .rfl
example (d a0 x y : Nat) (rs : List Pell501.Row) : shelf.enters none (inputV d a0 x y rs) = true := ShelfProved.enters_pell d a0 x y rs
/-- The right first period: each row is right, none but the last has 1 in the middle, and the last is ⟨a0, 1, 2·a0⟩. -/
example (d a0 : Nat) (u : Pell.State) (r r' : Pell501.Row) (rs : List Pell501.Row) : (checkedRows d a0 u [] ↔ False) ∧
    (checkedRows d a0 u [r] ↔ rowOK d a0 u r ∧ r = (a0, 1, 2 * a0)) ∧
    (checkedRows d a0 u (r :: r' :: rs) ↔ rowOK d a0 u r ∧ 1 < r.2.1 ∧ checkedRows d a0 (next d a0 u) (r' :: rs)) := ⟨.rfl, .rfl, .rfl⟩
example (d a0 m z a : Nat) (u : Pell.State) : rowOK d a0 u (m, z, a) ↔ m ≤ a0 ∧ 0 < z ∧ 0 < a ∧ m + u.m = u.a * u.z ∧ d = m * m + u.z * z ∧
    a * z ≤ a0 + m ∧ a0 + m < (a + 1) * z := .rfl
example (d a0 x y : Nat) (rs : List Pell501.Row) : inputV d a0 x y rs =
    .tuple [.nat d, .nat x, .nat y, .nat 0, .nat a0, .tuple (rs.map fun r => .tuple [.nat r.1, .nat r.2.1, .nat r.2.2])] := rfl
end

/-! 11 -/
section
open ShelfPlanar
example (σ : Schedule) (v : Value) (k : Pair) (o : Outcome) (h : Runs ShelfPlanar.program σ v k o)
    (hy : o.result = .returned (.case ⟨"planar", 3⟩ 0 (.tuple []))) :
    ∃ (n : Nat) (E : List (Nat × Nat)) (R : List (List Nat)) (D F A : Value),
      v = .tuple [.nat n, .tuple (E.map fun e => .tuple [.nat e.1, .nat e.2]), .nat 0, .tuple [.tuple (R.map fun r => .tuple (r.map .nat)), D, F, A]] ∧
      (∀ e ∈ E, e.1 < n ∧ e.2 < n) ∧
      (R.length = n ∧ ∀ u r, R[u]? = some r → r.Nodup ∧ ∀ d, d ∈ r ↔ d < 2 * E.length ∧ tail E d = u) ∧
      ∀ u, u < n → 0 < edges E u → points n E u + faces E R u = edges E u + 2 :=
  let ⟨n, E, R, D, F, A, e, hE, hR, hc⟩ := ShelfPlanar.rotationRun σ v k o h hy
  ⟨n, E, R, D, F, A, e, hE, ⟨hR.rows, hR.each⟩, hc⟩
open Classical in
example (n : Nat) (E : List (Nat × Nat)) (R : List (List Nat)) (u : Nat) :
    points n E u = ((List.range n).filter fun v => Chain (fun a b => (a, b) ∈ E ∨ (b, a) ∈ E) u v).length ∧
    edges E u = ((List.range E.length).filter fun e => Chain (fun a b => (a, b) ∈ E ∨ (b, a) ∈ E) u (tail E (2 * e))).length ∧
    faces E R u = ((List.range (2 * E.length)).filter fun d => Chain (fun a b => (a, b) ∈ E ∨ (b, a) ∈ E) u (tail E d) ∧
      ∀ e, Chain (Step E R) d e → d ≤ e).length := ⟨rfl, rfl, rfl⟩
example (E : List (Nat × Nat)) (R : List (List Nat)) (d d' : Nat) : Step E R d d' ↔ ∃ r i,
    R[tail E (if d % 2 = 0 then d + 1 else d - 1)]? = some r ∧ r[i]? = some (if d % 2 = 0 then d + 1 else d - 1) ∧
    r[if i + 1 = r.length then 0 else i + 1]? = some d' := Iff.rfl
example (E : List (Nat × Nat)) (d : Nat) : tail E d = if d % 2 = 0 then ((E[d / 2]?).getD (0, 0)).1 else ((E[d / 2]?).getD (0, 0)).2 := rfl
example (S : Nat → Nat → Prop) (a b : Nat) : Chain S a b ↔ a = b ∨ ∃ c, Chain S a c ∧ S c b :=
  ⟨fun h => by cases h with | refl => exact .inl rfl | step h hs => exact .inr ⟨_, h, hs⟩, fun h => by rcases h with rfl | ⟨_, h, hs⟩; exact .refl; exact .step h hs⟩
example (S : Nat → Nat → Prop) (a : Nat) (P : Nat → Prop) (h0 : P a) (h : ∀ b c, P b → S b c → P c) (b : Nat) (hb : Chain S a b) : P b := by
  induction hb with | refl => exact h0 | step _ hs ih => exact h _ _ ih hs
example (n : Nat) (E : List (Nat × Nat)) (R : List (List Nat)) (h : Rotation n E R) (hE : ∀ e ∈ E, e.1 < n ∧ e.2 < n) (d : Nat) (hd : d < 2 * E.length) :
    (∃ d', d' < 2 * E.length ∧ ∀ e, Step E R d e ↔ e = d') ∧ ∃ d', d' < 2 * E.length ∧ ∀ e, e < 2 * E.length → (Step E R e d ↔ e = d') := h.one_step hE hd
example (x : Value) : ShelfPlanar.program.enters none x = x.ok ShelfPlanar.program := ShelfPlanar.enters_planar x
end

/-! 12. After the statement: what each word in it means, down to rational and whole numbers. -/
section
open ShelfPoly Poly12 Poly12.IntList
example (σ : Schedule) (x : Value) (k : Pair) (o : Outcome) (h : Runs Generated.program σ x k o)
    (hy : o.result = .returned (.case ⟨"answer", 3⟩ 1 (.tuple [])) ∨ o.result = .returned (.case ⟨"answer", 3⟩ 2 (.tuple []))) :
    ∃ (as : List Int) (c : Value), x = .tuple [IntList.pl as, c] ∧ as.getLastD 0 = 1 ∧
      ¬ Constant (as.map fun a : Int => (a : Rat)) ∧
      ∀ g h : List Rat, IsProduct (as.map fun a : Int => (a : Rat)) g h → Constant g ∨ Constant h := irreducibleRun σ x k o h hy
example (f : List Rat) : Constant f ↔ ∀ i, 0 < i → f[i]?.getD 0 = 0 := Iff.rfl
example (f g h : List Rat) : IsProduct f g h ↔ ∀ i, f[i]?.getD 0 = productTo g h i (i + 1) := Iff.rfl
example (g h : List Rat) (i n : Nat) : productTo g h i 0 = 0 ∧ productTo g h i (n + 1) = productTo g h i n + g[n]?.getD 0 * h[i - n]?.getD 0 := ⟨rfl, rfl⟩
example (a : Int) (as : List Int) : IntList.pl [] = .tuple [] ∧ IntList.pl (a :: as) =
    .tuple [match a with | .ofNat n => .case ⟨"zrow", 2⟩ 0 (.nat n) | .negSucc n => .case ⟨"zrow", 2⟩ 1 (.nat n), IntList.pl as] := ⟨rfl, rfl⟩
/-- The right certificates of kind 1 get the first yes and those of kind 2 the second, and no other input gets one. -/
example (x : Value) :
    ((∃ σ k o, Runs Generated.program σ x k o ∧ o.result = .returned (.case ⟨"answer", 3⟩ 1 (.tuple []))) ↔
      ∃ (as : List Int) (p s : Nat), x = .tuple [IntList.pl as, .case ⟨"claim", 3⟩ 1 (.tuple [.nat p, .nat s])] ∧ IntList.EisenCertGood as p s) ∧
    ((∃ σ k o, Runs Generated.program σ x k o ∧ o.result = .returned (.case ⟨"answer", 3⟩ 2 (.tuple []))) ↔
      ∃ (as : List Int) (rs : List (Nat × List (List Nat))), x = .tuple [IntList.pl as, .case ⟨"claim", 3⟩ 2 (rl rs)] ∧ ModCertGood as rs) := yes_iff_good x
example (as : List Int) (p s : Nat) (h : IntList.EisenCertGood as p s) :
    ∃ q, Returns Generated.program (.tuple [IntList.pl as, .case ⟨"claim", 3⟩ 1 (.tuple [.nat p, .nat s])]) (.case ⟨"answer", 3⟩ 1 (.tuple [])) q := accepts.1 h
example (as : List Int) (rs : List (Nat × List (List Nat))) (h : ModCertGood as rs) :
    ∃ q, Returns Generated.program (.tuple [IntList.pl as, .case ⟨"claim", 3⟩ 2 (rl rs)]) (.case ⟨"answer", 3⟩ 2 (.tuple [])) q := accepts.2 h
example (as : List Int) (p s : Nat) : IntList.EisenCertGood as p s ↔ 2 ≤ as.length ∧ as.getLastD 0 = 1 ∧ (p = 2 ∨ p = 3 ∨ p = 5 ∨ p = 7) ∧ (s = 0 ∨ s = 1) ∧
    (∀ i, i + 1 < as.length → (p : Int) ∣ IntList.coeffZ (if s = 0 then as else IntList.shiftP as) i) ∧
    ¬ ((p * p : Nat) : Int) ∣ IntList.coeffZ (if s = 0 then as else IntList.shiftP as) 0 := Iff.rfl
example (as : List Int) (rs : List (Nat × List (List Nat))) : ModCertGood as rs ↔ 2 ≤ as.length ∧ as.getLastD 0 = 1 ∧ rs ≠ [] ∧ as.length < 8 ∧
    (∀ r ∈ rs, (r.1 = 2 ∨ r.1 = 3 ∨ r.1 = 5 ∨ r.1 = 7) ∧ r.2 ≠ [] ∧ (∀ f ∈ r.2, IrGuard r.1 f) ∧
      as.map (fun a => (a % (r.1 : Int)).toNat) = (factorProd r.2).map (fun a => (a % (r.1 : Int)).toNat)) ∧
    ∀ j, 1 ≤ j → 2 * j ≤ as.length - 1 → (rs.all fun r => allowDegree r.2 j) = false := Iff.rfl
example (p : Nat) (f : List Nat) : IrGuard p f ↔ 2 ≤ f.length ∧ f.getLastD 0 = 1 ∧ (∀ a ∈ f, a < p) ∧
    ∀ d : List Nat, 0 < d.length → 2 * d.length ≤ f.length - 1 → (∀ a ∈ d, a < p) →
      ¬ ∃ q, ∀ i, PolyMath.coeff f i % p = PolyMath.coeff (PolyMath.mul q (d ++ [1])) i % p := Iff.rfl
/-- The words in the two kinds of certificate: the product of the factors, f(x + 1), and the sums of degrees that some of the factors have. -/
example (f : List Nat) (fs : List (List Nat)) : factorProd [] = [1] ∧ factorProd (f :: fs) = mulP (f.map Int.ofNat) (factorProd fs) := ⟨rfl, rfl⟩
example (a : Int) (as : List Int) : shiftP [] = [] ∧ shiftP (a :: as) = addP (consP a []) (mulP [1, 1] (shiftP as)) := ⟨rfl, rfl⟩
example (a : Int) (as bs : List Int) (i : Nat) : coeffZ as i = as[i]?.getD 0 ∧ coeffZ (addP as bs) i = coeffZ as i + coeffZ bs i ∧ coeffZ (consP a as) i = coeffZ (a :: as) i ∧
    coeffZ (mulP as bs) i = convZ as bs i :=
  ⟨by induction as generalizing i with | nil => rfl | cons a as ih => cases i <;> simp [coeffZ, ih], coeff_addP as bs i, coeff_consP a as i, coeff_mulP as bs i⟩
example (a : Int) (as bs : List Int) (i : Nat) : convZ [] bs i = 0 ∧ convZ (a :: as) bs 0 = a * coeffZ bs 0 ∧ convZ (a :: as) bs (i + 1) = a * coeffZ bs (i + 1) + convZ as bs i := ⟨rfl, rfl, rfl⟩
example (a : Nat) (as bs : List Nat) (i : Nat) : PolyMath.coeff [] i = 0 ∧ PolyMath.coeff (a :: as) 0 = a ∧ PolyMath.coeff (a :: as) (i + 1) = PolyMath.coeff as i ∧
    PolyMath.mul [] bs = [] ∧ PolyMath.mul (a :: as) bs = PolyMath.add (PolyMath.scale a bs) (0 :: PolyMath.mul as bs) := ⟨rfl, rfl, rfl, rfl, rfl⟩
example (a : Nat) (as bs : List Nat) (i : Nat) : PolyMath.coeff (PolyMath.add as bs) i = PolyMath.coeff as i + PolyMath.coeff bs i ∧
    PolyMath.coeff (PolyMath.scale a as) i = a * PolyMath.coeff as i := ⟨PolyMath.coeff_add as bs i, PolyMath.coeff_scale a as i⟩
example (f : List Nat) (fs : List (List Nat)) (k : Nat) : allowDegree [] k = (k == 0) ∧
    allowDegree (f :: fs) k = if k = 0 then true else allowDegree fs k || (f.length - 1 ≤ k && allowDegree fs (k - (f.length - 1))) := ⟨rfl, by rw [allowDegree]; rfl⟩
example (r : Nat × List (List Nat)) (rs : List (Nat × List (List Nat))) (f : List Nat) (fs : List (List Nat)) (a : Nat) : rl [] = .tuple [] ∧
    rl (r :: rs) = .tuple [.tuple [.nat r.1, fl r.2], rl rs] ∧ fl [] = .tuple [] ∧ fl (f :: fs) = .tuple [nl f, fl fs] ∧ nl [] = .tuple [] ∧ nl (a :: f) = .tuple [.nat a, nl f] :=
  ⟨rfl, rfl, rfl, rfl, rfl, rfl⟩
example (x : Value) : Generated.program.enters none x = x.ok Generated.program := enters_poly x
/-- `answer.0(⟨⟩)`: f is the product of the two polynomials handed in, neither is a constant, and so f isn't irreducible. -/
example (σ : Schedule) (x : Value) (k : Pair) (o : Outcome) (h : Runs Generated.program σ x k o) (hy : o.result = .returned (.case ⟨"answer", 3⟩ 0 (.tuple []))) :
    ∃ as bs cs : List Int, x = .tuple [IntList.pl as, .case ⟨"claim", 3⟩ 0 (.tuple [IntList.pl bs, IntList.pl cs])] ∧ as.getLastD 0 = 1 ∧
      IsProduct (as.map fun a : Int => (a : Rat)) (bs.map fun a : Int => (a : Rat)) (cs.map fun a : Int => (a : Rat)) ∧
      ¬ Constant (bs.map fun a : Int => (a : Rat)) ∧ ¬ Constant (cs.map fun a : Int => (a : Rat)) ∧ ¬ Irreducible (as.map fun a : Int => (a : Rat)) := productRun σ x k o h hy
example (x : Value) : (∃ σ k o, Runs Generated.program σ x k o ∧ o.result = .returned (.case ⟨"answer", 3⟩ 0 (.tuple []))) ↔
    ∃ as bs cs : List Int, x = .tuple [IntList.pl as, .case ⟨"claim", 3⟩ 0 (.tuple [IntList.pl bs, IntList.pl cs])] ∧
      2 ≤ as.length ∧ as.getLastD 0 = 1 ∧ 2 ≤ bs.length ∧ bs.getLastD 0 = 1 ∧ 2 ≤ cs.length ∧ cs.getLastD 0 = 1 ∧ as = mulP bs cs := product_iff x
/-- Whatever can be split has evidence of this kind. -/
example (as : List Int) (hl : 2 ≤ as.length) (h1 : as.getLastD 0 = 1) (hn : ¬ Irreducible (as.map fun a : Int => (a : Rat))) :
    ∃ bs cs q, Returns Generated.program (.tuple [IntList.pl as, .case ⟨"claim", 3⟩ 0 (.tuple [IntList.pl bs, IntList.pl cs])]) (.case ⟨"answer", 3⟩ 0 (.tuple [])) q := product_exists as hl h1 hn
end

/-! 13 -/
section
open ShelfCode
example (σ : Schedule) (v : Value) (k : Pair) (o : Outcome) (h : Runs ShelfCode.program σ v k o)
    (hy : o.result = .returned (.case ⟨"code", 4⟩ 0 (.tuple []))) :
    ∃ (n : Nat) (G : List (List Nat)) (d : Nat) (w l : Value),
      v = .tuple [.nat n, .tuple (G.map fun r => .tuple (r.map .nat)), .nat d, .nat 0, w, l] ∧
      (∀ r ∈ G, r.length = n ∧ ∀ b ∈ r, b = 0 ∨ b = 1) ∧
      (∃ S T, word n G S ≠ word n G T ∧ distance (word n G S) (word n G T) = d) ∧
      ∀ S T, word n G S ≠ word n G T → d ≤ distance (word n G S) (word n G T) := ShelfCode.distanceRun σ v k o h hy
example (n : Nat) (G : List (List Nat)) (S : Nat → Bool) : word n G S = (List.range n).map fun i =>
    ((List.range G.length).map fun r => if S r then ((G[r]?.getD [])[i]?).getD 0 else 0).sum % 2 := rfl
example (x y : List Nat) : distance x y = ((List.range x.length).filter fun i => (x[i]?).getD 0 ≠ (y[i]?).getD 0).length := rfl
example (n d : Nat) (G : List (List Nat)) (h : Least n G d) : 0 < d ∧ 0 < n ∧ G ≠ [] := least_pos h
example (x : Value) : ShelfCode.program.enters none x = x.ok ShelfCode.program := ShelfCode.enters_code x
/-- How much is enough for 13: any numbers 0 and 1 in rows of the right lengths, right evidence or not. -/
example (n m d : Nat) (G lower : List (List Nat)) (choice word : List Nat) (B k : Nat) (hB : B = bits (max 6 (max n (max m (max (2 ^ m) d)))))
    (hk : k = (n + 2) * (2 ^ m + 2 * m + 4)) (hG : G.length = m ∧ ∀ r ∈ G, r.length = n ∧ ∀ x ∈ r, x < 2) (hc : choice.length = m ∧ ∀ x ∈ choice, x < 2)
    (hw : word.length = n ∧ ∀ x ∈ word, x < 2) (hl : lower.length = 2 ^ m ∧ ∀ r ∈ lower, r.length = n ∧ ∀ x ∈ r, x < 2)
    (a : Pair) (hW : k * (25 * B + 20 * bits (4 * B + 4) + 62) ≤ a.W) (hC : k * (2 * B + 7) ≤ a.C) (x : Value)
    (hx : x = .tuple [.nat n, .tuple (G.map fun r => .tuple (r.map .nat)), .nat d, .nat 0, .tuple [.tuple (choice.map .nat), .tuple (word.map .nat)], .tuple (lower.map fun r => .tuple (r.map .nat))]) :
    ∃ o v, Runs ShelfCode.program none x a o ∧ (∀ o', Runs ShelfCode.program none x a o' → o' = o) ∧ o.result = .returned v := by
  subst hk hB hx
  obtain ⟨o, v, h1, h2, h3, _⟩ := CodeAllowance.enough ⟨hG.1, hG.2, hc.1, hc.2, hw.1, hw.2, hl.1, hl.2⟩ (k := a) ⟨hW, hC⟩
  exact ⟨o, v, h1, h2, h3⟩
/-- The numbers on the page of 13. -/
example : CodeAllowance.allowance 3 1 3 = ⟨9480, 520⟩ := by decide
end

/-! 14. First the whole program, then `read` and `change` in any program that has them. A way is a list of digits below 4, a change a way and a number. -/
section
open TableShelf
example (d : Nat) (xs : List (List (Fin 4) × Nat)) (ks : List (List (Fin 4))) (hx : ∀ c ∈ xs, c.1.length = d) (hk : ∀ j ∈ ks, j.length = d) :
    Returns TableShelf.program (TableShelf.input d xs ks) (.nat (ks.map fun j => TableShelf.lastNat 0 j xs).sum) (TableShelf.totalPrice d xs ks) := typedReturns d xs ks hx hk
example (d : Nat) (xs : List (List (Fin 4) × Nat)) (ks : List (List (Fin 4))) (σ : Schedule) (k : Pair) (o : Outcome) (v : Value) (hx : ∀ c ∈ xs, c.1.length = d) (hk : ∀ j ∈ ks, j.length = d)
    (h : Runs TableShelf.program σ (TableShelf.input d xs ks) k o) (hv : o.result = .returned v) :
    v = .nat (ks.map fun j => TableShelf.lastNat 0 j xs).sum ∧ TableShelf.totalPrice d xs ks ≤ k ∧ total o.trace = TableShelf.totalPrice d xs ks := typedAnyReturn hx hk h hv
example (d : Nat) (xs : List (List (Fin 4) × Nat)) (ks : List (List (Fin 4))) (hl : (∃ c ∈ xs, c.1.length ≠ d) ∨ ∃ j ∈ ks, j.length ≠ d)
    (σ : Schedule) (k : Pair) (o : Outcome) (v : Value) (h : Runs TableShelf.program σ (TableShelf.input d xs ks) k o) : o.result ≠ .returned v := whole_outside hl h
example (x : Value) : TableShelf.program.enters none x = x.ok TableShelf.program := enters_table x
/-- The input, and the last number written to a way, else n. -/
example (d : Nat) (xs : List (List (Fin 4) × Nat)) (ks : List (List (Fin 4))) : TableShelf.input d xs ks =
    .tuple [.nat d, TableShelf.encChanges (xs.map fun c => (c.1, .nat c.2)), TableShelf.encPlaces ks] := rfl
example (j k : List (Fin 4)) (v : Value) (xs : List (List (Fin 4) × Value)) (ks : List (List (Fin 4))) :
    TableShelf.encChanges [] = .case ⟨"list", 2⟩ 0 (.tuple []) ∧ TableShelf.encChanges ((k, v) :: xs) = .case ⟨"list", 2⟩ 1 (.tuple [TableShelf.encWay k, v, TableShelf.encChanges xs]) ∧
    TableShelf.encPlaces [] = .case ⟨"list", 2⟩ 0 (.tuple []) ∧ TableShelf.encPlaces (j :: ks) = .case ⟨"list", 2⟩ 1 (.tuple [TableShelf.encWay j, TableShelf.encPlaces ks]) := ⟨rfl, rfl, rfl, rfl⟩
example (i : Fin 4) (is : List (Fin 4)) : TableShelf.encWay [] = .case ⟨"way", 5⟩ 0 (.tuple []) ∧ TableShelf.encWay (i :: is) = .case ⟨"way", 5⟩ (i.val + 1) (TableShelf.encWay is) := ⟨rfl, rfl⟩
example (n v : Nat) (j k : List (Fin 4)) (xs : List (List (Fin 4) × Nat)) : TableShelf.lastNat n j [] = n ∧
    TableShelf.lastNat n j ((k, v) :: xs) = TableShelf.lastNat (if j = k then v else n) j xs := ⟨rfl, rfl⟩
/-- The price, down to the tariffs of ../E3. -/
example (d : Nat) (xs : List (List (Fin 4) × Nat)) (ks : List (List (Fin 4))) (hx : ∀ c ∈ xs, c.1.length = d) : TableShelf.totalPrice d xs ks =
    ⟨22, 0⟩ + TableShelf.zerosPrice d + ⟨xs.length * (34 * d + 22) + 1 + (xs.map fun c => bits c.2).sum, xs.length * (5 * d + 2)⟩ +
      TableShelf.readsPrice (fun j => TableShelf.lastNat 0 j xs) ks 0 := by
  have h := writes_price_fixed d (valChanges xs) (fun _ hm => by obtain ⟨c, hc, rfl⟩ := List.mem_map.1 hm; exact hx c hc)
  rw [totalPrice, h]; simp [valChanges, Function.comp_def, Value.h]
example (d a : Nat) (f : List (Fin 4) → Nat) (k : List (Fin 4)) (ks : List (List (Fin 4))) : TableShelf.zerosPrice 0 = ⟨3, 0⟩ + (compareQuote 0 0).price ∧
    TableShelf.zerosPrice (d + 1) = ⟨18, 5⟩ + (compareQuote (d + 1) 0).price + (subQuote (d + 1) 1).price + TableShelf.zerosPrice d ∧
    TableShelf.readsPrice f [] a = ⟨1, 0⟩ ∧
    TableShelf.readsPrice f (k :: ks) a = ⟨15, 0⟩ + ⟨1 + 6 * k.length + (k.map fun i => bits i.val).sum, 0⟩ + (addQuote a (f k)).price + TableShelf.readsPrice f ks (a + f k) := ⟨rfl, rfl, rfl, rfl⟩
/-- Any program with the two definitions; the tables are the trees with d levels everywhere, forks of four, a value at each leaf. -/
example (P : LoomE3.Program) (n m : String) (f g : Nat) (hr : P.defs[f]? = some (TableShelf.readDef n f)) (hc : P.defs[g]? = some (TableShelf.changeDef m g))
    (t : Table14.Tree Value) (d : Nat) (k : List (Fin 4)) (hf : Table14.Full d t) (hk : k.length = d) (v : Value) :
    ∃ u, Table14.Full d u ∧ P.value g [TableShelf.encTree t, TableShelf.encWay k, v] = some (TableShelf.encTree u) ∧
      ∀ j, P.value f [TableShelf.encTree u, TableShelf.encWay j] = if j = k then some v else P.value f [TableShelf.encTree t, TableShelf.encWay j] := store_then_look hr hc hf hk v
example (P : LoomE3.Program) (n m : String) (f g : Nat) (hr : P.defs[f]? = some (TableShelf.readDef n f)) (hc : P.defs[g]? = some (TableShelf.changeDef m g))
    (t : Table14.Tree Value) (d : Nat) (k : List (Fin 4)) (hf : Table14.Full d t) (hk : k.length ≠ d) (v : Value) :
    P.value f [TableShelf.encTree t, TableShelf.encWay k] = none ∧ P.value g [TableShelf.encTree t, TableShelf.encWay k, v] = none := outside hr hc hf hk v
example (P : LoomE3.Program) (n m : String) (f g : Nat) (hr : P.defs[f]? = some (TableShelf.readDef n f)) (hc : P.defs[g]? = some (TableShelf.changeDef m g))
    (t : Table14.Tree Value) (d : Nat) (k : List (Fin 4)) (hf : Table14.Full d t) (hk : k.length = d) (v : Value) (env : List Value) (es es' : List LoomE3.Expr) (s s' : Site) (p p' : Pair)
    (ha : Obtains P env es [TableShelf.encTree t, TableShelf.encWay k] p) (ha' : Obtains P env es' [TableShelf.encTree t, TableShelf.encWay k, v] p') :
    (∃ w, Computes P env (.call s f es) w (p + ⟨2 + 6 * d + (k.map fun i => bits i.val).sum, 0⟩)) ∧
    ∃ u, Table14.Full d u ∧ Computes P env (.call s' g es') (TableShelf.encTree u) (p' + ⟨34 * d + v.h + 4, 5 * d + 2⟩) := prices hr hc hf hk v ha ha'
example (d : Nat) (t : Table14.Tree Value) : Table14.Full d t ↔ (d = 0 ∧ ∃ v, t = .leaf v) ∨
    ∃ e a b c x, d = e + 1 ∧ t = .fork a b c x ∧ Table14.Full e a ∧ Table14.Full e b ∧ Table14.Full e c ∧ Table14.Full e x :=
  ⟨fun h => by cases h with | leaf v => exact .inl ⟨rfl, _, rfl⟩ | fork h1 h2 h3 h4 => exact .inr ⟨_, _, _, _, _, rfl, rfl, h1, h2, h3, h4⟩,
    fun h => by rcases h with ⟨rfl, v, rfl⟩ | ⟨e, a, b, c, x, rfl, rfl, h1, h2, h3, h4⟩; exact .leaf v; exact .fork h1 h2 h3 h4⟩
example (v : Value) (a b c x : Table14.Tree Value) : TableShelf.encTree (.leaf v) = .case ⟨"leaf", 1⟩ 0 v ∧
    TableShelf.encTree (.fork a b c x) = .tuple [TableShelf.encTree a, TableShelf.encTree b, TableShelf.encTree c, TableShelf.encTree x] := ⟨rfl, rfl⟩
/-- On any values at all: what a lookup and a store return, and the whole program. -/
example (P : LoomE3.Program) (n : String) (f : Nat) (hr : P.defs[f]? = some (TableShelf.readDef n f)) (t k : Value) : P.value f [t, k] = TableShelf.rawRead t k := read_raw_any hr t k
example (P : LoomE3.Program) (m : String) (g : Nat) (hc : P.defs[g]? = some (TableShelf.changeDef m g)) (t k v : Value) : P.value g [t, k, v] = TableShelf.rawChange t k v := change_raw_any hc t k v
example (x v : Value) (σ : Schedule) (k : Pair) (o : Outcome) (h : Runs TableShelf.program σ x k o) (hv : o.result = .returned v) : TableShelf.rawMain x = some v := ordinaryReturned h hv
example (x v : Value) : TableShelf.rawMain x = some v ↔ ∃ p, Returns TableShelf.program x v p ∧ ∀ q, Returns TableShelf.program x v q → q = p := returned_iff x v
example (t p v : Value) (c : Choice) (j : Nat) : TableShelf.rawRead t (.case c j p) =
      (if c = ⟨"way", 5⟩ then if j = 0 then if isEmpty p then (match t with | .case c' 0 w => if c' = ⟨"leaf", 1⟩ then some w else none | _ => none) else none
        else if j ≤ 4 then TableShelf.rawRead (getEvent t (.nat (j - 1))).2 p else none else none) ∧
    TableShelf.rawChange t (.case c j p) v =
      (if c = ⟨"way", 5⟩ then if j = 0 then if isEmpty p then (match t with | .case c' 0 _ => if c' = ⟨"leaf", 1⟩ then some (.case ⟨"leaf", 1⟩ 0 v) else none | _ => none) else none
        else if j ≤ 4 then (TableShelf.rawChange (getEvent t (.nat (j - 1))).2 p v).map fun u =>
          .tuple ([0, 1, 2, 3].map fun i => if i = j - 1 then u else (getEvent t (.nat i)).2) else none else none) := ⟨rfl, rfl⟩
example (x : Value) : TableShelf.rawMain x = (rawWrites (initial (getEvent x (.nat 0)).2) (getEvent x (.nat 1)).2).bind fun t => rawReads t (.nat 0) (getEvent x (.nat 2)).2 := rfl
example (t a k v rest : Value) (more : List Value) : rawWrites t (.case ⟨"list", 2⟩ 0 (.tuple [])) = some t ∧ rawReads t a (.case ⟨"list", 2⟩ 0 (.tuple [])) = some a ∧
    rawWrites t (.case ⟨"list", 2⟩ 1 (.tuple (k :: v :: rest :: more))) = (rawChange t k v).bind (fun u => rawWrites u rest) ∧
    rawReads t a (.case ⟨"list", 2⟩ 1 (.tuple (k :: rest :: more))) = (rawRead t k).bind (fun w => rawReads t (primEvent .add a w).2 rest) := ⟨rfl, rfl, rfl, rfl⟩
end

/-! Any program -/
example (P : LoomE3.Program) (x v : Value) (p : Pair) : Returns P x v p ↔ ∀ k, ∃ o, Runs P none x k o ∧ (∀ o', Runs P none x k o' → o' = o) ∧
    (p ≤ k → o.result = .returned v ∧ total o.trace = p ∧ k = p + o.bal) ∧
    (¬ p ≤ k → ∃ r, o.result = .cut r ∧ ((r.axis = .work ∧ k.W < p.W) ∨ (r.axis = .construction ∧ k.C < p.C))) := Iff.rfl
example (P : LoomE3.Program) (σ : Schedule) (x v : Value) (p k : Pair) (o : Outcome) (h : Returns P x v p) (ho : Runs P σ x k o) :
    (p ≤ k ∧ o.result = .returned v ∧ total o.trace = p ∧ k = p + o.bal) ∨
    (¬ p ≤ k ∧ ∃ r, o.result = .cut r ∧ ((r.axis = .work ∧ k.W < p.W) ∨ (r.axis = .construction ∧ k.C < p.C))) ∨
    ∃ i out, o.result = .interrupted i out := h.any_run ho
example (P : LoomE3.Program) (x v : Value) : P.value P.entry [x] = some v ↔ ∃ σ k o, Runs P σ x k o ∧ o.result = .returned v := value_iff_run
example (P : LoomE3.Program) (σ : Schedule) (x v : Value) (k : Pair) (o : Outcome) (h : Runs P σ x k o) (hv : o.result = .returned v) :
    P.value P.entry [x] = some v := value_of_run h hv
example (P : LoomE3.Program) (x v : Value) (h : P.value P.entry [x] = some v) : ∃ p, Returns P x v p := returns_of_value h

/-! A program changed. `Alike` says: the entry of Q stands where that of P went, and body by body the two texts are equal once the names of all sites are taken away. -/
example (P Q : LoomE3.Program) (place : Nat → Nat) (h : Alike { place } P Q) (σ : Schedule) (x v : Value) (k : Pair) (o : Outcome) (run : Runs Q σ x k o)
    (ret : o.result = .returned v) : ∃ o', Runs P none x k o' ∧ o'.result = .returned v ∧ total o'.trace = total o.trace := run_before h run ret
example (P Q : LoomE3.Program) (place : Nat → Nat) (h : Alike { place } P Q) (x v : Value) (p : Pair) (hp : Returns P x v p) : Returns Q x v p := returns_after h hp
example (r : Renaming) (P Q : LoomE3.Program) : Alike r P Q ↔ Q.entry = (if P.entry < P.defs.length then r.place P.entry else Q.defs.length + P.entry) ∧
    P.defs.map (fun d => some ((r.between P Q).body d.body)) =
      (List.range P.defs.length).map fun f => (Q.defs[r.place f]?).map fun d => Renaming.noNames.body d.body := Iff.rfl

def same (file : String) (wanted : LoomE3.Program) : CommandElabM Unit := do
  let p ← match Shelf10.loadShelf (← IO.FS.readFile s!"../../../examples/{file}/program.json") with
    | .ok p => pure p
    | .error e => throwError "{file} can't be read: {e}"
  -- The instances are named, and `=` is no `==`, so that none of this folder can stand in for them.
  unless decide ((@repr _ LoomE3.instReprProgram p).pretty = (@repr _ LoomE3.instReprProgram wanted).pretty) do throwError "{file} is another program than that of the theorems"
  logInfo m!"program: {file} is that of the theorems, {p.defs.length} definitions"

run_cmd do
  same "01-add-and-budget" First01.program
  same "02-larger-number" First02.program
  same "03-recursive-sum" First03.program
  same "04-tuple-sum" First04.program
  same "05-first-rule" First05.program
  same "06-check-a-double" ShelfDouble.program
  same "07-exact-difference" ShelfDifference.program
  same "08-prime-proof-tree" ShelfPrime.program
  same "09-shortest-walk" ShortestShelf.program
  same "10-pell-least-solution" Shelf10.shelf
  same "11-planar-triangle" ShelfPlanar.program
  same "12-irreducible-polynomial" Poly12.Generated.program
  same "13-code-distance" ShelfCode.program
  same "14-changing-table" TableShelf.program
  -- `readDef` and `changeDef` under other names and at other places: the two in a copy of the file with one definition more, before all others.
  let text := (← IO.FS.readFile "../../../examples/14-changing-table/program.json").replace "\"read" "\"look" |>.replace "\"change\"" "\"put\"" |>.replace "\"change.r" "\"put.r"
    |>.replace "\"definitions\": {" "\"definitions\": {\"extra\": {\"parameters\": [\"x\"], \"root\": \"a\", \"sites\": {\"a\": [\"local\", \"extra.x\"]}},"
  let p ← match Shelf10.loadShelf text with
    | .ok p => pure p
    | .error e => throwError "the copy of 14: {e}"
  unless decide ((@repr _ (@instReprOption _ LoomE3.instReprDef) p.defs[5]?).pretty = (@repr _ (@instReprOption _ LoomE3.instReprDef) (some (TableShelf.readDef "look" 5))).pretty) &&
      decide ((@repr _ (@instReprOption _ LoomE3.instReprDef) p.defs[6]?).pretty = (@repr _ (@instReprOption _ LoomE3.instReprDef) (some (TableShelf.changeDef "put" 6))).pretty) do
    throwError "readDef and changeDef aren't the two definitions of 14 in a copy"
  logInfo m!"copies: the two definitions of 14 in another program are those of the theorems"
