import Prices
import Lean
/- My own reading of the contributor's definitions: runs them on a grid (env GRID, OUT), and small facts about the statements. -/
open Digit Digit.PriceRows
def dig (n : Nat) : List Bool := if n = 0 then [false] else (List.range (n.log2+1)).map n.testBit
def row (op : String) (x y : List Bool) : String :=
  let a := x.length; let b := y.length
  let show4 (p : Price) := s!"{p.alpha}\t{p.room}\t{p.temp}\t{p.gamma}"
  let one (r : List Bool) (n : Nat) (p : String) := s!"{op}\t{value x}\t{value y}\t{value r}\t{r.length}\t{n}\t{p}"
  let two (r : (List Bool × List Bool) × Nat) (p : String) :=
    s!"{op}\t{value x}\t{value y}\t{value r.1.1},{value r.1.2}\t{r.1.1.length+r.1.2.length+3}\t{r.2}\t{p}"
  match op with
  | "and" => one (andRun x y).1 (runCount (andRun x y)) (show4 (booleanReview true a b))
  | "or"  => one (orRun x y).1 (runCount (orRun x y)) (show4 (booleanReview false a b))
  | "xor" => one (xorRun x y).1 (runCount (xorRun x y)) (show4 (booleanReview false a b))
  | "shl" => one (leftRun x y).1 (leftRun x y).2.length (show4 (shlReview a b))
  | "shr" => one (rightRun x y).1 (rightRun x y).2.length (show4 (shrReview a b))
  | "mul" => one (ColumnCount.cTwoPass x y).1 (ColumnCount.cTwoPass x y).2 s!"-\t{mulRoom a b}\t-\t{mulGamma a b}"
  | _ => if value y = 0 then two (CountedDivision.zeroRun x) (show4 (divZero a b))
         else if a < b then two (CountedDivision.shortRun x) (show4 (divShortReview a b))
         else two (CountedDivision.sizedLongRun x y) (show4 (divLongReview a b))
#eval show IO Unit from do
  let some g ← IO.getEnv "GRID" | return ()
  let some o ← IO.getEnv "OUT" | return ()
  let h ← IO.FS.Handle.mk o .write
  let mut n := 0
  for l in ← IO.FS.lines g do
    let p := l.splitOn "\t"
    if p[0]! == "s" then
      let x := dig p[1]!.toNat!; let y := dig p[2]!.toNat!
      for op in ["and","or","xor","shl","shr","mul","divmod"] do
        if op != "shl" || y.length ≤ 10 then h.putStrLn (row op x y); n := n+1
  IO.println s!"rows {n}"

-- hypotheses can be met, and the bounds are reached
example : Canonical (dig 5) := Or.inr ⟨by decide, .cons _ _ _ (.cons _ _ _ .last)⟩
#eval (List.range 24).all fun a' => (List.range (a'+1)).all fun b' =>   -- long division: 2^a-1 by 2^(b-1), all b ≤ a ≤ 24
  let x := dig (2^(a'+1)-1); let y := dig (2^b')
  (CountedDivision.sizedLongRun x y).2 == (divLongReview (a'+1) (b'+1)).gamma
-- shl: for a ≥ 2 the price is never reached, always at least one unit too high
theorem shl_slack (x y : List Bool) (hx : Canonical x) (h : 2 ≤ x.length) :
    (leftRun x y).2.length + 1 ≤ (shlReview x.length y.length).gamma := by
  have := left_tighter x y hx
  unfold leftGammaTight leftReserve at this
  simp only [show x.length ≠ 1 by omega, if_false] at this
  simp only [shlReview]; omega
-- "Canonical" of and/or/xor and mul is more than is used: a width ≥ 1 is enough
theorem and_wide (x y : List Bool) (hx : 1 ≤ x.length) (hy : 1 ≤ y.length) :
    (andRun x y).1 = band x y ∧ runCount (andRun x y) = (booleanReview true x.length y.length).gamma := by
  have h := boolean_run (· && ·) (min x.length y.length) x y (by omega); exact ⟨h.1, h.2.1⟩
theorem mul_wide (x y : List Bool) (h : 0 < x.length + y.length) :
    (ColumnCount.cTwoPass x y).2 = mulGamma x.length y.length := ColumnCount.cTwoPass_price x y h
-- but it is needed for y in shr and division: results are wrong without it
example : (rightRun [true] [false,false,false]).1 ≠ shr [true] [false,false,false] := by decide
example : (CountedDivision.longRun [true,true] [true,false]).1 ≠ ([true,true],[false]) := by decide
-- end-to-end: price AND result AND meaning, in one statement (the contributor never states the three together)
theorem whole_mul (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    value (ColumnCount.cTwoPass x y).1 = value x * value y ∧
    (ColumnCount.cTwoPass x y).2 = mulGamma x.length y.length := by
  have ha := canonical_minwidth hx
  exact ⟨by rw [ColumnCount.cTwoPass_correct x y (by omega), product_correct], mul_price_quote x y hx hy⟩
theorem whole_long (x y : List Bool) (hy : Canonical y) (hd : 0 < value y) (hab : y.length ≤ x.length) :
    let r := CountedDivision.sizedLongRun x y
    value x = value y * value r.1.1 + value r.1.2 ∧ value r.1.2 < value y ∧ r.2 ≤ (divLongReview x.length y.length).gamma := by
  have h := CountedDivision.sized_long_result x y hy hd hab
  have e := euclidean x y hy hd
  simp only [h.1]; exact ⟨e.1, e.2, h.2⟩
theorem whole_bits (x y : List Bool) (hx : Canonical x) (hy : Canonical y) :
    value (andRun x y).1 = value x &&& value y ∧ value (orRun x y).1 = value x ||| value y ∧
    value (xorRun x y).1 = value x ^^^ value y ∧ value (leftRun x y).1 = value x <<< value y ∧
    value (rightRun x y).1 = value x >>> value y := by
  rw [(and_run x y hx hy).1, (or_run x y hx hy).1, (xor_run x y hx hy).1, (left_run x y hx).1, (right_run x y hx hy).1]
  exact ⟨band_correct x y, bor_correct x y, bxor_correct x y, shl_correct x y, shr_correct x y⟩

-- every constant of the contributor: how many theorems, which axioms, nothing unsafe/extern/implemented_by
open Lean in
#eval show CoreM Unit from do
  let env ← getEnv
  let mods := [`BitDigits,`Product,`Division,`Counts,`Buffer,`BooleanSteps,`ShiftSteps,`ColumnCount,`DivCounted,`DivSizing,`Prices]
  let ids := mods.filterMap env.getModuleIdx?
  let mut thm := 0; let mut bad := #[]; let mut ax : NameSet := {}; let mut own := 0
  for (n, c) in env.constants.map₁.toList do
    if let some i := env.getModuleIdxFor? n then
      let str := toString n
      if ids.contains i && (str.splitOn "_cstage").length == 1 && (str.splitOn "._spec_").length == 1 then  -- without the compiler's own copies
        own := own+1
        if c.isUnsafe || (Compiler.getImplementedBy? env n).isSome || isExtern env n then bad := bad.push n
        if c matches .axiomInfo _ then bad := bad.push n
        if c matches .opaqueInfo _ then bad := bad.push n
        if c matches .thmInfo _ then
          if !n.isInternal then thm := thm+1
          let (_, s) := ((Elab.Command.CollectAxioms.collect n).run env).run {}
          for a in s.axioms do ax := ax.insert a
  IO.println s!"modules {ids.length} constants {own} theorems (not internal) {thm} suspicious {bad} axioms {ax.toList}"
#print axioms and_price
#print axioms or_price
#print axioms xor_price
#print axioms left_price_quote
#print axioms right_price_quote
#print axioms mul_price_quote
#print axioms div_sized_price_quote
#print axioms div_short_price_quote
#print axioms div_zero_price_quote
#print axioms whole_mul
#print axioms whole_long
#print axioms whole_bits
