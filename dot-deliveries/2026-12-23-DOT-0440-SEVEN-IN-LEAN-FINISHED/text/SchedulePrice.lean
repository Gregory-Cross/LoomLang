import Lean
namespace LoomSchedule
/-- Shared portable mathematical functions used by the E4 transaction and the 4.8 count proof. -/
inductive Op where | mul | divmod | shl | shr | band | bor | bxor
deriving Inhabited, DecidableEq, Repr
inductive Policy where | grouped | draft deriving DecidableEq, Repr
def width (n : Nat) := n.log2+1
def low (b : Nat) := if b=1 then 0 else 2^(b-1)
def room (op : Op) (a b : Nat) (zeroDiv : Bool) : Nat :=
  match op with
  | .mul => a+b
  | .divmod => if zeroDiv then 3 else a+4
  | .shl => a+2^b-1
  | .shr => if b > width a then 1 else max 1 (a-low b)
  | .band => min a b
  | .bor | .bxor => max a b
def gamma (pol : Policy) (op : Op) (a b : Nat) (zeroDiv : Bool) : Nat :=
  let R := room op a b zeroDiv
  match op with
  | .mul => 2*(a*b+R)
  | .divmod =>
    if zeroDiv then 1 else if a<b then 2*R
    else let B:=b+1; let K:=a-b+1; 2*B+2*K*(3*B+1)+2*b+3
  | .shl => b+1+R
  | .shr => if b>width a then 1 else b+R
  | .band | .bor | .bxor => if pol=.grouped then R+1 else 2*(max a b+1)
inductive MathResult where
  | natural (n : Nat)
  | pair (q r : Nat)
deriving Repr
def mathematical (op : Op) (x y : Nat) : MathResult :=
  match op with
  | .mul => .natural (x*y)
  | .divmod => .pair (x/y) (x%y)
  | .shl => .natural (x <<< y)
  | .shr => .natural (x >>> y)
  | .band => .natural (x &&& y)
  | .bor => .natural (x ||| y)
  | .bxor => .natural (x ^^^ y)
end LoomSchedule
