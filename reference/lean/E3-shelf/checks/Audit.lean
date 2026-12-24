import Lean.Elab.Command
import Shelf
/-
Run by checks/check.py. The main theorems are there and say what is written here; no theorem of this folder or of ../E3, private ones included,
rests on more than Lean's own three axioms; and the seven programs of the theorems are those of the shelf's files, compared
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
  `LoomE3.ShelfCode.distanceRun, `LoomE3.ShelfCode.enters_code, `LoomE3.ShelfCode.least_pos, `LoomE3.ShelfPlanar.rotationRun, `LoomE3.ShelfPlanar.enters_planar,
  `LoomE3.ShelfPlanar.Rotation.one_step, `LoomE3.ShelfDifference.whole, `LoomE3.ShelfDifference.everyRun, `LoomE3.ShelfDifference.price_numbers, `LoomE3.ShelfDifference.answer_numbers, `LoomE3.ShelfDifference.otherwise,
  `LoomE3.ShelfDifference.enters_difference]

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

/-! The statements once more, so that none can be weakened unseen, and what the definitions of this folder mean that they name. Not here: those of ../E3. -/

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
end
/-! The tool -/
example (P : LoomE3.Program) (x v : Value) : P.value P.entry [x] = some v ↔ ∃ σ k o, Runs P σ x k o ∧ o.result = .returned v := value_iff_run
example (P : LoomE3.Program) (σ : Schedule) (x v : Value) (k : Pair) (o : Outcome) (h : Runs P σ x k o) (hv : o.result = .returned v) :
    P.value P.entry [x] = some v := value_of_run h hv
example (P : LoomE3.Program) (x v : Value) (h : P.value P.entry [x] = some v) : ∃ p, Returns P x v p := returns_of_value h

def same (file : String) (wanted : LoomE3.Program) : CommandElabM Unit := do
  let p ← match Shelf10.loadShelf (← IO.FS.readFile s!"../../../examples/{file}/program.json") with
    | .ok p => pure p
    | .error e => throwError "{file} can't be read: {e}"
  -- The instances are named, and `=` is no `==`, so that none of this folder can stand in for them.
  unless decide ((@repr _ LoomE3.instReprProgram p).pretty = (@repr _ LoomE3.instReprProgram wanted).pretty) do throwError "{file} is another program than that of the theorems"
  logInfo m!"program: {file} is that of the theorems, {p.defs.length} definitions"

run_cmd do
  same "10-pell-least-solution" Shelf10.shelf
  same "09-shortest-walk" ShortestShelf.program
  same "06-check-a-double" ShelfDouble.program
  same "08-prime-proof-tree" ShelfPrime.program
  same "13-code-distance" ShelfCode.program
  same "11-planar-triangle" ShelfPlanar.program
  same "07-exact-difference" ShelfDifference.program
