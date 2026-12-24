import Shelf.Meaning

open LoomE3

set_option maxRecDepth 100000

set_option maxHeartbeats 20000000

namespace Generated

-- gcd(p)

def «body_gcd» : Expr :=
  (.call ⟨"gcd", "call"⟩ 1 [(.get ⟨"gcd", "g0"⟩ (.loc ⟨"gcd", "p0"⟩ 0) (.lit ⟨"gcd", "i0"⟩ (.nat 0))), (.get ⟨"gcd", "g1"⟩ (.loc ⟨"gcd", "p1"⟩ 0) (.lit ⟨"gcd", "i1"⟩ (.nat 1)))])

def «definition_gcd» : Def := ⟨"gcd", 1, .plain «body_gcd»⟩

-- g(a, b)

def «body_g» : Expr :=
  (.caseOf ⟨"g", "t1"⟩ (.prim ⟨"g", "c1"⟩ .compare (.loc ⟨"g", "a1"⟩ 0) (.lit ⟨"g", "z1"⟩ (.nat 0))) ⟨"order", 3⟩ [(1, (.loc ⟨"g", "b1"⟩ 2))] (some (.caseOf ⟨"g", "t2"⟩ (.prim ⟨"g", "c2"⟩ .compare (.loc ⟨"g", "b2"⟩ 1) (.lit ⟨"g", "z2"⟩ (.nat 0))) ⟨"order", 3⟩ [(1, (.loc ⟨"g", "a2"⟩ 1))] (some (.caseOf ⟨"g", "t3"⟩ (.prim ⟨"g", "c3"⟩ .compare (.loc ⟨"g", "a3"⟩ 0) (.loc ⟨"g", "b3"⟩ 1)) ⟨"order", 3⟩ [(0, (.call ⟨"g", "r0"⟩ 1 [(.loc ⟨"g", "a4"⟩ 1), (.prim ⟨"g", "s0"⟩ .sub (.loc ⟨"g", "b4"⟩ 2) (.loc ⟨"g", "a5"⟩ 1))])), (1, (.loc ⟨"g", "a6"⟩ 1))] (some (.call ⟨"g", "r2"⟩ 1 [(.prim ⟨"g", "s2"⟩ .sub (.loc ⟨"g", "a7"⟩ 0) (.loc ⟨"g", "b7"⟩ 1)), (.loc ⟨"g", "b8"⟩ 1)])))))))

def «definition_g» : Def := ⟨"g", 2, .plain «body_g»⟩

def program : Program := ⟨[], [«definition_gcd», «definition_g»], 0⟩

theorem «gcd_value» (vs : List Value) : program.value 0 vs = (ev program.value vs «body_gcd») :=
  value_plain (d := «definition_gcd») rfl rfl

theorem «g_value» (vs : List Value) : program.value 1 vs = (ev program.value vs «body_g») :=
  value_plain (d := «definition_g») rfl rfl

end Generated
