import Shelf4.Reading
namespace LoomE4.First05
set_option maxRecDepth 10000
def body_main : Expr := (.call ⟨"main","go"⟩ 1 [(.loc ⟨"main","p"⟩ 0)])
def def_main : Def := ⟨"main",1,.plain body_main⟩
def rules_pick : List Rule := [⟨[(.con1 option 1 .var)],(.loc ⟨"pick","found"⟩ 0)⟩,⟨[.var],(.lit ⟨"pick","nothing"⟩ (.nat 0))⟩]
def def_pick : Def := ⟨"pick",1,.ruled rules_pick⟩
def program : Program := ⟨[],[def_main,def_pick],0⟩
theorem main_value (vs:List Value) : program.value 0 vs=ev program.value vs body_main := value_plain (d:=def_main) rfl rfl
theorem pick_value (vs:List Value) : program.value 1 vs=(firstMatch rules_pick vs).bind (fun r=>ev program.value r.1 r.2) := value_ruled (d:=def_pick) rfl rfl
end LoomE4.First05
