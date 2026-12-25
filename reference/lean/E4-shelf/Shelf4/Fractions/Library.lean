import Shelf4.Signed.Proved
/-
The nine definitions for fractions of `data/fractions.json`, as the audit compares them with that file. They stand on the ten for
negative numbers. `at_ i` is the place of definition i in the program that uses them, and the ten come first:

 10 gcdNat    11 normalizeFrac   12 fromTwo   13 fracAdd     14 fracSub
 15 fracMul   16 fracDiv         17 fracCmp   18 wholeRest
-/
namespace LoomE4.Fractions

def body_gcdNat (at_ : Nat → Nat) : Expr := (.caseOf ⟨"gcdNat", "s0"⟩ (.prim ⟨"gcdNat", "s1"⟩ .compare (.loc ⟨"gcdNat", "s2"⟩ 1) (.lit ⟨"gcdNat",
  "s3"⟩ (.nat 0))) ⟨"order",3⟩ [(1,(.loc ⟨"gcdNat", "s4"⟩ 1))] (some (.call ⟨"gcdNat", "s5"⟩ (at_ 10) [(.loc ⟨"gcdNat", "s6"⟩ 1),(.get ⟨"gcdNat",
  "s7"⟩ (.prim ⟨"gcdNat", "s8"⟩ .divmod (.loc ⟨"gcdNat", "s9"⟩ 0) (.loc ⟨"gcdNat", "s10"⟩ 1)) (.lit ⟨"gcdNat", "s11"⟩ (.nat 1)))])))
def def_gcdNat (at_ : Nat → Nat) : Def := ⟨"gcdNat", 2, .plain (body_gcdNat at_)⟩

def body_normalizeFrac (at_ : Nat → Nat) : Expr := (.letIn ⟨"normalizeFrac", "s0"⟩ (.call ⟨"normalizeFrac", "s1"⟩ (at_ 10) [(.call ⟨"normalizeFrac",
  "s2"⟩ (at_ 3) [(.loc ⟨"normalizeFrac", "s3"⟩ 0)]),(.loc ⟨"normalizeFrac", "s4"⟩ 1)]) (.tup ⟨"normalizeFrac", "s5"⟩ [(.get ⟨"normalizeFrac", "s6"⟩
  (.call ⟨"normalizeFrac", "s7"⟩ (at_ 9) [(.loc ⟨"normalizeFrac", "s8"⟩ 1),(.loc ⟨"normalizeFrac", "s9"⟩ 0)]) (.lit ⟨"normalizeFrac", "s10"⟩ (.nat
  0))),(.get ⟨"normalizeFrac", "s11"⟩ (.prim ⟨"normalizeFrac", "s12"⟩ .divmod (.loc ⟨"normalizeFrac", "s13"⟩ 2) (.loc ⟨"normalizeFrac", "s14"⟩ 0))
  (.lit ⟨"normalizeFrac", "s15"⟩ (.nat 0)))]))
def def_normalizeFrac (at_ : Nat → Nat) : Def := ⟨"normalizeFrac", 2, .plain (body_normalizeFrac at_)⟩

def body_fromTwo (at_ : Nat → Nat) : Expr := (.letIn ⟨"fromTwo", "s0"⟩ (.call ⟨"fromTwo", "s1"⟩ (at_ 3) [(.loc ⟨"fromTwo", "s2"⟩ 1)]) (.caseOf
  ⟨"fromTwo", "s3"⟩ (.prim ⟨"fromTwo", "s4"⟩ .compare (.loc ⟨"fromTwo", "s5"⟩ 0) (.lit ⟨"fromTwo", "s6"⟩ (.nat 0))) ⟨"order",3⟩ [(1,(.lit ⟨"fromTwo",
  "s7"⟩ (.case ⟨"option",2⟩ 0 (.tuple []))))] (some (.cas ⟨"fromTwo", "s8"⟩ ⟨"option",2⟩ 1 (.call ⟨"fromTwo", "s9"⟩ (at_ 11) [(.caseOf ⟨"fromTwo",
  "s10"⟩ (.loc ⟨"fromTwo", "s11"⟩ 2) ⟨"signed",2⟩ [(0,(.loc ⟨"fromTwo", "s12"⟩ 2)),(1,(.call ⟨"fromTwo", "s13"⟩ (at_ 2) [(.loc ⟨"fromTwo", "s14"⟩
  2)]))] none),(.loc ⟨"fromTwo", "s15"⟩ 0)])))))
def def_fromTwo (at_ : Nat → Nat) : Def := ⟨"fromTwo", 2, .plain (body_fromTwo at_)⟩

def body_fracAdd (at_ : Nat → Nat) : Expr := (.call ⟨"fracAdd", "s0"⟩ (at_ 11) [(.call ⟨"fracAdd", "s1"⟩ (at_ 5) [(.call ⟨"fracAdd", "s2"⟩ (at_ 7)
  [(.get ⟨"fracAdd", "s3"⟩ (.loc ⟨"fracAdd", "s4"⟩ 0) (.lit ⟨"fracAdd", "s5"⟩ (.nat 0))),(.call ⟨"fracAdd", "s6"⟩ (at_ 0) [(.get ⟨"fracAdd", "s7"⟩
  (.loc ⟨"fracAdd", "s8"⟩ 1) (.lit ⟨"fracAdd", "s9"⟩ (.nat 1)))])]),(.call ⟨"fracAdd", "s10"⟩ (at_ 7) [(.get ⟨"fracAdd", "s11"⟩ (.loc ⟨"fracAdd",
  "s12"⟩ 1) (.lit ⟨"fracAdd", "s13"⟩ (.nat 0))),(.call ⟨"fracAdd", "s14"⟩ (at_ 0) [(.get ⟨"fracAdd", "s15"⟩ (.loc ⟨"fracAdd", "s16"⟩ 0) (.lit
  ⟨"fracAdd", "s17"⟩ (.nat 1)))])])]),(.prim ⟨"fracAdd", "s18"⟩ .mul (.get ⟨"fracAdd", "s19"⟩ (.loc ⟨"fracAdd", "s20"⟩ 0) (.lit ⟨"fracAdd", "s21"⟩
  (.nat 1))) (.get ⟨"fracAdd", "s22"⟩ (.loc ⟨"fracAdd", "s23"⟩ 1) (.lit ⟨"fracAdd", "s24"⟩ (.nat 1))))])
def def_fracAdd (at_ : Nat → Nat) : Def := ⟨"fracAdd", 2, .plain (body_fracAdd at_)⟩

def body_fracSub (at_ : Nat → Nat) : Expr := (.call ⟨"fracSub", "s0"⟩ (at_ 13) [(.loc ⟨"fracSub", "s1"⟩ 0),(.tup ⟨"fracSub", "s2"⟩ [(.call ⟨"fracSub",
  "s3"⟩ (at_ 2) [(.get ⟨"fracSub", "s4"⟩ (.loc ⟨"fracSub", "s5"⟩ 1) (.lit ⟨"fracSub", "s6"⟩ (.nat 0)))]),(.get ⟨"fracSub", "s7"⟩ (.loc ⟨"fracSub",
  "s8"⟩ 1) (.lit ⟨"fracSub", "s9"⟩ (.nat 1)))])])
def def_fracSub (at_ : Nat → Nat) : Def := ⟨"fracSub", 2, .plain (body_fracSub at_)⟩

def body_fracMul (at_ : Nat → Nat) : Expr := (.call ⟨"fracMul", "s0"⟩ (at_ 11) [(.call ⟨"fracMul", "s1"⟩ (at_ 7) [(.get ⟨"fracMul", "s2"⟩ (.loc
  ⟨"fracMul", "s3"⟩ 0) (.lit ⟨"fracMul", "s4"⟩ (.nat 0))),(.get ⟨"fracMul", "s5"⟩ (.loc ⟨"fracMul", "s6"⟩ 1) (.lit ⟨"fracMul", "s7"⟩ (.nat
  0)))]),(.prim ⟨"fracMul", "s8"⟩ .mul (.get ⟨"fracMul", "s9"⟩ (.loc ⟨"fracMul", "s10"⟩ 0) (.lit ⟨"fracMul", "s11"⟩ (.nat 1))) (.get ⟨"fracMul",
  "s12"⟩ (.loc ⟨"fracMul", "s13"⟩ 1) (.lit ⟨"fracMul", "s14"⟩ (.nat 1))))])
def def_fracMul (at_ : Nat → Nat) : Def := ⟨"fracMul", 2, .plain (body_fracMul at_)⟩

def body_fracDiv (at_ : Nat → Nat) : Expr := (.call ⟨"fracDiv", "s0"⟩ (at_ 12) [(.call ⟨"fracDiv", "s1"⟩ (at_ 7) [(.get ⟨"fracDiv", "s2"⟩ (.loc
  ⟨"fracDiv", "s3"⟩ 0) (.lit ⟨"fracDiv", "s4"⟩ (.nat 0))),(.call ⟨"fracDiv", "s5"⟩ (at_ 0) [(.get ⟨"fracDiv", "s6"⟩ (.loc ⟨"fracDiv", "s7"⟩ 1) (.lit
  ⟨"fracDiv", "s8"⟩ (.nat 1)))])]),(.call ⟨"fracDiv", "s9"⟩ (at_ 7) [(.get ⟨"fracDiv", "s10"⟩ (.loc ⟨"fracDiv", "s11"⟩ 1) (.lit ⟨"fracDiv", "s12"⟩
  (.nat 0))),(.call ⟨"fracDiv", "s13"⟩ (at_ 0) [(.get ⟨"fracDiv", "s14"⟩ (.loc ⟨"fracDiv", "s15"⟩ 0) (.lit ⟨"fracDiv", "s16"⟩ (.nat 1)))])])])
def def_fracDiv (at_ : Nat → Nat) : Def := ⟨"fracDiv", 2, .plain (body_fracDiv at_)⟩

def body_fracCmp (at_ : Nat → Nat) : Expr := (.call ⟨"fracCmp", "s0"⟩ (at_ 8) [(.call ⟨"fracCmp", "s1"⟩ (at_ 7) [(.get ⟨"fracCmp", "s2"⟩ (.loc
  ⟨"fracCmp", "s3"⟩ 0) (.lit ⟨"fracCmp", "s4"⟩ (.nat 0))),(.call ⟨"fracCmp", "s5"⟩ (at_ 0) [(.get ⟨"fracCmp", "s6"⟩ (.loc ⟨"fracCmp", "s7"⟩ 1) (.lit
  ⟨"fracCmp", "s8"⟩ (.nat 1)))])]),(.call ⟨"fracCmp", "s9"⟩ (at_ 7) [(.get ⟨"fracCmp", "s10"⟩ (.loc ⟨"fracCmp", "s11"⟩ 1) (.lit ⟨"fracCmp", "s12"⟩
  (.nat 0))),(.call ⟨"fracCmp", "s13"⟩ (at_ 0) [(.get ⟨"fracCmp", "s14"⟩ (.loc ⟨"fracCmp", "s15"⟩ 0) (.lit ⟨"fracCmp", "s16"⟩ (.nat 1)))])])])
def def_fracCmp (at_ : Nat → Nat) : Def := ⟨"fracCmp", 2, .plain (body_fracCmp at_)⟩

def body_wholeRest (at_ : Nat → Nat) : Expr := (.letIn ⟨"wholeRest", "s0"⟩ (.call ⟨"wholeRest", "s1"⟩ (at_ 9) [(.get ⟨"wholeRest", "s2"⟩ (.loc
  ⟨"wholeRest", "s3"⟩ 0) (.lit ⟨"wholeRest", "s4"⟩ (.nat 0))),(.get ⟨"wholeRest", "s5"⟩ (.loc ⟨"wholeRest", "s6"⟩ 0) (.lit ⟨"wholeRest", "s7"⟩ (.nat
  1)))]) (.tup ⟨"wholeRest", "s8"⟩ [(.get ⟨"wholeRest", "s9"⟩ (.loc ⟨"wholeRest", "s10"⟩ 0) (.lit ⟨"wholeRest", "s11"⟩ (.nat 0))),(.call ⟨"wholeRest",
  "s12"⟩ (at_ 11) [(.call ⟨"wholeRest", "s13"⟩ (at_ 0) [(.get ⟨"wholeRest", "s14"⟩ (.loc ⟨"wholeRest", "s15"⟩ 0) (.lit ⟨"wholeRest", "s16"⟩ (.nat
  1)))]),(.get ⟨"wholeRest", "s17"⟩ (.loc ⟨"wholeRest", "s18"⟩ 1) (.lit ⟨"wholeRest", "s19"⟩ (.nat 1)))])]))
def def_wholeRest (at_ : Nat → Nat) : Def := ⟨"wholeRest", 1, .plain (body_wholeRest at_)⟩

/-- The nine in the order of the file. -/
def library (at_ : Nat → Nat) : List Def :=
  [def_gcdNat at_, def_normalizeFrac at_, def_fromTwo at_, def_fracAdd at_, def_fracSub at_, def_fracMul at_, def_fracDiv at_, def_fracCmp at_,
  def_wholeRest at_]

end LoomE4.Fractions
