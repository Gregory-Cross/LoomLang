import LoomE3.Value
/-
Programs of edition 3 after resolution: every name is already replaced by what it denotes.
-/
namespace LoomE3

/-- A place in a program.
SOURCE reference/ocaml/PROGRAM-INPUT.md: "A *site* is an occurrence of an expression in a definition, named `<definition>.<occurrence>`." -/
structure Site where
  definition : String
  occurrence : String
deriving DecidableEq, Repr

/-- The three operations written with `prim`.
SOURCE compiler/m2/editions/E3/EDITION.md: "["prim",op,[left,right]] for add, sub and compare" -/
inductive PrimOp where
  | add | sub | compare
deriving DecidableEq, Repr

/-- The written forms.
SOURCE compiler/m2/editions/E3/EDITION.md: "Use ["local",binder], ["literal",label], ["let",init,body], ["call",definition,[args…]], ["tuple",[fields…]], ["case",name,j,payload], ["case_of",subject,name,[[j,body]…],elseOrNull], ["prim",op,[left,right]] for add, sub and compare, ["length",t], ["get",t,i]."

A local is the position of its binder in the environment: the binder of the innermost let or branch
first, then outward, then the parameters or rule variables in written order (CHOICE 2). A
definition is its position in the program. A child that both positions of one `prim` name is written
here twice, with the same sites (CHOICE 3). -/
inductive Expr where
  | loc (s : Site) (i : Nat)
  | lit (s : Site) (v : Value)
  | letIn (s : Site) (init body : Expr)
  | call (s : Site) (f : Nat) (args : List Expr)
  | tup (s : Site) (fields : List Expr)
  | cas (s : Site) (c : Choice) (j : Nat) (payload : Expr)
  | caseOf (s : Site) (subject : Expr) (c : Choice) (arms : List (Nat × Expr)) (els : Option Expr)
  | prim (s : Site) (op : PrimOp) (left right : Expr)
  | len (s : Site) (t : Expr)
  | get (s : Site) (t i : Expr)
deriving Repr

/-- Patterns.
SOURCE compiler/m2/editions/E3/EDITION.md: "Patterns ["var",x] and ["con",name,j,children] permit zero or one child for a constructor." -/
inductive Pattern where
  | var
  | con0 (c : Choice) (j : Nat)
  | con1 (c : Choice) (j : Nat) (p : Pattern)
deriving Repr

/-- SOURCE reference/ocaml/PROGRAM-INPUT.md: "a *rule* is a list of patterns, one per parameter, with a body site" -/
structure Rule where
  patterns : List Pattern
  body : Expr
deriving Repr

/-- SOURCE compiler/m2/editions/E3/EDITION.md: "Definitions give parameters, sites and either root or ordered rules with patterns and body." -/
inductive Body where
  | plain (root : Expr)
  | ruled (rules : List Rule)
deriving Repr

/-- One definition. -/
structure Def where
  name : String
  arity : Nat
  body : Body
deriving Repr

/-- One program: its declared choices, its definitions, and which of them is the entry. -/
structure Program where
  declared : List Choice
  defs : List Def
  entry : Nat
deriving Repr

end LoomE3
