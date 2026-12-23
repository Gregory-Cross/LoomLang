import E4Core
import LoomE3.Price
/-
The prices of the extension beside those of dot/0433, which were written from the same page by somebody else: work, construction,
value and the two ends of the widths, for the five operations. Build SchedulePrice.lean and E4Core.lean of dot/0433 first.
-/
open LoomE3

def pairs : List (PrimOp × LoomSchedule.Op) := [(.band, .band), (.bor, .bor), (.bxor, .bxor), (.shl, .shl), (.shr, .shr)]
def ends : LoomE4.Widths → Option (Nat × Nat)
  | .set l => some (l.head!, l.getLast!)
  | .interval (.number l) (.number h) => some (l, h)
  | .pointInterval p _ (.number h) => some (p, h)
  | _ => none
def same (p : PrimOp × LoomSchedule.Op) (x y : Nat) : Bool :=
  let (q, v) := primEvent p.1 (.nat x) (.nat y)
  match LoomE4.quote .grouped p.2 (LoomE4.header (.nat x)) (LoomE4.header (.nat y)) (2 ^ 70) with
  | none => false
  | some r => r.work == q.work && r.row == s!"{LoomE4.Op.text p.2}.natural" && (repr (LoomE4.answer p.2 x y)).pretty == (repr v).pretty
      && LoomE4.consCharge v == q.cons && ends (LoomE4.evidence p.2 (bits x) (bits y) false) == some (q.lo, q.hi)

#eval do
  let xs := List.range 70 ++ [127, 128, 255, 256, 1000, 1023, 1024, 65535, 65536]
  let ys := List.range 40
  let all := pairs.flatMap fun p => xs.flatMap fun x => ys.map fun y => same p x y
  IO.println s!"{all.length} pairs, {(all.filter (!·)).length} differ"
