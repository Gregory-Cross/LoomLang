import Shelf4.Reading
namespace LoomE4.First03
set_option maxRecDepth 10000
def body_main : Expr := (.call ⟨"main","startSum"⟩ 1 [(.loc ⟨"main","n"⟩ 0)])
def def_main : Def := ⟨"main",1,.plain body_main⟩
def body_sum : Expr := (.caseOf ⟨"sum","look"⟩ (.prim ⟨"sum","test"⟩ .compare (.loc ⟨"sum","a"⟩ 0) (.lit ⟨"sum","b"⟩ (.nat 0))) order [(1,(.lit ⟨"sum","done"⟩ (.nat 0)))] (some (.prim ⟨"sum","step"⟩ .add (.loc ⟨"sum","head"⟩ 0) (.call ⟨"sum","tail"⟩ 1 [(.prim ⟨"sum","dec"⟩ .sub (.loc ⟨"sum","n2"⟩ 0) (.lit ⟨"sum","one"⟩ (.nat 1)))]))))
def def_sum : Def := ⟨"sum",1,.plain body_sum⟩
def program : Program := ⟨[],[def_main,def_sum],0⟩
theorem main_value (vs:List Value) : program.value 0 vs=ev program.value vs body_main := value_plain (d:=def_main) rfl rfl
theorem sum_value (vs:List Value) : program.value 1 vs=ev program.value vs body_sum := value_plain (d:=def_sum) rfl rfl
end LoomE4.First03
