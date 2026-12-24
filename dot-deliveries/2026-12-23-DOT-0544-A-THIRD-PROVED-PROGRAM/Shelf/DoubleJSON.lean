import Shelf.DoubleStatement
namespace LoomE3.ShelfDouble

/- JSON SHA-256 65bd9a8baf2218556d93c015e39999276471d29bf61a367f11eee94e5b665468; 16 distinct written sites. -/
def resolvedJSON : Program := ⟨[], [⟨"main", 1, .plain (.letIn ⟨"main","n"⟩ (.get ⟨"main","readN"⟩ (.loc ⟨"main","p0"⟩ 0) (.lit ⟨"main","idx0"⟩ (.nat 0))) (.letIn ⟨"main","q"⟩ (.get ⟨"main","readQ"⟩ (.loc ⟨"main","p1"⟩ 1) (.lit ⟨"main","idx1"⟩ (.nat 1))) (.caseOf ⟨"main","look"⟩ (.prim ⟨"main","test"⟩ .compare (.prim ⟨"main","calc"⟩ .add (.loc ⟨"main","q1"⟩ 0) (.loc ⟨"main","q2"⟩ 0)) (.loc ⟨"main","n1"⟩ 1)) order [(1,(.lit ⟨"main","yes"⟩ (.case truth 1 (.tuple []))))] (some (.lit ⟨"main","no"⟩ (.case truth 0 (.tuple [])))))))⟩], 0⟩
theorem exactJSON : program = resolvedJSON := rfl
end LoomE3.ShelfDouble
