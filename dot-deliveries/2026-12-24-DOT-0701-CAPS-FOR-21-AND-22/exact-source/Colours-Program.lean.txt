import Shelf4.Meaning
/-
The program of `examples/21-colours`, as the audit compares it with that file. Definitions are numbered by place, and a variable
by its distance to the innermost binder. G holds the rows of the graph, C the colours, Q the joined points. A scan goes from the
last place down to 0 and gives 1, or the number of the first fault that it meets:

 0 eqResult  1 if an order is "equal", else 0           7 edges          no j < J is joined to I and has the colour of I
 1 ltResult  1 if an order is "less", else 0            8 colourGraph    edges, for every point
 2 edge      digit J of row I                           9 cliqueMembers  every entry of Q is a number below N
 3 rows      every row is a number below 2^N           10 cliquePairs    every entry before I is smaller, and joined to it
 4 sym       I is joined to j as j to I, for j < J     11 cliqueGraph    cliquePairs, for every place
 5 graph     nobody is joined to himself, and sym      12 main           the entry: the shape, then 3, 5, 6, 8, 9, 11
 6 colours   every colour is a number below K
-/
namespace LoomE4.Colours

def rules_eqResult : List Rule := [⟨[(.con0 ⟨"order", 3⟩ 1)],(.lit ⟨"eqResult", "yes"⟩ (.nat 1))⟩,⟨[.var],(.lit ⟨"eqResult", "no"⟩
  (.nat 0))⟩]
def def_eqResult : Def := ⟨"eqResult",1,.ruled rules_eqResult⟩
def rules_ltResult : List Rule := [⟨[(.con0 ⟨"order", 3⟩ 0)],(.lit ⟨"ltResult", "yes"⟩ (.nat 1))⟩,⟨[.var],(.lit ⟨"ltResult", "no"⟩
  (.nat 0))⟩]
def def_ltResult : Def := ⟨"ltResult",1,.ruled rules_ltResult⟩
def body_edge: Expr := (.prim ⟨"edge", "s0"⟩ .band (.prim ⟨"edge", "s1"⟩ .shr (.get ⟨"edge", "s2"⟩ (.loc ⟨"edge", "s3"⟩ 0) (.loc
  ⟨"edge", "s4"⟩ 1)) (.loc ⟨"edge", "s5"⟩ 2)) (.lit ⟨"edge", "s6"⟩ (.nat 1)))
def def_edge: Def := ⟨"edge",3,.plain body_edge⟩
def body_rows: Expr := (.caseOf ⟨"rows", "s0"⟩ (.prim ⟨"rows", "s1"⟩ .compare (.loc ⟨"rows", "s2"⟩ 2) (.lit ⟨"rows", "s3"⟩ (.nat
  0))) ⟨"order", 3⟩ [(1,(.lit ⟨"rows", "s4"⟩ (.nat 1)))] (some (.letIn ⟨"rows", "s5"⟩ (.prim ⟨"rows", "s6"⟩ .sub (.loc ⟨"rows",
  "s7"⟩ 2) (.lit ⟨"rows", "s8"⟩ (.nat 1))) (.letIn ⟨"rows", "s9"⟩ (.loc ⟨"rows", "s10"⟩ 0) (.letIn ⟨"rows", "s11"⟩ (.caseOf
  ⟨"rows", "s12"⟩ (.prim ⟨"rows", "s13"⟩ .compare (.call ⟨"rows", "s14"⟩ 0 [(.prim ⟨"rows", "s15"⟩ .compare (.get ⟨"rows", "s16"⟩
  (.loc ⟨"rows", "s17"⟩ 2) (.loc ⟨"rows", "s18"⟩ 0)) (.get ⟨"rows", "s19"⟩ (.loc ⟨"rows", "s20"⟩ 2) (.loc ⟨"rows", "s21"⟩ 0)))])
  (.lit ⟨"rows", "s22"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.caseOf ⟨"rows", "s23"⟩ (.prim ⟨"rows", "s24"⟩ .compare (.call ⟨"rows",
  "s25"⟩ 0 [(.prim ⟨"rows", "s26"⟩ .compare (.prim ⟨"rows", "s27"⟩ .shr (.get ⟨"rows", "s28"⟩ (.loc ⟨"rows", "s29"⟩ 3) (.loc
  ⟨"rows", "s30"⟩ 1)) (.loc ⟨"rows", "s31"⟩ 4)) (.lit ⟨"rows", "s32"⟩ (.nat 0)))]) (.lit ⟨"rows", "s33"⟩ (.nat 1))) ⟨"order", 3⟩
  [(1,(.lit ⟨"rows", "s34"⟩ (.nat 1)))] (some (.lit ⟨"rows", "s35"⟩ (.nat 3)))))] (some (.lit ⟨"rows", "s36"⟩ (.nat 2)))) (.caseOf
  ⟨"rows", "s37"⟩ (.prim ⟨"rows", "s38"⟩ .compare (.call ⟨"rows", "s39"⟩ 0 [(.prim ⟨"rows", "s40"⟩ .compare (.loc ⟨"rows", "s41"⟩
  0) (.lit ⟨"rows", "s42"⟩ (.nat 1)))]) (.lit ⟨"rows", "s43"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.call ⟨"rows", "s44"⟩ 3 [(.loc ⟨"rows",
  "s45"⟩ 4), (.loc ⟨"rows", "s46"⟩ 5), (.loc ⟨"rows", "s47"⟩ 2)]))] (some (.loc ⟨"rows", "s48"⟩ 0))))))))
def def_rows: Def := ⟨"rows",3,.plain body_rows⟩
def body_sym: Expr := (.caseOf ⟨"sym", "s0"⟩ (.prim ⟨"sym", "s1"⟩ .compare (.loc ⟨"sym", "s2"⟩ 2) (.lit ⟨"sym", "s3"⟩ (.nat 0)))
  ⟨"order", 3⟩ [(1,(.lit ⟨"sym", "s4"⟩ (.nat 1)))] (some (.letIn ⟨"sym", "s5"⟩ (.prim ⟨"sym", "s6"⟩ .sub (.loc ⟨"sym", "s7"⟩ 2)
  (.lit ⟨"sym", "s8"⟩ (.nat 1))) (.letIn ⟨"sym", "s9"⟩ (.loc ⟨"sym", "s10"⟩ 0) (.caseOf ⟨"sym", "s11"⟩ (.prim ⟨"sym", "s12"⟩
  .compare (.call ⟨"sym", "s13"⟩ 0 [(.prim ⟨"sym", "s14"⟩ .compare (.call ⟨"sym", "s15"⟩ 2 [(.loc ⟨"sym", "s16"⟩ 2), (.loc ⟨"sym",
  "s17"⟩ 3), (.loc ⟨"sym", "s18"⟩ 0)]) (.call ⟨"sym", "s19"⟩ 2 [(.loc ⟨"sym", "s20"⟩ 2), (.loc ⟨"sym", "s21"⟩ 0), (.loc ⟨"sym",
  "s22"⟩ 3)]))]) (.lit ⟨"sym", "s23"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.call ⟨"sym", "s24"⟩ 4 [(.loc ⟨"sym", "s25"⟩ 3), (.loc ⟨"sym",
  "s26"⟩ 4), (.loc ⟨"sym", "s27"⟩ 1)]))] (some (.lit ⟨"sym", "s28"⟩ (.nat 3))))))))
def def_sym: Def := ⟨"sym",3,.plain body_sym⟩
def body_graph: Expr := (.caseOf ⟨"graph", "s0"⟩ (.prim ⟨"graph", "s1"⟩ .compare (.loc ⟨"graph", "s2"⟩ 1) (.lit ⟨"graph", "s3"⟩
  (.nat 0))) ⟨"order", 3⟩ [(1,(.lit ⟨"graph", "s4"⟩ (.nat 1)))] (some (.letIn ⟨"graph", "s5"⟩ (.prim ⟨"graph", "s6"⟩ .sub (.loc
  ⟨"graph", "s7"⟩ 1) (.lit ⟨"graph", "s8"⟩ (.nat 1))) (.letIn ⟨"graph", "s9"⟩ (.loc ⟨"graph", "s10"⟩ 0) (.caseOf ⟨"graph", "s11"⟩
  (.prim ⟨"graph", "s12"⟩ .compare (.call ⟨"graph", "s13"⟩ 0 [(.prim ⟨"graph", "s14"⟩ .compare (.call ⟨"graph", "s15"⟩ 2 [(.loc
  ⟨"graph", "s16"⟩ 2), (.loc ⟨"graph", "s17"⟩ 0), (.loc ⟨"graph", "s18"⟩ 0)]) (.lit ⟨"graph", "s19"⟩ (.nat 0)))]) (.lit ⟨"graph",
  "s20"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.letIn ⟨"graph", "s21"⟩ (.call ⟨"graph", "s22"⟩ 4 [(.loc ⟨"graph", "s23"⟩ 3), (.loc
  ⟨"graph", "s24"⟩ 1), (.loc ⟨"graph", "s25"⟩ 1)]) (.caseOf ⟨"graph", "s26"⟩ (.prim ⟨"graph", "s27"⟩ .compare (.call ⟨"graph",
  "s28"⟩ 0 [(.prim ⟨"graph", "s29"⟩ .compare (.loc ⟨"graph", "s30"⟩ 0) (.lit ⟨"graph", "s31"⟩ (.nat 1)))]) (.lit ⟨"graph", "s32"⟩
  (.nat 1))) ⟨"order", 3⟩ [(1,(.call ⟨"graph", "s33"⟩ 5 [(.loc ⟨"graph", "s34"⟩ 5), (.loc ⟨"graph", "s35"⟩ 3)]))] (some (.loc
  ⟨"graph", "s36"⟩ 0)))))] (some (.lit ⟨"graph", "s37"⟩ (.nat 3))))))))
def def_graph: Def := ⟨"graph",2,.plain body_graph⟩
def body_colours: Expr := (.caseOf ⟨"colours", "s0"⟩ (.prim ⟨"colours", "s1"⟩ .compare (.loc ⟨"colours", "s2"⟩ 2) (.lit
  ⟨"colours", "s3"⟩ (.nat 0))) ⟨"order", 3⟩ [(1,(.lit ⟨"colours", "s4"⟩ (.nat 1)))] (some (.letIn ⟨"colours", "s5"⟩ (.prim
  ⟨"colours", "s6"⟩ .sub (.loc ⟨"colours", "s7"⟩ 2) (.lit ⟨"colours", "s8"⟩ (.nat 1))) (.letIn ⟨"colours", "s9"⟩ (.get ⟨"colours",
  "s10"⟩ (.loc ⟨"colours", "s11"⟩ 1) (.loc ⟨"colours", "s12"⟩ 0)) (.caseOf ⟨"colours", "s13"⟩ (.prim ⟨"colours", "s14"⟩ .compare
  (.call ⟨"colours", "s15"⟩ 0 [(.prim ⟨"colours", "s16"⟩ .compare (.loc ⟨"colours", "s17"⟩ 0) (.loc ⟨"colours", "s18"⟩ 0))]) (.lit
  ⟨"colours", "s19"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.caseOf ⟨"colours", "s20"⟩ (.prim ⟨"colours", "s21"⟩ .compare (.call ⟨"colours",
  "s22"⟩ 1 [(.prim ⟨"colours", "s23"⟩ .compare (.loc ⟨"colours", "s24"⟩ 1) (.loc ⟨"colours", "s25"⟩ 4))]) (.lit ⟨"colours", "s26"⟩
  (.nat 1))) ⟨"order", 3⟩ [(1,(.call ⟨"colours", "s27"⟩ 6 [(.loc ⟨"colours", "s28"⟩ 4), (.loc ⟨"colours", "s29"⟩ 5), (.loc
  ⟨"colours", "s30"⟩ 3)]))] (some (.lit ⟨"colours", "s31"⟩ (.nat 4)))))] (some (.lit ⟨"colours", "s32"⟩ (.nat 2))))))))
def def_colours: Def := ⟨"colours",3,.plain body_colours⟩
def body_edges: Expr := (.caseOf ⟨"edges", "s0"⟩ (.prim ⟨"edges", "s1"⟩ .compare (.loc ⟨"edges", "s2"⟩ 3) (.lit ⟨"edges", "s3"⟩
  (.nat 0))) ⟨"order", 3⟩ [(1,(.lit ⟨"edges", "s4"⟩ (.nat 1)))] (some (.letIn ⟨"edges", "s5"⟩ (.prim ⟨"edges", "s6"⟩ .sub (.loc
  ⟨"edges", "s7"⟩ 3) (.lit ⟨"edges", "s8"⟩ (.nat 1))) (.letIn ⟨"edges", "s9"⟩ (.loc ⟨"edges", "s10"⟩ 0) (.caseOf ⟨"edges", "s11"⟩
  (.prim ⟨"edges", "s12"⟩ .compare (.call ⟨"edges", "s13"⟩ 0 [(.prim ⟨"edges", "s14"⟩ .compare (.call ⟨"edges", "s15"⟩ 2 [(.loc
  ⟨"edges", "s16"⟩ 2), (.loc ⟨"edges", "s17"⟩ 4), (.loc ⟨"edges", "s18"⟩ 0)]) (.lit ⟨"edges", "s19"⟩ (.nat 0)))]) (.lit ⟨"edges",
  "s20"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.call ⟨"edges", "s21"⟩ 7 [(.loc ⟨"edges", "s22"⟩ 3), (.loc ⟨"edges", "s23"⟩ 4), (.loc
  ⟨"edges", "s24"⟩ 5), (.loc ⟨"edges", "s25"⟩ 1)]))] (some (.caseOf ⟨"edges", "s26"⟩ (.prim ⟨"edges", "s27"⟩ .compare (.call
  ⟨"edges", "s28"⟩ 0 [(.prim ⟨"edges", "s29"⟩ .compare (.call ⟨"edges", "s30"⟩ 0 [(.prim ⟨"edges", "s31"⟩ .compare (.get ⟨"edges",
  "s32"⟩ (.loc ⟨"edges", "s33"⟩ 3) (.loc ⟨"edges", "s34"⟩ 4)) (.get ⟨"edges", "s35"⟩ (.loc ⟨"edges", "s36"⟩ 3) (.loc ⟨"edges",
  "s37"⟩ 0)))]) (.lit ⟨"edges", "s38"⟩ (.nat 0)))]) (.lit ⟨"edges", "s39"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.call ⟨"edges", "s40"⟩ 7
  [(.loc ⟨"edges", "s41"⟩ 3), (.loc ⟨"edges", "s42"⟩ 4), (.loc ⟨"edges", "s43"⟩ 5), (.loc ⟨"edges", "s44"⟩ 1)]))] (some (.lit
  ⟨"edges", "s45"⟩ (.nat 4))))))))))
def def_edges: Def := ⟨"edges",4,.plain body_edges⟩
def body_colourGraph: Expr := (.caseOf ⟨"colourGraph", "s0"⟩ (.prim ⟨"colourGraph", "s1"⟩ .compare (.loc ⟨"colourGraph", "s2"⟩ 2)
  (.lit ⟨"colourGraph", "s3"⟩ (.nat 0))) ⟨"order", 3⟩ [(1,(.lit ⟨"colourGraph", "s4"⟩ (.nat 1)))] (some (.letIn ⟨"colourGraph",
  "s5"⟩ (.prim ⟨"colourGraph", "s6"⟩ .sub (.loc ⟨"colourGraph", "s7"⟩ 2) (.lit ⟨"colourGraph", "s8"⟩ (.nat 1))) (.letIn
  ⟨"colourGraph", "s9"⟩ (.loc ⟨"colourGraph", "s10"⟩ 0) (.letIn ⟨"colourGraph", "s11"⟩ (.call ⟨"colourGraph", "s12"⟩ 7 [(.loc
  ⟨"colourGraph", "s13"⟩ 2), (.loc ⟨"colourGraph", "s14"⟩ 3), (.loc ⟨"colourGraph", "s15"⟩ 0), (.loc ⟨"colourGraph", "s16"⟩ 0)])
  (.caseOf ⟨"colourGraph", "s17"⟩ (.prim ⟨"colourGraph", "s18"⟩ .compare (.call ⟨"colourGraph", "s19"⟩ 0 [(.prim ⟨"colourGraph",
  "s20"⟩ .compare (.loc ⟨"colourGraph", "s21"⟩ 0) (.lit ⟨"colourGraph", "s22"⟩ (.nat 1)))]) (.lit ⟨"colourGraph", "s23"⟩ (.nat
  1))) ⟨"order", 3⟩ [(1,(.call ⟨"colourGraph", "s24"⟩ 8 [(.loc ⟨"colourGraph", "s25"⟩ 4), (.loc ⟨"colourGraph", "s26"⟩ 5), (.loc
  ⟨"colourGraph", "s27"⟩ 2)]))] (some (.loc ⟨"colourGraph", "s28"⟩ 0))))))))
def def_colourGraph: Def := ⟨"colourGraph",3,.plain body_colourGraph⟩
def body_cliqueMembers: Expr := (.caseOf ⟨"cliqueMembers", "s0"⟩ (.prim ⟨"cliqueMembers", "s1"⟩ .compare (.loc ⟨"cliqueMembers",
  "s2"⟩ 2) (.lit ⟨"cliqueMembers", "s3"⟩ (.nat 0))) ⟨"order", 3⟩ [(1,(.lit ⟨"cliqueMembers", "s4"⟩ (.nat 1)))] (some (.letIn
  ⟨"cliqueMembers", "s5"⟩ (.prim ⟨"cliqueMembers", "s6"⟩ .sub (.loc ⟨"cliqueMembers", "s7"⟩ 2) (.lit ⟨"cliqueMembers", "s8"⟩ (.nat
  1))) (.letIn ⟨"cliqueMembers", "s9"⟩ (.get ⟨"cliqueMembers", "s10"⟩ (.loc ⟨"cliqueMembers", "s11"⟩ 1) (.loc ⟨"cliqueMembers",
  "s12"⟩ 0)) (.caseOf ⟨"cliqueMembers", "s13"⟩ (.prim ⟨"cliqueMembers", "s14"⟩ .compare (.call ⟨"cliqueMembers", "s15"⟩ 0 [(.prim
  ⟨"cliqueMembers", "s16"⟩ .compare (.loc ⟨"cliqueMembers", "s17"⟩ 0) (.loc ⟨"cliqueMembers", "s18"⟩ 0))]) (.lit ⟨"cliqueMembers",
  "s19"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.caseOf ⟨"cliqueMembers", "s20"⟩ (.prim ⟨"cliqueMembers", "s21"⟩ .compare (.call
  ⟨"cliqueMembers", "s22"⟩ 1 [(.prim ⟨"cliqueMembers", "s23"⟩ .compare (.loc ⟨"cliqueMembers", "s24"⟩ 1) (.loc ⟨"cliqueMembers",
  "s25"⟩ 4))]) (.lit ⟨"cliqueMembers", "s26"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.call ⟨"cliqueMembers", "s27"⟩ 9 [(.loc
  ⟨"cliqueMembers", "s28"⟩ 4), (.loc ⟨"cliqueMembers", "s29"⟩ 5), (.loc ⟨"cliqueMembers", "s30"⟩ 3)]))] (some (.lit
  ⟨"cliqueMembers", "s31"⟩ (.nat 5)))))] (some (.lit ⟨"cliqueMembers", "s32"⟩ (.nat 2))))))))
def def_cliqueMembers: Def := ⟨"cliqueMembers",3,.plain body_cliqueMembers⟩
def body_cliquePairs: Expr := (.caseOf ⟨"cliquePairs", "s0"⟩ (.prim ⟨"cliquePairs", "s1"⟩ .compare (.loc ⟨"cliquePairs", "s2"⟩ 3)
  (.lit ⟨"cliquePairs", "s3"⟩ (.nat 0))) ⟨"order", 3⟩ [(1,(.lit ⟨"cliquePairs", "s4"⟩ (.nat 1)))] (some (.letIn ⟨"cliquePairs",
  "s5"⟩ (.prim ⟨"cliquePairs", "s6"⟩ .sub (.loc ⟨"cliquePairs", "s7"⟩ 3) (.lit ⟨"cliquePairs", "s8"⟩ (.nat 1))) (.letIn
  ⟨"cliquePairs", "s9"⟩ (.loc ⟨"cliquePairs", "s10"⟩ 0) (.letIn ⟨"cliquePairs", "s11"⟩ (.get ⟨"cliquePairs", "s12"⟩ (.loc
  ⟨"cliquePairs", "s13"⟩ 3) (.loc ⟨"cliquePairs", "s14"⟩ 0)) (.letIn ⟨"cliquePairs", "s15"⟩ (.get ⟨"cliquePairs", "s16"⟩ (.loc
  ⟨"cliquePairs", "s17"⟩ 4) (.loc ⟨"cliquePairs", "s18"⟩ 5)) (.caseOf ⟨"cliquePairs", "s19"⟩ (.prim ⟨"cliquePairs", "s20"⟩
  .compare (.call ⟨"cliquePairs", "s21"⟩ 1 [(.prim ⟨"cliquePairs", "s22"⟩ .compare (.loc ⟨"cliquePairs", "s23"⟩ 1) (.loc
  ⟨"cliquePairs", "s24"⟩ 0))]) (.lit ⟨"cliquePairs", "s25"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.caseOf ⟨"cliquePairs", "s26"⟩ (.prim
  ⟨"cliquePairs", "s27"⟩ .compare (.call ⟨"cliquePairs", "s28"⟩ 0 [(.prim ⟨"cliquePairs", "s29"⟩ .compare (.call ⟨"cliquePairs",
  "s30"⟩ 2 [(.loc ⟨"cliquePairs", "s31"⟩ 5), (.loc ⟨"cliquePairs", "s32"⟩ 2), (.loc ⟨"cliquePairs", "s33"⟩ 1)]) (.lit
  ⟨"cliquePairs", "s34"⟩ (.nat 1)))]) (.lit ⟨"cliquePairs", "s35"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.call ⟨"cliquePairs", "s36"⟩ 10
  [(.loc ⟨"cliquePairs", "s37"⟩ 6), (.loc ⟨"cliquePairs", "s38"⟩ 7), (.loc ⟨"cliquePairs", "s39"⟩ 8), (.loc ⟨"cliquePairs", "s40"⟩
  4)]))] (some (.lit ⟨"cliquePairs", "s41"⟩ (.nat 5)))))] (some (.lit ⟨"cliquePairs", "s42"⟩ (.nat 5))))))))))
def def_cliquePairs: Def := ⟨"cliquePairs",4,.plain body_cliquePairs⟩
def body_cliqueGraph: Expr := (.caseOf ⟨"cliqueGraph", "s0"⟩ (.prim ⟨"cliqueGraph", "s1"⟩ .compare (.loc ⟨"cliqueGraph", "s2"⟩ 2)
  (.lit ⟨"cliqueGraph", "s3"⟩ (.nat 0))) ⟨"order", 3⟩ [(1,(.lit ⟨"cliqueGraph", "s4"⟩ (.nat 1)))] (some (.letIn ⟨"cliqueGraph",
  "s5"⟩ (.prim ⟨"cliqueGraph", "s6"⟩ .sub (.loc ⟨"cliqueGraph", "s7"⟩ 2) (.lit ⟨"cliqueGraph", "s8"⟩ (.nat 1))) (.letIn
  ⟨"cliqueGraph", "s9"⟩ (.loc ⟨"cliqueGraph", "s10"⟩ 0) (.letIn ⟨"cliqueGraph", "s11"⟩ (.call ⟨"cliqueGraph", "s12"⟩ 10 [(.loc
  ⟨"cliqueGraph", "s13"⟩ 2), (.loc ⟨"cliqueGraph", "s14"⟩ 3), (.loc ⟨"cliqueGraph", "s15"⟩ 0), (.loc ⟨"cliqueGraph", "s16"⟩ 0)])
  (.caseOf ⟨"cliqueGraph", "s17"⟩ (.prim ⟨"cliqueGraph", "s18"⟩ .compare (.call ⟨"cliqueGraph", "s19"⟩ 0 [(.prim ⟨"cliqueGraph",
  "s20"⟩ .compare (.loc ⟨"cliqueGraph", "s21"⟩ 0) (.lit ⟨"cliqueGraph", "s22"⟩ (.nat 1)))]) (.lit ⟨"cliqueGraph", "s23"⟩ (.nat
  1))) ⟨"order", 3⟩ [(1,(.call ⟨"cliqueGraph", "s24"⟩ 11 [(.loc ⟨"cliqueGraph", "s25"⟩ 4), (.loc ⟨"cliqueGraph", "s26"⟩ 5), (.loc
  ⟨"cliqueGraph", "s27"⟩ 2)]))] (some (.loc ⟨"cliqueGraph", "s28"⟩ 0))))))))
def def_cliqueGraph: Def := ⟨"cliqueGraph",3,.plain body_cliqueGraph⟩
def body_main: Expr := (.caseOf ⟨"main", "s0"⟩ (.prim ⟨"main", "s1"⟩ .compare (.call ⟨"main", "s2"⟩ 0 [(.prim ⟨"main", "s3"⟩
  .compare (.len ⟨"main", "s4"⟩ (.loc ⟨"main", "s5"⟩ 0)) (.lit ⟨"main", "s6"⟩ (.nat 5)))]) (.lit ⟨"main", "s7"⟩ (.nat 1)))
  ⟨"order", 3⟩ [(1,(.letIn ⟨"main", "s8"⟩ (.get ⟨"main", "s9"⟩ (.loc ⟨"main", "s10"⟩ 1) (.lit ⟨"main", "s11"⟩ (.nat 0))) (.letIn
  ⟨"main", "s12"⟩ (.get ⟨"main", "s13"⟩ (.loc ⟨"main", "s14"⟩ 2) (.lit ⟨"main", "s15"⟩ (.nat 1))) (.letIn ⟨"main", "s16"⟩ (.get
  ⟨"main", "s17"⟩ (.loc ⟨"main", "s18"⟩ 3) (.lit ⟨"main", "s19"⟩ (.nat 2))) (.letIn ⟨"main", "s20"⟩ (.get ⟨"main", "s21"⟩ (.loc
  ⟨"main", "s22"⟩ 4) (.lit ⟨"main", "s23"⟩ (.nat 3))) (.letIn ⟨"main", "s24"⟩ (.get ⟨"main", "s25"⟩ (.loc ⟨"main", "s26"⟩ 5) (.lit
  ⟨"main", "s27"⟩ (.nat 4))) (.caseOf ⟨"main", "s28"⟩ (.prim ⟨"main", "s29"⟩ .compare (.call ⟨"main", "s30"⟩ 0 [(.prim ⟨"main",
  "s31"⟩ .compare (.loc ⟨"main", "s32"⟩ 4) (.loc ⟨"main", "s33"⟩ 4))]) (.lit ⟨"main", "s34"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.caseOf
  ⟨"main", "s35"⟩ (.prim ⟨"main", "s36"⟩ .compare (.call ⟨"main", "s37"⟩ 0 [(.prim ⟨"main", "s38"⟩ .compare (.loc ⟨"main", "s39"⟩
  4) (.loc ⟨"main", "s40"⟩ 4))]) (.lit ⟨"main", "s41"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.caseOf ⟨"main", "s42"⟩ (.prim ⟨"main", "s43"⟩
  .compare (.call ⟨"main", "s44"⟩ 0 [(.prim ⟨"main", "s45"⟩ .compare (.len ⟨"main", "s46"⟩ (.loc ⟨"main", "s47"⟩ 4)) (.loc
  ⟨"main", "s48"⟩ 6))]) (.lit ⟨"main", "s49"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.caseOf ⟨"main", "s50"⟩ (.prim ⟨"main", "s51"⟩ .compare
  (.call ⟨"main", "s52"⟩ 0 [(.prim ⟨"main", "s53"⟩ .compare (.len ⟨"main", "s54"⟩ (.loc ⟨"main", "s55"⟩ 4)) (.loc ⟨"main", "s56"⟩
  7))]) (.lit ⟨"main", "s57"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.caseOf ⟨"main", "s58"⟩ (.prim ⟨"main", "s59"⟩ .compare (.call ⟨"main",
  "s60"⟩ 0 [(.prim ⟨"main", "s61"⟩ .compare (.len ⟨"main", "s62"⟩ (.loc ⟨"main", "s63"⟩ 4)) (.loc ⟨"main", "s64"⟩ 7))]) (.lit
  ⟨"main", "s65"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.caseOf ⟨"main", "s66"⟩ (.prim ⟨"main", "s67"⟩ .compare (.call ⟨"main", "s68"⟩ 0
  [(.prim ⟨"main", "s69"⟩ .compare (.call ⟨"main", "s70"⟩ 1 [(.prim ⟨"main", "s71"⟩ .compare (.loc ⟨"main", "s72"⟩ 9) (.loc
  ⟨"main", "s73"⟩ 8))]) (.lit ⟨"main", "s74"⟩ (.nat 0)))]) (.lit ⟨"main", "s75"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.letIn ⟨"main",
  "s76"⟩ (.call ⟨"main", "s77"⟩ 3 [(.loc ⟨"main", "s78"⟩ 8), (.loc ⟨"main", "s79"⟩ 10), (.loc ⟨"main", "s80"⟩ 10)]) (.caseOf
  ⟨"main", "s81"⟩ (.prim ⟨"main", "s82"⟩ .compare (.call ⟨"main", "s83"⟩ 0 [(.prim ⟨"main", "s84"⟩ .compare (.loc ⟨"main", "s85"⟩
  0) (.lit ⟨"main", "s86"⟩ (.nat 1)))]) (.lit ⟨"main", "s87"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.letIn ⟨"main", "s88"⟩ (.call ⟨"main",
  "s89"⟩ 5 [(.loc ⟨"main", "s90"⟩ 10), (.loc ⟨"main", "s91"⟩ 12)]) (.caseOf ⟨"main", "s92"⟩ (.prim ⟨"main", "s93"⟩ .compare (.call
  ⟨"main", "s94"⟩ 0 [(.prim ⟨"main", "s95"⟩ .compare (.loc ⟨"main", "s96"⟩ 0) (.lit ⟨"main", "s97"⟩ (.nat 1)))]) (.lit ⟨"main",
  "s98"⟩ (.nat 1))) ⟨"order", 3⟩ [(1,(.letIn ⟨"main", "s99"⟩ (.call ⟨"main", "s100"⟩ 6 [(.loc ⟨"main", "s101"⟩ 11), (.loc ⟨"main",
  "s102"⟩ 13), (.loc ⟨"main", "s103"⟩ 14)]) (.caseOf ⟨"main", "s104"⟩ (.prim ⟨"main", "s105"⟩ .compare (.call ⟨"main", "s106"⟩ 0
  [(.prim ⟨"main", "s107"⟩ .compare (.loc ⟨"main", "s108"⟩ 0) (.lit ⟨"main", "s109"⟩ (.nat 1)))]) (.lit ⟨"main", "s110"⟩ (.nat
  1))) ⟨"order", 3⟩ [(1,(.letIn ⟨"main", "s111"⟩ (.call ⟨"main", "s112"⟩ 8 [(.loc ⟨"main", "s113"⟩ 14), (.loc ⟨"main", "s114"⟩
  13), (.loc ⟨"main", "s115"⟩ 16)]) (.caseOf ⟨"main", "s116"⟩ (.prim ⟨"main", "s117"⟩ .compare (.call ⟨"main", "s118"⟩ 0 [(.prim
  ⟨"main", "s119"⟩ .compare (.loc ⟨"main", "s120"⟩ 0) (.lit ⟨"main", "s121"⟩ (.nat 1)))]) (.lit ⟨"main", "s122"⟩ (.nat 1)))
  ⟨"order", 3⟩ [(1,(.letIn ⟨"main", "s123"⟩ (.call ⟨"main", "s124"⟩ 9 [(.loc ⟨"main", "s125"⟩ 14), (.loc ⟨"main", "s126"⟩ 18),
  (.loc ⟨"main", "s127"⟩ 17)]) (.caseOf ⟨"main", "s128"⟩ (.prim ⟨"main", "s129"⟩ .compare (.call ⟨"main", "s130"⟩ 0 [(.prim
  ⟨"main", "s131"⟩ .compare (.loc ⟨"main", "s132"⟩ 0) (.lit ⟨"main", "s133"⟩ (.nat 1)))]) (.lit ⟨"main", "s134"⟩ (.nat 1)))
  ⟨"order", 3⟩ [(1,(.call ⟨"main", "s135"⟩ 11 [(.loc ⟨"main", "s136"⟩ 18), (.loc ⟨"main", "s137"⟩ 16), (.loc ⟨"main", "s138"⟩
  19)]))] (some (.loc ⟨"main", "s139"⟩ 0)))))] (some (.loc ⟨"main", "s140"⟩ 0)))))] (some (.loc ⟨"main", "s141"⟩ 0)))))] (some
  (.loc ⟨"main", "s142"⟩ 0)))))] (some (.loc ⟨"main", "s143"⟩ 0)))))] (some (.lit ⟨"main", "s144"⟩ (.nat 2)))))] (some (.lit
  ⟨"main", "s145"⟩ (.nat 2)))))] (some (.lit ⟨"main", "s146"⟩ (.nat 2)))))] (some (.lit ⟨"main", "s147"⟩ (.nat 2)))))] (some (.lit
  ⟨"main", "s148"⟩ (.nat 2)))))] (some (.lit ⟨"main", "s149"⟩ (.nat 2))))))))))] (some (.lit ⟨"main", "s150"⟩ (.nat 2))))
def def_main: Def := ⟨"main",1,.plain body_main⟩
def program : Program :=
  ⟨[],[def_eqResult,def_ltResult,def_edge,def_rows,def_sym,def_graph,def_colours,def_edges,def_colourGraph,def_cliqueMembers,def_cliquePairs,def_cliqueGraph,def_main],12⟩
theorem val_eqResult (vs : List Value) : program.value 0 vs = (firstMatch rules_eqResult vs).bind fun r => ev program.value r.1
  r.2 := value_ruled (d:=def_eqResult) rfl rfl
theorem val_ltResult (vs : List Value) : program.value 1 vs = (firstMatch rules_ltResult vs).bind fun r => ev program.value r.1
  r.2 := value_ruled (d:=def_ltResult) rfl rfl
theorem val_edge (vs : List Value) : program.value 2 vs = ev program.value vs body_edge := value_plain (d:=def_edge) rfl rfl
theorem val_rows (vs : List Value) : program.value 3 vs = ev program.value vs body_rows := value_plain (d:=def_rows) rfl rfl
theorem val_sym (vs : List Value) : program.value 4 vs = ev program.value vs body_sym := value_plain (d:=def_sym) rfl rfl
theorem val_graph (vs : List Value) : program.value 5 vs = ev program.value vs body_graph := value_plain (d:=def_graph) rfl rfl
theorem val_colours (vs : List Value) : program.value 6 vs = ev program.value vs body_colours := value_plain (d:=def_colours) rfl
  rfl
theorem val_edges (vs : List Value) : program.value 7 vs = ev program.value vs body_edges := value_plain (d:=def_edges) rfl rfl
theorem val_colourGraph (vs : List Value) : program.value 8 vs = ev program.value vs body_colourGraph := value_plain
  (d:=def_colourGraph) rfl rfl
theorem val_cliqueMembers (vs : List Value) : program.value 9 vs = ev program.value vs body_cliqueMembers := value_plain
  (d:=def_cliqueMembers) rfl rfl
theorem val_cliquePairs (vs : List Value) : program.value 10 vs = ev program.value vs body_cliquePairs := value_plain
  (d:=def_cliquePairs) rfl rfl
theorem val_cliqueGraph (vs : List Value) : program.value 11 vs = ev program.value vs body_cliqueGraph := value_plain
  (d:=def_cliqueGraph) rfl rfl
theorem val_main (vs : List Value) : program.value 12 vs = ev program.value vs body_main := value_plain (d:=def_main) rfl rfl

end LoomE4.Colours
