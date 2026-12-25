import Shelf.Meaning

open LoomE3

set_option maxRecDepth 100000

set_option maxHeartbeats 20000000

namespace Generated

-- square(n)

def «body_square» : Expr :=
  (.caseOf ⟨"square", "look"⟩ (.prim ⟨"square", "test"⟩ .compare (.loc ⟨"square", "n1"⟩ 0) (.lit ⟨"square", "z0"⟩ (.nat 0))) ⟨"order", 3⟩ [(1, (.lit ⟨"square", "zero"⟩ (.nat 0)))] (some (.prim ⟨"square", "sum"⟩ .add (.call ⟨"square", "previous"⟩ 0 [(.prim ⟨"square", "smaller"⟩ .sub (.loc ⟨"square", "n2"⟩ 0) (.lit ⟨"square", "one1"⟩ (.nat 1)))]) (.prim ⟨"square", "odd"⟩ .sub (.prim ⟨"square", "twice"⟩ .add (.loc ⟨"square", "n3"⟩ 0) (.loc ⟨"square", "n4"⟩ 0)) (.lit ⟨"square", "one2"⟩ (.nat 1))))))

def «definition_square» : Def := ⟨"square", 1, .plain «body_square»⟩

def program : Program := ⟨[], [«definition_square»], 0⟩

theorem «square_value» (vs : List Value) : program.value 0 vs = (ev program.value vs «body_square») :=
  value_plain (d := «definition_square») rfl rfl

end Generated
