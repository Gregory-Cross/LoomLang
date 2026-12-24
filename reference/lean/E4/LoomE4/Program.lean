import Borrow
import LoomE4.Value
borrow "E3/LoomE3/Program.lean" until PrimOp

/-- The operations written with `prim`: three of edition 3, and of the seven that are proposed after it the three bitwise ones,
the two shifts, the product and the quotient with remainder (EXTENSION.md). `Edition3.oldProgram` picks the programs that use only the first three.
SOURCE compiler/m2/editions/E3/EDITION.md: "["prim",op,[left,right]] for add, sub and compare" -/
inductive PrimOp where
  | add | sub | compare
  | band | bor | bxor | shl | shr
  | mul | divmod
deriving DecidableEq, Repr

borrow "E3/LoomE3/Program.lean" from Expr
