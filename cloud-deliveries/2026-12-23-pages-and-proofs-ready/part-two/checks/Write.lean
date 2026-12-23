import LoomE3
/- lake env lean --run Write.lean   Writes, from the Lean terms themselves, one JSON line for each claim to be compared:
the program, the input, and what the theorem says of it (end and price, computed with the functions in the statement).
compare_proved.py makes start documents of them. Nothing here is taken from a document or from another program. -/
open LoomE3

def q (s : String) : String := "\"" ++ s ++ "\""
def arr (l : List String) : String := "[" ++ ",".intercalate l ++ "]"

partial def val : Value → String
  | .nat n => toString n
  | .tuple vs => arr [q "tuple", arr (vs.map val)]
  | .case c j v => arr [q "case", q c.name, toString c.count, toString j, val v]

/-- The sites of an expression in definition d, whose binders in scope are `sc`, the innermost first. -/
partial def sites (names : List String) (d : String) (sc : List String) : Expr → List (String × String)
  | .loc s i => [(s.occurrence, arr [q "local", q (sc[i]?.getD "?")])]
  | .lit s v => [(s.occurrence, arr [q "literal", val v])]
  | .letIn s a b => (s.occurrence, arr [q "let", o a, o b]) :: (sites names d sc a ++ sites names d (s!"{d}.{s.occurrence}" :: sc) b)
  | .call s f es => (s.occurrence, arr [q "call", q (names[f]?.getD "?"), arr (es.map o)]) :: es.flatMap (sites names d sc)
  | .tup s es => (s.occurrence, arr [q "tuple", arr (es.map o)]) :: es.flatMap (sites names d sc)
  | .cas s c j e => (s.occurrence, arr [q "case", q c.name, toString j, o e]) :: sites names d sc e
  | .caseOf s e c arms els =>
    (s.occurrence, arr [q "case_of", o e, q c.name, arr (arms.map fun a => arr [toString a.1, o a.2]), (els.map o).getD "null"]) ::
      (sites names d sc e ++ arms.zipIdx.flatMap (fun (a, i) => sites names d (s!"{d}.{s.occurrence}.b{i}" :: sc) a.2) ++
       (els.map (sites names d sc)).getD [])
  | .prim s op l r => (s.occurrence, arr [q "prim", q (match op with | .add => "add" | .sub => "sub" | .compare => "compare"), arr [o l, o r]]) ::
      (sites names d sc l ++ sites names d sc r)
  | .len s t => (s.occurrence, arr [q "length", o t]) :: sites names d sc t
  | .get s t i => (s.occurrence, arr [q "get", o t, o i]) :: (sites names d sc t ++ sites names d sc i)
where o (e : Expr) : String := q (match e with
  | .loc s _ | .lit s _ | .letIn s _ _ | .call s _ _ | .tup s _ | .cas s _ _ _ | .caseOf s _ _ _ _ | .prim s _ _ _ | .len s _ | .get s _ _ => s.occurrence)

partial def pat (n : Nat) : Pattern → String × Nat
  | .var => (arr [q "var", q s!"x{n}"], n + 1)
  | .con0 c j => (arr [q "con", q c.name, toString j, "[]"], n)
  | .con1 c j p => let (s, m) := pat n p; (arr [q "con", q c.name, toString j, arr [s]], m)

def obj (l : List (String × String)) : String := "{" ++ ",".intercalate (l.map fun (k, v) => q k ++ ":" ++ v) ++ "}"
def root (d : String) (e : Expr) : String := match sites [] d [] e with | (s, _) :: _ => q s | [] => "?"

def definition (names : List String) (d : Def) : String × String :=
  let ps := (List.range d.arity).map fun i => s!"in{i}"
  (d.name, match d.body with
  | .plain e => obj [("parameters", arr (ps.map q)), ("root", root d.name e), ("sites", obj (sites names d.name (ps.map (s!"{d.name}." ++ ·)) e))]
  | .ruled rs =>
    let parts := rs.zipIdx.map fun (r, i) =>
      let (ps, n) := r.patterns.foldl (fun (l, n) p => let (s, m) := pat n p; (l ++ [s], m)) ([], 0)
      (obj [("patterns", arr ps), ("body", root d.name r.body)], sites names d.name ((List.range n).map fun k => s!"{d.name}.r{i}.x{k}") r.body)
    obj [("parameters", arr (ps.map q)), ("rules", arr (parts.map (·.1))), ("sites", obj (parts.flatMap (·.2)))])

def program (P : Program) : String :=
  let names := P.defs.map Def.name
  obj [("entry", q (names[P.entry]?.getD "?")), ("definitions", obj (P.defs.map (definition names)))]

/-- One line. `theorem'` names the statement; the end and the price are the ones it gives. -/
def line (theorem' : String) (P : Program) (x : Value) (e : End) (p : Pair) : IO Unit :=
  IO.println <| obj [("theorem", q theorem'), ("enters", toString (P.enters none x)),
    ("declarations", arr (P.declared.map fun c => arr [q c.name, toString c.count])), ("program", program P), ("input", val x),
    ("end", match e with
      | .returned v => arr [q "return", val v]
      | .failed f a => arr [q "failure", q ((P.defs[f]?.map Def.name).getD "?"), arr (a.map val)]
      | _ => arr [q "other"]), ("price", arr [toString p.W, toString p.C])]

def near (k : Nat) : List Nat := [2 ^ k - 1, 2 ^ k, 2 ^ k + 1]
/-- A fixed sequence of numbers of many sizes. -/
def some' (seed : Nat) : List Nat := (List.range (seed * 7 % 23)).map fun i => (seed * 7919 + i * 104729 + i * i * 31) % 2 ^ ((seed * 5 + i * 11) % 60 + 1)
def others : List Value := [.tuple [], .tuple [.nat 4], .tuple [.tuple []], .none, .case option 1 (.nat 7), .case order 2 .empty, .case truth 1 (.tuple [.nat 5])]

def main : IO Unit := do
  for n in List.range 34 ++ (List.range 8).flatMap (fun k => near (k + 5)) ++ [999, 1000] do
    line "Parity.solves" Parity.program (.nat n) (.returned (.nat (n % 2))) (Parity.fullPrice n)
  for x in others do line "Parity.not_a_number" Parity.program x (.returned .none) ⟨6, 0⟩
  let tuples := [[], [0], [1], [7], [3, 4], [0, 0], [2 ^ 64], [2 ^ 64 - 1, 1], [2 ^ 200, 1], [1, 2 ^ 200], List.replicate 64 1, List.range 100,
    (List.range 64).map (2 ^ ·)] ++ (List.range 40).map some'
  for l in tuples do
    line "TupleSum.solves" TupleSum.program (.tuple (l.map .nat)) (.returned (.nat l.sum)) (TupleSum.fullPrice (l.map .nat))
  for vs in [[.tuple []], [.nat 1, .none, .nat 2], [.nat 5, .tuple [.nat 6]], List.replicate 9 (.case truth 1 .empty)] do
    line "TupleSum.not_all_numbers" TupleSum.program (.tuple vs) (.returned .none) (TupleSum.fullPrice vs)
  for x in [.nat 0, .nat 1023, .nat 1024, .nat (2 ^ 70), .none, .case option 1 (.nat (2 ^ 90))] do
    line "TupleSum.not_a_tuple" TupleSum.program x (.returned .none) ⟨11 + x.h, 0⟩
  for n in List.range 20 ++ [31, 32, 33, 100] do
    line "Sum.solves" Sum.program (.nat n) (.returned (.nat (Sum.sumTo n))) (entryQuote.price + Sum.price n)
  for a in List.range 8 do for b in [0, 1, 2, 3, 6, 7, 12, 40] do
    line "Gcd.solves" Gcd.program (.tuple [.nat a, .nat b]) (.returned (.nat (Nat.gcd a b))) (entryQuote.price + Gcd.entryPrice a b)
  for (a, b) in [(2 ^ 40, 3 * 2 ^ 39), (1071, 462), (89, 144)] do
    line "Gcd.solves" Gcd.program (.tuple [.nat a, .nat b]) (.returned (.nat (Nat.gcd a b))) (entryQuote.price + Gcd.entryPrice a b)
  for x in [0, 1, 5, 2 ^ 64] do for l in [[], [5], [0, 1], [1, 5, 5], [2 ^ 64, 0], List.range 20] do
    line "Search.solves" Search.program (.tuple [.nat x, Search.encode l]) (.returned (Search.answer (l.idxOf? x))) (entryQuote.price + Search.entryPrice x l)
  for x in [0, 3] do for n in [0, 9, 2 ^ 33] do
    line "Search.fails_whole" Search.program (.tuple [.nat x, .nat n]) (.failed 1 [.nat x, .nat n, .nat 0])
      (entryQuote.price + (Search.field 0 + (Search.field 1 + Search.lit) + callQuote.price))
