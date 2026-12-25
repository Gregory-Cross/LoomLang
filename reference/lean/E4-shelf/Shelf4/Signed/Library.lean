import Shelf4.Meaning
/-
The ten definitions of `data/signed.json`, as the audit compares them with that file. A call names a definition by its place in the
program, so each body takes `at_`: `at_ i` is the place of the library's definition i in the program that uses it.

 0 fromNat    1 negative   2 negate     3 abs       4 difference
 5 add        6 subtract   7 multiply   8 compare   9 dividePositive
-/
namespace LoomE4.Signed

def body_fromNat : Expr := (.cas ⟨"fromNat", "s0"⟩ ⟨"signed",2⟩ 0 (.loc ⟨"fromNat", "s1"⟩ 0))
def def_fromNat : Def := ⟨"fromNat", 1, .plain body_fromNat⟩

def body_negative : Expr := (.caseOf ⟨"negative", "s0"⟩ (.prim ⟨"negative", "s1"⟩ .compare (.loc ⟨"negative", "s2"⟩ 0) (.lit ⟨"negative", "s3"⟩ (.nat
  0))) ⟨"order",3⟩ [(1,(.cas ⟨"negative", "s4"⟩ ⟨"signed",2⟩ 0 (.lit ⟨"negative", "s5"⟩ (.nat 0))))] (some (.cas ⟨"negative", "s6"⟩ ⟨"signed",2⟩ 1
  (.loc ⟨"negative", "s7"⟩ 0))))
def def_negative : Def := ⟨"negative", 1, .plain body_negative⟩

def body_negate (at_ : Nat → Nat) : Expr := (.caseOf ⟨"negate", "s0"⟩ (.loc ⟨"negate", "s1"⟩ 0) ⟨"signed",2⟩ [(0,(.call ⟨"negate", "s2"⟩ (at_ 1)
  [(.loc ⟨"negate", "s3"⟩ 0)])),(1,(.call ⟨"negate", "s4"⟩ (at_ 0) [(.loc ⟨"negate", "s5"⟩ 0)]))] none)
def def_negate (at_ : Nat → Nat) : Def := ⟨"negate", 1, .plain (body_negate at_)⟩

def body_abs : Expr := (.caseOf ⟨"abs", "s0"⟩ (.loc ⟨"abs", "s1"⟩ 0) ⟨"signed",2⟩ [(0,(.loc ⟨"abs", "s2"⟩ 0)),(1,(.loc ⟨"abs", "s3"⟩ 0))] none)
def def_abs : Def := ⟨"abs", 1, .plain body_abs⟩

def body_difference (at_ : Nat → Nat) : Expr := (.caseOf ⟨"difference", "s0"⟩ (.prim ⟨"difference", "s1"⟩ .compare (.loc ⟨"difference", "s2"⟩ 0) (.loc
  ⟨"difference", "s3"⟩ 1)) ⟨"order",3⟩ [(0,(.call ⟨"difference", "s4"⟩ (at_ 1) [(.prim ⟨"difference", "s5"⟩ .sub (.loc ⟨"difference", "s6"⟩ 2) (.loc
  ⟨"difference", "s7"⟩ 1))]))] (some (.call ⟨"difference", "s8"⟩ (at_ 0) [(.prim ⟨"difference", "s9"⟩ .sub (.loc ⟨"difference", "s10"⟩ 0) (.loc
  ⟨"difference", "s11"⟩ 1))])))
def def_difference (at_ : Nat → Nat) : Def := ⟨"difference", 2, .plain (body_difference at_)⟩

def body_add (at_ : Nat → Nat) : Expr := (.caseOf ⟨"add", "s0"⟩ (.loc ⟨"add", "s1"⟩ 0) ⟨"signed",2⟩ [(0,(.caseOf ⟨"add", "s2"⟩ (.loc ⟨"add", "s3"⟩ 2)
  ⟨"signed",2⟩ [(0,(.call ⟨"add", "s4"⟩ (at_ 0) [(.prim ⟨"add", "s5"⟩ .add (.loc ⟨"add", "s6"⟩ 1) (.loc ⟨"add", "s7"⟩ 0))])),(1,(.call ⟨"add", "s8"⟩
  (at_ 4) [(.loc ⟨"add", "s9"⟩ 1),(.loc ⟨"add", "s10"⟩ 0)]))] none)),(1,(.caseOf ⟨"add", "s11"⟩ (.loc ⟨"add", "s12"⟩ 2) ⟨"signed",2⟩ [(0,(.call
  ⟨"add", "s13"⟩ (at_ 4) [(.loc ⟨"add", "s14"⟩ 0),(.loc ⟨"add", "s15"⟩ 1)])),(1,(.call ⟨"add", "s16"⟩ (at_ 1) [(.prim ⟨"add", "s17"⟩ .add (.loc
  ⟨"add", "s18"⟩ 1) (.loc ⟨"add", "s19"⟩ 0))]))] none))] none)
def def_add (at_ : Nat → Nat) : Def := ⟨"add", 2, .plain (body_add at_)⟩

def body_subtract (at_ : Nat → Nat) : Expr := (.call ⟨"subtract", "s0"⟩ (at_ 5) [(.loc ⟨"subtract", "s1"⟩ 0),(.call ⟨"subtract", "s2"⟩ (at_ 2) [(.loc
  ⟨"subtract", "s3"⟩ 1)])])
def def_subtract (at_ : Nat → Nat) : Def := ⟨"subtract", 2, .plain (body_subtract at_)⟩

def body_multiply (at_ : Nat → Nat) : Expr := (.caseOf ⟨"multiply", "s0"⟩ (.loc ⟨"multiply", "s1"⟩ 0) ⟨"signed",2⟩ [(0,(.caseOf ⟨"multiply", "s2"⟩
  (.loc ⟨"multiply", "s3"⟩ 2) ⟨"signed",2⟩ [(0,(.call ⟨"multiply", "s4"⟩ (at_ 0) [(.prim ⟨"multiply", "s5"⟩ .mul (.loc ⟨"multiply", "s6"⟩ 1) (.loc
  ⟨"multiply", "s7"⟩ 0))])),(1,(.call ⟨"multiply", "s8"⟩ (at_ 1) [(.prim ⟨"multiply", "s9"⟩ .mul (.loc ⟨"multiply", "s10"⟩ 1) (.loc ⟨"multiply",
  "s11"⟩ 0))]))] none)),(1,(.caseOf ⟨"multiply", "s12"⟩ (.loc ⟨"multiply", "s13"⟩ 2) ⟨"signed",2⟩ [(0,(.call ⟨"multiply", "s14"⟩ (at_ 1) [(.prim
  ⟨"multiply", "s15"⟩ .mul (.loc ⟨"multiply", "s16"⟩ 1) (.loc ⟨"multiply", "s17"⟩ 0))])),(1,(.call ⟨"multiply", "s18"⟩ (at_ 0) [(.prim ⟨"multiply",
  "s19"⟩ .mul (.loc ⟨"multiply", "s20"⟩ 1) (.loc ⟨"multiply", "s21"⟩ 0))]))] none))] none)
def def_multiply (at_ : Nat → Nat) : Def := ⟨"multiply", 2, .plain (body_multiply at_)⟩

def body_compare : Expr := (.caseOf ⟨"compare", "s0"⟩ (.loc ⟨"compare", "s1"⟩ 0) ⟨"signed",2⟩ [(0,(.caseOf ⟨"compare", "s2"⟩ (.loc ⟨"compare", "s3"⟩
  2) ⟨"signed",2⟩ [(0,(.prim ⟨"compare", "s4"⟩ .compare (.loc ⟨"compare", "s5"⟩ 1) (.loc ⟨"compare", "s6"⟩ 0))),(1,(.lit ⟨"compare", "s7"⟩ (.case
  ⟨"order",3⟩ 2 (.tuple []))))] none)),(1,(.caseOf ⟨"compare", "s8"⟩ (.loc ⟨"compare", "s9"⟩ 2) ⟨"signed",2⟩ [(0,(.lit ⟨"compare", "s10"⟩ (.case
  ⟨"order",3⟩ 0 (.tuple [])))),(1,(.prim ⟨"compare", "s11"⟩ .compare (.loc ⟨"compare", "s12"⟩ 0) (.loc ⟨"compare", "s13"⟩ 1)))] none))] none)
def def_compare : Def := ⟨"compare", 2, .plain body_compare⟩

def body_dividePositive (at_ : Nat → Nat) : Expr := (.caseOf ⟨"dividePositive", "s0"⟩ (.loc ⟨"dividePositive", "s1"⟩ 0) ⟨"signed",2⟩ [(0,(.letIn
  ⟨"dividePositive", "s2"⟩ (.prim ⟨"dividePositive", "s3"⟩ .divmod (.loc ⟨"dividePositive", "s4"⟩ 0) (.loc ⟨"dividePositive", "s5"⟩ 2)) (.letIn
  ⟨"dividePositive", "s6"⟩ (.get ⟨"dividePositive", "s7"⟩ (.loc ⟨"dividePositive", "s8"⟩ 0) (.lit ⟨"dividePositive", "s9"⟩ (.nat 0))) (.letIn
  ⟨"dividePositive", "s10"⟩ (.get ⟨"dividePositive", "s11"⟩ (.loc ⟨"dividePositive", "s12"⟩ 1) (.lit ⟨"dividePositive", "s13"⟩ (.nat 1))) (.tup
  ⟨"dividePositive", "s14"⟩ [(.call ⟨"dividePositive", "s15"⟩ (at_ 0) [(.loc ⟨"dividePositive", "s16"⟩ 1)]),(.loc ⟨"dividePositive", "s17"⟩
  0)]))))),(1,(.letIn ⟨"dividePositive", "s18"⟩ (.prim ⟨"dividePositive", "s19"⟩ .divmod (.loc ⟨"dividePositive", "s20"⟩ 0) (.loc ⟨"dividePositive",
  "s21"⟩ 2)) (.letIn ⟨"dividePositive", "s22"⟩ (.get ⟨"dividePositive", "s23"⟩ (.loc ⟨"dividePositive", "s24"⟩ 0) (.lit ⟨"dividePositive", "s25"⟩
  (.nat 0))) (.letIn ⟨"dividePositive", "s26"⟩ (.get ⟨"dividePositive", "s27"⟩ (.loc ⟨"dividePositive", "s28"⟩ 1) (.lit ⟨"dividePositive", "s29"⟩
  (.nat 1))) (.caseOf ⟨"dividePositive", "s30"⟩ (.prim ⟨"dividePositive", "s31"⟩ .compare (.loc ⟨"dividePositive", "s32"⟩ 0) (.lit ⟨"dividePositive",
  "s33"⟩ (.nat 0))) ⟨"order",3⟩ [(1,(.tup ⟨"dividePositive", "s34"⟩ [(.call ⟨"dividePositive", "s35"⟩ (at_ 1) [(.loc ⟨"dividePositive", "s36"⟩
  2)]),(.lit ⟨"dividePositive", "s37"⟩ (.nat 0))]))] (some (.tup ⟨"dividePositive", "s38"⟩ [(.call ⟨"dividePositive", "s39"⟩ (at_ 1) [(.prim
  ⟨"dividePositive", "s40"⟩ .add (.loc ⟨"dividePositive", "s41"⟩ 1) (.lit ⟨"dividePositive", "s42"⟩ (.nat 1)))]),(.prim ⟨"dividePositive", "s43"⟩ .sub
  (.loc ⟨"dividePositive", "s44"⟩ 5) (.loc ⟨"dividePositive", "s45"⟩ 0))])))))))] none)
def def_dividePositive (at_ : Nat → Nat) : Def := ⟨"dividePositive", 2, .plain (body_dividePositive at_)⟩

/-- The ten in the order of the file. -/
def library (at_ : Nat → Nat) : List Def :=
  [def_fromNat, def_negative, def_negate at_, def_abs, def_difference at_,
   def_add at_, def_subtract at_, def_multiply at_, def_compare, def_dividePositive at_]

end LoomE4.Signed
