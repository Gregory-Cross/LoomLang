import LoomE4.Coded
/-
From a coded tree to the program, the input and the allowance: the rules of Written.lean once more, as functions that the kernel runs. Where they hand something over, the
rules hold (the theorems `…_right`). Where they hand over nothing, that means nothing.
-/
namespace LoomE4.Written.Coded
open Decode (J)

/-- What the kernel is given of a document. The pool may be a part of the document's pool: the labels that are needed. -/
structure Table where
  choices : List (Nat × Nat)
  pool : List (Nat × K)
  definitions : List (Nat × K)
  later : Bool

abbrev w_natural : Nat := 31069400252703084
abbrev w_tuple : Nat := 500186508389
abbrev w_case : Nat := 1667330917
abbrev w_local : Nat := 465725251948
abbrev w_literal : Nat := 30515246123868524
abbrev w_let : Nat := 7103860
abbrev w_call : Nat := 1667329132
abbrev w_case_of : Nat := 27973170944241510
abbrev w_prim : Nat := 1886546285
abbrev w_length : Nat := 119182899770472
abbrev w_get : Nat := 6776180
abbrev w_var : Nat := 7758194
abbrev w_con : Nat := 6516590
abbrev w_patterns : Nat := 8097881648255889011
abbrev w_body : Nat := 1651467385
abbrev w_parameters : Nat := 530702622245625667089011
abbrev w_sites : Nat := 495690474867
abbrev w_root : Nat := 1919905652
abbrev w_rules : Nat := 491596309875
abbrev w_entry : Nat := 435644822137
abbrev w_definitions : Nat := 121371430141253840138104435
abbrev w_program : Nat := 31651020194079085
abbrev w_declarations : Nat := 31071072003467530396268195443
abbrev w_pool : Nat := 1886351212
abbrev w_context : Nat := 27988542884247668
abbrev w_descriptors : Nat := 121371669517707117046231667
abbrev w_profile : Nat := 31651020176714853
abbrev w_offered : Nat := 31356312389576036
abbrev w_admissions : Nat := 459922107205288756997747
abbrev w_grant : Nat := 444300619380
abbrev w_W : Nat := 87
abbrev w_C : Nat := 67
abbrev w_schedule : Nat := 8314604121742470245
abbrev w_no_external_interruption : Nat := 2707840824536923533310044403700884570908213159243970867054
abbrev w_a4_pair : Nat := 27360442504538482

theorem n_natural : nm w_natural = "natural" := by decide +kernel
theorem n_tuple : nm w_tuple = "tuple" := by decide +kernel
theorem n_case : nm w_case = "case" := by decide +kernel
theorem n_local : nm w_local = "local" := by decide +kernel
theorem n_literal : nm w_literal = "literal" := by decide +kernel
theorem n_let : nm w_let = "let" := by decide +kernel
theorem n_call : nm w_call = "call" := by decide +kernel
theorem n_case_of : nm w_case_of = "case_of" := by decide +kernel
theorem n_prim : nm w_prim = "prim" := by decide +kernel
theorem n_length : nm w_length = "length" := by decide +kernel
theorem n_get : nm w_get = "get" := by decide +kernel
theorem n_var : nm w_var = "var" := by decide +kernel
theorem n_con : nm w_con = "con" := by decide +kernel
theorem n_patterns : nm w_patterns = "patterns" := by decide +kernel
theorem n_body : nm w_body = "body" := by decide +kernel
theorem n_parameters : nm w_parameters = "parameters" := by decide +kernel
theorem n_sites : nm w_sites = "sites" := by decide +kernel
theorem n_root : nm w_root = "root" := by decide +kernel
theorem n_rules : nm w_rules = "rules" := by decide +kernel
theorem n_entry : nm w_entry = "entry" := by decide +kernel
theorem n_definitions : nm w_definitions = "definitions" := by decide +kernel
theorem n_program : nm w_program = "program" := by decide +kernel
theorem n_declarations : nm w_declarations = "declarations" := by decide +kernel
theorem n_pool : nm w_pool = "pool" := by decide +kernel
theorem n_context : nm w_context = "context" := by decide +kernel
theorem n_descriptors : nm w_descriptors = "descriptors" := by decide +kernel
theorem n_profile : nm w_profile = "profile" := by decide +kernel
theorem n_offered : nm w_offered = "offered" := by decide +kernel
theorem n_admissions : nm w_admissions = "admissions" := by decide +kernel
theorem n_grant : nm w_grant = "grant" := by decide +kernel
theorem n_W : nm w_W = "W" := by decide +kernel
theorem n_C : nm w_C = "C" := by decide +kernel
theorem n_schedule : nm w_schedule = "schedule" := by decide +kernel
theorem n_no_external_interruption : nm w_no_external_interruption = "no-external-interruption" := by decide +kernel
theorem n_a4_pair : nm w_a4_pair = "a4-pair" := by decide +kernel

/-- Every one of a list, or nothing. -/
def every {α β : Type} (f : α → Option β) : List α → Option (List β)
  | [] => some []
  | a :: l => match f a, every f l with
    | some b, some bs => some (b :: bs)
    | _, _ => none

def label : K → Option Nat
  | .str s => some s
  | _ => none

/-- The value of a label. -/
def value (pool : List (Nat × K)) : Nat → Nat → Option Value
  | 0, _ => none
  | f + 1, r => match find pool r with
    | some (.num n) => some (.nat n)
    | some (.arr [.str t, .arr rs]) => bif Nat.beq t w_tuple then
        match every label rs with
        | some rs => (every (value pool f) rs).map .tuple
        | none => none
      else none
    | some (.arr [.str t, .str name, .num count, .num j, .str r]) => bif Nat.beq t w_case then (value pool f r).map (.case ⟨nm name, count⟩ j) else none
    | _ => none

def pick (T : Table) (name : Nat) : Option Choice :=
  match T.choices.filter fun p => Nat.beq p.1 name with
  | [p] => some ⟨nm p.1, p.2⟩
  | _ => none

/-- The one place of b in the scope. -/
def place (scope : List Nat) (b : Nat) : Option Nat :=
  match (scope.zipIdx.filter fun p => Nat.beq p.1 b).map (·.2) with
  | [i] => some i
  | _ => none

def index (definitions : List (Nat × K)) (g : Nat) : Option Nat := definitions.findIdx? fun p => Nat.beq p.1 g

def sameLetters : List Char → List Char → Bool
  | [], [] => true
  | a :: l, b :: m => Nat.beq a.toNat b.toNat && sameLetters l m
  | _, _ => false

/-- The number of a name that is put together from letters. -/
def named (cs : List Char) : Option Nat := bif sameLetters (letters (number cs)) cs then some (number cs) else none

def operation (later : Bool) (name : Nat) : Option PrimOp :=
  (([(6382692, PrimOp.add), (7566690, PrimOp.sub), (27988538521907813, PrimOp.compare)] ++ (bif later then [(6385252, PrimOp.band), (28530, PrimOp.bor), (7892850, PrimOp.bxor), (7563372, PrimOp.shl), (7563378, PrimOp.shr), (7173484, PrimOp.mul), (110404121227108, PrimOp.divmod)] else [])).find? fun p : Nat × PrimOp => Nat.beq p.1 name).map Prod.snd

/-- The branches of a case analysis, from the i-th on. -/
def arms (go : List Nat → K → Option Expr) (scope : List Nat) (own : List Char) : Nat → List K → Option (List (Nat × Expr))
  | _, [] => some []
  | i, .arr [.num j, t] :: ts => match named (own ++ ['.', 'b'] ++ Nat.toDigits 10 i) with
    | some b => match go (b :: scope) t, arms go scope own (i + 1) ts with
      | some e, some es => some ((j, e) :: es)
      | _, _ => none
    | none => none
  | _, _ => none

/-- The expression of a site. -/
def expr (T : Table) (f : Nat) (sites : List (Nat × K)) : Nat → List Nat → K → Option Expr
  | n + 1, scope, .str o => match find sites o with
    | some (.arr [.str t, .str b]) =>
      bif Nat.beq t w_local then (place scope b).map (.loc ⟨nm f, nm o⟩)
      else bif Nat.beq t w_literal then (value T.pool (T.pool.length + 1) b).map (.lit ⟨nm f, nm o⟩)
      else bif Nat.beq t w_length then (expr T f sites n scope (.str b)).map (.len ⟨nm f, nm o⟩)
      else none
    | some (.arr [.str t, .arr es]) => bif Nat.beq t w_tuple then (every (expr T f sites n scope) es).map (.tup ⟨nm f, nm o⟩) else none
    | some (.arr [.str t, .str a, .str b]) =>
      bif Nat.beq t w_get then match expr T f sites n scope (.str a), expr T f sites n scope (.str b) with
        | some a, some b => some (.get ⟨nm f, nm o⟩ a b)
        | _, _ => none
      else bif Nat.beq t w_let then match named (letters f ++ '.' :: letters o) with
        | some c => match expr T f sites n scope (.str a), expr T f sites n (c :: scope) (.str b) with
          | some a, some b => some (.letIn ⟨nm f, nm o⟩ a b)
          | _, _ => none
        | none => none
      else none
    | some (.arr [.str t, .str g, .arr es]) => match every (expr T f sites n scope) es with
      | none => none
      | some es' =>
        bif Nat.beq t w_call then (index T.definitions g).map fun i => .call ⟨nm f, nm o⟩ i es'
        else bif Nat.beq t w_prim then match operation T.later g, es' with
          | some op, [l, r] => some (.prim ⟨nm f, nm o⟩ op l r)
          | _, _ => none
        else none
    | some (.arr [.str t, .str name, .num j, .str a]) =>
      bif Nat.beq t w_case then match pick T name, expr T f sites n scope (.str a) with
        | some c, some a => some (.cas ⟨nm f, nm o⟩ c j a)
        | _, _ => none
      else none
    | some (.arr [.str t, .str a, .str name, .arr ts, els]) =>
      bif Nat.beq t w_case_of then match pick T name, expr T f sites n scope (.str a), arms (expr T f sites n) scope (letters f ++ '.' :: letters o) 0 ts with
        | some c, some a, some es => match els with
          | .null => some (.caseOf ⟨nm f, nm o⟩ a c es none)
          | els => (expr T f sites n scope els).map fun e => .caseOf ⟨nm f, nm o⟩ a c es (some e)
        | _, _, _ => none
      else none
    | _ => none
  | _, _, _ => none

def pattern (T : Table) : Nat → K → Option (Pattern × List Nat)
  | n + 1, .arr [.str t, .str x] => match n with | _ => bif Nat.beq t w_var then some (.var, [x]) else none
  | n + 1, .arr [.str t, .str name, .num j, .arr ps] => bif Nat.beq t w_con then match pick T name, ps with
      | some c, [] => some (.con0 c j, [])
      | some c, [p] => (pattern T n p).map fun r => (.con1 c j r.1, r.2)
      | _, _ => none
    else none
  | _, _ => none

def patterns (T : Table) : List K → Option (List Pattern × List Nat)
  | [] => some ([], [])
  | p :: ps => match pattern T 100 p, patterns T ps with
    | some (p, xs), some (ps, ys) => some (p :: ps, xs ++ ys)
    | _, _ => none

def once : List Nat → Bool
  | [] => true
  | x :: l => l.all (fun y => !Nat.beq x y) && once l

def rule (T : Table) (f : Nat) (sites : List (Nat × K)) (i : Nat) : K → Option Rule
  | .obj l => match find l w_patterns, find l w_body with
    | some (.arr ps), some body => match patterns T ps with
      | some (ps, xs) => bif once xs then
          match every (fun x => named (letters f ++ '.' :: 'r' :: Nat.toDigits 10 i ++ '.' :: letters x)) xs with
          | some scope => (expr T f sites (sites.length + 1) scope body).map fun e => ⟨ps, e⟩
          | none => none
        else none
      | none => none
    | _, _ => none
  | _ => none

def rules (T : Table) (f : Nat) (sites : List (Nat × K)) : Nat → List K → Option (List Rule)
  | _, [] => some []
  | i, t :: ts => match rule T f sites i t, rules T f sites (i + 1) ts with
    | some r, some rs => some (r :: rs)
    | _, _ => none

def definition (T : Table) : Nat × K → Option Def
  | (f, .obj l) => match find l w_parameters, find l w_sites with
    | some (.arr ps), some (.obj sites) => match every label ps with
      | some ps => match find l w_root with
        | some root => match every (fun p => named (letters f ++ '.' :: letters p)) ps with
          | some scope => (expr T f sites (sites.length + 1) scope root).map fun e => ⟨nm f, ps.length, .plain e⟩
          | none => none
        | none => match find l w_rules with
          | some (.arr rs) => (rules T f sites 0 rs).map fun rs => ⟨nm f, ps.length, .ruled rs⟩
          | _ => none
      | none => none
    | _, _ => none
  | _ => none

def definitions (T : Table) : List (Nat × K) → Option (List Def)
  | [] => some []
  | d :: ds => match definition T d, definitions T ds with
    | some d, some ds => some (d :: ds)
    | _, _ => none

end LoomE4.Written.Coded
