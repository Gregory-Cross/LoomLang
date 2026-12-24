import CodeProved
namespace LoomE4
/-- Reusable exact E4 quote and result for any two bits in any program.
No assumption about other definitions or the input schema. -/
theorem xorBits_compute {P:Program} {env:List Value} {s u v:Site} {a b:Nat}
    (ha:a<2)(hb:b<2)(hl:env[0]?=some (.nat a))(hr:env[1]?=some (.nat b)) :
    Computes P env (.prim s .bxor (.loc u 0) (.loc v 1)) (.nat ((a+b)%2)) ⟨23,1⟩ := by
  have ha':a=0∨a=1:=by omega
  have hb':b=0∨b=1:=by omega
  rcases ha' with rfl|rfl <;> rcases hb' with rfl|rfl <;>
    exact computes_xor (computes_loc hl) (computes_loc hr)
#print axioms xorBits_compute
end LoomE4

namespace LoomE3.ShelfCode
/-- The old exact helper pays the equality comparison, two ordered arguments,
one call fee and the final literal. -/
theorem equalBits_compute (a b:Nat) (ha:a<2)(hb:b<2) :
    Computes program [.nat a,.nat b] eqBody (tr (if a=b then 1 else 0)) ⟨27,2⟩ := by
  have ha':a=0∨a=1:=by omega
  have hb':b=0∨b=1:=by omega
  rcases ha' with rfl|rfl <;> rcases hb' with rfl|rfl
  · unfold eqBody
    have hc:Computes program [Value.nat 0,Value.nat 0]
        (.prim ⟨"eq","s1"⟩ .compare (.loc ⟨"eq","s2"⟩ 0) (.loc ⟨"eq","s3"⟩ 1))
        (orderOf 0 0) ⟨26,2⟩ := computes_compare (computes_loc rfl) (computes_loc rfl)
    exact computes_caseOf (env':=[.tuple [],.nat 0,.nat 0])
      (e':=.lit ⟨"eq","s5"⟩ (.case ⟨"truth",2⟩ 1 (.tuple []))) hc (by rfl) computes_lit
  · unfold eqBody
    have hc:Computes program [Value.nat 0,Value.nat 1]
        (.prim ⟨"eq","s1"⟩ .compare (.loc ⟨"eq","s2"⟩ 0) (.loc ⟨"eq","s3"⟩ 1))
        (orderOf 0 1) ⟨26,2⟩ := computes_compare (computes_loc rfl) (computes_loc rfl)
    exact computes_caseOf (env':=[.tuple [],.nat 0,.nat 1])
      (e':=.lit ⟨"eq","s4"⟩ (.case ⟨"truth",2⟩ 0 (.tuple []))) hc (by rfl) computes_lit
  · unfold eqBody
    have hc:Computes program [Value.nat 1,Value.nat 0]
        (.prim ⟨"eq","s1"⟩ .compare (.loc ⟨"eq","s2"⟩ 0) (.loc ⟨"eq","s3"⟩ 1))
        (orderOf 1 0) ⟨26,2⟩ := computes_compare (computes_loc rfl) (computes_loc rfl)
    exact computes_caseOf (env':=[.tuple [],.nat 1,.nat 0])
      (e':=.lit ⟨"eq","s6"⟩ (.case ⟨"truth",2⟩ 0 (.tuple []))) hc (by rfl) computes_lit
  · unfold eqBody
    have hc:Computes program [Value.nat 1,Value.nat 1]
        (.prim ⟨"eq","s1"⟩ .compare (.loc ⟨"eq","s2"⟩ 0) (.loc ⟨"eq","s3"⟩ 1))
        (orderOf 1 1) ⟨26,2⟩ := computes_compare (computes_loc rfl) (computes_loc rfl)
    exact computes_caseOf (env':=[.tuple [],.nat 1,.nat 1])
      (e':=.lit ⟨"eq","s5"⟩ (.case ⟨"truth",2⟩ 1 (.tuple []))) hc (by rfl) computes_lit

theorem oldXorBits_compute (a b:Nat) (ha:a<2)(hb:b<2) :
    Computes program [.nat a,.nat b] xorBody (.nat ((a+b)%2)) ⟨31,2⟩ := by
  have args:Obtains program [.nat a,.nat b] [(.loc ⟨"xor","s2"⟩ 0),(.loc ⟨"xor","s3"⟩ 1)] [.nat a,.nat b] ⟨2,0⟩ :=
    obtains_cons (computes_loc rfl) (obtains_cons (computes_loc rfl) obtains_nil)
  have hcall:Computes program [.nat a,.nat b] (.call ⟨"xor","s1"⟩ 0 [(.loc ⟨"xor","s2"⟩ 0),(.loc ⟨"xor","s3"⟩ 1)])
      (tr (if a=b then 1 else 0)) ⟨30,2⟩ := computes_call args (by rfl) (by rfl) (equalBits_compute a b ha hb)
  have ha':a=0∨a=1:=by omega
  have hb':b=0∨b=1:=by omega
  rcases ha' with rfl|rfl <;> rcases hb' with rfl|rfl <;>
    unfold xorBody <;> exact computes_caseOf hcall rfl computes_lit
#print axioms equalBits_compute
#print axioms oldXorBits_compute
end LoomE3.ShelfCode

namespace LoomE4.ShelfCode88
theorem newXorBits_compute (a b:Nat) (ha:a<2)(hb:b<2) :
    Computes program [.nat a,.nat b] xorBody (.nat ((a+b)%2)) ⟨23,1⟩ :=
  xorBits_compute ha hb rfl rfl
#print axioms newXorBits_compute
end LoomE4.ShelfCode88
