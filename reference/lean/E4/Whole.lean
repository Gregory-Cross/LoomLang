import Borrow
/-
`lake exe whole FILE…` writes a file of this folder as if it borrowed nothing: every borrowed declaration stands in it with its
comments, under today's names. To read, to search, and to compare two editions with `diff`. Nothing is built from it.
-/
open Lean Borrow

unsafe def main (files : List String) : IO UInt32 := do
  initSearchPath (← findSysroot) [".lake/build/lib/lean"]
  enableInitializersExecution
  let env ← importModules #[{ module := `Init }, { module := `Borrow }] {} (loadExts := true)
  for f in files do
    let path := below (← IO.FS.realPath ".").parent.get!.toString (← IO.FS.realPath f).toString
    let o : Order := { definitions := false, path, first := none, stop := none, except := [], words := [] }
    let (found, _) ← pieces env (← IO.FS.realPath ".").parent.get! (library path) o
    for i in (← IO.FS.lines f) do if i.startsWith "import " && i != "import Borrow" then IO.println i
    for p in found do IO.print p.text
  return 0
