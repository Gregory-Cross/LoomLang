import Lean
/-
`borrow`: text of an earlier edition, read where it stands and checked here again as if it stood here.

    borrow "E3/LoomE3/Total.lean"
    borrow "E3/LoomE3/Price.lean" from pw until primEvent
    borrow definitions "E3/LoomE3/Run.lean" from Control reading "a" as "b" without Pair

The path starts at `reference/lean`. The name `LoomE3` becomes that of the folder in which the borrowing file stands (`LoomE4`), and the
declarations are elaborated in their order. `from` and `until` name the first declaration taken and the first one no longer taken,
`without` single ones left out, `definitions` leaves out all theorems. `reading` changes words that must differ; words that don't occur
are an error, as are names that aren't found. A `mutual` block has the name of its first member. A borrowed file may borrow itself.
What it imports must be imported here. Nothing here is trusted: Lean's kernel checks what comes out as it checks any other text.
-/
open Lean Parser Elab Command

namespace Borrow

syntax change := &" reading " str &" as " str
syntax (name := borrowed) "borrow " (&"definitions ")? str (" from " ident)? (&" until " ident)? change* (&" without " ident+)? : command

/-- One command of a borrowed file: its syntax, its name if it declares something, whether that is a theorem, its text with the
comments before it, and the file. -/
structure Piece where
  stx : Syntax
  name : Option Name
  isTheorem : Bool
  text : String
  file : String
  map : FileMap

/-- The folder `reference/lean`: the nearest one above `file` that holds `path`. -/
partial def findRoot (file path : System.FilePath) : IO System.FilePath := do
  let mut dir := (← IO.FS.realPath file).parent
  while true do
    match dir with
    | some d => if ← (d / path).pathExists then return d else dir := d.parent
    | none => break
  throw <| .userError s!"{path} stands in no folder above {file}"

/-- `E3/…` ↦ `LoomE3`. In a path that the system gives, `\` may stand between the parts (Windows). -/
def library (path : String) : String := "Loom" ++ ((path.map fun c => if c == '\\' then '/' else c).splitOn "/").headD ""

/-- What is left of `path` below the folder `root`. The root of a drive (`C:\`) ends in a sign between parts, other folders don't. -/
def below (root path : String) : String := ((path.drop root.length).dropWhile fun c => c == '/' || c == '\\').toString

-- Asked on every system when this file is built: paths as Linux, macOS and Windows give them. Expected is the library of the file.
#guard [("/home/x/reference/lean", "/home/x/reference/lean/E4/LoomE4/Price.lean"),
  ("/", "/E4/LoomE4/Price.lean"),
  ("C:\\Users\\x\\LoomLang\\reference\\lean", "C:\\Users\\x\\LoomLang\\reference\\lean\\E4\\LoomE4\\Price.lean"),
  ("C:\\", "C:\\E4\\LoomE4\\Price.lean"),
  ("D:\\my files\\Größe\\reference\\lean", "D:\\my files\\Größe\\reference\\lean\\E4\\LoomE4\\Names\\Run.lean"),
  ("\\\\server\\share\\reference\\lean", "\\\\server\\share\\reference\\lean\\E4\\E4run.lean"),
  ("C:/x/reference/lean", "C:/x/reference/lean\\E4/LoomE4\\Price.lean")].all fun (root, path) => library (below root path) == "LoomE4"
#guard library "E3/LoomE3/Price.lean" == "LoomE3"

/-- The name that a command declares. -/
partial def declared (stx : Syntax) : Option Name × Bool :=
  if stx.isOfKind ``Command.in then declared stx[2]
  else if stx.isOfKind ``Command.mutual then ((stx[1].getArgs[0]?.map (declared · |>.1)).join, false)
  else if stx.isOfKind ``Command.declaration then
    ((stx[1].getArgs.find? (·.isOfKind ``Command.declId)).map (·[0].getId), stx[1].isOfKind ``Command.theorem)
  else (none, false)

/-- Commands without a name that `definitions` may leave out unsaid: they declare nothing. -/
def silent (stx : Syntax) : Bool :=
  [``Command.namespace, ``Command.section, ``Command.end, ``Command.open, ``Command.variable, ``Command.set_option, ``Command.moduleDoc].any stx.isOfKind ||
    (stx.isOfKind ``Command.declaration && stx[1].isOfKind ``Command.example)

/-- What a `borrow` asks for. -/
structure Order where
  definitions : Bool
  path : String
  first : Option Name
  stop : Option Name
  except : List Name
  words : List (String × String)

def order (stx : Syntax) : Order where
  definitions := !stx[1].isNone
  path := stx[2].isStrLit?.getD ""
  first := if stx[3].isNone then none else some stx[3][1].getId
  stop := if stx[4].isNone then none else some stx[4][1].getId
  except := if stx[6].isNone then [] else stx[6][1].getArgs.toList.map (·.getId)
  words := stx[5].getArgs.toList.map fun r => (r[1].isStrLit?.getD "", r[3].isStrLit?.getD "")

/-- The pieces that an order brings, and the modules that their files import, both with the names of the library `lib`. -/
partial def pieces (env : Environment) (root : System.FilePath) (lib : String) (o : Order) : IO (Array Piece × List Name) := do
  let mut text := ((← IO.FS.readFile (root / o.path)).replace "\r\n" "\n").replace (library o.path) lib
  for (a, b) in o.words do
    if (text.splitOn a).length < 2 then throw <| .userError s!"{o.path}: nothing to read as {b}: {a}"
    text := text.replace a b
  let input := mkInputContext text (root / o.path).toString
  let (header, state, messages) ← parseHeader input
  if messages.hasErrors then throw <| .userError s!"{o.path}: the header can't be read"
  let mut imports := (headerToImports header (includeInit := false)).toList.map (·.module)
  let mut state := state
  let mut messages := messages
  let mut found := #[]
  let mut start := header.raw.getTailPos?.getD 0       -- a comment after the imports belongs to the first piece
  while true do
    let (stx, state', messages') := parseCommand input { env, options := {} } state messages
    state := state'; messages := messages'
    if messages.hasErrors then throw <| .userError s!"{o.path}: {← (messages.toList.filter (·.severity == .error)).head!.toString}"
    if isTerminalCommand stx then break
    if stx.isOfKind ``borrowed then
      let (inner, more) ← pieces env root lib (order stx)
      found := found ++ inner; imports := imports ++ more
    else
      let (name, isTheorem) := declared stx
      found := found.push { stx, name, isTheorem, text := String.Pos.Raw.extract text start state.pos, file := input.fileName, map := input.fileMap }
    start := state.pos
  let place (n : Name) : IO Nat := match found.findIdx? (·.name == some n) with
    | some i => if (found.filter (·.name == some n)).size > 1 then throw <| .userError s!"{o.path} has more than one {n}" else pure i
    | none => throw <| .userError s!"{o.path} has no {n}"
  let i ← match o.first with | some n => place n | none => pure 0
  let j ← match o.stop with | some n => place n | none => pure found.size
  if j ≤ i then throw <| .userError s!"{o.path}: nothing stands between these two"
  for n in o.except do
    let k ← place n
    if k < i || j ≤ k then throw <| .userError s!"{o.path}: {n} isn't among what is borrowed"
  if o.definitions then for p in found.extract i j do
    if p.name.isNone && !silent p.stx then throw <| .userError s!"{o.path}: `definitions` would leave out, without a name: {p.text.trimAscii}"
  -- what is read otherwise must stand in what is taken, not only beside it
  let plain ← if o.words.isEmpty then pure #[] else (·.1) <$> pieces env root lib { o with words := [] }
  for (a, b) in o.words do
    unless plain.any fun p => (p.text.splitOn a).length > 1 do throw <| .userError s!"{o.path}: nothing that is borrowed is read as {b}: {a}"
  let taken := (found.extract i j).filter fun p => !(o.definitions && (p.isTheorem || p.name.isNone)) && !(p.name.any o.except.contains)
  return (taken, imports)

@[command_elab borrowed] def elabBorrow : CommandElab := fun stx => do
  let o := order stx
  let root ← findRoot (← getFileName) o.path
  let own := below root.toString (← IO.FS.realPath (← getFileName)).toString
  let (found, imports) ← pieces (← getEnv) root (library own) o
  for m in imports do
    unless (← getEnv).header.moduleNames.contains m do throwError "{o.path} imports {m}, and this file doesn't"
  -- proofs are checked in their order from here on, so that an error in one is known when its piece is done
  modify fun s => { s with scopes := s.scopes.map fun c => { c with opts := c.opts.setBool `Elab.async false } }
  for p in found do
    let clean := !(← get).messages.hasErrors
    withReader (fun c => { c with fileName := p.file, fileMap := p.map, ref := p.stx }) <| elabCommand p.stx
    if clean && (← get).messages.hasErrors then      -- Lean prints the name of this file beside a line of the borrowed one
      logError m!"the error is in borrowed text, {p.name.getD .anonymous}, and its line is one of {p.file}"

end Borrow
