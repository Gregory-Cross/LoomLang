import Lean
/-
Texts as lists of characters, so that the kernel can compute with them.

`c!"ab"` is the list ['a','b'], written out. `text_file n "f"` reads the file f byte for byte and defines
`n : String`, `n.chars : List Char`, and proves `n.toList = n.chars`. The kernel checks all three.
-/
namespace LoomText4
open Lean Elab Term Command

abbrev Chars := List Char

private def charsExpr (s : String) : Expr :=
  s.toList.foldr (fun c r => mkApp3 (mkConst ``List.cons [.zero]) (mkConst ``Char)
    (mkApp (mkConst ``Char.ofNat) (mkRawNatLit c.toNat)) r) (mkApp (mkConst ``List.nil [.zero]) (mkConst ``Char))

elab:max "c!" s:str : term => return charsExpr s.getString

elab "text_file " n:ident f:str : command => do
  let here := System.FilePath.mk (← getFileName)
  let some dir := here.parent | throwError "no folder"
  let text ← IO.FS.readFile (dir / f.getString)
  let name := (← getCurrNamespace) ++ n.getId
  let chars := name ++ `chars
  let listChar := mkApp (mkConst ``List [.zero]) (mkConst ``Char)
  let define (n : Name) (type value : Expr) : CommandElabM Unit := liftCoreM <| addDecl <| .defnDecl
    { name := n, levelParams := [], type, value, hints := .abbrev, safety := .safe }
  define name (mkConst ``String) (mkStrLit text)
  liftCoreM <| compileDecl (.defnDecl { name, levelParams := [], type := mkConst ``String, value := mkStrLit text, hints := .abbrev, safety := .safe })
  define chars listChar (charsExpr text)
  let toList := mkApp (mkConst ``String.toList) (mkConst name)
  liftCoreM <| addDecl <| .thmDecl
    { name := name ++ `toList_eq, levelParams := []
      type := mkApp3 (mkConst ``Eq [.succ .zero]) listChar toList (mkConst chars)
      value := mkApp (mkConst ``String.toList_ofList) (mkConst chars) }

end LoomText4
