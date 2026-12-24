import Lean.Elab.Command
import Shelf
/-
Run by checks/check.py. The main theorems are there and say what is written here; no theorem of this folder or of ../E3, private ones included,
rests on more than Lean's own three axioms; and the four programs of the theorems are those of the shelf's files, compared
whole: definitions, sites, literals, choices, entry. White space in those files doesn't matter.
-/
open Lean Elab Command LoomE3

def named : List Name := [`LoomE3.ShortestShelf.shelfShortestRun, `LoomE3.ShortestShelf.shelfNoPathRun,
  `LoomE3.ShortestShelf.shelfNegativeRun, `LoomE3.ShortestShelf.graphTrichotomy, `LoomE3.ShelfProved.smallestRun,
  `LoomE3.ShelfPell.smallest, `LoomE3.ShelfPell.acceptsLeast, `LoomE3.ShelfProved.enters_finite,
  `LoomE3.ShelfProved.enters_noPath, `LoomE3.ShelfProved.enters_negative, `LoomE3.ShelfProved.enters_pell,
  `LoomE3.value_plain, `LoomE3.value_ruled, `LoomE3.value_of_run, `LoomE3.returns_of_value, `LoomE3.value_iff_run,
  `LoomE3.ShelfDouble.answerRun, `LoomE3.ShelfDouble.doubleRun, `LoomE3.ShelfDouble.whole, `LoomE3.ShelfDouble.enters_double,
  `LoomE3.ShelfPrime.lucas, `LoomE3.ShelfPrime.primeRun, `LoomE3.ShelfPrime.yes_iff_good, `LoomE3.ShelfPrime.accepts,
  `LoomE3.ShelfPrime.enters_prime, `LoomE3.ShelfPrime.enters_good,
  `LoomE3.Poly12.ordinaryEitherYes, `LoomE3.Poly12.ordinaryEitherPrice]

run_cmd do
  let env ← getEnv
  let allowed := [``propext, ``Classical.choice, ``Quot.sound]
  for name in named do
    unless (env.find? name matches some (.thmInfo _)) do throwError "no theorem {name}"
  let mut count := 0
  for (name, info) in env.constants.toList do
    let some i := env.getModuleIdxFor? name | continue
    let root := env.header.moduleNames[i.toNat]!.getRoot
    if root == `Shelf || root == `LoomE3 then
      if info matches .axiomInfo _ then throwError "added axiom {name}"
      let bad := (← collectAxioms name).filter (!allowed.contains ·)
      if !bad.isEmpty then throwError "{name} rests on {bad}"
      if root == `Shelf && (info matches .thmInfo _) then count := count + 1
  logInfo m!"axioms: {count} theorems of this folder, with those that Lean generates; none rests on more than {allowed}"

/-! The statements once more, so that none can be weakened unseen. A definition that one of them names isn't unfolded here, but for those of 08. -/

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
/-! 08 -/
example (σ : Schedule) (v : Value) (k : Pair) (o : Outcome) (h : Runs ShelfPrime.program σ v k o)
    (hy : o.result = .returned (.case ⟨"prime", 1⟩ 0 (.tuple []))) :
    ∃ (n : Nat) (c : Value), v = .tuple [.nat n, .case ⟨"claim", 3⟩ 0 c] ∧ 2 ≤ n ∧ ∀ d : Nat, d ∣ n → d = 1 ∨ d = n :=
  ShelfPrime.primeRun σ v k o h hy
example (v : Value) : (∃ σ k o, Runs ShelfPrime.program σ v k o ∧ o.result = .returned ShelfPrime.yes) ↔
    ∃ n c, v = ShelfPrime.question n c ∧ ShelfPrime.Good n c := ShelfPrime.yes_iff_good v
example (n : Nat) (c : Value) (h : ShelfPrime.Good n c) : ∃ p : Pair, Returns ShelfPrime.program (ShelfPrime.question n c) ShelfPrime.yes p := ShelfPrime.accepts h
example (n : Nat) (c : Value) (h : ShelfPrime.Good n c) : ShelfPrime.program.enters none (ShelfPrime.question n c) = true := ShelfPrime.enters_good h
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
example (d a0 x y : Nat) (rs : List Pell501.Row) (h : floorBound d a0) (hc : checkedRows d a0 (Pell.start a0) rs)
    (hy : 0 < y) (hs : x * x = d * y * y + 1) (hl : ∀ X Y : Nat, 0 < Y → X * X = d * Y * Y + 1 → y ≤ Y ∧ x ≤ X) :
    ∃ p, Returns shelf (inputV d a0 x y rs) (.case ⟨"pell", 3⟩ 0 .empty) p := ShelfPell.acceptsLeast d a0 x y rs h hc hy hs hl
example (d a0 : Nat) : floorBound d a0 ↔ a0 * a0 < d ∧ d < (a0 + 1) * (a0 + 1) := .rfl
example (d a0 x y : Nat) (rs : List Pell501.Row) : inputV d a0 x y rs =
    .tuple [.nat d, .nat x, .nat y, .nat 0, .nat a0, .tuple (rs.map fun r => .tuple [.nat r.1, .nat r.2.1, .nat r.2.2])] := rfl
end

/-! The tool -/
example (P : LoomE3.Program) (x v : Value) : P.value P.entry [x] = some v ↔ ∃ σ k o, Runs P σ x k o ∧ o.result = .returned v := value_iff_run

section
open LoomE3.Poly12 LoomE3.Poly12.IntList
open Generated
example {x : Value} {σ : Schedule} {k : Pair} {o : Outcome} {j : Nat}
    (h : Runs program σ x k o) (hr : o.result=.returned (ans j)) (hj : j=1 ∨ j=2) :
    ∃ as : List Int, ∃ cert : Value,
      x=.tuple [pl as,cert] ∧ 2≤as.length ∧ as.getLastD 0=1 ∧
      MathGauss.IrreducibleQ as ∧
      ((j=1 ∧ ∃ p s, cert=eisCert p s ∧ EisenCertGood as p s) ∨
       (j=2 ∧ ∃ rs, cert=.case ⟨"claim",3⟩ 2 (rl rs) ∧ ModCertGood as rs)) := ordinaryEitherYes h hr hj
example (x : Value) (j : Nat) (hj:j=1∨j=2) :
    ((j=1 ∧ ∃ as p s, x=eisenInput as p s ∧ EisenCertGood as p s) ∨
     (j=2 ∧ ∃ as rs, x=modInput as rs ∧ ModCertGood as rs)) ↔
    ∃ price, Returns program x (ans j) price ∧
      ∀ q, Returns program x (ans j) q → q=price := ordinaryEitherPrice x j hj
end

def same (file : String) (wanted : LoomE3.Program) : CommandElabM Unit := do
  let p ← match Shelf10.loadShelf (← IO.FS.readFile s!"../../../examples/{file}/program.json") with
    | .ok p => pure p
    | .error e => throwError "{file} can't be read: {e}"
  unless (repr p).pretty == (repr wanted).pretty do throwError "{file} is another program than that of the theorems"
  logInfo m!"program: {file} is that of the theorems, {p.defs.length} definitions"

run_cmd do
  same "10-pell-least-solution" Shelf10.shelf
  same "09-shortest-walk" ShortestShelf.program
  same "12-irreducible-polynomial" Generated.program
