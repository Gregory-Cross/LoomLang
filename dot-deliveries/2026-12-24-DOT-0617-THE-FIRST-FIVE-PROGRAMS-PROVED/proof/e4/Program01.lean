import Shelf4.Reading
namespace LoomE4.First01
set_option maxRecDepth 10000
def body_main : Expr := (.prim ⟨"main","sum"⟩ .add (.loc ⟨"main","left"⟩ 0) (.lit ⟨"main","right"⟩ (.nat 2)))
def def_main : Def := ⟨"main",1,.plain body_main⟩
def program : Program := ⟨[],[def_main],0⟩
theorem main_value (vs:List Value) : program.value 0 vs=ev program.value vs body_main := value_plain (d:=def_main) rfl rfl
end LoomE4.First01
