import Text.Chars
/-
The C texts that this folder can read: the function `root` and the functions `definition_N`, each a list of calls of the runtime and of
calls of one another, with one table of rows.

`print` gives the characters of a tree, `read` gives the tree of some characters. `read` accepts nothing that `print` doesn't
give back character for character (`read_exact`). So it overlooks nothing; and how it finds the tree doesn't matter.
-/
namespace LoomText4

/-! ## The trees -/

/-- What a row does: the column `op`. -/
inductive Op where
  | entry | loc | lit | call | add | sub | compare | mul | divmod | shl | shr | band | bor | bxor | letIn | tuple | get | length | cas | analysis | rules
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
  /-- of a call: the name of the called definition, and N, if the row names the array `formals_N` -/
  callee : Option (Chars × Nat)
  /-- of the rules of a definition: k, if the row names the array `heads_k`. Then `choice` is the number of parameters, `alternative` that of the rules -/
  heads : Option Nat
deriving DecidableEq, Repr

/-- One parameter's place in the head of a rule: the tags that it asks for, from outside to inside, each a number of the array `choices` and an alternative;
and the cell and the name of the variable at the end. Without a name the last payload must be the empty tuple. -/
structure Place where
  tags : List (Nat × Nat)
  cell : Nat
  name : Option Chars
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
  | opened (i : Nat)        -- a1_open(r,&f,i)
  | tail (i : Nat)          -- a1_tail(r,&f,i)
  | jump (i : Nat)          -- a1_jump(r,&f,i)
  | ret (i : Nat)           -- a1_return(r,&f,i)
  | receive (j : Nat)       -- a1_receive(r,&f,j,pass+j)
  | hand (i : Nat)          -- a1_hand(r,&f,i,pass)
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
  /-- the search among the rules, before the chain of their bodies -/
  | matching (i : Nat)
  | path (k : Nat)
  | join
  /-- the block that calls `definition_F` for row i: the cells of the arguments, and whether the array `pass` has one cell more. With `via` G it calls
  the driver `group_G`, which then calls `definition_F` -/
  | call (F i : Nat) (cells : List Nat) (spare : Bool) (via : Option Nat)
  | close
  | body
  | goBody
  | returnTrue
  | returnFalse
deriving DecidableEq, Repr

/-- One function of the text. -/
structure Fun where
  /-- N for `definition_N`, nothing for `root` -/
  number : Option Nat
  frame : Nat
  body : List Stmt
deriving DecidableEq, Repr

/-- A function `group_G`, the driver of definitions that hand calls over to one another: the places of its array `pass`, and for each row of a call that
can come to it the definition that it calls then. -/
structure Driver where
  number : Nat
  room : Nat
  ways : List (Nat × Nat)
deriving DecidableEq, Repr

structure CText where
  tickets : Nat
  /-- places of the table of the open argument sets, 0 if the text has none -/
  sets : Nat
  positions : Nat
  /-- places of the table of the choices whose subject is running, 0 if the text has none -/
  subjects : Nat
  /-- the arrays `formals_N`: the names of the parameters of definition N -/
  formals : List (Nat × List Chars)
  tables : List (Nat × List Nat)
  /-- the arrays `arms_k`: for each arm its alternative, the cell of its variable and that variable's name -/
  arms : List (Nat × List (Nat × Nat × Chars))
  /-- the arrays `tags_k` and `heads_k`: head after head, one place for each parameter -/
  heads : List (Nat × List (List Place))
  written : List Nat
  /-- the choices that the program declares, as written, and all choices by their numbers -/
  declared : List (Chars × Nat)
  choices : List (Chars × Nat)
  /-- for each row that of its site's first copy, if some site has two -/
  first : Option (List Nat)
  rows : List Row
  subject : Chars
  entry : Chars
  binder : Chars
  drivers : List Driver
  /-- the functions in the order of the text -/
  funs : List Fun
  /-- what the messages call the cells of `root`, and for the rows of the calls of a definition those of its frame -/
  names : List Chars
  shown : List (List Nat × List Chars)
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
  | .entry => c!"ENTRY" | .loc => c!"LOCAL" | .lit => c!"LITERAL" | .call => c!"CALL" | .add => c!"ADD" | .sub => c!"SUB" | .compare => c!"COMPARE"
  | .mul => c!"MUL" | .divmod => c!"DIVMOD" | .shl => c!"SHL" | .shr => c!"SHR" | .band => c!"AND" | .bor => c!"OR" | .bxor => c!"XOR"
  | .letIn => c!"LET" | .tuple => c!"TUPLE" | .get => c!"GET" | .length => c!"LENGTH" | .cas => c!"CASE"
  | .analysis => c!"ANALYSIS" | .rules => c!"RULES"

def Row.print (r : Row) : Chars :=
  c!"{" ++ commas [quoted r.occ, quoted r.place, (r.label.map quoted).getD c!"NULL", r.op.print, c!"0", c!"0",
    num r.parent, num r.position, quoted r.definition, (r.callee.map (quoted ·.1)).getD c!"NULL", num r.arity, num r.binding, num r.dest,
    (r.args.map (c!"args_" ++ num ·)).getD c!"NULL", (r.callee.map (c!"formals_" ++ num ·.2)).getD c!"NULL", num r.binder, num r.choice, num r.alternative,
    (r.arms.map (c!"arms_" ++ num ·)).getD c!"NULL", (r.heads.map (c!"heads_" ++ num ·)).getD c!"NULL"] ++ c!"},"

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
  | .opened i => c!"a1_open(r,&f," ++ num i ++ c!")"
  | .tail i => c!"a1_tail(r,&f," ++ num i ++ c!")"
  | .jump i => c!"a1_jump(r,&f," ++ num i ++ c!")"
  | .ret i => c!"a1_return(r,&f," ++ num i ++ c!")"
  | .hand i => c!"a1_hand(r,&f," ++ num i ++ c!",pass)"
  | .receive j => c!"a1_receive(r,&f," ++ num j ++ c!",pass+" ++ num j ++ c!")"

/-- What a function returns after a fault. -/
def failed (root : Bool) : Chars := if root then c!"M1_INVALID" else c!"false"

/-- `root`: does the line stand in `root`? A block that calls has more than one line. -/
def Stmt.print (root : Bool) : Stmt → Chars
  | .orStop c => c!"if(!" ++ c.print ++ c!") goto stop;"
  | .orInvalid c => c!"if(!" ++ c.print ++ c!") return " ++ failed root ++ c!";"
  | .projectOrStop => c!"if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }"
  | .returnDone => c!"return M1_DONE;"
  | .label => c!"stop:"
  | .ifFault => c!"if(r->fault) return " ++ failed root ++ c!";"
  | .sweep n => c!"for(size_t i=" ++ num n ++ c!";i-->0;) if(!a1_release(r,&f,i,true)) return " ++ failed root ++ c!";"
  | .abandon => c!"a1_abandon(r,&f);"
  | .ifShort => c!"if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }"
  | .returnProject => c!"return a1_project(r)?M1_DONE:M1_INCOMPLETE;"
  | .select i => c!"b=a1_select(r,&f," ++ num i ++ c!"); if(b<0) goto stop;"
  | .matching i => c!"b=a1_match(r,&f," ++ num i ++ c!"); if(b<0) goto stop;"
  | .path k => if k = 0 then c!"if(b==0) {" else c!"} else if(b==" ++ num k ++ c!") {"
  | .join => c!"}"
  | .call F i cells spare via =>
    c!"{ cell pass[" ++ num (cells.length + if spare then 1 else 0) ++ c!"]={" ++
      commas (cells.map (c!"frame[" ++ num · ++ c!"]") ++ if spare then [c!"{NULL,0,0}"] else []) ++ c!"};" ++ ['\n'] ++
    cells.flatMap (fun c => c!"frame[" ++ num c ++ c!"]=" ++ (if spare then c!"pass[" ++ num cells.length ++ c!"]" else c!"(cell){0}") ++ c!";" ++ ['\n']) ++
    c!"A1_GUARD(stack_call,fill();)" ++ ['\n'] ++
    c!"if(!" ++ (match via with | none => c!"definition_" ++ num F | some G => c!"group_" ++ num G) ++ c!"(r,&f," ++ num i ++ c!",pass)) goto stop; }"
  | .close => c!"a1_close(r,&f);"
  | .body => c!"body:"
  | .goBody => c!"goto body;"
  | .returnTrue => c!"return true;"
  | .returnFalse => c!"return false;"

/-- The rows of a table of choices, with its last row. -/
def tableOf (l : List (Chars × Nat)) : Chars :=
  c!"{" ++ commas (l.map (fun (n, k) => c!"{" ++ quoted n ++ c!"," ++ quoted (num k) ++ c!"}") ++ [c!"{NULL,NULL}"]) ++ c!"};"

/-- The rows of an array `heads_k`; `off` is the number of tags before. The last row is empty. -/
def placeRows (k : Nat) : List Place → (off : Nat) → List Chars
  | [], off => [c!"{tags_" ++ num k ++ c!"+" ++ num off ++ c!",0,0,NULL}"]
  | p :: ps, off => (c!"{tags_" ++ num k ++ c!"+" ++ num off ++ c!"," ++ num p.tags.length ++ c!"," ++ num p.cell ++ c!"," ++ (p.name.map quoted).getD c!"NULL" ++ c!"}") ::
      placeRows k ps (off + p.tags.length)

/-- The arrays `tags_k` and `heads_k`. -/
def headLines (k : Nat) (hs : List (List Place)) : List Chars :=
  [c!"static const struct case_tag tags_" ++ num k ++ c!"[]={" ++
     commas ((hs.flatten.flatMap Place.tags ++ [(0, 0)]).map fun (c, j) => c!"{" ++ num c ++ c!"," ++ num j ++ c!"}") ++ c!"};",
   c!"static const pattern heads_" ++ num k ++ c!"[]={" ++ commas (placeRows k hs.flatten 0) ++ c!"};"]

/-- `a4-pair`, the one profile of edition 4, in octal, as the emitter writes it. -/
def profile : Chars := c!"\"\\141\\064\\055\\160\\141\\151\\162\""

/-- A driver: its array, the copy of the arguments that it is given, and the loop over the calls that are handed over. -/
def Driver.lines (d : Driver) : List Chars :=
  [c!"static __attribute__((noinline,unused)) bool group_" ++ num d.number ++ c!"(run *r,activation *caller,size_t call,cell *given) {",
   c!"cell pass[" ++ num d.room ++ c!"];",
   c!"a1_carry(r,call,given,pass," ++ num d.room ++ c!");",
   c!"do {"] ++
  d.ways.zipIdx.map (fun ((i, F), k) => (if k = 0 then [] else c!"else ") ++ c!"if(call==" ++ num i ++ c!") { if(!definition_" ++ num F ++
    c!"(r,caller," ++ num i ++ c!",pass)) return false; }") ++
  [c!"else return a1_lost(r);", c!"} while((call=r->handed));", c!"return true; }"]

/-- Does the function need the variable `b`? -/
def Fun.chooses (g : Fun) : Bool := g.body.any fun | .select _ | .matching _ => true | _ => false

def Fun.lines (g : Fun) : List Chars :=
  (match g.number with
    | none => [c!"static __attribute__((noinline)) m1_status root(run *r) {",
        c!"cell frame[" ++ num g.frame ++ c!"]={0}; activation f={.cells=frame};"]
    | some n => [c!"static __attribute__((noinline,unused)) bool definition_" ++ num n ++ c!"(run *r,activation *caller,size_t call,cell *pass) {",
        c!"cell frame[" ++ num g.frame ++ c!"]={0};",
        c!"activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};"]) ++
  (if g.chooses then [c!"int b;"] else []) ++ g.body.map (Stmt.print g.number.isNone) ++ [c!"}"]

/-- The lines that name an empty cell, and those that name a full one. -/
def emptyLines (l : List Chars) : List Chars :=
  l.zipIdx.map fun (n, i) => c!"if(i==" ++ num i ++ c!") return read?\"empty read source " ++ n ++ c!"\":\"empty " ++ n ++ c!"\";"
def fullLines (l : List Chars) : List Chars :=
  l.zipIdx.map fun (n, i) => c!"if(i==" ++ num i ++ c!") return \"full destination " ++ n ++ c!"\";"
def cases (lines : List Chars → List Chars) (l : List (List Nat × List Chars)) : List Chars :=
  l.flatMap fun (rows, names) => rows.map (c!"case " ++ num · ++ c!":") ++ lines names ++ [c!"break;"]

/-- The rows of the definitions by rules. -/
def CText.ruled (t : CText) : List Nat := (List.range t.rows.length).filter fun i => (t.rows[i]?.map Row.op) = some .rules

def CText.lines (t : CText) : List Chars :=
  [c!"#include \"a1.h\"",
   c!"ticket loom_a1_tickets[" ++ num t.tickets ++ c!"]={0};",
   c!"uint64_t loom_a1_visits[" ++ num t.rows.length ++ c!"]={0};",
   c!"cell loom_a1_projection={0};"] ++
  (if t.sets = 0 then [] else [c!"argument_set loom_a1_sets[" ++ num t.sets ++ c!"]={0};", c!"producer loom_a1_positions[" ++ num t.positions ++ c!"]={0};"]) ++
  (if t.subjects = 0 then [] else [c!"open_subject loom_a1_subjects[" ++ num t.subjects ++ c!"]={0};"]) ++
  t.formals.map (fun (k, l) => c!"static const char *const formals_" ++ num k ++ c!"[]={" ++ commas (l.map quoted) ++ c!"};") ++
  t.tables.flatMap (fun (k, l) => (c!"static const size_t args_" ++ num k ++ c!"[]={" ++ commas (l.map num) ++ c!"};") ::
    ((t.arms.lookup k).map fun a => c!"static const arm arms_" ++ num k ++ c!"[]={" ++
      commas (a.map fun (j, cell, name) => c!"{" ++ commas [num j, num cell, quoted name] ++ c!"}") ++ c!"};").toList ++
    ((t.heads.lookup k).map (headLines k)).getD []) ++
  [c!"static const size_t written[]={" ++ commas ((t.written ++ [0]).map num) ++ c!"};",
   c!"static const m1_choice declared[]=" ++ tableOf t.declared,
   c!"static const m1_choice choices[]=" ++ tableOf t.choices,
   c!"static const char *const spoiled[]={NULL};"] ++
  (t.first.map fun l => c!"static const size_t first[]={" ++ commas (l.map num) ++ c!"};").toList ++
  (if t.ruled = [] then [] else [c!"static const size_t ruled[]={" ++ commas (t.ruled.map num) ++ c!"};"]) ++
  [c!"static const node nodes[]={"] ++
  t.rows.map Row.print ++
  [c!"};",
   c!"static const image program={" ++ commas [quoted t.subject, profile, quoted t.entry,
     quoted t.binder, c!"nodes", num t.rows.length, num t.tickets, c!"loom_a1_tickets", c!"loom_a1_visits", c!"&loom_a1_projection",
     if t.sets = 0 then c!"NULL" else c!"loom_a1_sets", if t.sets = 0 then c!"NULL" else c!"loom_a1_positions", num t.sets, num t.positions,
     c!"written", num t.written.length,
     c!"0", c!"4", c!"declared", num t.declared.length, c!"choices", num t.choices.length, c!"spoiled", c!"0", c!"{NULL,NULL}",
     if t.first.isSome then c!"first" else c!"NULL",
     if t.subjects = 0 then c!"NULL" else c!"loom_a1_subjects", num t.subjects, c!"NULL",
     if t.ruled = [] then c!"NULL" else c!"ruled", num t.ruled.length] ++ c!"};",
   c!"const image *a1_image(void) { return &program; }",
   c!"A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {",
   c!"volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })"] ++
  ((List.range t.funs.length).filter fun n => t.funs.any (·.number = some n)).map (fun n =>
    c!"static bool definition_" ++ num n ++ c!"(run *,activation *,size_t,cell *);") ++
  t.drivers.flatMap Driver.lines ++
  t.funs.flatMap Fun.lines ++
  [c!"m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }",
   c!"const char *a1_empty(size_t i,bool read) {"] ++
  emptyLines t.names ++
  [c!"return read?\"empty read source projection\":\"empty projection\"; }",
   c!"const char *a1_full(size_t i) {"] ++
  fullLines t.names ++
  [c!"return \"full destination projection\"; }",
   c!"const char *a1_cell_name(size_t call,size_t i,bool read) {",
   c!"if(i==SIZE_MAX) return a1_empty(i,read);",
   c!"switch(call) {"] ++ cases emptyLines t.shown ++
  [c!"} return a1_empty(i,read); }",
   c!"const char *a1_cell_full(size_t call,size_t i) {",
   c!"if(i==SIZE_MAX) return a1_full(i);",
   c!"switch(call) {"] ++ cases fullLines t.shown ++
  [c!"} return a1_full(i); }"]

/-- The text, each line with its line break. -/
def CText.print (t : CText) : Chars := t.lines.flatMap (· ++ ['\n'])

/-- A name that C reads as it is written: no quotation mark, no backslash, no line break, no sign outside of ASCII. The emitter
writes others in octal; `read` refuses them. -/
def plain (s : Chars) : Bool := s.all fun c => c.isAlphanum || c == '_' || c == '.' || c == ' ' || c == '-'

def CText.plain (t : CText) : Bool :=
  LoomText4.plain t.subject && LoomText4.plain t.entry && LoomText4.plain t.binder &&
  t.names.all LoomText4.plain && t.shown.all (·.2.all LoomText4.plain) && t.formals.all (·.2.all LoomText4.plain) && t.declared.all (LoomText4.plain ·.1) && t.choices.all (LoomText4.plain ·.1) &&
  t.arms.all (fun (_, l) => l.all fun (_, _, name) => LoomText4.plain name) &&
  t.heads.all (fun (_, l) => l.all fun h => h.all fun p => LoomText4.plain (p.name.getD [])) &&
  t.rows.all fun r => LoomText4.plain r.occ && LoomText4.plain r.place && LoomText4.plain r.definition && LoomText4.plain (r.label.getD []) &&
    LoomText4.plain ((r.callee.map (·.1)).getD [])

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
  | occ :: place :: label :: op :: _ :: _ :: parent :: position :: definition :: callee :: arity :: binding :: dest :: args :: formals :: binder :: choice :: alternative :: arms :: heads :: _ => do
    let first (s : Chars) := (nums s none).head?
    let op ← [Op.entry, .loc, .lit, .call, .add, .sub, .compare, .mul, .divmod, .shl, .shr, .band, .bor, .bxor, .letIn, .tuple, .get, .length, .cas, .analysis, .rules].find? (·.print = op)
    return { occ := unquoted occ, place := unquoted place, label := if label = c!"NULL" then none else some (unquoted label), op
             parent := ← first parent, position := ← first position, definition := unquoted definition
             arity := ← first arity, binding := ← first binding, dest := ← first dest, args := first args
             binder := ← first binder, choice := ← first choice, alternative := ← first alternative, arms := first arms
             callee := (first formals).map (unquoted callee, ·), heads := first heads }
  | _ => none

def guessStmt (root : Bool) (l : Chars) : Option Stmt :=
  let calls (n : Nat) : List Call := [.step n, .bind n, .release n, .move n, .enter n, .opened n, .tail n, .jump n, .ret n, .receive n, .hand n]
  let plain : List Stmt := [.projectOrStop, .returnDone, .label, .ifFault, .abandon, .ifShort, .returnProject, .join,
    .orInvalid .releaseResult, .orStop .project, .close, .body, .goBody, .returnTrue, .returnFalse]
  let numbered := (nums l none).flatMap fun n => (calls n).map .orStop ++ (calls n).map .orInvalid ++ [.sweep n, .select n, .matching n, .path n]
  (plain ++ numbered).find? (·.print root = l)

/-- The lines of a function; those of a block that calls are taken together, and `skip` counts the ones that are used up. -/
def guessBody (calleeOf : Nat → Nat) (root : Bool) : (skip : Nat) → List Chars → List (Option Stmt)
  | _, [] => []
  | skip + 1, _ :: l => guessBody calleeOf root skip l
  | 0, x :: l =>
    if c!"{ cell pass[".isPrefixOf x then
      let spare := x.contains 'N'
      let cells := ((nums x none).drop 1).take ((nums x none).headD 0 - if spare then 1 else 0)
      let last := nums (l.getD (cells.length + 1) []) none
      (match last with | F :: i :: _ => some (if c!"if(!group_".isPrefixOf (l.getD (cells.length + 1) []) then .call (calleeOf i) i cells spare (some F) else .call F i cells spare none) | _ => none) :: guessBody calleeOf root (cells.length + 2) l
    else guessStmt root x :: guessBody calleeOf root 0 l

def isRoot (l : Chars) : Bool := c!"static __attribute__((noinline)) m1_status root(".isPrefixOf l
def isDriver (l : Chars) : Bool := c!"static __attribute__((noinline,unused)) bool group_".isPrefixOf l
def isDefinition (l : Chars) : Bool := c!"static __attribute__((noinline,unused)) bool definition_".isPrefixOf l

def guessFuns (calleeOf : Nat → Nat) : List Chars → Option (List Fun)
  | [] => some []
  | x :: l =>
    if isRoot x || isDefinition x then do
      let root := isRoot x
      let inside := ((l.drop (if root then 1 else 2)).takeWhile fun y => !(isRoot y || isDefinition y || c!"m1_status a1_root".isPrefixOf y)).dropLast
      let body ← (guessBody calleeOf root 0 (if inside.head? = some c!"int b;" then inside.tail else inside)).mapM id
      let number ← (nums x none).head?
      return ⟨if root then none else some number, ← (nums (← l.head?) none).head?, body⟩ :: (← guessFuns calleeOf l)
    else guessFuns calleeOf l

def guessDrivers : List Chars → List Driver
  | [] => []
  | x :: l =>
    if isDriver x then
      { number := (nums x none).headD 0, room := (nums (l.headD []) none).headD 0
        ways := ((l.drop 3).takeWhile (!c!"else return".isPrefixOf ·)).filterMap fun y => match nums y none with | i :: F :: _ => some (i, F) | _ => none } :: guessDrivers l
    else guessDrivers l

def chunks {α} (n : Nat) : (fuel : Nat) → List α → List (List α)
  | 0, _ | _, [] => []
  | fuel + 1, l => l.take n :: chunks n fuel (l.drop n)

/-- An array `heads_k`, cut into heads of n places, with the tags of its array `tags_k`. -/
def guessHeads (tags : List (Nat × Nat)) (n : Nat) (l : Chars) : List (List Place) :=
  let places := ((cut '{' l []).drop 2).filterMap fun x =>
    let q := cut '"' x []
    match nums (q.headD []) none with
    | [_, off, depth, cell] => some ⟨(tags.drop off).take depth, cell, q[1]?⟩
    | _ => none
  chunks n places.length places.dropLast

def pairsOf : List Nat → List (Nat × Nat)
  | a :: b :: l => (a, b) :: pairsOf l
  | _ => []

/-- The name in a line for a full cell. -/
def fullName (l : Chars) : Option Chars := match cut '"' l [] with
  | [_, m, _] => some (m.drop 17)     -- behind `full destination `
  | _ => none

/-- The cases of `a1_cell_full`: the rows, the names. -/
def guessCases : List Chars → List Nat → List Chars → List (List Nat × List Chars)
  | [], _, _ => []
  | x :: l, rows, names =>
    if c!"case ".isPrefixOf x then guessCases l (rows ++ nums x none) names
    else if x = c!"break;" then (rows, names) :: guessCases l [] []
    else guessCases l rows (names ++ (fullName x).toList)

def guess (s : Chars) : Option CText := do
  let lines := cut '\n' s []
  let having (p : Chars) := lines.filter (p.isPrefixOf ·)
  let numbers (p : Chars) := (having p).map (nums · none)
  let size (p : Chars) := ((numbers p).head?.bind (·[1]?))
  let names := (having c!"static const image program=").flatMap (cut '"' · [])
  let armsOf (l : Chars) : List (Nat × Nat × Chars) :=
    let rec go : List Chars → List (Nat × Nat × Chars)
      | l :: n :: r => match (nums l none).reverse with
        | cell :: j :: _ => (j, cell, n) :: go r
        | _ => []
      | _ => []
    go (cut '"' l [])
  let quotes (l : Chars) : List Chars :=
    let rec each : List Chars → List Chars
      | _ :: n :: r => n :: each r
      | _ => []
    each (cut '"' l [])
  let table (p : Chars) : List (Chars × Nat) :=
    let rec pairs : List Chars → List (Chars × Nat)
      | _ :: n :: _ :: k :: l => (n, (nums k none).headD 0) :: pairs l
      | _ => []
    (having p).flatMap fun l => pairs (cut '"' l [])
  let rows ← (having c!"{\"").mapM guessRow
  let calleeOf (i : Nat) : Nat := ((rows[i]?.bind Row.callee).map (·.2)).getD 0
  let behindLine (x : Chars) := (lines.dropWhile (· ≠ x)).drop 1
  return {
    tickets := ← size c!"ticket loom_a1_tickets["
    sets := (size c!"argument_set loom_a1_sets[").getD 0
    positions := (size c!"producer loom_a1_positions[").getD 0
    subjects := (size c!"open_subject loom_a1_subjects[").getD 0
    formals := (having c!"static const char *const formals_").filterMap fun l => (nums l none).head?.map (·, quotes l)
    arms := (having c!"static const arm arms_").filterMap fun l => (nums l none).head?.map (·, armsOf l)
    heads := (having c!"static const pattern heads_").filterMap fun l => (nums l none).head?.map fun k =>
      (k, guessHeads (((numbers c!"static const struct case_tag tags_").find? (·.head? = some k)).elim [] (pairsOf ·.tail)) ((rows[k]?.map Row.choice).getD 0) l)
    tables := (numbers c!"static const size_t args_").filterMap fun l => l.head?.map (·, l.tail)
    written := (← (numbers c!"static const size_t written").head?).dropLast
    rows
    drivers := guessDrivers lines
    declared := table c!"static const m1_choice declared", choices := table c!"static const m1_choice choices"
    first := (numbers c!"static const size_t first[").head?
    names := ((behindLine c!"const char *a1_full(size_t i) {").takeWhile (c!"if(i==".isPrefixOf ·)).filterMap fullName
    shown := guessCases ((behindLine c!"const char *a1_cell_full(size_t call,size_t i) {").drop 2) [] []
    subject := ← names[1]?
    entry := ← names[5]?
    binder := ← names[7]?
    funs := ← guessFuns calleeOf lines }

/-- The tree of a text. It has every character of the text, or there is none. -/
def read (text : String) : Option CText :=
  (guess text.toList).filter fun t => t.plain && t.print = text.toList

theorem read_exact {text : String} {t : CText} (h : read text = some t) : text = String.ofList t.print := by
  simp only [read, Option.filter_eq_some_iff, Bool.and_eq_true, decide_eq_true_eq] at h
  rw [h.2.2, String.ofList_toList]

theorem read_plain {text : String} {t : CText} (h : read text = some t) : t.plain = true := by
  simp only [read, Option.filter_eq_some_iff, Bool.and_eq_true] at h
  exact h.2.1

end LoomText4
