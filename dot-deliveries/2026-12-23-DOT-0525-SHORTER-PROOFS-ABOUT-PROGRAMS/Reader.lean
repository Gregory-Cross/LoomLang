import LoomE3.Programs.ProofTools
open LoomE3 LoomE3.ProofTools
def readerExpression (P : Program) := compareLT (s := ⟨"demo","compare"⟩) (c := ⟨"demo","choice"⟩)
  (show Computes P [.tuple [.nat 2, .nat 3]] (readField ⟨"demo","gl"⟩ ⟨"demo","xl"⟩ ⟨"demo","il"⟩ 0 0) (.nat 2) (fieldPrice 0) from field rfl rfl)
  (show Computes P [.tuple [.nat 2, .nat 3]] (readField ⟨"demo","gr"⟩ ⟨"demo","xr"⟩ ⟨"demo","ir"⟩ 0 1) (.nat 3) (fieldPrice 1) from field rfl rfl)
  (fun _ => show Computes P [.tuple [], .tuple [.nat 2, .nat 3]] (readField ⟨"demo","gt"⟩ ⟨"demo","xt"⟩ ⟨"demo","it"⟩ 1 1) (.nat 3) (fieldPrice 1) from field rfl rfl)
  (fun _ => show Computes P [.tuple [.nat 2, .nat 3]] (readField ⟨"demo","ge"⟩ ⟨"demo","xe"⟩ ⟨"demo","ie"⟩ 0 0) (.nat 2) (fieldPrice 0) from field rfl rfl)
#check readerExpression
