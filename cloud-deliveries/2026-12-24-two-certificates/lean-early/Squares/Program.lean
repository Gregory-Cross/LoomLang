import Shelf4.Meaning
/-
The program of `examples/24-never-negative`, as the audit compares it with that file. Definitions are numbered by place, and a variable by
its distance to the innermost binder. A term is ⟨a, b, exponents⟩, for a − b times the monomial. Variable i gets the value 2^(s·tⁱ).

 0 place    n·tʲ and the first j exponents as digits in base t; ⟨⟩ if one of them isn't below b
 1 poly     A, B and C, and to each what the first i terms of p give: the parts a, the parts b, and all coefficients
 2 squares  the same for the first i weights and squares, and at the end the comparison
 3 main     the entry: ⟨h, s, P, W⟩
-/
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
namespace LoomE4.Squares
def body_place : Expr := (.caseOf ⟨"place", "s0"⟩ (.prim ⟨"place", "s1"⟩ .compare (.loc ⟨"place", "s2"⟩ 1) (.lit ⟨"place", "s3"⟩ (.nat 0)))
  ⟨"order", 3⟩ [(1, (.loc ⟨"place", "s4"⟩ 5))] (some (.letIn ⟨"place", "s5"⟩ (.prim ⟨"place", "s6"⟩ .sub (.loc ⟨"place", "s7"⟩ 1) (.lit
  ⟨"place", "s8"⟩ (.nat 1))) (.letIn ⟨"place", "s9"⟩ (.get ⟨"place", "s10"⟩ (.loc ⟨"place", "s11"⟩ 1) (.loc ⟨"place", "s12"⟩ 0)) (.caseOf
  ⟨"place", "s13"⟩ (.prim ⟨"place", "s14"⟩ .compare (.loc ⟨"place", "s15"⟩ 0) (.loc ⟨"place", "s16"⟩ 4)) ⟨"order", 3⟩ [(0, (.call ⟨"place",
  "s17"⟩ 0 [(.loc ⟨"place", "s18"⟩ 3), (.loc ⟨"place", "s19"⟩ 2), (.loc ⟨"place", "s20"⟩ 5), (.loc ⟨"place", "s21"⟩ 6), (.prim ⟨"place",
  "s22"⟩ .add (.prim ⟨"place", "s23"⟩ .mul (.loc ⟨"place", "s24"⟩ 7) (.loc ⟨"place", "s25"⟩ 6)) (.loc ⟨"place", "s26"⟩ 1))]))] (some (.lit
  ⟨"place", "s27"⟩ (.tuple []))))))))
def def_place : Def := ⟨"place", 5, .plain body_place⟩
def body_poly : Expr := (.caseOf ⟨"poly", "s0"⟩ (.prim ⟨"poly", "s1"⟩ .compare (.loc ⟨"poly", "s2"⟩ 1) (.lit ⟨"poly", "s3"⟩ (.nat 0)))
  ⟨"order", 3⟩ [(1, (.tup ⟨"poly", "s4"⟩ [(.loc ⟨"poly", "s5"⟩ 6), (.loc ⟨"poly", "s6"⟩ 7), (.loc ⟨"poly", "s7"⟩ 8)]))] (some (.letIn
  ⟨"poly", "s8"⟩ (.prim ⟨"poly", "s9"⟩ .sub (.loc ⟨"poly", "s10"⟩ 1) (.lit ⟨"poly", "s11"⟩ (.nat 1))) (.letIn ⟨"poly", "s12"⟩ (.get ⟨"poly",
  "s13"⟩ (.loc ⟨"poly", "s14"⟩ 1) (.loc ⟨"poly", "s15"⟩ 0)) (.caseOf ⟨"poly", "s16"⟩ (.prim ⟨"poly", "s17"⟩ .compare (.len ⟨"poly", "s18"⟩
  (.loc ⟨"poly", "s19"⟩ 0)) (.lit ⟨"poly", "s20"⟩ (.nat 3))) ⟨"order", 3⟩ [(1, (.letIn ⟨"poly", "s21"⟩ (.get ⟨"poly", "s22"⟩ (.loc ⟨"poly",
  "s23"⟩ 1) (.lit ⟨"poly", "s24"⟩ (.nat 0))) (.letIn ⟨"poly", "s25"⟩ (.get ⟨"poly", "s26"⟩ (.loc ⟨"poly", "s27"⟩ 2) (.lit ⟨"poly", "s28"⟩
  (.nat 1))) (.letIn ⟨"poly", "s29"⟩ (.prim ⟨"poly", "s30"⟩ .mul (.loc ⟨"poly", "s31"⟩ 9) (.call ⟨"poly", "s32"⟩ 0 [(.get ⟨"poly", "s33"⟩
  (.loc ⟨"poly", "s34"⟩ 3) (.lit ⟨"poly", "s35"⟩ (.nat 2))), (.len ⟨"poly", "s36"⟩ (.get ⟨"poly", "s37"⟩ (.loc ⟨"poly", "s38"⟩ 3) (.lit
  ⟨"poly", "s39"⟩ (.nat 2)))), (.loc ⟨"poly", "s40"⟩ 7), (.loc ⟨"poly", "s41"⟩ 8), (.lit ⟨"poly", "s42"⟩ (.nat 0))])) (.call ⟨"poly", "s43"⟩
  1 [(.loc ⟨"poly", "s44"⟩ 6), (.loc ⟨"poly", "s45"⟩ 5), (.loc ⟨"poly", "s46"⟩ 8), (.loc ⟨"poly", "s47"⟩ 9), (.loc ⟨"poly", "s48"⟩ 10),
  (.prim ⟨"poly", "s49"⟩ .add (.loc ⟨"poly", "s50"⟩ 11) (.prim ⟨"poly", "s51"⟩ .shl (.loc ⟨"poly", "s52"⟩ 2) (.loc ⟨"poly", "s53"⟩ 0))),
  (.prim ⟨"poly", "s54"⟩ .add (.loc ⟨"poly", "s55"⟩ 12) (.prim ⟨"poly", "s56"⟩ .shl (.loc ⟨"poly", "s57"⟩ 1) (.loc ⟨"poly", "s58"⟩ 0))),
  (.prim ⟨"poly", "s59"⟩ .add (.loc ⟨"poly", "s60"⟩ 13) (.prim ⟨"poly", "s61"⟩ .add (.loc ⟨"poly", "s62"⟩ 2) (.loc ⟨"poly", "s63"⟩
  1)))])))))] (some (.lit ⟨"poly", "s64"⟩ (.tuple []))))))))
def def_poly : Def := ⟨"poly", 8, .plain body_poly⟩
def body_squares : Expr := (.caseOf ⟨"squares", "s0"⟩ (.prim ⟨"squares", "s1"⟩ .compare (.loc ⟨"squares", "s2"⟩ 1) (.lit ⟨"squares", "s3"⟩
  (.nat 0))) ⟨"order", 3⟩ [(1, (.caseOf ⟨"squares", "s4"⟩ (.prim ⟨"squares", "s5"⟩ .compare (.prim ⟨"squares", "s6"⟩ .shr (.loc ⟨"squares",
  "s7"⟩ 8) (.loc ⟨"squares", "s8"⟩ 5)) (.lit ⟨"squares", "s9"⟩ (.nat 0))) ⟨"order", 3⟩ [(1, (.caseOf ⟨"squares", "s10"⟩ (.prim ⟨"squares",
  "s11"⟩ .compare (.loc ⟨"squares", "s12"⟩ 7) (.loc ⟨"squares", "s13"⟩ 8)) ⟨"order", 3⟩ [(1, (.lit ⟨"squares", "s14"⟩ (.nat 1)))] (some
  (.lit ⟨"squares", "s15"⟩ (.nat 0)))))] (some (.lit ⟨"squares", "s16"⟩ (.nat 3)))))] (some (.letIn ⟨"squares", "s17"⟩ (.prim ⟨"squares",
  "s18"⟩ .sub (.loc ⟨"squares", "s19"⟩ 1) (.lit ⟨"squares", "s20"⟩ (.nat 1))) (.letIn ⟨"squares", "s21"⟩ (.get ⟨"squares", "s22"⟩ (.loc
  ⟨"squares", "s23"⟩ 1) (.loc ⟨"squares", "s24"⟩ 0)) (.caseOf ⟨"squares", "s25"⟩ (.prim ⟨"squares", "s26"⟩ .compare (.len ⟨"squares", "s27"⟩
  (.loc ⟨"squares", "s28"⟩ 0)) (.lit ⟨"squares", "s29"⟩ (.nat 3))) ⟨"order", 3⟩ [(1, (.caseOf ⟨"squares", "s30"⟩ (.prim ⟨"squares", "s31"⟩
  .compare (.get ⟨"squares", "s32"⟩ (.loc ⟨"squares", "s33"⟩ 1) (.lit ⟨"squares", "s34"⟩ (.nat 1))) (.lit ⟨"squares", "s35"⟩ (.nat 0)))
  ⟨"order", 3⟩ [(1, (.letIn ⟨"squares", "s36"⟩ (.get ⟨"squares", "s37"⟩ (.loc ⟨"squares", "s38"⟩ 2) (.lit ⟨"squares", "s39"⟩ (.nat 0)))
  (.letIn ⟨"squares", "s40"⟩ (.call ⟨"squares", "s41"⟩ 1 [(.get ⟨"squares", "s42"⟩ (.loc ⟨"squares", "s43"⟩ 3) (.lit ⟨"squares", "s44"⟩
  (.nat 2))), (.len ⟨"squares", "s45"⟩ (.get ⟨"squares", "s46"⟩ (.loc ⟨"squares", "s47"⟩ 3) (.lit ⟨"squares", "s48"⟩ (.nat 2)))), (.loc
  ⟨"squares", "s49"⟩ 7), (.loc ⟨"squares", "s50"⟩ 8), (.loc ⟨"squares", "s51"⟩ 9), (.lit ⟨"squares", "s52"⟩ (.nat 0)), (.lit ⟨"squares",
  "s53"⟩ (.nat 0)), (.lit ⟨"squares", "s54"⟩ (.nat 0))]) (.letIn ⟨"squares", "s55"⟩ (.get ⟨"squares", "s56"⟩ (.loc ⟨"squares", "s57"⟩ 0)
  (.lit ⟨"squares", "s58"⟩ (.nat 0))) (.letIn ⟨"squares", "s59"⟩ (.get ⟨"squares", "s60"⟩ (.loc ⟨"squares", "s61"⟩ 1) (.lit ⟨"squares",
  "s62"⟩ (.nat 1))) (.letIn ⟨"squares", "s63"⟩ (.get ⟨"squares", "s64"⟩ (.loc ⟨"squares", "s65"⟩ 2) (.lit ⟨"squares", "s66"⟩ (.nat 2)))
  (.letIn ⟨"squares", "s67"⟩ (.prim ⟨"squares", "s68"⟩ .mul (.loc ⟨"squares", "s69"⟩ 2) (.loc ⟨"squares", "s70"⟩ 1)) (.call ⟨"squares",
  "s71"⟩ 2 [(.loc ⟨"squares", "s72"⟩ 10), (.loc ⟨"squares", "s73"⟩ 9), (.loc ⟨"squares", "s74"⟩ 12), (.loc ⟨"squares", "s75"⟩ 13), (.loc
  ⟨"squares", "s76"⟩ 14), (.prim ⟨"squares", "s77"⟩ .add (.loc ⟨"squares", "s78"⟩ 15) (.prim ⟨"squares", "s79"⟩ .mul (.loc ⟨"squares",
  "s80"⟩ 5) (.prim ⟨"squares", "s81"⟩ .add (.loc ⟨"squares", "s82"⟩ 0) (.loc ⟨"squares", "s83"⟩ 0)))), (.prim ⟨"squares", "s84"⟩ .add (.loc
  ⟨"squares", "s85"⟩ 16) (.prim ⟨"squares", "s86"⟩ .mul (.loc ⟨"squares", "s87"⟩ 5) (.prim ⟨"squares", "s88"⟩ .add (.prim ⟨"squares", "s89"⟩
  .mul (.loc ⟨"squares", "s90"⟩ 3) (.loc ⟨"squares", "s91"⟩ 3)) (.prim ⟨"squares", "s92"⟩ .mul (.loc ⟨"squares", "s93"⟩ 2) (.loc ⟨"squares",
  "s94"⟩ 2))))), (.prim ⟨"squares", "s95"⟩ .add (.loc ⟨"squares", "s96"⟩ 17) (.prim ⟨"squares", "s97"⟩ .mul (.loc ⟨"squares", "s98"⟩ 5)
  (.prim ⟨"squares", "s99"⟩ .mul (.loc ⟨"squares", "s100"⟩ 1) (.loc ⟨"squares", "s101"⟩ 1))))]))))))))] (some (.lit ⟨"squares", "s102"⟩
  (.nat 2)))))] (some (.lit ⟨"squares", "s103"⟩ (.nat 4))))))))
def def_squares : Def := ⟨"squares", 8, .plain body_squares⟩
def body_main : Expr := (.caseOf ⟨"main", "s0"⟩ (.prim ⟨"main", "s1"⟩ .compare (.len ⟨"main", "s2"⟩ (.loc ⟨"main", "s3"⟩ 0)) (.lit ⟨"main",
  "s4"⟩ (.nat 4))) ⟨"order", 3⟩ [(1, (.letIn ⟨"main", "s5"⟩ (.get ⟨"main", "s6"⟩ (.loc ⟨"main", "s7"⟩ 1) (.lit ⟨"main", "s8"⟩ (.nat 0)))
  (.letIn ⟨"main", "s9"⟩ (.get ⟨"main", "s10"⟩ (.loc ⟨"main", "s11"⟩ 2) (.lit ⟨"main", "s12"⟩ (.nat 1))) (.caseOf ⟨"main", "s13"⟩ (.prim
  ⟨"main", "s14"⟩ .compare (.lit ⟨"main", "s15"⟩ (.nat 0)) (.loc ⟨"main", "s16"⟩ 1)) ⟨"order", 3⟩ [(0, (.letIn ⟨"main", "s17"⟩ (.prim
  ⟨"main", "s18"⟩ .sub (.prim ⟨"main", "s19"⟩ .add (.loc ⟨"main", "s20"⟩ 2) (.loc ⟨"main", "s21"⟩ 2)) (.lit ⟨"main", "s22"⟩ (.nat 1)))
  (.letIn ⟨"main", "s23"⟩ (.call ⟨"main", "s24"⟩ 1 [(.get ⟨"main", "s25"⟩ (.loc ⟨"main", "s26"⟩ 5) (.lit ⟨"main", "s27"⟩ (.nat 2))), (.len
  ⟨"main", "s28"⟩ (.get ⟨"main", "s29"⟩ (.loc ⟨"main", "s30"⟩ 5) (.lit ⟨"main", "s31"⟩ (.nat 2)))), (.loc ⟨"main", "s32"⟩ 0), (.loc ⟨"main",
  "s33"⟩ 0), (.loc ⟨"main", "s34"⟩ 2), (.lit ⟨"main", "s35"⟩ (.nat 0)), (.lit ⟨"main", "s36"⟩ (.nat 0)), (.lit ⟨"main", "s37"⟩ (.nat 0))])
  (.call ⟨"main", "s38"⟩ 2 [(.get ⟨"main", "s39"⟩ (.loc ⟨"main", "s40"⟩ 6) (.lit ⟨"main", "s41"⟩ (.nat 3))), (.len ⟨"main", "s42"⟩ (.get
  ⟨"main", "s43"⟩ (.loc ⟨"main", "s44"⟩ 6) (.lit ⟨"main", "s45"⟩ (.nat 3)))), (.loc ⟨"main", "s46"⟩ 4), (.loc ⟨"main", "s47"⟩ 1), (.loc
  ⟨"main", "s48"⟩ 3), (.get ⟨"main", "s49"⟩ (.loc ⟨"main", "s50"⟩ 0) (.lit ⟨"main", "s51"⟩ (.nat 0))), (.get ⟨"main", "s52"⟩ (.loc ⟨"main",
  "s53"⟩ 0) (.lit ⟨"main", "s54"⟩ (.nat 1))), (.get ⟨"main", "s55"⟩ (.loc ⟨"main", "s56"⟩ 0) (.lit ⟨"main", "s57"⟩ (.nat 2)))]))))] (some
  (.lit ⟨"main", "s58"⟩ (.nat 3)))))))] (some (.lit ⟨"main", "s59"⟩ (.nat 4))))
def def_main : Def := ⟨"main", 1, .plain body_main⟩
def program : Program := ⟨[], [def_place, def_poly, def_squares, def_main], 3⟩
theorem val_place (vs : List Value) : program.value 0 vs = ev program.value vs body_place := value_plain (d := def_place) rfl rfl
theorem val_poly (vs : List Value) : program.value 1 vs = ev program.value vs body_poly := value_plain (d := def_poly) rfl rfl
theorem val_squares (vs : List Value) : program.value 2 vs = ev program.value vs body_squares := value_plain (d := def_squares) rfl rfl
theorem val_main (vs : List Value) : program.value 3 vs = ev program.value vs body_main := value_plain (d := def_main) rfl rfl
end LoomE4.Squares
