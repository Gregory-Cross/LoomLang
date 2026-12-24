import Shelf.Seven
namespace LoomE3.ShelfSeven
def boundSource : Program := ⟨[], [⟨"main", 1, (.plain (.letIn ⟨"main","a"⟩ (.get ⟨"main","a1"⟩ (.loc ⟨"main","p1"⟩ 0) (.lit ⟨"main","i0"⟩ (.nat 0))) (.letIn ⟨"main","b"⟩ (.get ⟨"main","b1"⟩ (.loc ⟨"main","p2"⟩ 1) (.lit ⟨"main","i1"⟩ (.nat 1))) (.call ⟨"main","ask"⟩ 1 [(.prim ⟨"main","test"⟩ .compare (.loc ⟨"main","a3"⟩ 1) (.loc ⟨"main","b3"⟩ 0)), (.loc ⟨"main","a4"⟩ 1), (.loc ⟨"main","b4"⟩ 0)]))))⟩, ⟨"minus", 3, (.ruled [⟨[(.con0 order 1), .var, .var], (.lit ⟨"minus","same"⟩ (.nat 0))⟩, ⟨[(.con0 order 2), .var, .var], (.prim ⟨"minus","less"⟩ .sub (.loc ⟨"minus","m"⟩ 0) (.loc ⟨"minus","n"⟩ 1))⟩])⟩], 0⟩
theorem source_exact : program = boundSource := rfl
#print axioms source_exact
end LoomE3.ShelfSeven
