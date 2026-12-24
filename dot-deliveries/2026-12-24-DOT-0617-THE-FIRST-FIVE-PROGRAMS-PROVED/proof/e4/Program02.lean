import Shelf4.Reading
namespace LoomE4.First02
set_option maxRecDepth 10000
def body_main : Expr := (.caseOf ⟨"main","look"⟩ (.prim ⟨"main","test"⟩ .compare (.loc ⟨"main","a"⟩ 0) (.lit ⟨"main","b"⟩ (.nat 6))) order [(0,(.lit ⟨"main","low"⟩ (.nat 6)))] (some (.loc ⟨"main","rest"⟩ 0)))
def def_main : Def := ⟨"main",1,.plain body_main⟩
def program : Program := ⟨[],[def_main],0⟩
theorem main_value (vs:List Value) : program.value 0 vs=ev program.value vs body_main := value_plain (d:=def_main) rfl rfl
end LoomE4.First02
