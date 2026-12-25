import LoomE4.Decode
open LoomE4 LoomE4.Decode
def q (s : String) : String := "\"" ++ s ++ "\""      -- no quote or backslash can be in a name
def arr (l : List String) : String := "[" ++ ",".intercalate l ++ "]"
def ch (c : Choice) : String := arr [q c.name, toString c.count]
partial def val : Value → String
  | .nat n => toString n
  | .tuple l => arr (q "tuple" :: l.map val)
  | .case c j x => arr [q "case", q c.name, toString c.count, toString j, val x]
def st (s : Site) : String := q (s.definition ++ "." ++ s.occurrence)
partial def ex : Expr → String
  | .loc s i => arr [q "local", st s, toString i]
  | .lit s v => arr [q "literal", st s, val v]
  | .letIn s a b => arr [q "let", st s, ex a, ex b]
  | .call s f l => arr [q "call", st s, toString f, arr (l.map ex)]
  | .tup s l => arr [q "tuple", st s, arr (l.map ex)]
  | .cas s c j a => arr [q "case", st s, ch c, toString j, ex a]
  | .caseOf s a c l e => arr [q "case_of", st s, ex a, ch c, arr (l.map fun p => arr [toString p.1, ex p.2]), match e with | none => "null" | some e => ex e]
  | .prim s op a b => arr [q "prim", st s, q (match op with | .add => "add" | .sub => "sub" | .compare => "compare" | .band => "and" | .bor => "or" | .bxor => "xor" | .shl => "shl" | .shr => "shr" | .mul => "mul" | .divmod => "divmod"), ex a, ex b]
  | .len s a => arr [q "length", st s, ex a]
  | .get s a b => arr [q "get", st s, ex a, ex b]
partial def pat : Pattern → String
  | .var => q "var"
  | .con0 c j => arr [ch c, toString j]
  | .con1 c j p => arr [ch c, toString j, pat p]
def df (d : Def) : String := arr [q d.name, toString d.arity, match d.body with
  | .plain e => ex e
  | .ruled rs => arr (q "rules" :: rs.map fun r => arr [arr (r.patterns.map pat), ex r.body])]
def sched : Schedule → String
  | none => "null"
  | some i => arr [st i.site, toString i.visit, q (match i.after with | .beforeQuote => "before-quote" | .hold => "hold" | .commit => "commit"), q i.cause]
def line (b : ByteArray) : String := match documentOfBytes b with
  | .error e => "[\"refused\"," ++ q (e.replace "\"" "'") ++ "]"
  | .ok d => if !d.grounds.isEmpty then arr [q "grounds", toString d.grounds.length] else match d.start with
    | .error e => arr [q "nostart", q (e.replace "\"" "'")]
    | .ok a => arr [q "start", arr (a.program.declared.map ch), arr (a.program.defs.map df), toString a.program.entry, val a.input, toString a.allowance.W, toString a.allowance.C, sched a.schedule]
def main (args : List String) : IO Unit := do
  let out ← IO.getStdout
  for f in (← IO.FS.lines args.head!) do out.putStrLn (line (← IO.FS.readBinFile f))
