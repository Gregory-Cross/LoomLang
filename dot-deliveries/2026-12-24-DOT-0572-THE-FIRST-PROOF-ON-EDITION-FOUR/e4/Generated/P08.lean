import Shelf4.Meaning

open LoomE4

set_option maxRecDepth 100000

set_option maxHeartbeats 20000000

namespace Generated

-- 6d756c (UTF-8 hex)

def «body_mul» : Expr :=
  (.prim ⟨"mul", "n0"⟩ .mul (.loc ⟨"mul", "n1"⟩ 0) (.loc ⟨"mul", "n2"⟩ 1))

def «definition_mul» : Def := ⟨"mul", 2, .plain «body_mul»⟩

-- 6d6d756c (UTF-8 hex)

def «body_mmul» : Expr :=
  (.get ⟨"mmul", "n0"⟩ (.prim ⟨"mmul", "n1"⟩ .divmod (.prim ⟨"mmul", "n2"⟩ .mul (.loc ⟨"mmul", "n3"⟩ 0) (.loc ⟨"mmul", "n4"⟩ 1)) (.loc ⟨"mmul", "n5"⟩ 2)) (.lit ⟨"mmul", "n6"⟩ (.nat 1)))

def «definition_mmul» : Def := ⟨"mmul", 3, .plain «body_mmul»⟩

-- 706f77 (UTF-8 hex)

def «body_pow» : Expr :=
  (.call ⟨"pow", "n0"⟩ 8 [(.loc ⟨"pow", "n1"⟩ 0), (.loc ⟨"pow", "n2"⟩ 1), (.loc ⟨"pow", "n3"⟩ 2), (.lit ⟨"pow", "n4"⟩ (.nat 1))])

def «definition_pow» : Def := ⟨"pow", 3, .plain «body_pow»⟩

-- 70726f64 (UTF-8 hex)

def «body_prod» : Expr :=
  (.caseOf ⟨"prod", "s0"⟩ (.caseOf ⟨"prod", "s1"⟩ (.prim ⟨"prod", "s2"⟩ .compare (.loc ⟨"prod", "s3"⟩ 3) (.lit ⟨"prod", "s4"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.lit ⟨"prod", "s5"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"prod", "s6"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"prod", "s7"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.letIn ⟨"prod", "s8"⟩ (.call ⟨"prod", "s9"⟩ 0 [(.loc ⟨"prod", "s10"⟩ 2), (.loc ⟨"prod", "s11"⟩ 3)]) (.caseOf ⟨"prod", "s12"⟩ (.caseOf ⟨"prod", "s13"⟩ (.prim ⟨"prod", "s14"⟩ .compare (.loc ⟨"prod", "s15"⟩ 0) (.loc ⟨"prod", "s16"⟩ 2)) ⟨"order", 3⟩ [(0, (.lit ⟨"prod", "s17"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"prod", "s18"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"prod", "s19"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.call ⟨"prod", "s20"⟩ 3 [(.loc ⟨"prod", "s21"⟩ 3), (.loc ⟨"prod", "s22"⟩ 1), (.loc ⟨"prod", "s23"⟩ 5), (.prim ⟨"prod", "s24"⟩ .sub (.loc ⟨"prod", "s25"⟩ 6) (.lit ⟨"prod", "s26"⟩ (.nat 1)))])), (1, (.lit ⟨"prod", "s27"⟩ (.nat 0)))] none))), (1, (.loc ⟨"prod", "s28"⟩ 2))] none)

def «definition_prod» : Def := ⟨"prod", 4, .plain «body_prod»⟩

-- 726f7773 (UTF-8 hex)

def «body_rows» : Expr :=
  (.caseOf ⟨"rows", "s0"⟩ (.prim ⟨"rows", "s1"⟩ .compare (.loc ⟨"rows", "s2"⟩ 4) (.loc ⟨"rows", "s3"⟩ 7)) ⟨"order", 3⟩ [(0, (.letIn ⟨"rows", "s4"⟩ (.get ⟨"rows", "s5"⟩ (.loc ⟨"rows", "s6"⟩ 4) (.loc ⟨"rows", "s7"⟩ 5)) (.caseOf ⟨"rows", "s8"⟩ (.caseOf ⟨"rows", "s9"⟩ (.prim ⟨"rows", "s10"⟩ .compare (.len ⟨"rows", "s11"⟩ (.loc ⟨"rows", "s12"⟩ 0)) (.lit ⟨"rows", "s13"⟩ (.nat 4))) ⟨"order", 3⟩ [(0, (.lit ⟨"rows", "s14"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"rows", "s15"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"rows", "s16"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"rows", "s17"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"rows", "s18"⟩ (.get ⟨"rows", "s19"⟩ (.loc ⟨"rows", "s20"⟩ 1) (.lit ⟨"rows", "s21"⟩ (.nat 0))) (.letIn ⟨"rows", "s22"⟩ (.get ⟨"rows", "s23"⟩ (.loc ⟨"rows", "s24"⟩ 2) (.lit ⟨"rows", "s25"⟩ (.nat 1))) (.letIn ⟨"rows", "s26"⟩ (.get ⟨"rows", "s27"⟩ (.loc ⟨"rows", "s28"⟩ 3) (.lit ⟨"rows", "s29"⟩ (.nat 2))) (.letIn ⟨"rows", "s30"⟩ (.get ⟨"rows", "s31"⟩ (.loc ⟨"rows", "s32"⟩ 4) (.lit ⟨"rows", "s33"⟩ (.nat 3))) (.caseOf ⟨"rows", "s34"⟩ (.caseOf ⟨"rows", "s35"⟩ (.prim ⟨"rows", "s36"⟩ .compare (.loc ⟨"rows", "s37"⟩ 3) (.lit ⟨"rows", "s38"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.lit ⟨"rows", "s39"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"rows", "s40"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"rows", "s41"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"rows", "s42"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"rows", "s43"⟩ (.caseOf ⟨"rows", "s44"⟩ (.prim ⟨"rows", "s45"⟩ .compare (.loc ⟨"rows", "s46"⟩ 3) (.lit ⟨"rows", "s47"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.lit ⟨"rows", "s48"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"rows", "s49"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"rows", "s50"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"rows", "s51"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"rows", "s52"⟩ (.caseOf ⟨"rows", "s53"⟩ (.prim ⟨"rows", "s54"⟩ .compare (.loc ⟨"rows", "s55"⟩ 3) (.lit ⟨"rows", "s56"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.lit ⟨"rows", "s57"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"rows", "s58"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"rows", "s59"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"rows", "s60"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"rows", "s61"⟩ (.caseOf ⟨"rows", "s62"⟩ (.prim ⟨"rows", "s63"⟩ .compare (.loc ⟨"rows", "s64"⟩ 6) (.loc ⟨"rows", "s65"⟩ 15)) ⟨"order", 3⟩ [(0, (.lit ⟨"rows", "s66"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"rows", "s67"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"rows", "s68"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"rows", "s69"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"rows", "s70"⟩ (.caseOf ⟨"rows", "s71"⟩ (.prim ⟨"rows", "s72"⟩ .compare (.loc ⟨"rows", "s73"⟩ 7) (.loc ⟨"rows", "s74"⟩ 11)) ⟨"order", 3⟩ [(0, (.lit ⟨"rows", "s75"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.lit ⟨"rows", "s76"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"rows", "s77"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"rows", "s78"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"rows", "s79"⟩ (.caseOf ⟨"rows", "s80"⟩ (.prim ⟨"rows", "s81"⟩ .compare (.loc ⟨"rows", "s82"⟩ 7) (.lit ⟨"rows", "s83"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.lit ⟨"rows", "s84"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"rows", "s85"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"rows", "s86"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"rows", "s87"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"rows", "s88"⟩ (.caseOf ⟨"rows", "s89"⟩ (.prim ⟨"rows", "s90"⟩ .compare (.loc ⟨"rows", "s91"⟩ 8) (.loc ⟨"rows", "s92"⟩ 14)) ⟨"order", 3⟩ [(0, (.lit ⟨"rows", "s93"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.lit ⟨"rows", "s94"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"rows", "s95"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"rows", "s96"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"rows", "s97"⟩ (.caseOf ⟨"rows", "s98"⟩ (.prim ⟨"rows", "s99"⟩ .compare (.loc ⟨"rows", "s100"⟩ 8) (.lit ⟨"rows", "s101"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.lit ⟨"rows", "s102"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"rows", "s103"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"rows", "s104"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"rows", "s105"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"rows", "s106"⟩ (.caseOf ⟨"rows", "s107"⟩ (.prim ⟨"rows", "s108"⟩ .compare (.loc ⟨"rows", "s109"⟩ 9) (.loc ⟨"rows", "s110"⟩ 16)) ⟨"order", 3⟩ [(0, (.lit ⟨"rows", "s111"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.lit ⟨"rows", "s112"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"rows", "s113"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"rows", "s114"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"rows", "s115"⟩ (.caseOf ⟨"rows", "s116"⟩ (.prim ⟨"rows", "s117"⟩ .compare (.call ⟨"rows", "s118"⟩ 0 [(.loc ⟨"rows", "s119"⟩ 12), (.loc ⟨"rows", "s120"⟩ 10)]) (.loc ⟨"rows", "s121"⟩ 17)) ⟨"order", 3⟩ [(0, (.lit ⟨"rows", "s122"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"rows", "s123"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"rows", "s124"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"rows", "s125"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"rows", "s126"⟩ (.call ⟨"rows", "s127"⟩ 5 [(.loc ⟨"rows", "s128"⟩ 13), (.loc ⟨"rows", "s129"⟩ 10)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"rows", "s130"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"rows", "s131"⟩ (.caseOf ⟨"rows", "s132"⟩ (.prim ⟨"rows", "s133"⟩ .compare (.call ⟨"rows", "s134"⟩ 2 [(.loc ⟨"rows", "s135"⟩ 20), (.loc ⟨"rows", "s136"⟩ 12), (.loc ⟨"rows", "s137"⟩ 18)]) (.lit ⟨"rows", "s138"⟩ (.nat 1))) ⟨"order", 3⟩ [(0, (.lit ⟨"rows", "s139"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.lit ⟨"rows", "s140"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"rows", "s141"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"rows", "s142"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"rows", "s143"⟩ (.call ⟨"rows", "s144"⟩ 3 [(.loc ⟨"rows", "s145"⟩ 20), (.loc ⟨"rows", "s146"⟩ 25), (.loc ⟨"rows", "s147"⟩ 15), (.loc ⟨"rows", "s148"⟩ 14)]) (.caseOf ⟨"rows", "s149"⟩ (.caseOf ⟨"rows", "s150"⟩ (.prim ⟨"rows", "s151"⟩ .compare (.loc ⟨"rows", "s152"⟩ 0) (.lit ⟨"rows", "s153"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.lit ⟨"rows", "s154"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"rows", "s155"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"rows", "s156"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"rows", "s157"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"rows", "s158"⟩ 4 [(.loc ⟨"rows", "s159"⟩ 21), (.loc ⟨"rows", "s160"⟩ 22), (.loc ⟨"rows", "s161"⟩ 23), (.loc ⟨"rows", "s162"⟩ 24), (.prim ⟨"rows", "s163"⟩ .add (.loc ⟨"rows", "s164"⟩ 25) (.lit ⟨"rows", "s165"⟩ (.nat 1))), (.loc ⟨"rows", "s166"⟩ 17), (.loc ⟨"rows", "s167"⟩ 1), (.loc ⟨"rows", "s168"⟩ 28)]))] none)))] none))] none))] none))] none))] none))] none))] none))] none))] none))] none))] none))] none))))))] none))), (1, (.caseOf ⟨"rows", "s169"⟩ (.prim ⟨"rows", "s170"⟩ .compare (.loc ⟨"rows", "s171"⟩ 7) (.loc ⟨"rows", "s172"⟩ 2)) ⟨"order", 3⟩ [(0, (.lit ⟨"rows", "s173"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"rows", "s174"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"rows", "s175"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)), (2, (.lit ⟨"rows", "s176"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_rows» : Def := ⟨"rows", 8, .plain «body_rows»⟩

-- 7072696d65 (UTF-8 hex)

def «body_prime» : Expr :=
  (.caseOf ⟨"prime", "s0"⟩ (.caseOf ⟨"prime", "s1"⟩ (.prim ⟨"prime", "s2"⟩ .compare (.loc ⟨"prime", "s3"⟩ 0) (.lit ⟨"prime", "s4"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.lit ⟨"prime", "s5"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"prime", "s6"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"prime", "s7"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"prime", "s8"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"prime", "s9"⟩ (.caseOf ⟨"prime", "s10"⟩ (.prim ⟨"prime", "s11"⟩ .compare (.loc ⟨"prime", "s12"⟩ 1) (.lit ⟨"prime", "s13"⟩ (.nat 1))) ⟨"order", 3⟩ [(0, (.lit ⟨"prime", "s14"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"prime", "s15"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"prime", "s16"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"prime", "s17"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"prime", "s18"⟩ (.loc ⟨"prime", "s19"⟩ 3) ⟨"pcert", 2⟩ [(0, (.caseOf ⟨"prime", "s20"⟩ (.caseOf ⟨"prime", "s21"⟩ (.prim ⟨"prime", "s22"⟩ .compare (.loc ⟨"prime", "s23"⟩ 3) (.lit ⟨"prime", "s24"⟩ (.nat 2))) ⟨"order", 3⟩ [(0, (.lit ⟨"prime", "s25"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"prime", "s26"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"prime", "s27"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"prime", "s28"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"prime", "s29"⟩ (.prim ⟨"prime", "s30"⟩ .compare (.len ⟨"prime", "s31"⟩ (.loc ⟨"prime", "s32"⟩ 1)) (.lit ⟨"prime", "s33"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.lit ⟨"prime", "s34"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"prime", "s35"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"prime", "s36"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none))] none)), (1, (.caseOf ⟨"prime", "s37"⟩ (.caseOf ⟨"prime", "s38"⟩ (.prim ⟨"prime", "s39"⟩ .compare (.loc ⟨"prime", "s40"⟩ 3) (.lit ⟨"prime", "s41"⟩ (.nat 2))) ⟨"order", 3⟩ [(0, (.lit ⟨"prime", "s42"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"prime", "s43"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"prime", "s44"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"prime", "s45"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"prime", "s46"⟩ (.caseOf ⟨"prime", "s47"⟩ (.prim ⟨"prime", "s48"⟩ .compare (.len ⟨"prime", "s49"⟩ (.loc ⟨"prime", "s50"⟩ 1)) (.lit ⟨"prime", "s51"⟩ (.nat 2))) ⟨"order", 3⟩ [(0, (.lit ⟨"prime", "s52"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"prime", "s53"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"prime", "s54"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"prime", "s55"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"prime", "s56"⟩ (.get ⟨"prime", "s57"⟩ (.loc ⟨"prime", "s58"⟩ 2) (.lit ⟨"prime", "s59"⟩ (.nat 0))) (.letIn ⟨"prime", "s60"⟩ (.get ⟨"prime", "s61"⟩ (.loc ⟨"prime", "s62"⟩ 3) (.lit ⟨"prime", "s63"⟩ (.nat 1))) (.caseOf ⟨"prime", "s64"⟩ (.caseOf ⟨"prime", "s65"⟩ (.prim ⟨"prime", "s66"⟩ .compare (.loc ⟨"prime", "s67"⟩ 1) (.lit ⟨"prime", "s68"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.lit ⟨"prime", "s69"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"prime", "s70"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"prime", "s71"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"prime", "s72"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"prime", "s73"⟩ (.caseOf ⟨"prime", "s74"⟩ (.prim ⟨"prime", "s75"⟩ .compare (.loc ⟨"prime", "s76"⟩ 2) (.lit ⟨"prime", "s77"⟩ (.nat 1))) ⟨"order", 3⟩ [(0, (.lit ⟨"prime", "s78"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"prime", "s79"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"prime", "s80"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"prime", "s81"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"prime", "s82"⟩ (.caseOf ⟨"prime", "s83"⟩ (.prim ⟨"prime", "s84"⟩ .compare (.loc ⟨"prime", "s85"⟩ 3) (.loc ⟨"prime", "s86"⟩ 9)) ⟨"order", 3⟩ [(0, (.lit ⟨"prime", "s87"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.lit ⟨"prime", "s88"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"prime", "s89"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"prime", "s90"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"prime", "s91"⟩ (.len ⟨"prime", "s92"⟩ (.loc ⟨"prime", "s93"⟩ 3)) (.caseOf ⟨"prime", "s94"⟩ (.caseOf ⟨"prime", "s95"⟩ (.prim ⟨"prime", "s96"⟩ .compare (.loc ⟨"prime", "s97"⟩ 0) (.lit ⟨"prime", "s98"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.lit ⟨"prime", "s99"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"prime", "s100"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"prime", "s101"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"prime", "s102"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"prime", "s103"⟩ (.caseOf ⟨"prime", "s104"⟩ (.prim ⟨"prime", "s105"⟩ .compare (.loc ⟨"prime", "s106"⟩ 1) (.lit ⟨"prime", "s107"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.lit ⟨"prime", "s108"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"prime", "s109"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"prime", "s110"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"prime", "s111"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"prime", "s112"⟩ (.prim ⟨"prime", "s113"⟩ .sub (.loc ⟨"prime", "s114"⟩ 13) (.lit ⟨"prime", "s115"⟩ (.nat 1))) (.caseOf ⟨"prime", "s116"⟩ (.call ⟨"prime", "s117"⟩ 4 [(.loc ⟨"prime", "s118"⟩ 14), (.loc ⟨"prime", "s119"⟩ 0), (.loc ⟨"prime", "s120"⟩ 8), (.loc ⟨"prime", "s121"⟩ 7), (.lit ⟨"prime", "s122"⟩ (.nat 0)), (.lit ⟨"prime", "s123"⟩ (.nat 1)), (.lit ⟨"prime", "s124"⟩ (.nat 1)), (.loc ⟨"prime", "s125"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"prime", "s126"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"prime", "s127"⟩ (.prim ⟨"prime", "s128"⟩ .compare (.call ⟨"prime", "s129"⟩ 2 [(.loc ⟨"prime", "s130"⟩ 9), (.loc ⟨"prime", "s131"⟩ 1), (.loc ⟨"prime", "s132"⟩ 15)]) (.lit ⟨"prime", "s133"⟩ (.nat 1))) ⟨"order", 3⟩ [(0, (.lit ⟨"prime", "s134"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"prime", "s135"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"prime", "s136"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none))] none)))] none))] none)))] none))] none))] none))))] none))] none))] none))] none))] none)

def «definition_prime» : Def := ⟨"prime", 2, .plain «body_prime»⟩

-- 636865636b (UTF-8 hex)

def «body_check» : Expr :=
  (.caseOf ⟨"check", "s0"⟩ (.caseOf ⟨"check", "s1"⟩ (.prim ⟨"check", "s2"⟩ .compare (.len ⟨"check", "s3"⟩ (.loc ⟨"check", "s4"⟩ 0)) (.lit ⟨"check", "s5"⟩ (.nat 2))) ⟨"order", 3⟩ [(0, (.lit ⟨"check", "s6"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"check", "s7"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"check", "s8"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s9"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"check", "s10"⟩ (.get ⟨"check", "s11"⟩ (.loc ⟨"check", "s12"⟩ 1) (.lit ⟨"check", "s13"⟩ (.nat 0))) (.letIn ⟨"check", "s14"⟩ (.get ⟨"check", "s15"⟩ (.loc ⟨"check", "s16"⟩ 2) (.lit ⟨"check", "s17"⟩ (.nat 1))) (.caseOf ⟨"check", "s18"⟩ (.caseOf ⟨"check", "s19"⟩ (.prim ⟨"check", "s20"⟩ .compare (.loc ⟨"check", "s21"⟩ 1) (.lit ⟨"check", "s22"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.lit ⟨"check", "s23"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"check", "s24"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"check", "s25"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s26"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s27"⟩ (.loc ⟨"check", "s28"⟩ 1) ⟨"claim", 3⟩ [(0, (.caseOf ⟨"check", "s29"⟩ (.call ⟨"check", "s30"⟩ 5 [(.loc ⟨"check", "s31"⟩ 3), (.loc ⟨"check", "s32"⟩ 0)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s33"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"check", "s34"⟩ (.case ⟨"prime", 1⟩ 0 (.tuple []))))] none)), (1, (.caseOf ⟨"check", "s35"⟩ (.caseOf ⟨"check", "s36"⟩ (.prim ⟨"check", "s37"⟩ .compare (.loc ⟨"check", "s38"⟩ 3) (.lit ⟨"check", "s39"⟩ (.nat 1))) ⟨"order", 3⟩ [(0, (.lit ⟨"check", "s40"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"check", "s41"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"check", "s42"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s43"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s44"⟩ (.caseOf ⟨"check", "s45"⟩ (.prim ⟨"check", "s46"⟩ .compare (.len ⟨"check", "s47"⟩ (.loc ⟨"check", "s48"⟩ 1)) (.lit ⟨"check", "s49"⟩ (.nat 2))) ⟨"order", 3⟩ [(0, (.lit ⟨"check", "s50"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"check", "s51"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"check", "s52"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s53"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"check", "s54"⟩ (.get ⟨"check", "s55"⟩ (.loc ⟨"check", "s56"⟩ 2) (.lit ⟨"check", "s57"⟩ (.nat 0))) (.letIn ⟨"check", "s58"⟩ (.get ⟨"check", "s59"⟩ (.loc ⟨"check", "s60"⟩ 3) (.lit ⟨"check", "s61"⟩ (.nat 1))) (.caseOf ⟨"check", "s62"⟩ (.caseOf ⟨"check", "s63"⟩ (.prim ⟨"check", "s64"⟩ .compare (.loc ⟨"check", "s65"⟩ 1) (.lit ⟨"check", "s66"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.lit ⟨"check", "s67"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"check", "s68"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"check", "s69"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s70"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s71"⟩ (.caseOf ⟨"check", "s72"⟩ (.prim ⟨"check", "s73"⟩ .compare (.loc ⟨"check", "s74"⟩ 1) (.lit ⟨"check", "s75"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.lit ⟨"check", "s76"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"check", "s77"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"check", "s78"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s79"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s80"⟩ (.caseOf ⟨"check", "s81"⟩ (.prim ⟨"check", "s82"⟩ .compare (.loc ⟨"check", "s83"⟩ 3) (.lit ⟨"check", "s84"⟩ (.nat 1))) ⟨"order", 3⟩ [(0, (.lit ⟨"check", "s85"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"check", "s86"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"check", "s87"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s88"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s89"⟩ (.caseOf ⟨"check", "s90"⟩ (.prim ⟨"check", "s91"⟩ .compare (.loc ⟨"check", "s92"⟩ 3) (.lit ⟨"check", "s93"⟩ (.nat 1))) ⟨"order", 3⟩ [(0, (.lit ⟨"check", "s94"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"check", "s95"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"check", "s96"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s97"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s98"⟩ (.caseOf ⟨"check", "s99"⟩ (.prim ⟨"check", "s100"⟩ .compare (.loc ⟨"check", "s101"⟩ 5) (.loc ⟨"check", "s102"⟩ 11)) ⟨"order", 3⟩ [(0, (.lit ⟨"check", "s103"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.lit ⟨"check", "s104"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"check", "s105"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s106"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s107"⟩ (.caseOf ⟨"check", "s108"⟩ (.prim ⟨"check", "s109"⟩ .compare (.loc ⟨"check", "s110"⟩ 5) (.loc ⟨"check", "s111"⟩ 12)) ⟨"order", 3⟩ [(0, (.lit ⟨"check", "s112"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.lit ⟨"check", "s113"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"check", "s114"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s115"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s116"⟩ (.caseOf ⟨"check", "s117"⟩ (.prim ⟨"check", "s118"⟩ .compare (.call ⟨"check", "s119"⟩ 0 [(.loc ⟨"check", "s120"⟩ 7), (.loc ⟨"check", "s121"⟩ 6)]) (.loc ⟨"check", "s122"⟩ 13)) ⟨"order", 3⟩ [(0, (.lit ⟨"check", "s123"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"check", "s124"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"check", "s125"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s126"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"check", "s127"⟩ (.case ⟨"composite", 1⟩ 0 (.tuple []))))] none))] none))] none))] none))] none))] none))] none))))] none))] none)), (2, (.caseOf ⟨"check", "s128"⟩ (.caseOf ⟨"check", "s129"⟩ (.prim ⟨"check", "s130"⟩ .compare (.len ⟨"check", "s131"⟩ (.loc ⟨"check", "s132"⟩ 0)) (.lit ⟨"check", "s133"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.lit ⟨"check", "s134"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"check", "s135"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"check", "s136"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s137"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"check", "s138"⟩ (.case ⟨"unknown", 1⟩ 0 (.tuple []))))] none))] none))] none))))] none)

def «definition_check» : Def := ⟨"check", 1, .plain «body_check»⟩

-- 706f7765725f64656d6f (UTF-8 hex)

def «body_power_demo» : Expr :=
  (.letIn ⟨"power_demo", "s0"⟩ (.get ⟨"power_demo", "s1"⟩ (.loc ⟨"power_demo", "s2"⟩ 0) (.lit ⟨"power_demo", "s3"⟩ (.nat 0))) (.letIn ⟨"power_demo", "s4"⟩ (.get ⟨"power_demo", "s5"⟩ (.loc ⟨"power_demo", "s6"⟩ 1) (.lit ⟨"power_demo", "s7"⟩ (.nat 1))) (.letIn ⟨"power_demo", "s8"⟩ (.get ⟨"power_demo", "s9"⟩ (.loc ⟨"power_demo", "s10"⟩ 2) (.lit ⟨"power_demo", "s11"⟩ (.nat 2))) (.call ⟨"power_demo", "s12"⟩ 2 [(.loc ⟨"power_demo", "s13"⟩ 2), (.loc ⟨"power_demo", "s14"⟩ 1), (.loc ⟨"power_demo", "s15"⟩ 0)]))))

def «definition_power_demo» : Def := ⟨"power_demo", 1, .plain «body_power_demo»⟩

-- 706f7762696e (UTF-8 hex)

def «body_powbin» : Expr :=
  (.caseOf ⟨"powbin", "n0"⟩ (.prim ⟨"powbin", "n1"⟩ .compare (.loc ⟨"powbin", "n2"⟩ 1) (.lit ⟨"powbin", "n3"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.loc ⟨"powbin", "n4"⟩ 4)), (1, (.loc ⟨"powbin", "n5"⟩ 4)), (2, (.caseOf ⟨"powbin", "n6"⟩ (.prim ⟨"powbin", "n7"⟩ .compare (.loc ⟨"powbin", "n8"⟩ 2) (.lit ⟨"powbin", "n9"⟩ (.nat 1))) ⟨"order", 3⟩ [(0, (.letIn ⟨"powbin", "n10"⟩ (.prim ⟨"powbin", "n11"⟩ .shr (.loc ⟨"powbin", "n12"⟩ 3) (.lit ⟨"powbin", "n13"⟩ (.nat 1))) (.caseOf ⟨"powbin", "n14"⟩ (.prim ⟨"powbin", "n15"⟩ .compare (.prim ⟨"powbin", "n16"⟩ .band (.loc ⟨"powbin", "n17"⟩ 4) (.lit ⟨"powbin", "n18"⟩ (.nat 1))) (.lit ⟨"powbin", "n19"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.call ⟨"powbin", "n20"⟩ 8 [(.call ⟨"powbin", "n21"⟩ 1 [(.loc ⟨"powbin", "n22"⟩ 4), (.loc ⟨"powbin", "n23"⟩ 4), (.loc ⟨"powbin", "n24"⟩ 6)]), (.loc ⟨"powbin", "n25"⟩ 1), (.loc ⟨"powbin", "n26"⟩ 6), (.loc ⟨"powbin", "n27"⟩ 7)])), (1, (.call ⟨"powbin", "n28"⟩ 8 [(.call ⟨"powbin", "n29"⟩ 1 [(.loc ⟨"powbin", "n30"⟩ 4), (.loc ⟨"powbin", "n31"⟩ 4), (.loc ⟨"powbin", "n32"⟩ 6)]), (.loc ⟨"powbin", "n33"⟩ 1), (.loc ⟨"powbin", "n34"⟩ 6), (.loc ⟨"powbin", "n35"⟩ 7)])), (2, (.call ⟨"powbin", "n36"⟩ 8 [(.call ⟨"powbin", "n37"⟩ 1 [(.loc ⟨"powbin", "n38"⟩ 4), (.loc ⟨"powbin", "n39"⟩ 4), (.loc ⟨"powbin", "n40"⟩ 6)]), (.loc ⟨"powbin", "n41"⟩ 1), (.loc ⟨"powbin", "n42"⟩ 6), (.call ⟨"powbin", "n43"⟩ 1 [(.loc ⟨"powbin", "n44"⟩ 7), (.loc ⟨"powbin", "n45"⟩ 4), (.loc ⟨"powbin", "n46"⟩ 6)])]))] none))), (1, (.call ⟨"powbin", "n47"⟩ 1 [(.loc ⟨"powbin", "n48"⟩ 5), (.loc ⟨"powbin", "n49"⟩ 2), (.loc ⟨"powbin", "n50"⟩ 4)])), (2, (.letIn ⟨"powbin", "n51"⟩ (.prim ⟨"powbin", "n52"⟩ .shr (.loc ⟨"powbin", "n53"⟩ 3) (.lit ⟨"powbin", "n54"⟩ (.nat 1))) (.caseOf ⟨"powbin", "n55"⟩ (.prim ⟨"powbin", "n56"⟩ .compare (.prim ⟨"powbin", "n57"⟩ .band (.loc ⟨"powbin", "n58"⟩ 4) (.lit ⟨"powbin", "n59"⟩ (.nat 1))) (.lit ⟨"powbin", "n60"⟩ (.nat 0))) ⟨"order", 3⟩ [(0, (.call ⟨"powbin", "n61"⟩ 8 [(.call ⟨"powbin", "n62"⟩ 1 [(.loc ⟨"powbin", "n63"⟩ 4), (.loc ⟨"powbin", "n64"⟩ 4), (.loc ⟨"powbin", "n65"⟩ 6)]), (.loc ⟨"powbin", "n66"⟩ 1), (.loc ⟨"powbin", "n67"⟩ 6), (.loc ⟨"powbin", "n68"⟩ 7)])), (1, (.call ⟨"powbin", "n69"⟩ 8 [(.call ⟨"powbin", "n70"⟩ 1 [(.loc ⟨"powbin", "n71"⟩ 4), (.loc ⟨"powbin", "n72"⟩ 4), (.loc ⟨"powbin", "n73"⟩ 6)]), (.loc ⟨"powbin", "n74"⟩ 1), (.loc ⟨"powbin", "n75"⟩ 6), (.loc ⟨"powbin", "n76"⟩ 7)])), (2, (.call ⟨"powbin", "n77"⟩ 8 [(.call ⟨"powbin", "n78"⟩ 1 [(.loc ⟨"powbin", "n79"⟩ 4), (.loc ⟨"powbin", "n80"⟩ 4), (.loc ⟨"powbin", "n81"⟩ 6)]), (.loc ⟨"powbin", "n82"⟩ 1), (.loc ⟨"powbin", "n83"⟩ 6), (.call ⟨"powbin", "n84"⟩ 1 [(.loc ⟨"powbin", "n85"⟩ 7), (.loc ⟨"powbin", "n86"⟩ 4), (.loc ⟨"powbin", "n87"⟩ 6)])]))] none)))] none))] none)

def «definition_powbin» : Def := ⟨"powbin", 4, .plain «body_powbin»⟩

def program : Program := ⟨[⟨"pcert", 2⟩, ⟨"claim", 3⟩, ⟨"prime", 1⟩, ⟨"composite", 1⟩, ⟨"unknown", 1⟩], [«definition_mul», «definition_mmul», «definition_pow», «definition_prod», «definition_rows», «definition_prime», «definition_check», «definition_power_demo», «definition_powbin»], 6⟩

theorem «mul_value» (vs : List Value) : program.value 0 vs = (ev program.value vs «body_mul») :=
  value_plain (d := «definition_mul») rfl rfl

#print axioms «mul_value»

theorem «mmul_value» (vs : List Value) : program.value 1 vs = (ev program.value vs «body_mmul») :=
  value_plain (d := «definition_mmul») rfl rfl

#print axioms «mmul_value»

theorem «pow_value» (vs : List Value) : program.value 2 vs = (ev program.value vs «body_pow») :=
  value_plain (d := «definition_pow») rfl rfl

#print axioms «pow_value»

theorem «prod_value» (vs : List Value) : program.value 3 vs = (ev program.value vs «body_prod») :=
  value_plain (d := «definition_prod») rfl rfl

#print axioms «prod_value»

theorem «rows_value» (vs : List Value) : program.value 4 vs = (ev program.value vs «body_rows») :=
  value_plain (d := «definition_rows») rfl rfl

#print axioms «rows_value»

theorem «prime_value» (vs : List Value) : program.value 5 vs = (ev program.value vs «body_prime») :=
  value_plain (d := «definition_prime») rfl rfl

#print axioms «prime_value»

theorem «check_value» (vs : List Value) : program.value 6 vs = (ev program.value vs «body_check») :=
  value_plain (d := «definition_check») rfl rfl

#print axioms «check_value»

theorem «power_demo_value» (vs : List Value) : program.value 7 vs = (ev program.value vs «body_power_demo») :=
  value_plain (d := «definition_power_demo») rfl rfl

#print axioms «power_demo_value»

theorem «powbin_value» (vs : List Value) : program.value 8 vs = (ev program.value vs «body_powbin») :=
  value_plain (d := «definition_powbin») rfl rfl

#print axioms «powbin_value»

end Generated

namespace Dump
def atom (s : String) : String := toString s.utf8ByteSize ++ ":" ++ s
def row (xs : List String) : String := String.join (xs.map atom) ++ "\n"
def c (x : Choice) : List String := [x.name,toString x.count]
partial def value : Value → String
  | .nat n => row ["nat",toString n]
  | .tuple vs => row ["tuple",toString vs.length] ++ String.join (vs.map value)
  | .case ch j v => row (["case"] ++ c ch ++ [toString j]) ++ value v
def at_ (s : Site) := [s.definition,s.occurrence]
def op : PrimOp → String | .add => "add" | .sub => "sub" | .compare => "compare" | .band => "and" | .bor => "or" | .bxor => "xor" | .shl => "shl" | .shr => "shr" | .mul => "mul" | .divmod => "divmod"
partial def walk : Expr → String
  | .loc s i => row (at_ s ++ ["local",toString i])
  | .lit s v => row (at_ s ++ ["literal"]) ++ value v
  | .letIn s x y => row (at_ s ++ ["let"]) ++ walk x ++ walk y
  | .call s f es => row (at_ s ++ ["call",toString f,toString es.length]) ++ String.join (es.map walk)
  | .tup s es => row (at_ s ++ ["tuple",toString es.length]) ++ String.join (es.map walk)
  | .cas s ch j e => row (at_ s ++ ["case"] ++ c ch ++ [toString j]) ++ walk e
  | .caseOf s e ch arms els =>
    row (at_ s ++ ["case_of"] ++ c ch ++ [toString arms.length,if els.isSome then "1" else "0"])
    ++ walk e ++ String.join (arms.map fun (j,b) => row ["arm",toString j] ++ walk b)
    ++ (match els with | some b => walk b | none => "")
  | .prim s o l r => row (at_ s ++ ["prim",op o]) ++ walk l ++ walk r
  | .len s t => row (at_ s ++ ["length"]) ++ walk t
  | .get s t i => row (at_ s ++ ["get"]) ++ walk t ++ walk i
def pattern : Pattern → String
  | .var => row ["var"]
  | .con0 ch j => row (["con0"] ++ c ch ++ [toString j])
  | .con1 ch j p => row (["con1"] ++ c ch ++ [toString j]) ++ pattern p
def rule (r : Rule) : String := row ["rule",toString r.patterns.length] ++ String.join (r.patterns.map pattern) ++ walk r.body
def defn (d : Def) : String := row ["definition",d.name,toString d.arity] ++ match d.body with
  | .plain e => row ["plain"] ++ walk e
  | .ruled rs => row ["ruled",toString rs.length] ++ String.join (rs.map rule)
def program (p : Program) : String :=
  row ["entry",toString p.entry,toString p.declared.length,toString p.defs.length] ++
  String.join (p.declared.map fun x => row ("declared" :: c x)) ++ String.join (p.defs.map defn)
end Dump


def main : IO Unit := IO.print (Dump.program Generated.program)
