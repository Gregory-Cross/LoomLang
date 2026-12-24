import LoomE4.Rules
namespace LoomE4.XorShared88
/-- The new E4 xor operation agrees with addition mod2 on all bits. -/
theorem bit_parity {a b:Nat} (ha:a<2)(hb:b<2) : a ^^^ b = (a+b)%2 := by
  have hA:a=0∨a=1:=by omega
  have hB:b=0∨b=1:=by omega
  rcases hA with rfl|rfl <;> rcases hB with rfl|rfl <;> decide
/-- Exact new quote on two bits plus their two local reads, independently
of program definitions and the rest of the continuation. -/
theorem bits_compute {P:Program} {env:List Value} {s u v:Site} {a b:Nat}
    (ha:a<2)(hb:b<2)(hl:env[0]?=some (.nat a))(hr:env[1]?=some (.nat b)) :
    Computes P env (.prim s .bxor (.loc u 0) (.loc v 1)) (.nat ((a+b)%2)) ⟨23,1⟩ := by
  have hA:a=0∨a=1:=by omega
  have hB:b=0∨b=1:=by omega
  rcases hA with rfl|rfl <;> rcases hB with rfl|rfl <;>
    exact computes_xor (computes_loc hl) (computes_loc hr)
#print axioms bit_parity
#print axioms bits_compute
end LoomE4.XorShared88
