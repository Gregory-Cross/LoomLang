import Borrow
/- The function `library` of Borrow.lean on paths as Linux and Windows give them, and the step before it, which cuts the root off.
`before` is the function as it was in PLACE.patch. Run in E4: lake env lean paths.lean -/
open Borrow
def before (path : String) : String := "Loom" ++ (path.splitOn "/").headD ""
/-- What elabBorrow does with the two paths. -/
def own (file root : String) : String := (file.drop (root.length + 1)).toString
def cases : List (String × String × String) := [         -- file, root, library
  ("/r/reference/lean/E4/LoomE4/Price.lean", "/r/reference/lean", "LoomE4"),
  ("C:\\r\\reference\\lean\\E4\\LoomE4\\Price.lean", "C:\\r\\reference\\lean", "LoomE4"),
  ("C:\\r\\reference\\lean\\E4\\LoomE4\\Names\\Run.lean", "C:\\r\\reference\\lean", "LoomE4"),
  ("C:\\r\\reference\\lean\\E4\\E4run.lean", "C:\\r\\reference\\lean", "LoomE4"),
  ("C:\\r r\\é 𝔸\\lean\\E4\\LoomE4\\Price.lean", "C:\\r r\\é 𝔸\\lean", "LoomE4"),
  ("\\\\server\\share\\lean\\E4\\LoomE4\\Price.lean", "\\\\server\\share\\lean", "LoomE4"),
  ("C:\\r\\lean/E4\\LoomE4/Price.lean", "C:\\r\\lean", "LoomE4"),
  ("C:\\E4\\LoomE4\\Price.lean", "C:\\", "LoomE4")]
#eval do
  for (f, r, want) in cases do
    IO.println s!"{if library (own f r) == want then "ok " else "BAD"} before {if before (own f r) == want then "ok " else "BAD"}  {f}  ->  {library (own f r)}"
  -- paths written in a borrow have / everywhere; one with \ is read too
  for (p, want) in [("E3/LoomE3/Price.lean", "LoomE3"), ("E3\\LoomE3\\Price.lean", "LoomE3"), ("E3/Main.lean", "LoomE3"), ("", "Loom")] do
    IO.println s!"{if library p == want then "ok " else "BAD"} before {if before p == want then "ok " else "BAD"}  {p}  ->  {library p}"
#eval System.FilePath.pathSeparators
