import Text.Chars
/-
The C texts that this folder can read: one function `root` that is a list of calls of the runtime, with its table of rows.

`print` gives the characters of a tree, `read` gives the tree of some characters. `read` accepts nothing that `print` doesn't
give back character for character (`read_exact`). So it overlooks nothing; and how it finds the tree doesn't matter.
-/
namespace LoomText

/-! ## The trees -/

/-- What a row does: the column `op`. -/
inductive Op where
  | entry | loc | lit | add | sub | compare | letIn | tuple | get | length | cas | analysis
deriving DecidableEq, Repr

/-- One row of the table `nodes`. The columns that are 0 or NULL in every text of this kind stand only in `print`. -/
structure Row where
  occ : Chars
  place : Chars
  label : Option Chars
  op : Op
  parent : Nat
  position : Nat
  definition : Chars
  arity : Nat
  binding : Nat
  dest : Nat
  args : Option Nat
  /-- of a local that reads the variable of a `let` or of an arm: the row of that `let` or `case_of`, else 0 -/
  binder : Nat
  /-- of a case: its choice, as a number of the array `choices`, and which alternative; of a `case_of`: its choice, and how many arms; else 0 -/
  choice : Nat
  alternative : Nat
  /-- of a `case_of` with arms: k, if the row names the array `arms_k` -/
  arms : Option Nat
deriving DecidableEq, Repr

/-- A call of a function of the runtime. -/
inductive Call where
  | step (i : Nat)          -- a1_step(r,&f,i)
  | bind (i : Nat)          -- a1_bind(r,&f,i)
  | release (i : Nat)       -- a1_release(r,&f,i,false)
  | clean (i : Nat)         -- a1_release(r,&f,i,true)
  | releaseResult           -- a1_release(r,&f,SIZE_MAX,false)
  | cleanResult             -- a1_release(r,&f,SIZE_MAX,true)
  | move (i : Nat)          -- a1_move(r,&f,i)
  | project                 -- a1_project(r)
  | enter (i : Nat)         -- a1_enter(r,&f,i)
deriving DecidableEq, Repr

/-- One line of the body. `Stmt.print` says which. The lines of a choice stay lines here: `select`, then `path 0`, the first path, `path 1`,
the second, and so on, and `join`. What the braces mean says `Machine.line`. -/
inductive Stmt where
  | orStop (c : Call)
  | orInvalid (c : Call)
  | projectOrStop
  | returnDone
  | label
  | ifFault
  | sweep (n : Nat)
  | abandon
  | ifShort
  | returnProject
  | select (i : Nat)
  | path (k : Nat)
  | join
deriving DecidableEq, Repr

/-- The two profiles of edition 3. Of the forms here `a3a-pair` lacks `case_of`, and an image with one has another text
(`Source.laid` asks for `a3b-pair` then). -/
inductive Profile where
  | a3a | a3b
deriving DecidableEq, Repr

structure CText where
  tickets : Nat
  /-- places of the table of the choices whose subject is running, 0 if the text has none -/
  subjects : Nat
  tables : List (Nat × List Nat)
  /-- the arrays `arms_k`: for each arm its alternative, the cell of its variable and that variable's name -/
  arms : List (Nat × List (Nat × Nat × Chars))
  written : List Nat
  /-- the choices that the program declares, as written, and all choices by their numbers -/
  declared : List (Chars × Nat)
  choices : List (Chars × Nat)
  /-- for each row that of its site's first copy, if some site has two -/
  first : Option (List Nat)
  rows : List Row
  subject : Chars
  profile : Profile
  entry : Chars
  binder : Chars
  /-- what the messages call the cells of the variables -/
  variables : List Chars
  frame : Nat
  body : List Stmt
deriving DecidableEq, Repr

/-! ## Their characters -/

def digits : Nat → Nat → Chars → Chars
  | 0, _, l => l
  | fuel + 1, n, l =>
    let l := Char.ofNat (48 + n % 10) :: l
    if n < 10 then l else digits fuel (n / 10) l

def num (n : Nat) : Chars := digits (n + 1) n []

def quoted (s : Chars) : Chars := c!"\"" ++ s ++ c!"\""

def commas : List Chars → Chars
  | [] => []
  | [x] => x
  | x :: xs => x ++ c!"," ++ commas xs

def Op.print : Op → Chars
  | .entry => c!"ENTRY" | .loc => c!"LOCAL" | .lit => c!"LITERAL" | .add => c!"ADD" | .sub => c!"SUB" | .compare => c!"COMPARE"
  | .letIn => c!"LET" | .tuple => c!"TUPLE" | .get => c!"GET" | .length => c!"LENGTH" | .cas => c!"CASE"
  | .analysis => c!"ANALYSIS"

def Row.print (r : Row) : Chars :=
  c!"{" ++ commas [quoted r.occ, quoted r.place, (r.label.map quoted).getD c!"NULL", r.op.print, c!"0", c!"0",
    num r.parent, num r.position, quoted r.definition, c!"NULL", num r.arity, num r.binding, num r.dest,
    (r.args.map (c!"args_" ++ num ·)).getD c!"NULL", c!"NULL", num r.binder, num r.choice, num r.alternative,
    (r.arms.map (c!"arms_" ++ num ·)).getD c!"NULL", c!"NULL"] ++ c!"},"

def Call.print : Call → Chars
  | .step i => c!"a1_step(r,&f," ++ num i ++ c!")"
  | .bind i => c!"a1_bind(r,&f," ++ num i ++ c!")"
  | .release i => c!"a1_release(r,&f," ++ num i ++ c!",false)"
  | .clean i => c!"a1_release(r,&f," ++ num i ++ c!",true)"
  | .releaseResult => c!"a1_release(r,&f,SIZE_MAX,false)"
  | .cleanResult => c!"a1_release(r,&f,SIZE_MAX,true)"
  | .move i => c!"a1_move(r,&f," ++ num i ++ c!")"
  | .project => c!"a1_project(r)"
  | .enter i => c!"a1_enter(r,&f," ++ num i ++ c!")"

def Stmt.print : Stmt → Chars
  | .orStop c => c!"if(!" ++ c.print ++ c!") goto stop;"
  | .orInvalid c => c!"if(!" ++ c.print ++ c!") return M1_INVALID;"
  | .projectOrStop => c!"if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }"
  | .returnDone => c!"return M1_DONE;"
  | .label => c!"stop:"
  | .ifFault => c!"if(r->fault) return M1_INVALID;"
  | .sweep n => c!"for(size_t i=" ++ num n ++ c!";i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;"
  | .abandon => c!"a1_abandon(r,&f);"
  | .ifShort => c!"if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }"
  | .returnProject => c!"return a1_project(r)?M1_DONE:M1_INCOMPLETE;"
  | .select i => c!"b=a1_select(r,&f," ++ num i ++ c!"); if(b<0) goto stop;"
  | .path k => if k = 0 then c!"if(b==0) {" else c!"} else if(b==" ++ num k ++ c!") {"
  | .join => c!"}"

/-- What the messages of a fault call cell i: the parameter, then the variables, then the temporaries. -/
def cellName (variables : List Chars) (i : Nat) : Chars :=
  if i = 0 then c!"root" else (variables[i - 1]?).getD (c!"t" ++ num (i - variables.length))

/-- The rows of a table of choices, with its last row. -/
def tableOf (l : List (Chars × Nat)) : Chars :=
  c!"{" ++ commas (l.map (fun (n, k) => c!"{" ++ quoted n ++ c!"," ++ quoted (num k) ++ c!"}") ++ [c!"{NULL,NULL}"]) ++ c!"};"

/-- In octal, as the emitter writes it. -/
def Profile.print : Profile → Chars
  | .a3a => c!"\"\\141\\063\\141\\055\\160\\141\\151\\162\""
  | .a3b => c!"\"\\141\\063\\142\\055\\160\\141\\151\\162\""

/-- Does the text need the variable `b`? -/
def CText.chooses (t : CText) : Bool := t.rows.any (·.op = .analysis)

def CText.lines (t : CText) : List Chars :=
  [c!"#include \"a1.h\"",
   c!"ticket loom_a1_tickets[" ++ num t.tickets ++ c!"]={0};",
   c!"uint64_t loom_a1_visits[" ++ num t.rows.length ++ c!"]={0};",
   c!"cell loom_a1_projection={0};"] ++
  (if t.subjects = 0 then [] else [c!"open_subject loom_a1_subjects[" ++ num t.subjects ++ c!"]={0};"]) ++
  t.tables.flatMap (fun (k, l) => (c!"static const size_t args_" ++ num k ++ c!"[]={" ++ commas (l.map num) ++ c!"};") ::
    ((t.arms.lookup k).map fun a => c!"static const arm arms_" ++ num k ++ c!"[]={" ++
      commas (a.map fun (j, cell, name) => c!"{" ++ commas [num j, num cell, quoted name] ++ c!"}") ++ c!"};").toList) ++
  [c!"static const size_t written[]={" ++ commas ((t.written ++ [0]).map num) ++ c!"};",
   c!"static const m1_choice declared[]=" ++ tableOf t.declared,
   c!"static const m1_choice choices[]=" ++ tableOf t.choices,
   c!"static const char *const spoiled[]={NULL};"] ++
  (t.first.map fun l => c!"static const size_t first[]={" ++ commas (l.map num) ++ c!"};").toList ++
  [c!"static const node nodes[]={"] ++
  t.rows.map Row.print ++
  [c!"};",
   c!"static const image program={" ++ commas [quoted t.subject, t.profile.print, quoted t.entry,
     quoted t.binder, c!"nodes", num t.rows.length, num t.tickets, c!"loom_a1_tickets", c!"loom_a1_visits", c!"&loom_a1_projection",
     c!"NULL", c!"NULL", c!"0", c!"0", c!"written", num t.written.length,
     c!"0", c!"3", c!"declared", num t.declared.length, c!"choices", num t.choices.length, c!"spoiled", c!"0", c!"{NULL,NULL}",
     if t.first.isSome then c!"first" else c!"NULL",
     if t.subjects = 0 then c!"NULL" else c!"loom_a1_subjects", num t.subjects, c!"NULL", c!"NULL", c!"0"] ++ c!"};",
   c!"const image *a1_image(void) { return &program; }",
   c!"A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {",
   c!"volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })",
   c!"static __attribute__((noinline)) m1_status root(run *r) {",
   c!"cell frame[" ++ num t.frame ++ c!"]={0}; activation f={.cells=frame};"] ++
  (if t.chooses then [c!"int b;"] else []) ++
  t.body.map Stmt.print ++
  [c!"}",
   c!"m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }",
   c!"const char *a1_empty(size_t i,bool read) {"] ++
  (List.range t.frame).map (fun i => c!"if(i==" ++ num i ++ c!") return read?\"empty read source " ++ cellName t.variables i ++
    c!"\":\"empty " ++ cellName t.variables i ++ c!"\";") ++
  [c!"return read?\"empty read source projection\":\"empty projection\"; }",
   c!"const char *a1_full(size_t i) {"] ++
  (List.range t.frame).map (fun i => c!"if(i==" ++ num i ++ c!") return \"full destination " ++ cellName t.variables i ++ c!"\";") ++
  [c!"return \"full destination projection\"; }",
   c!"const char *a1_cell_name(size_t call,size_t i,bool read) {",
   c!"if(i==SIZE_MAX) return a1_empty(i,read);",
   c!"switch(call) {",
   c!"} return a1_empty(i,read); }",
   c!"const char *a1_cell_full(size_t call,size_t i) {",
   c!"if(i==SIZE_MAX) return a1_full(i);",
   c!"switch(call) {",
   c!"} return a1_full(i); }"]

/-- The text, each line with its line break. -/
def CText.print (t : CText) : Chars := t.lines.flatMap (· ++ ['\n'])

/-- A name that C reads as it is written: no quotation mark, no backslash, no line break, no sign outside of ASCII. The emitter
writes others in octal; `read` refuses them. -/
def plain (s : Chars) : Bool := s.all fun c => c.isAlphanum || c == '_' || c == '.' || c == ' ' || c == '-'

def CText.plain (t : CText) : Bool :=
  LoomText.plain t.subject && LoomText.plain t.entry && LoomText.plain t.binder &&
  t.variables.all LoomText.plain && t.declared.all (LoomText.plain ·.1) && t.choices.all (LoomText.plain ·.1) &&
  t.arms.all (fun (_, l) => l.all fun (_, _, name) => LoomText.plain name) &&
  t.rows.all fun r => LoomText.plain r.occ && LoomText.plain r.place && LoomText.plain r.definition && LoomText.plain (r.label.getD [])

/-! ## From the characters to the tree: a guess, and then the comparison -/

def cut (sep : Char) : Chars → Chars → List Chars
  | [], cur => [cur.reverse]
  | c :: cs, cur => if c = sep then cur.reverse :: cut sep cs [] else cut sep cs (c :: cur)

/-- All numbers in a line. -/
def nums : Chars → Option Nat → List Nat
  | [], none => []
  | [], some n => [n]
  | c :: cs, cur =>
    if 48 ≤ c.toNat ∧ c.toNat ≤ 57 then nums cs (some (10 * cur.getD 0 + (c.toNat - 48)))
    else match cur with
      | none => nums cs none
      | some n => n :: nums cs none

def unquoted (s : Chars) : Chars := (s.drop 1).dropLast

def guessRow (l : Chars) : Option Row :=
  match cut ',' (l.drop 1) [] with
  | occ :: place :: label :: op :: _ :: _ :: parent :: position :: definition :: _ :: arity :: binding :: dest :: args :: _ :: binder :: choice :: alternative :: arms :: _ => do
    let first (s : Chars) := (nums s none).head?
    let op ← [Op.entry, .loc, .lit, .add, .sub, .compare, .letIn, .tuple, .get, .length, .cas, .analysis].find? (·.print = op)
    return { occ := unquoted occ, place := unquoted place, label := if label = c!"NULL" then none else some (unquoted label), op
             parent := ← first parent, position := ← first position, definition := unquoted definition
             arity := ← first arity, binding := ← first binding, dest := ← first dest, args := first args
             binder := ← first binder, choice := ← first choice, alternative := ← first alternative, arms := first arms }
  | _ => none

def guessStmt (l : Chars) : Option Stmt :=
  let calls (n : Nat) : List Call := [.step n, .bind n, .release n, .move n, .enter n]
  let plain : List Stmt := [.projectOrStop, .returnDone, .label, .ifFault, .abandon, .ifShort, .returnProject, .join,
    .orInvalid .releaseResult, .orStop .project]
  let numbered := (nums l none).flatMap fun n => (calls n).map .orStop ++ (calls n).map .orInvalid ++ [.sweep n, .select n, .path n]
  (plain ++ numbered).find? (·.print = l)

def guess (s : Chars) : Option CText := do
  let lines := cut '\n' s []
  let having (p : Chars) := lines.filter (p.isPrefixOf ·)
  let numbers (p : Chars) := (having p).map (nums · none)
  let names := (having c!"static const image program=").flatMap (cut '"' · [])
  let afterFrame := (lines.dropWhile fun l => !(c!"cell frame[".isPrefixOf l)).drop 1
  let inside := afterFrame.takeWhile fun l => !(c!"m1_status a1_root".isPrefixOf l)
  let armsOf (l : Chars) : List (Nat × Nat × Chars) :=
    let rec go : List Chars → List (Nat × Nat × Chars)
      | l :: n :: r => match (nums l none).reverse with
        | cell :: j :: _ => (j, cell, n) :: go r
        | _ => []
      | _ => []
    go (cut '"' l [])
  let table (p : Chars) : List (Chars × Nat) :=
    let rec pairs : List Chars → List (Chars × Nat)
      | _ :: n :: _ :: k :: l => (n, (nums k none).headD 0) :: pairs l
      | _ => []
    (having p).flatMap fun l => pairs (cut '"' l [])
  let full := (having c!"if(i==").filterMap fun l => match cut '"' l [] with
    | [_, m, _] => some (m.drop 17)     -- behind `full destination `
    | _ => none
  return {
    tickets := ← (← (numbers c!"ticket loom_a1_tickets[").head?)[1]?
    subjects := (((numbers c!"open_subject loom_a1_subjects[").head?.bind (·[1]?))).getD 0
    arms := (having c!"static const arm arms_").filterMap fun l => (nums l none).head?.map (·, armsOf l)
    tables := (numbers c!"static const size_t args_").filterMap fun l => l.head?.map (·, l.tail)
    written := (← (numbers c!"static const size_t written").head?).dropLast
    rows := ← (having c!"{\"").mapM guessRow
    declared := table c!"static const m1_choice declared", choices := table c!"static const m1_choice choices"
    first := (numbers c!"static const size_t first[").head?
    variables := (full.drop 1).filter ('.' ∈ ·)
    subject := ← names[1]?
    profile := if names[3]? = some c!"\\141\\063\\141\\055\\160\\141\\151\\162" then .a3a else .a3b
    entry := ← names[5]?
    binder := ← names[7]?
    frame := ← (← (numbers c!"cell frame[").head?).head?
    body := ← ((if inside.head? = some c!"int b;" then inside.tail else inside).dropLast).mapM guessStmt }

/-- The tree of a text. It has every character of the text, or there is none. -/
def read (text : String) : Option CText :=
  (guess text.toList).filter fun t => t.plain && t.print = text.toList

theorem read_exact {text : String} {t : CText} (h : read text = some t) : text = String.ofList t.print := by
  simp only [read, Option.filter_eq_some_iff, Bool.and_eq_true, decide_eq_true_eq] at h
  rw [h.2.2, String.ofList_toList]

theorem read_plain {text : String} {t : CText} (h : read text = some t) : t.plain = true := by
  simp only [read, Option.filter_eq_some_iff, Bool.and_eq_true] at h
  exact h.2.1

end LoomText
