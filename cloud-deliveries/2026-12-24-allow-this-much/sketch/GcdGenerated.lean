import Shelf4.Reading

open LoomE4

set_option maxRecDepth 100000

set_option maxHeartbeats 20000000

namespace Gcd

-- main(x)

def «body_main» : Expr :=
  (.call ⟨"main", "go"⟩ 1 [(.get ⟨"main", "fa"⟩ (.loc ⟨"main", "ofa"⟩ 0) (.lit ⟨"main", "ata"⟩ (.nat 0))), (.get ⟨"main", "fb"⟩ (.loc ⟨"main", "ofb"⟩ 0) (.lit ⟨"main", "atb"⟩ (.nat 1))), (.get ⟨"main", "fg"⟩ (.loc ⟨"main", "ofg"⟩ 0) (.lit ⟨"main", "atg"⟩ (.nat 2))), (.get ⟨"main", "fu"⟩ (.loc ⟨"main", "ofu"⟩ 0) (.lit ⟨"main", "atu"⟩ (.nat 3))), (.get ⟨"main", "fv"⟩ (.loc ⟨"main", "ofv"⟩ 0) (.lit ⟨"main", "atv"⟩ (.nat 4))), (.get ⟨"main", "fs"⟩ (.loc ⟨"main", "ofs"⟩ 0) (.lit ⟨"main", "ats"⟩ (.nat 5))), (.get ⟨"main", "ft"⟩ (.loc ⟨"main", "oft"⟩ 0) (.lit ⟨"main", "att"⟩ (.nat 6)))])

def «definition_main» : Def := ⟨"main", 1, .plain «body_main»⟩

-- check(a, b, g, u, v, s, t)

def «body_check» : Expr :=
  (.caseOf ⟨"check", "intoA"⟩ (.prim ⟨"check", "intoACmp"⟩ .compare (.loc ⟨"check", "s14"⟩ 0) (.prim ⟨"check", "gu"⟩ .mul (.loc ⟨"check", "s15"⟩ 2) (.loc ⟨"check", "s16"⟩ 3))) ⟨"order", 3⟩ [(0, (.lit ⟨"check", "s17"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "intoB"⟩ (.prim ⟨"check", "intoBCmp"⟩ .compare (.loc ⟨"check", "s9"⟩ 2) (.prim ⟨"check", "gv"⟩ .mul (.loc ⟨"check", "s10"⟩ 3) (.loc ⟨"check", "s11"⟩ 5))) ⟨"order", 3⟩ [(0, (.lit ⟨"check", "s12"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "largest"⟩ (.prim ⟨"check", "largestCmp"⟩ .compare (.prim ⟨"check", "sa"⟩ .mul (.loc ⟨"check", "s1"⟩ 7) (.loc ⟨"check", "s2"⟩ 2)) (.prim ⟨"check", "right"⟩ .add (.loc ⟨"check", "s3"⟩ 4) (.prim ⟨"check", "tb"⟩ .mul (.loc ⟨"check", "s4"⟩ 8) (.loc ⟨"check", "s5"⟩ 3)))) ⟨"order", 3⟩ [(0, (.lit ⟨"check", "s7"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"check", "s6"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"check", "s8"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)), (2, (.lit ⟨"check", "s13"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)), (2, (.lit ⟨"check", "s18"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_check» : Def := ⟨"check", 7, .plain «body_check»⟩

def program : Program := ⟨[], [«definition_main», «definition_check»], 0⟩

theorem «main_value» (vs : List Value) : program.value 0 vs = (ev program.value vs «body_main») :=
  value_plain (d := «definition_main») rfl rfl

theorem «check_value» (vs : List Value) : program.value 1 vs = (ev program.value vs «body_check») :=
  value_plain (d := «definition_check») rfl rfl

end Gcd
