import Shelf4.Reading
namespace LoomE4.First04
set_option maxRecDepth 10000
def body_main : Expr := (.call ⟨"main","go"⟩ 1 [(.loc ⟨"main","tuple"⟩ 0),(.lit ⟨"main","idx"⟩ (.nat 0))])
def def_main : Def := ⟨"main",1,.plain body_main⟩
def body_walk : Expr := (.caseOf ⟨"walk","look"⟩ (.prim ⟨"walk","test"⟩ .compare (.loc ⟨"walk","idx"⟩ 1) (.len ⟨"walk","size"⟩ (.loc ⟨"walk","t1"⟩ 0))) order [(1,(.lit ⟨"walk","done"⟩ (.nat 0)))] (some (.prim ⟨"walk","step"⟩ .add (.get ⟨"walk","field"⟩ (.loc ⟨"walk","t2"⟩ 0) (.loc ⟨"walk","i2"⟩ 1)) (.call ⟨"walk","tail"⟩ 1 [(.loc ⟨"walk","t3"⟩ 0),(.prim ⟨"walk","inc"⟩ .add (.loc ⟨"walk","i3"⟩ 1) (.lit ⟨"walk","one"⟩ (.nat 1)))]))))
def def_walk : Def := ⟨"walk",2,.plain body_walk⟩
def program : Program := ⟨[],[def_main,def_walk],0⟩
theorem main_value (vs:List Value) : program.value 0 vs=ev program.value vs body_main := value_plain (d:=def_main) rfl rfl
theorem walk_value (vs:List Value) : program.value 1 vs=ev program.value vs body_walk := value_plain (d:=def_walk) rfl rfl
end LoomE4.First04
