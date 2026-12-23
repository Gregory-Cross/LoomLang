import Panel
/- Reviewer's own check, card 0238: the two grant theorems on Core's own `next`, over ALL ordered pairs of a grid of grants
   (also pairs that are not comparable). Comparison of whole Core rows, only pre/post/available erased, as Core 714-743 says. -/
open LoomTrial
deriving instance BEq for Operand
deriving instance BEq for Position
deriving instance BEq for Pending
deriving instance BEq for Request
deriving instance BEq for Evidence
deriving instance BEq for Effect
deriving instance BEq for StopKind
deriving instance BEq for StopInfo
deriving instance BEq for Row
deriving instance BEq for LogLine
deriving instance BEq for Sample
deriving instance BEq for Context
deriving instance BEq for CollectOp
deriving instance BEq for Frame
deriving instance BEq for Control

def le (a b : Pair) : Bool := a.w ≤ b.w && a.c ≤ b.c
def sh (g h a b : Pair) : Bool := plus a h == plus b g
def cutA (c : Control) : Bool := match c with | .cut t => (match t.reason with | .host .. => false | _ => true) | _ => false
def stable (m : Machine) : List LogLine := if cutA m.ctrl then m.st.log.dropLast else m.st.log
def al (g h : Pair) : LogLine → LogLine → Bool
  | .event a,.event b => sh g h a.pre b.pre && sh g h a.post b.post
  | .letExtend _ _ _ _ k,.letExtend _ _ _ _ l => sh g h k l
  | _,_ => false
/-- xs is a prefix of ys up to shifted balances -/
def pre (strip : LogLine → LogLine) (g h : Pair) : List LogLine → List LogLine → Bool
  | [],_ => true | _,[] => false
  | x::xs,y::ys => strip x == strip y && al g h x y && pre strip g h xs ys
def same (g h : Pair) (m n : Machine) : Bool :=
  m.ctrl == n.ctrl && m.st.keys == n.st.keys && m.st.paid == n.st.paid && m.st.spent == n.st.spent && m.st.visits == n.st.visits &&
  m.st.assigned == n.st.assigned && m.st.nextName == n.st.nextName && m.st.nextActivation == n.st.nextActivation &&
  m.st.log.length == n.st.log.length && pre stripBalances g h m.st.log n.st.log && sh g h m.st.remaining n.st.remaining &&
  (sampleFor m).debit == (sampleFor n).debit && sh g h (sampleFor m).available (sampleFor n).available
def smp (g h : Pair) (m n : Machine) : Bool := match m.st.sample with
  | none => true | some a => match n.st.sample with | none => false | some b => a.debit == b.debit && sh g h a.available b.available
def prefixResult (g h : Pair) (m n : Machine) : Bool :=
  semanticFinal n.ctrl && pre stripBalances g h (stable m) n.st.log && smp g h m n && (cutA m.ctrl || same g h m n)
def ret (m : Machine) : Bool := match m.ctrl with | .returned _ => true | _ => false

def names : List String := ["ordered pairs","  low run cut, stop kind changes","sufficient pairs","  of them not ordered","all pairs: stable records comparable",
  "  of them not comparable grants","return => too small a grant never returns","runs","returned","work","construction","host","not final",
  "BAD ordered","BAD sufficient","BAD comparable","BAD too small",
  "PLANT keep the stop row","PLANT erase nothing","PLANT sufficiency by work only","PLANT sufficiency from spent - 1 work","PLANT not-comparable: whole record of g is prefix of h","PLANT end the paid host row away and ask equal length","PLANT unshifted remaining"]
def kindN (m : Machine) : Nat := match m.ctrl with
  | .returned _ => 8 | .cut t => (match t.reason with | .work => 9 | .construction => 10 | _ => 11) | _ => 12
def main (a : List String) : IO Unit := do
  let n := (a.getD 0 "60").toNat!
  let wmax := (a.getD 1 "34").toNat!
  let cmax := (a.getD 2 "4").toNat!
  let ps := panel n ((a.getD 3 "11").toNat!)
  let gs : List Pair := (List.range (wmax+1)).flatMap fun w => (List.range (cmax+1)).map fun c => ⟨w,c⟩
  let mut t : Array Nat := Array.replicate names.length 0
  for p in ps do
    let rs := gs.toArray.map fun g => let s := {p with grant := g}; (g,(runFor s 4000 (initialMachine s)).getD (initialMachine s))
    for (_,m) in rs do t := (t.modify 7 (·+1)).modify (kindN m) (·+1)
    for (g,m) in rs do for (h,k) in rs do
      let o := le g h
      let inc := !o && !le h g
      let add (t : Array Nat) (i : Nat) (b : Bool) := if b then t.modify i (·+1) else t
      if o then
        let ok := prefixResult g h m k
        t := add (add (add t 0 true) 1 (cutA m.ctrl && cutA k.ctrl && kindN m != kindN k)) 13 (!ok)
        t := add t 17 (!pre stripBalances g h m.st.log k.st.log)
        t := add t 18 (!pre id g h (stable m) k.st.log)
        t := add t 22 (kindN m == 11 && !((m.st.log.dropLast).length == k.st.log.length))
        t := add t 23 (ret m && m.st.remaining != k.st.remaining)
      if ret m then
        if le m.st.spent h then
          t := add (add (add t 2 true) 3 (!o)) 14 (!(ret k && same g h m k))
        else t := add (add t 6 true) 16 (!cutA k.ctrl)
        t := add t 19 (m.st.spent.w ≤ h.w && !(ret k && same g h m k))
        t := add t 20 (m.st.spent.w ≤ h.w+1 && m.st.spent.c ≤ h.c && !(ret k && same g h m k))
      let x := stable m; let y := stable k
      t := add (add (add t 4 true) 5 inc) 15 (!(if x.length ≤ y.length then pre stripBalances g h x y else pre stripBalances h g y x))
      t := add t 21 (inc && !pre stripBalances g h x y)
  IO.println s!"programs {ps.length}, grants W 0..{wmax} x C 0..{cmax}"
  for (i,x) in (List.range names.length).zip names do IO.println s!"{x}: {t[i]!}"
