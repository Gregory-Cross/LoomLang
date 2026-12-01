(* program.ml - the reference evaluator for resolved programs under a paired
   grant. See program.mli and PROGRAM-INPUT.md.

   Words used here.
   - A grant is a pair (W, C) of naturals: work and construction. Every event
     quotes a pair q, is checked against the available pair, and on payment
     debits exactly q. The first refusal ends the run.
   - A site is an occurrence of an expression inside a definition; an
     activation is one run of a definition's body, numbered from 1; a visit
     counts the reaches of a site, refused ones included.
   - A reference names a value: a pool reference names an admitted value,
     ["formed", k] names the k-th distinct tuple or case content formed in the
     run, and ["builtin", "none"] and ["builtin", "empty-tuple"] name the two
     admitted constants when no root holds their content. With admission_mode
     both constants are fixed at admission, before entry, and held from then
     on like any admitted value: an analysis selects none, and a paid
     formation of a constant's content pays in full and returns the
     constant's reference. Equal content has one reference.
   - A binder is what a local reads: a parameter, a let, a branch of an
     analysis, or a variable of a rule's head. Its identity is a structured
     value, not its written spelling. The document check resolves every
     written local to one binder, and the run compares binders only.
   - The witness of an obtained value is the paid event that stands for it: a
     read's or a formation's own commit, a call's own commit (not its body's),
     and for a let or a case analysis the witness of its body. The constant
     none that an analysis returns for a subject outside its choice has no
     paid event: its origin is the analysis itself.
   - A choice is a name with a count of cases. A tag is one case number of one
     choice of this program. A document's written choice names are resolved to
     choices and tags while it is decoded; the run compares tokens only.

   Rules (the installed evaluator pages ENTRY, LOCAL, LITERAL, ARGS, CALL, LET,
   TUPLE, CASE, LINKED-EXACT, ANALYSIS, CHOICE, MATCH and UNMATCHED).
   - Entry, local read, literal read and call quote (1,0) and take the work
     check alone.
   - A call evaluates its arguments left to right in the caller's activation,
     then quotes; payment opens a fresh activation whose parameters are bound
     by that commit.
   - A let has no event: it evaluates its initializer, binds it, and evaluates
     its body in the same activation.
   - A tuple of j fields quotes (s + j + 1, j + 1), s the sum of the fields'
     argument contributions; a case quotes (a + 2, 2), a its payload's
     contribution. The contribution of a natural is its validated width, of a
     tuple one, of the built-in none option.0(<>) one. Both take the pair
     check: work first, then construction, and a hold only when both pass.
     Every formation pays in full, also when its content already exists.
   - A case analysis has no event. It evaluates its subject; a case of its
     choice with a branch binds that branch's binder to the held reference and
     runs the branch; a case of its choice without a branch runs the else; any
     other subject gives the constant none.
   - A call to a definition with rules pays first. Then the rules are tried in
     written order, each head over the whole argument vector, and the first
     head that matches binds its variables and runs its body. With no match
     the call fails with the definition and its arguments; the failure adds
     no debit and ends the run. *)

exception Malformed of string
exception Stopped of string * Json.t * int  (* the axis, the stop, the refused visit *)

let bad fmt = Printf.ksprintf (fun m -> raise (Malformed m)) fmt

(* ---- JSON output ------------------------------------------------------- *)

let str x = Json.Str x
let i x = Json.Num (Nat.of_int x)
let pair (w, c) = Json.Arr [Json.Num w; Json.Num c]
let obj fields = Json.Dict (List.sort (fun (a, _) (b, _) -> String.compare a b) fields)
let zero = Nat.zero, Nat.zero
let one = Nat.one, Nat.zero

let emit out record =
  let b = Buffer.create 2048 in
  Json.add_to_buffer b record;
  Buffer.add_char b '\n';
  output_string out (Buffer.contents b)

(* ---- the probe's step hook --------------------------------------------- *)

(* Besides the reads of stored values (Values below), the probe image is told
   of every step that prepares or changes what a run keeps: the preparation of
   a branch map, a lookup in the content index, a write to it, and the
   creation of a stored value. Each line says what the step holds: a map's
   entries, a lookup's key and answer, a write's key and reference, a stored
   value's header and slots. A lookup reports once it has its answer; a
   write reports before it inserts. These lines are a diagnostic of this
   text, not an encoding of values.

   The regular image installs no hook, and then nothing is prepared for these
   lines: step reporting uses [if probing ()] or the probe build switch, so no member, no
   list and no function value is made, and the table that gives a token's
   tag back (it serves the lines' keys alone) does not exist. Nor is anything
   formatted on the way to a step site: what a caller passes for a line alone
   is a constant or a name the document already holds, and a text such as a
   site's joined name is made under the test. What a step site costs the
   regular image is that one test. The hook must therefore be installed
   before the document is decoded. *)
(* The probe carries one pending marker on the installed hook. Its next
   Admission value-write consumes it before the callback receives the line. *)
type step_sink = { report : Json.t -> unit; mutable tag_inserted : bool }
let step_hook : step_sink option ref = ref None
let on_step report = step_hook := Some { report; tag_inserted = false }
let probing () = match !step_hook with None -> false | Some _ -> true

let step kind members =
  match !step_hook with
  | None -> ()
  | Some sink ->
    let members =
      if Probe_switch.enabled && sink.tag_inserted then begin
        sink.tag_inserted <- false;
        ("tag_inserted", Json.Bool true) :: members
      end else members in
    sink.report (obj (("step", str kind) :: members))

(* ---- the start document ------------------------------------------------ *)

(* One choice of this program: a built-in or a declaration. *)
type choice = { c_token : int; c_name : string; c_count : Nat.t }

(* What a written choice name denotes. A name the program declares twice, or
   declares although it is built in, denotes no single choice: its count is
   unavailable. *)
type resolution = Resolved of choice | Undeclared | Unavailable

(* One token per (choice, alternative) in this admitted document.
   The display fields are shared by evidence and projection, outside the key. *)
type admitted_tag = {
  token : int;
  choice_token : int;
  display_name : string;
  alternative : Nat.t;
  count : Nat.t;
  option_zero : bool;
  fields : (string * Json.t) list;
}

type tag_resolution = Tag of admitted_tag | No_choice | No_count

type pattern =
  | Var of string                                       (* the variable's name within its rule *)
  | Con of string * Nat.t * tag_resolution * pattern list  (* choice, alternative, subpatterns *)

(* A binder's identity. [spelling] below gives its written form in a document.
   Two binders can share a spelling, so nothing after the document check
   compares spellings. *)
type binder =
  | Parameter_of of string * string       (* definition, parameter *)
  | Let_of of string * string             (* definition, the let's site *)
  | Branch_of of string * string * int    (* definition, the analysis's site, written branch position *)
  | Variable_of of string * int * string  (* definition, written rule position, the variable's name *)

(* The branch map of one analysis: for each written branch its written
   position, its case number and its body, in written order. It is prepared
   once, when the document is resolved, and retained. Admission reads its
   entries and dispatch finds a case number in them; the map is never made
   again. No other code can make one, and [prepare] reports the entries it
   retains to the step hook. The analysis's site reaches [prepare] as the two
   names the document writes, its definition and its occurrence: the site's
   own name serves the step line alone, and is joined only for that line. *)
module Branch_map : sig
  type t
  val prepare : definition:string -> occurrence:string -> (Nat.t * string) list -> t
  val entries : t -> (int * Nat.t * string) list
  val find : t -> Nat.t -> (int * string) option
end = struct
  type t = (int * Nat.t * string) list
  let prepare ~definition ~occurrence branches =
    let map = List.mapi (fun position (alternative, body) -> position, alternative, body) branches in
    if probing () then
      step "branch-map-prepare"
        [ "branches", i (List.length map);
          "entries", Json.Arr (List.map (fun (position, alternative, body) ->
            Json.Arr [i position; Json.Num alternative; str body]) map);
          "site", str (definition ^ "." ^ occurrence) ];
    map
  let entries map = map
  let rec find map alternative =
    match map with
    | [] -> None
    | (position, number, body) :: rest ->
      if Nat.equal number alternative then Some (position, body) else find rest alternative
end

(* A site's form. ['b] is what a local holds: its written spelling in a
   decoded document, its binder once the document check has resolved it. *)
type 'b node =
  | Local of 'b                      (* the binder: a parameter, a let, a branch or a rule variable *)
  | Literal of string                (* a pool reference *)
  | Call of string * string list     (* target definition, argument sites in order *)
  | Let of string * string           (* initializer site, body site *)
  | Tuple of string list             (* field sites in order *)
  | Case of string * Nat.t * tag_resolution * string  (* choice, alternative, payload site *)
  | Case_of of string * string * resolution * Branch_map.t * string option
      (* subject site, choice, the retained branch map, else *)

type rule = { patterns : pattern list; body : string }

type shape = Plain of string | Ruled of rule list  (* a root site, or rules in written order *)

type 'b definition = {
  name : string;
  parameters : string list;
  shape : shape;
  sites : (string * 'b node) list;
}

(* A catalogue entry: a natural, a tuple of pool references, or a case with
   its own choice name and count, its alternative and its payload reference. *)
type entry =
  | Nat_entry of Core.value
  | Tuple_entry of string list
  | Case_entry of string * Nat.t * Nat.t * string * resolution

type 'b start = {
  batch : string;
  id : string;
  context : (string * Json.t) list;  (* the members of start_context that the document fixes *)
  profile : string;
  program : string;
  scope : string;
  admission_mode : bool;             (* choice admission over the roots, and the structural lines *)
  rule_mode : bool;                  (* definitions by rules, and located pre-entry reports *)
  pool : (string * entry) list;
  admissions : (string * string) list;
  offered : string list;
  grant : (string * Nat.t) list;     (* the members present among W and C *)
  declarations : (string * Nat.t) list;
  tag_of : choice -> Nat.t -> admitted_tag;
  by_token : (int, admitted_tag) Hashtbl.t option;  (* a token's tag, for step lines; None without a step hook *)
  none_tag : admitted_tag;
  entry : string;
  definitions : 'b definition list;
  selection : string * string * Nat.t;
}

let builtins = ["option", Nat.of_int 2; "order", Nat.of_int 3; "truth", Nat.of_int 2]

(* The operations each paired trial descriptor has a row for. A case analysis
   has no price; it belongs to the descriptor that prices case formation. *)
let rows = function
  | "b2-pair" -> ["entry"; "local"; "literal"]
  | "b3-pair" -> ["entry"; "local"; "literal"; "call"; "let"]
  | "b4-pair" -> ["entry"; "local"; "literal"; "call"; "let"; "tuple"; "case"; "analysis"]
  | _ -> []

let fields = function Json.Dict kvs -> kvs | _ -> bad "expected an object"
let items = function Json.Arr xs -> xs | _ -> bad "expected an array"
let text = function Json.Str x -> x | _ -> bad "expected a string"
let natural = function Json.Num n -> n | _ -> bad "expected a natural"

let member name j =
  match List.assoc_opt name (fields j) with
  | Some v -> v
  | None -> bad "missing member %s" name

let only names j =
  List.iter (fun (k, _) -> if not (List.mem k names) then bad "unknown member %s" k) (fields j)

let name_ok x = x <> "" && not (String.contains x '.')

let rec distinct = function
  | [] -> true
  | x :: rest -> not (List.mem x rest) && distinct rest

let rec pattern resolve j =
  match items j with
  | [Json.Str "var"; Json.Str x] -> Var x
  | [Json.Str "con"; Json.Str choice; Json.Num alternative; Json.Arr subpatterns] ->
    Con (choice, alternative, resolve choice alternative, List.map (pattern resolve) subpatterns)
  | _ -> bad "unknown pattern form"

let node ~definition ~occurrence resolve resolve_choice j =
  match items j with
  | [Json.Str "local"; Json.Str binder] -> Local binder
  | [Json.Str "literal"; Json.Str reference] -> Literal reference
  | [Json.Str "call"; Json.Str target; Json.Arr arguments] -> Call (target, List.map text arguments)
  | [Json.Str "let"; Json.Str initializer_; Json.Str body] -> Let (initializer_, body)
  | [Json.Str "tuple"; Json.Arr members] -> Tuple (List.map text members)
  | [Json.Str "case"; Json.Str choice; Json.Num alternative; Json.Str payload] ->
    Case (choice, alternative, resolve choice alternative, payload)
  | [Json.Str "case_of"; Json.Str subject; Json.Str choice; Json.Arr branches; otherwise] ->
    let branch = function
      | Json.Arr [Json.Num alternative; Json.Str body] -> alternative, body
      | _ -> bad "a branch is [alternative, body site]"
    in
    let otherwise =
      match otherwise with
      | Json.Null -> None
      | Json.Str body -> Some body
      | _ -> bad "an else is a site or null"
    in
    (* The branch map is prepared here, once, and retained in the site. *)
    Case_of (subject, choice, resolve_choice choice,
             Branch_map.prepare ~definition ~occurrence (List.map branch branches), otherwise)
  | _ -> bad "unknown site form"

let decode document =
  let doc =
    try Json_in.parse document with Json_in.Malformed m -> bad "start document: %s" m
  in
  only ["batch"; "start"; "context"; "pool"; "admissions"; "offered"; "grant";
        "declarations"; "program"; "selection"; "admission_mode"; "rule_mode"] doc;
  let context = member "context" doc in
  only ["admission"; "admission_map"; "build"; "descriptors"; "export"; "program";
        "schedule"; "scope"] context;
  let descriptors = member "descriptors" context in
  only ["canonical"; "hash"; "profile"] descriptors;
  let word j name = text (member name j) in
  let mode name value =
    match List.assoc_opt name (fields doc) with
    | None -> false
    | Some (Json.Str x) when x = value -> true
    | Some _ -> bad "%s, when present, is %S" name value
  in
  let program = member "program" doc in
  only ["entry"; "definitions"] program;
  let declarations =
    match member "declarations" doc with
    | Json.Dict members -> List.map (fun (choice, count) -> choice, natural count) members
    | Json.Arr pairs ->
      List.map (function
        | Json.Arr [Json.Str choice; Json.Num count] -> choice, count
        | _ -> bad "a declaration is [name, count]") pairs
    | _ -> bad "declarations is an object or a list of pairs"
  in
  (* Resolution: every written choice name is replaced here, once, by the
     choice it denotes. Nothing after this function looks a choice up by name. *)
  let built_in = List.mapi (fun n (name, count) -> { c_token = n; c_name = name; c_count = count }) builtins in
  let declared =
    List.mapi (fun n (name, count) -> { c_token = List.length builtins + n; c_name = name; c_count = count })
      declarations
  in
  let resolve_choice spelling =
    match List.filter (fun c -> c.c_name = spelling) built_in,
          List.filter (fun c -> c.c_name = spelling) declared with
    | [c], [] | [], [c] -> Resolved c
    | [], [] -> Undeclared
    | _ -> Unavailable
  in
  let option_choice = List.find (fun c -> c.c_name = "option") built_in in
  let tags = Hashtbl.create 8 in
  (* From a token back to its tag: kept for the step lines' keys alone, so it
     exists only when a step hook is installed. *)
  let by_token = if probing () then Some (Hashtbl.create 8) else None in
  let tag_of choice alternative =
    let key = choice.c_token, Nat.to_decimal alternative in
    match Hashtbl.find_opt tags key with
    | Some tag -> tag
    | None ->
      let tag = {
        token = Hashtbl.length tags; choice_token = choice.c_token; display_name = choice.c_name;
        alternative; count = choice.c_count;
        option_zero = choice.c_token = option_choice.c_token && Nat.equal alternative Nat.zero;
        fields = ["alternative", Json.Num alternative; "choice", str choice.c_name; "count", Json.Num choice.c_count]
      } in
      Hashtbl.add tags key tag;
      (match by_token with Some table -> Hashtbl.add table tag.token tag | None -> ());
      tag
  in
  let resolve spelling alternative =
    match resolve_choice spelling with
    | Resolved choice -> Tag (tag_of choice alternative)
    | Undeclared -> No_choice
    | Unavailable -> No_count
  in
  let definition (name, j) =
    only ["parameters"; "root"; "rules"; "sites"] j;
    let shape =
      match List.assoc_opt "root" (fields j), List.assoc_opt "rules" (fields j) with
      | Some (Json.Str root), None -> Plain root
      | None, Some (Json.Arr rules) ->
        Ruled (List.map (fun rule ->
          only ["patterns"; "body"] rule;
          { patterns = List.map (pattern resolve) (items (member "patterns" rule));
            body = word rule "body" }) rules)
      | _ -> bad "definition %s has either a root site or a list of rules" name
    in
    { name;
      parameters = List.map text (items (member "parameters" j));
      shape;
      sites = List.map (fun (occurrence, form) ->
          occurrence, node ~definition:name ~occurrence resolve resolve_choice form)
          (fields (member "sites" j)) }
  in
  let pool_entry = function
    | Json.Num n -> Nat_entry (Core.value (Nat.to_decimal n))
    | Json.Arr [Json.Str "tuple"; Json.Arr slots] -> Tuple_entry (List.map text slots)
    | Json.Arr [Json.Str "case"; Json.Str choice; Json.Num count; Json.Num alternative; Json.Str payload] ->
      Case_entry (choice, count, alternative, payload, resolve_choice choice)
    | _ -> bad "unknown pool entry form"
  in
  let grant = member "grant" doc in
  only ["W"; "C"] grant;
  let selection =
    match items (member "selection" doc) with
    | [Json.Str d; Json.Str occurrence; Json.Num visit] -> d, occurrence, visit
    | _ -> bad "selection is [definition, occurrence, visit]"
  in
  { batch = word doc "batch";
    id = word doc "start";
    context =
      [ "admission", str (word context "admission");
        "admission_map", str (word context "admission_map");
        "build", str (word context "build");
        "descriptors", obj [ "canonical", str (word descriptors "canonical");
                             "hash", str (word descriptors "hash");
                             "profile", str (word descriptors "profile") ];
        "export", str (word context "export");
        "program", str (word context "program");
        "schedule", str (word context "schedule");
        "scope", str (word context "scope") ];
    profile = word descriptors "profile";
    program = word context "program";
    scope = word context "scope";
    admission_mode = mode "admission_mode" "program-choice-roots";
    rule_mode = mode "rule_mode" "guard-free-first-match";
    pool = List.map (fun (r, v) -> r, pool_entry v) (fields (member "pool" doc));
    admissions = List.map (fun (handle, r) -> handle, text r) (fields (member "admissions" doc));
    offered = List.map text (items (member "offered" doc));
    grant = List.map (fun (limit, v) -> limit, natural v) (fields grant);
    declarations;
    tag_of;
    by_token;
    none_tag = tag_of option_choice Nat.zero;
    entry = word program "entry";
    definitions = List.map definition (fields (member "definitions" program));
    selection }

let find_definition s name =
  match List.find_opt (fun d -> d.name = name) s.definitions with
  | Some d -> d
  | None -> bad "unknown definition %s" name

let site_node d occurrence =
  match List.assoc_opt occurrence d.sites with
  | Some n -> n
  | None -> bad "unknown site %s.%s" d.name occurrence

let site_id definition occurrence = definition ^ "." ^ occurrence

(* A binder's written form (PROGRAM-INPUT.md), which the records also show.
   It is not injective. Names have no dot, so a form has two parts or three.
   With two, a parameter and a let at an occurrence of the same name would
   share a form; the document check refuses a parameter that has a site's
   name. With three, branch 0 of an analysis at the occurrence r0 and the
   variable b0 of rule 0 are both written <definition>.r0.b0. *)
let spelling = function
  | Parameter_of (definition, parameter) -> site_id definition parameter
  | Let_of (definition, occurrence) -> site_id definition occurrence
  | Branch_of (definition, occurrence, position) ->
    site_id definition occurrence ^ ".b" ^ string_of_int position
  | Variable_of (definition, index, x) -> definition ^ ".r" ^ string_of_int index ^ "." ^ x

let rec pattern_variables = function
  | Var x -> [x]
  | Con (_, _, _, subpatterns) -> List.concat_map pattern_variables subpatterns

let kind_of = function
  | Local _ -> "local" | Literal _ -> "literal" | Call _ -> "call"
  | Let _ -> "let" | Tuple _ -> "tuple" | Case _ -> "case" | Case_of _ -> "analysis"

(* The written content of a catalogue entry, for the document check below. *)
type written =
  | Written_natural of string
  | Written_tuple of int list
  | Written_case of string * string * string * int

let walk_bound = 100_000

(* What a resolved program guarantees. A document that breaks one of these is
   not a start: it is a tool error, never a report. The answer is the start
   with every written local replaced by the binder it names. *)
let structure s =
  let context name = match List.assoc name s.context with Json.Str x -> x | _ -> "" in
  if context "export" <> "b" then bad "this increment defines export b only";
  if context "schedule" <> "no-external-interruption" then
    bad "this increment defines the schedule with no external interruption only";
  if s.scope <> "serial-root" then bad "this increment defines the serial root scope only";
  if s.rule_mode && not s.admission_mode then bad "rule_mode needs admission_mode";
  (* Choice admission, case analysis and rules are trial rules of the b4-pair
     descriptor only; no other descriptor has a page for them. *)
  if s.admission_mode && s.profile <> "b4-pair" then
    bad "admission_mode is defined for the b4-pair trial descriptor only";
  (* The catalogue is a finite acyclic graph, and it is interned by content:
     no two references hold one value. Written descriptors are compared here,
     in the document, before any run. *)
  let classes : (written, int) Hashtbl.t = Hashtbl.create 16 in
  let class_of : (string, int) Hashtbl.t = Hashtbl.create 16 in
  let rec classify path r =
    match Hashtbl.find_opt class_of r with
    | Some c -> c
    | None ->
      if List.mem r path then bad "pool reference %s holds itself" r;
      let inner = classify (r :: path) in
      let content =
        match List.assoc_opt r s.pool with
        | None -> bad "unknown pool reference %s" r
        | Some (Nat_entry v) -> Written_natural (Core.id v)
        | Some (Tuple_entry slots) -> Written_tuple (List.map inner slots)
        | Some (Case_entry (choice, count, alternative, payload, _)) ->
          Written_case (choice, Nat.to_decimal count, Nat.to_decimal alternative, inner payload)
      in
      (match Hashtbl.find_opt classes content, content with
       | Some _, Written_natural _ -> bad "two pool references hold one natural: the pool is interned by content"
       | Some _, _ -> bad "two pool references hold one value: the pool is interned by content"
       | None, _ -> ());
      let c = Hashtbl.length classes in
      Hashtbl.add classes content c;
      Hashtbl.add class_of r c;
      c
  in
  if not (distinct (List.map fst s.pool)) then bad "a pool reference is written twice";
  List.iter (fun (r, _) -> ignore (classify [] r)) s.pool;
  List.iter (fun (_, r) -> if not (List.mem_assoc r s.pool) then bad "admission to an unknown pool reference %s" r)
    s.admissions;
  if not (distinct s.offered) then bad "a handle is offered twice";
  if not s.admission_mode then begin
    List.iter (fun (r, e) ->
      match e with Nat_entry _ -> () | _ -> bad "the compound pool entry %s needs admission_mode" r) s.pool;
    if not (distinct (List.map fst s.declarations)) then bad "a choice is declared twice";
    List.iter (fun (choice, _) -> if List.mem_assoc choice builtins then bad "declaration %s repeats a built-in choice" choice)
      s.declarations
  end;
  if s.definitions = [] then bad "no definition";
  if not (distinct (List.map (fun d -> d.name) s.definitions)) then bad "a definition is written twice";
  let definitions = List.map (fun d ->
    if not (name_ok d.name) then bad "definition name %S" d.name;
    if not (distinct d.parameters) then bad "repeated parameter in %s" d.name;
    List.iter (fun p ->
      if not (name_ok p) || p = "entry" || List.mem_assoc p d.sites then bad "parameter name %S in %s" p d.name)
      d.parameters;
    List.iter (fun (occurrence, _) ->
      if not (name_ok occurrence) || occurrence = "entry" then bad "site name %S in %s" occurrence d.name)
      d.sites;
    (* First the tree: every site has one parent, and a root reaches it. A
       written local is resolved on the way against the binders in scope. It
       must spell exactly one of them: a spelling that two binders in scope
       share does not say which one the document means. *)
    let seen = Hashtbl.create 16 in
    let resolved : (string, binder) Hashtbl.t = Hashtbl.create 16 in
    let rec walk scope occurrence =
      if Hashtbl.mem seen occurrence then bad "site %s.%s has two parents" d.name occurrence;
      Hashtbl.add seen occurrence ();
      let n = site_node d occurrence in
      match n with
      | Local written ->
        (match List.sort_uniq compare (List.filter (fun binder -> spelling binder = written) scope) with
         | [binder] -> Hashtbl.add resolved occurrence binder
         | [] -> bad "unbound local %s at %s.%s" written d.name occurrence
         | _ ->
           bad "the local %s at %s.%s is the written name of two binders in scope, a branch binder and a rule variable: the written form does not tell them apart"
             written d.name occurrence)
      | Literal r -> if not (List.mem_assoc r s.pool) then bad "literal outside the pool at %s.%s" d.name occurrence
      | Call (target, arguments) ->
        if List.length arguments <> List.length (find_definition s target).parameters then
          bad "argument count at %s.%s" d.name occurrence;
        List.iter (walk scope) arguments
      | Let (initializer_, body) ->
        walk scope initializer_;
        walk (Let_of (d.name, occurrence) :: scope) body
      | Tuple members -> List.iter (walk scope) members
      | Case (_, _, _, payload) -> walk scope payload
      | Case_of (subject, _, _, branches, otherwise) ->
        if not s.admission_mode then bad "the case analysis at %s.%s needs admission_mode" d.name occurrence;
        walk scope subject;
        List.iter (fun (position, _, body) -> walk (Branch_of (d.name, occurrence, position) :: scope) body)
          (Branch_map.entries branches);
        Option.iter (walk scope) otherwise
    in
    (match d.shape with
     | Plain root -> walk (List.map (fun p -> Parameter_of (d.name, p)) d.parameters) root
     | Ruled rules ->
       if not s.rule_mode then bad "the definition %s by rules needs rule_mode" d.name;
       List.iteri (fun index rule ->
         let rec grammar = function
           | Var x -> if not (name_ok x) then bad "pattern variable name %S in %s" x d.name
           | Con (_, _, _, subpatterns) ->
             if List.length subpatterns > 1 then bad "a constructor pattern in %s holds more than one subpattern" d.name;
             List.iter grammar subpatterns
         in
         List.iter grammar rule.patterns;
         (* A rule body sees its own head's variables and nothing else. *)
         walk (List.map (fun x -> Variable_of (d.name, index, x)) (List.concat_map pattern_variables rule.patterns))
           rule.body)
         rules);
    if Hashtbl.length seen <> List.length d.sites then bad "unreachable site in %s" d.name;
    { d with sites =
        List.map (fun (occurrence, n) ->
          occurrence,
          (match n with
           | Local _ -> Local (Hashtbl.find resolved occurrence)
           | Literal r -> Literal r
           | Call (target, arguments) -> Call (target, arguments)
           | Let (initializer_, body) -> Let (initializer_, body)
           | Tuple members -> Tuple members
           | Case (choice, alternative, tag, payload) -> Case (choice, alternative, tag, payload)
           | Case_of (subject, choice, resolution, branches, otherwise) ->
             Case_of (subject, choice, resolution, branches, otherwise)))
          d.sites })
    s.definitions
  in
  let resolved name =
    match List.find_opt (fun d -> d.name = name) definitions with
    | Some d -> d
    | None -> bad "unknown definition %s" name
  in
  let entry = resolved s.entry in
  (match entry.shape with
   | Plain _ -> ()
   | Ruled _ -> bad "the entry must be a definition with a root, not one by rules");
  if List.length entry.parameters <> 1 || List.length s.offered <> 1 then
    bad "this increment defines a unary entry with one offered handle only";
  { s with definitions }

(* ---- the sites a run can reach ----------------------------------------- *)

(* A head is unconditional when it has one variable pattern for each
   parameter and its variables are distinct: it matches every argument
   vector. Selection takes the first complete match in written order
   (MATCH.md), so a rule written after the first unconditional head is never
   selected: [selectable] gives the rules up to and including that head, a
   prefix of the written rules, so a rule's position in it is its written
   position. The head's shape is tested here and not taken from admission, so
   this holds of every document.

   A site is live when some run could evaluate it: every site of a definition
   with a root, and in a definition by rules the sites under the body of a
   selectable rule. Only this text's own limits read liveness (the argument
   form pass and the two limits below): they ask what a run could demand.
   Admission reads every written head and body, live or not. *)
let unconditional d rule =
  List.length rule.patterns = List.length d.parameters
  && List.for_all (function Var _ -> true | Con _ -> false) rule.patterns
  && distinct (List.concat_map pattern_variables rule.patterns)

let rec selectable d = function
  | [] -> []
  | rule :: rest -> if unconditional d rule then [rule] else rule :: selectable d rest

let live_sites d =
  match d.shape with
  | Plain _ -> d.sites
  | Ruled rules ->
    let seen : (string, unit) Hashtbl.t = Hashtbl.create 16 in
    let rec mark occurrence =
      if not (Hashtbl.mem seen occurrence) then begin
        Hashtbl.add seen occurrence ();
        match site_node d occurrence with
        | Local _ | Literal _ -> ()
        | Call (_, arguments) -> List.iter mark arguments
        | Let (initializer_, body) -> mark initializer_; mark body
        | Tuple members -> List.iter mark members
        | Case (_, _, _, payload) -> mark payload
        | Case_of (subject, _, _, branches, otherwise) ->
          mark subject;
          List.iter (fun (_, _, body) -> mark body) (Branch_map.entries branches);
          (match otherwise with Some body -> mark body | None -> ())
      end
    in
    List.iter (fun rule -> mark rule.body) (selectable d rules);
    List.filter (fun (occurrence, _) -> Hashtbl.mem seen occurrence) d.sites

(* ---- limits on what an admitted start may run -------------------------- *)

(* Two limits of this text, not rules of the pages: each refuses a program
   whose run could ask for a record no page gives. They concern execution
   alone, so [main] applies them only to a start with no established
   pre-entry ground: a start with a ground gets its report, or the
   diagnostic of several grounds, whatever its bodies hold.

   They bind only live sites of reached definitions. A definition is reached
   when a call at a live site leads to it from the entry; a definition that
   no such call reaches runs nothing. *)
let pending_limits s =
  let resolved = find_definition s in
  let entry = resolved s.entry in
  let live = List.map (fun d -> d.name, live_sites d) s.definitions in
  let live_of d = List.assoc d.name live in
  let reached : (string, unit) Hashtbl.t = Hashtbl.create 16 in
  let rec reach = function
    | [] -> ()
    | name :: rest when Hashtbl.mem reached name -> reach rest
    | name :: rest ->
      Hashtbl.add reached name ();
      reach (List.filter_map (function _, Call (target, _) -> Some target | _ -> None) (live_of (resolved name)) @ rest)
  in
  reach [entry.name];
  let reached_definitions = List.filter (fun d -> Hashtbl.mem reached d.name) s.definitions in
  (* The constant none of an analysis has no paid event. Where a value must
     bring one - a call argument, a formation operand, an analysis subject -
     the pages give no rule for it, so such a program is not a start here. *)
  List.iter (fun d ->
    let rec may_return_none occurrence =
      match site_node d occurrence with
      | Case_of _ -> true
      | Let (_, body) -> may_return_none body
      | _ -> false
    in
    List.iter (fun (parent, n) ->
      let witnessed child =
        if may_return_none child then
          bad "site %s.%s takes %s.%s, which may return the constant none of an analysis: no witness rule covers it"
            d.name parent d.name child
      in
      match n with
      | Call (_, arguments) -> List.iter witnessed arguments
      | Tuple members -> List.iter witnessed members
      | Case (_, _, _, payload) -> witnessed payload
      | Case_of (subject, _, _, _, _) -> witnessed subject
      | Local _ | Literal _ | Let _ -> ())
      (live_of d))
    reached_definitions;
  (* An unmatched call propagates through the positions UNMATCHED.md names: an
     argument, a selected body, a caller and a let initializer. An analysis
     subject and a formation operand are not among them, and no page gives the
     record of a failure under a pending analysis or a pending formation. So
     a reached analysis whose subject, or a reached formation whose operand,
     may end in an unmatched call is not a start here.

     A call may end so when its target may: a definition none of whose rules
     has an unconditional head, or one that calls, at a live site, a
     definition that may. One kind of call is decided before entry instead.
     An argument that is a literal, or the entry's parameter when no live
     call in a reached definition targets the entry, names the same
     catalogue value in every activation. A call to a
     definition by rules with such arguments only selects the same rule in
     every run, the first whose head matches those values, as the run's
     matcher would decide it. The call is then judged by that rule's body
     alone, and it always ends unmatched when no head matches. *)
  let may_fail : (string, unit) Hashtbl.t = Hashtbl.create 16 in
  let changed = ref true in
  while !changed do
    changed := false;
    List.iter (fun d ->
      if not (Hashtbl.mem may_fail d.name) then begin
        let own = match d.shape with Ruled rules -> not (List.exists (unconditional d) rules) | Plain _ -> false in
        let calls = List.exists (fun (_, n) -> match n with Call (target, _) -> Hashtbl.mem may_fail target | _ -> false) (live_of d) in
        if own || calls then begin Hashtbl.add may_fail d.name (); changed := true end
      end) s.definitions
  done;
  let entry_is_called =
    List.exists (fun d ->
      List.exists (function _, Call (target, _) -> target = entry.name | _ -> false) (live_of d))
      reached_definitions
  in
  let fixed d occurrence =
    match site_node d occurrence with
    | Literal r -> Some r
    | Local (Parameter_of (definition, _)) when definition = entry.name && not entry_is_called ->
      List.assoc_opt (List.hd s.offered) s.admissions
    | _ -> None
  in
  (* One pattern against one catalogue value. [None]: a tag that did not
     resolve, which admission reports, so nothing is decided here. *)
  let rec fits p r =
    match p, List.assoc r s.pool with
    | Var _, _ -> Some true
    | Con (_, _, Tag expected, subpatterns), Case_entry (_, _, alternative, payload, Resolved choice) ->
      if expected.choice_token <> choice.c_token || not (Nat.equal expected.alternative alternative) then Some false
      else
        (match subpatterns with
         | [] -> Some (match List.assoc payload s.pool with Tuple_entry [] -> true | _ -> false)
         | [sub] -> fits sub payload
         | _ -> None)
    | Con (_, _, Tag _, _), (Nat_entry _ | Tuple_entry _) -> Some false
    | Con _, _ -> None
  in
  (* The body a call selects when the catalogue decides it; [Some None] when
     every head fails. *)
  let selected d target arguments =
    match (resolved target).shape with
    | Plain _ -> None
    | Ruled rules ->
      let values = List.filter_map (fixed d) arguments in
      if List.length values <> List.length arguments then None
      else
        let rec first = function
          | [] -> Some None
          | rule :: rest ->
            if List.length rule.patterns <> List.length values then None
            else
              let verdicts = List.map2 fits rule.patterns values in
              if List.mem None verdicts then None
              else if List.mem (Some false) verdicts then first rest
              else Some (Some rule.body)
        in
        first rules
  in
  let reaches d occurrence =
    (* The selected bodies already under judgement. Meeting one again adds
       nothing: a failure has a first cause, and that body is being searched. *)
    let judged : (string * string, unit) Hashtbl.t = Hashtbl.create 8 in
    let rec reaches d occurrence =
      match site_node d occurrence with
      | Local _ | Literal _ -> false
      | Call (target, arguments) ->
        List.exists (reaches d) arguments
        || (match selected d target arguments with
            | None -> Hashtbl.mem may_fail target
            | Some None -> true
            | Some (Some body) ->
              not (Hashtbl.mem judged (target, body))
              && begin
                Hashtbl.add judged (target, body) ();
                reaches (resolved target) body
              end)
      | Let (initializer_, body) -> reaches d initializer_ || reaches d body
      | Tuple members -> List.exists (reaches d) members
      | Case (_, _, _, payload) -> reaches d payload
      | Case_of (subject, _, _, branches, otherwise) ->
        reaches d subject || List.exists (fun (_, _, body) -> reaches d body) (Branch_map.entries branches)
        || (match otherwise with Some body -> reaches d body | None -> false)
    in
    reaches d occurrence
  in
  List.iter (fun d ->
    let operand occurrence child =
      if reaches d child then
        bad "the operand %s.%s of the formation at %s.%s may end in an unmatched call: the pages give no record of a failure under a pending formation"
          d.name child d.name occurrence
    in
    List.iter (fun (occurrence, n) ->
      match n with
      | Case_of (subject, _, _, _, _) when reaches d subject ->
        bad "the subject of the analysis at %s.%s may end in an unmatched call: the pages name no propagation through an analysis subject"
          d.name occurrence
      | Tuple members -> List.iter (operand occurrence) members
      | Case (_, _, _, payload) -> operand occurrence payload
      | _ -> ()) (live_of d))
    reached_definitions

(* ---- refusals before entry --------------------------------------------- *)

(* The classification before entry is one procedure in five steps, and the
   code below follows them in order.

   P0  The document is in the domain of this text: [structure] and
       [check_call_scope]. A failure is a tool error whatever else holds.
   P1  The grounds: [grounds]. Each is a complete condition on the resolved
       program, its roots or the configuration (CHOICE.md), read from the
       document alone. None reads an operand's form, a traversal or another
       ground; where a ground needs a count, the pages make an unresolved
       declaration withhold it, and that is the only dependence.
   P2  The forms: [operand_forms]. The form of a site on a call path, with
       no calculation of what a recursion returns and nothing provisional.
   P3  The kinds: [operand_forms], one walk that classifies every formation
       operand on every call path the written calls give from the entry.
   P4  The decision: [decide], one table of the number of grounds against the
       kinds present.

   The form of a value, as far as an argument contribution needs it: the
   shapes it can have when an expression returns it. Five shapes exist: a
   natural, the empty tuple, a tuple with fields, the built-in none, and any
   other case (an ordinary case). A form here is one shape, or one of two
   others. [Any_case] is a case that is either none or ordinary: option.0 of
   a payload of no established form, which is none exactly when that payload
   is the empty tuple. [Unknown] is any shape: what this text does not
   establish. *)
type form = Natural | Empty_tuple | Full_tuple | None_case | Other_case | Any_case | Unknown

(* The kind of a formation operand (P3). Covered: every shape it can have has
   an argument contribution in the descriptor. Uncovered: it is an ordinary
   case whenever it is obtained, and the descriptor has no contribution for
   one. Not established: this text does not settle which. *)
type kind = Covered | Uncovered | Not_established

let operand_kind = function
  | Natural | Empty_tuple | Full_tuple | None_case -> Covered
  | Other_case -> Uncovered
  | Any_case | Unknown -> Not_established

(* One pre-entry fault. Batches 2 to 6 report it flat; the rule trial reports
   a program subject with a separate locus. A fault has the forms the pages
   define for it. *)
type fault = { flat : Json.t option; located : Json.t option }

let flat_only report = { flat = Some report; located = None }

(* What P3 found: which kinds other than covered are present, each by the
   diagnostic of its first operand in the walk's fixed order. [first] is the
   first diagnostic of either kind; [uncovered] the first of an uncovered
   operand. Which kinds are present is a property of the program and its
   offer: the walk classifies every operand on every call path, and a form
   on a path depends on nothing the walk did before. *)
type forms = { first : string option; uncovered : string option }

let no_forms = { first = None; uncovered = None }

(* The outcome of the classification (P4). *)
type decision =
  | Enter                (* no ground, every operand covered: the limits on what may run, then the run *)
  | Unsettled of string  (* no ground, and a diagnostic of P3: the limits, then that tool error *)
  | Withheld of string   (* one ground beside an uncovered operand: that operand's tool error *)
  | Refused of fault     (* one ground: its pre-entry report *)
  | Several of int       (* several grounds: the tool error that counts them *)

(* The one table. Rows: the number of established grounds. Columns: an
   uncovered operand present; otherwise an operand of no established form
   present; otherwise neither.

     grounds   uncovered          not established    neither
     0         Unsettled first    Unsettled first    Enter
     1         Withheld           Refused            Refused
     2 or more Several            Several            Several

   No ground: a diagnostic of P3 says this text cannot settle the offer, and
   the one named is the first in the walk's order, which carries no meaning.
   One ground beside an uncovered operand: the text holds a candidate for a
   second refusal, a profile rejection whose report the pages fix for the
   frozen programs only; a report of the ground would rank it before that
   candidate, so the operand's diagnostic stays. One ground otherwise: its
   report, also beside a form that is not established, which names no
   candidate (CHOICE.md: "Independently established grounds may still be
   reported"); the start does not enter either way. Several grounds: the
   pages fix no order among them, whatever P3 found. *)
let decide grounds forms =
  match grounds, forms with
  | [], { first = None; _ } -> Enter
  | [], { first = Some diagnostic; _ } -> Unsettled diagnostic
  | [_], { uncovered = Some diagnostic; _ } -> Withheld diagnostic
  | [ground], _ -> Refused ground
  | several, _ -> Several (List.length several)

let site_json definition occurrence =
  obj ["definition", str definition; "occurrence", str occurrence; "site", str (site_id definition occurrence)]

let report category detail extra =
  obj (["category", str category; "detail", str detail] @ extra)

let selection_faults s observer =
  if observer = "ordinary" then []
  else
    let definition, occurrence, visit = s.selection in
    let selection = ["selection", Json.Arr [str definition; str occurrence; Json.Num visit]] in
    let configuration detail = [report "configuration" detail selection] in
    let structural () = [report "admission" "structural-selection" selection] in
    (* Two independent grounds: the visit, and the selected occurrence. Each
       is established on its own; a selection with both has two faults. *)
    let visit_ground =
      if Nat.equal visit Nat.zero then configuration "selection-visit-out-of-range" else []
    in
    let occurrence_ground =
      match List.find_opt (fun d -> d.name = definition) s.definitions with
      | None -> configuration "unknown-selected-occurrence"
      | Some _ when occurrence = "entry" ->
        if definition = s.entry then [] else structural ()
      | Some d ->
        match List.assoc_opt occurrence d.sites with
        | None -> configuration "unknown-selected-occurrence"
        | Some (Let _ | Case_of _) -> structural ()
        | Some _ -> []
    in
    visit_ground @ occurrence_ground

let profile_faults s =
  match rows s.profile with
  | [] -> [report "configuration" "unknown-profile" ["profile", str s.profile]]
  | available ->
    let missing =
      List.concat_map (fun d ->
        List.filter_map (fun (occurrence, n) ->
          let operation = kind_of n in
          if List.mem operation available then None
          else Some (obj ["operation", str operation; "occurrence", site_json d.name occurrence]))
          d.sites)
        s.definitions
    in
    List.map (fun operation ->
      report "profile" "missing-operation-row"
        ["profile", str s.profile; "program", str s.program; "operations", Json.Arr [operation]])
      missing

(* The rule trial prices an ordinary call of any positive arity at (1,0). *)
let check_call_scope s =
  if List.mem "call" (rows s.profile) then
    List.iter (fun d ->
      List.iter (function
        | occurrence, Call (_, []) ->
          bad "nullary call at %s.%s is outside the priced trial" d.name occurrence
        | occurrence, Call (_, _ :: _ :: _) when s.profile = "b4-pair" && not s.rule_mode ->
          bad "non-unary call at %s.%s is outside the B4 trial" d.name occurrence
        | _ -> ())
        d.sites)
      s.definitions

(* G28 in CASES-TUPLE-CASE supplies the trial's missing-contribution report:
   its program, offered a natural, is refused at the outer constructor for
   that constructor's payload, the inner case. CASE.md fixes the report "for
   these frozen programs only", from "their known natural inputs". So the
   frozen ground has two premises, and each is read from the document alone.
   The resolved program and declaration identify the program (context labels
   alone cannot establish that a document is in the frozen domain), and the
   offered handle is admitted to a natural. With both, the outer operation's
   operand is the case ch0.1 of that natural whatever the natural is, so the
   ground needs no traversal: the answer is the one operation and operand
   the report names, in the entry's own context. A document that differs in
   either premise, in a name of the program as much as in its offer, is
   outside the frozen programs, and an uncovered operand in it is a tool
   diagnostic. *)
let frozen_missing_contribution s =
  let program =
    match s.entry, s.definitions, s.declarations with
    | "d0", [d], [("ch0", count)]
      when d.name = "d0" && d.parameters = ["p0"] && d.shape = Plain "n0"
           && List.length d.sites = 3 && Nat.equal count (Nat.of_int 2) ->
      (match List.assoc_opt "n0" d.sites, List.assoc_opt "n1" d.sites, List.assoc_opt "n2" d.sites with
       | Some (Case ("ch0", outer, _, "n1")), Some (Case ("ch0", inner, _, "n2")),
         Some (Local (Parameter_of ("d0", "p0")))
         when Nat.equal outer Nat.zero && Nat.equal inner Nat.one -> Some ("n0", "n1")
       | _ -> None)
    | _ -> None
  in
  let natural_offered =
    match Option.map (fun r -> List.assoc r s.pool) (List.assoc_opt (List.hd s.offered) s.admissions) with
    | Some (Nat_entry _) -> true
    | Some (Tuple_entry _ | Case_entry _) | None -> false
  in
  if s.profile = "b4-pair" && natural_offered then program else None

(* P1. The established grounds, each from the document alone, with no
   priority among them. *)
let grounds s observer =
  let context name = match List.assoc name s.context with Json.Str x -> x | _ -> "" in
  let located category cause locus extra =
    obj ([ "category", str category; "cause", str cause; "detail", str cause; "locus", obj locus;
           "phase", str "pre-entry";
           "subject", obj ["kind", str "program"; "program", str s.program] ] @ extra)
  in
  let located_only cause locus extra = { flat = None; located = Some (located "admission" cause locus extra) } in
  let configuration =
    if List.mem_assoc "W" s.grant && List.mem_assoc "C" s.grant then []
    else [{ flat = Some (obj ["category", str "configuration"; "detail", str "missing-required-grant"]);
            located = Some (located "configuration" "missing-required-grant"
                              ["export", str (context "export"); "kind", str "export"] []) }]
  in
  let handles =
    List.filter_map (fun handle ->
      if List.mem_assoc handle s.admissions then None
      else Some { flat = Some (obj ["category", str "admission"; "detail", str "unadmitted-handle"]);
                  located = Some (located "admission" "unadmitted-handle"
                                    [ "admission_map", str (context "admission_map"); "kind", str "handle";
                                      "offered", Json.Arr (List.map str s.offered) ] []) })
      s.offered
  in
  (* CHOICE: declaration names differ from each other and from the built-ins. *)
  let declarations =
    if not s.admission_mode then []
    else
      List.concat (List.mapi (fun position (choice, _) ->
        let fault detail =
          flat_only (obj [ "category", str "admission"; "choice", str choice; "declaration_position", i position;
                           "detail", str detail; "program", str s.program ])
        in
        let earlier = List.filteri (fun n _ -> n < position) s.declarations in
        (if List.mem_assoc choice builtins then [fault "built-in-choice-redeclared"] else [])
        @ (if List.mem_assoc choice earlier then [fault "duplicate-choice-declaration"] else []))
        s.declarations)
  in
  (* CHOICE: every case at any depth of a root - the admitted input and each
     literal - has a descriptor of this program (the trial's program-only
     admission) and an alternative below its own count. A descriptor whose
     name has no single declaration establishes no domain ground. *)
  let roots =
    if not s.admission_mode then []
    else begin
      let steps = ref 0 in
      let rec check root path r =
        incr steps;
        if !steps > walk_bound then bad "the walk of the admitted roots reached its bound of %d entries" walk_bound;
        let path = path @ [r] in
        match List.assoc r s.pool with
        | Nat_entry _ -> []
        | Tuple_entry slots -> List.concat_map (check root path) slots
        | Case_entry (choice, count, alternative, payload, resolution) ->
          let fault detail =
            flat_only (obj [ "alternative", Json.Num alternative; "catalogue_reference", str r;
                             "category", str "admission"; "choice", str choice; "count", Json.Num count;
                             "detail", str detail; "path", Json.Arr (List.map str path);
                             "program", str s.program; "root", root ])
          in
          let domain =
            match resolution with
            | Resolved c when Nat.equal c.c_count count -> []
            | Unavailable -> []
            | Resolved _ | Undeclared -> [fault "choice-descriptor-outside-program"]
          in
          let range =
            if Nat.compare alternative count >= 0 then [fault "root-case-number-out-of-range"] else []
          in
          domain @ range @ check root path payload
      in
      let inputs =
        List.filter_map (fun handle ->
          Option.map (fun r -> obj ["handle", str handle; "kind", str "input"; "reference", str r], r)
            (List.assoc_opt handle s.admissions))
          s.offered
      in
      let literals =
        List.concat_map (fun d ->
          List.filter_map (function
            | occurrence, Literal r ->
              Some (obj [ "definition", str d.name; "kind", str "literal"; "occurrence", str occurrence;
                          "reference", str r; "site", str (site_id d.name occurrence) ], r)
            | _ -> None)
            d.sites)
          s.definitions
      in
      List.concat_map (fun (root, r) -> check root [] r) (inputs @ literals)
    end
  in
  let constructors =
    List.concat_map (fun d ->
      List.filter_map (fun (occurrence, n) ->
        match n with
        | Case (choice, alternative, resolved, _) ->
          let report detail extra =
            Some (flat_only (obj ([ "alternative", Json.Num alternative; "category", str "admission";
                                    "choice", str choice; "definition", str d.name; "detail", str detail;
                                    "occurrence", str occurrence; "program", str s.program;
                                    "site", str (site_id d.name occurrence) ] @ extra)))
          in
          (match resolved with
           | No_choice -> report "undeclared-choice" []
           | Tag tag when Nat.compare alternative tag.count >= 0 ->
             report "case-number-out-of-range" ["count", Json.Num tag.count]
           | Tag _ | No_count -> None)
        | _ -> None)
        d.sites)
      s.definitions
  in
  (* CHOICE: an analysis names a choice of the program; each branch number is
     below that choice's count; no two branches share a number; and without an
     else every number below the count has a branch. Two branches for one
     number need no count, so that ground is established whatever the choice
     resolves to; the grounds that use the count need a resolved choice. *)
  let analyses =
    List.concat_map (fun d ->
      List.concat_map (fun (occurrence, n) ->
        match n with
        | Case_of (_, written, resolution, branches, otherwise) ->
          let base =
            [ "category", str "admission"; "choice", str written; "definition", str d.name;
              "occurrence", str occurrence; "program", str s.program; "site", str (site_id d.name occurrence) ]
          in
          let numbered = Branch_map.entries branches in
          (* An unresolved choice leaves its count out of the fault. *)
          let count =
            match resolution with
            | Resolved choice -> ["count", Json.Num choice.c_count]
            | Undeclared | Unavailable -> []
          in
          let at detail (position, alternative) =
            flat_only (obj (base @ count @ [ "alternative", Json.Num alternative; "detail", str detail;
                                             "position", i position ]))
          in
          let repeated =
            List.filter_map (fun (position, alternative, _) ->
              if List.exists (fun (p, a, _) -> p < position && Nat.equal a alternative) numbered
              then Some (at "duplicate-branch-number" (position, alternative)) else None)
              numbered
          in
          (match resolution with
           | Unavailable -> repeated
           | Undeclared -> flat_only (obj (("detail", str "undeclared-analysis-choice") :: base)) :: repeated
           | Resolved choice ->
             let range =
               List.filter_map (fun (position, alternative, _) ->
                 if Nat.compare alternative choice.c_count >= 0
                 then Some (at "branch-number-out-of-range" (position, alternative)) else None)
                 numbered
             in
             let covered =
               List.sort_uniq Nat.compare
                 (List.filter (fun a -> Nat.compare a choice.c_count < 0)
                    (List.map (fun (_, alternative, _) -> alternative) numbered))
             in
             let coverage =
               if otherwise = None && Nat.compare (Nat.of_int (List.length covered)) choice.c_count < 0
               then [flat_only (obj (base @ count @ [ "covered", Json.Arr (List.map (fun a -> Json.Num a) covered);
                                                      "detail", str "incomplete-branch-coverage" ]))]
               else []
             in
             range @ repeated @ coverage)
        | _ -> [])
        d.sites)
      s.definitions
  in
  (* MATCH: a definition by rules has a rule; a head has one pattern per
     parameter, distinct variables, and at each constructor pattern a choice
     of the program with the alternative in range. *)
  let heads =
    List.concat_map (fun d ->
      match d.shape with
      | Plain _ -> []
      | Ruled [] -> [located_only "empty-rule-definition" ["definition", str d.name; "kind", str "definition"] []]
      | Ruled rules ->
        List.concat (List.mapi (fun index rule ->
          let head extra = ["definition", str d.name; "kind", str "rule-head"; "rule", i index] @ extra in
          let arity =
            if List.length rule.patterns = List.length d.parameters then []
            else [located_only "rule-head-arity" (head [])
                    [ "expected", i (List.length d.parameters); "observed", i (List.length rule.patterns) ]]
          in
          let bound = ref [] in
          let rec check position depth p =
            let locus = head ["parameter_position", i position; "payload_depth", i depth] in
            match p with
            | Var x ->
              if List.mem x !bound then [located_only "duplicate-pattern-variable" locus ["variable", str x]]
              else begin bound := x :: !bound; [] end
            | Con (written, alternative, resolved, subpatterns) ->
              let here =
                match resolved with
                | No_choice -> [located_only "undeclared-pattern-choice" locus ["choice", str written]]
                | Tag tag when Nat.compare alternative tag.count >= 0 ->
                  [located_only "pattern-alternative-out-of-range" locus
                     [ "alternative", Json.Num alternative; "choice", str written; "count", Json.Num tag.count ]]
                | Tag _ | No_count -> []
              in
              let inner = List.map (check position (depth + 1)) subpatterns in
              here @ List.concat inner
          in
          let positions = List.mapi (fun n p -> check (n + 1) 0 p) rule.patterns in
          arity @ List.concat positions)
          rules))
      s.definitions
  in
  (* CASE: the frozen programs' missing contribution, from the program and its
     offer alone. *)
  let frozen =
    match frozen_missing_contribution s with
    | None -> []
    | Some (operation, operand) ->
      [flat_only (report "profile" "absent-argument-contribution" [
         "call_context", Json.Arr [];
         "operand", site_json s.entry operand; "operation", site_json s.entry operation;
         "position", i 1; "profile", str s.profile; "program", str s.program ])]
  in
  configuration @ List.map flat_only (selection_faults s observer) @ handles @ declarations @ roots
  @ constructors @ analyses @ heads @ List.map flat_only (profile_faults s) @ frozen

(* The bound on the context evaluations of P2 and P3. A context that lies on
   no cycle of calls is evaluated once; one on a cycle is evaluated again on
   each call path that reaches it, and the bound is on their total. *)
let form_bound = 100_000

(* P2 and P3. This text checks argument contributions for B4 programs that
   write a formation, from the resolved syntax and the call contexts, starting
   at the entry. The obligations arise at formation operands only.

   A context is a definition with the forms of its arguments. A call path is
   the contexts entered and not yet left, from the entry down; none occurs on
   it twice.

   P2, the forms. A local has the form its binder holds: a parameter its
   argument's, a let binder its initializer's; a branch binder and a rule
   variable have no established form (this text infers nothing through a
   header test). A literal and the offered input have their root's form,
   where the catalogue establishes one (below). A tuple is the empty tuple or
   a tuple with fields. A case of a constructor the program admits is an
   ordinary case, except option.0, whose form follows its payload's: none for
   the empty tuple, an ordinary case for any other shape, none or ordinary
   where the payload has no established form. A case of a constructor the
   collector refuses, or whose choice has no single declaration, has no
   established form: no such value exists, so the text asserts nothing of its
   shape; its payload is an operand all the same. An analysis and a
   definition by rules return no established form (this text infers nothing
   of what a branch or a rule body returns). A let returns its body's form.
   A call returns what its context returns on the path extended by that
   context, with one exception, which is this text's limit on recursion: a
   call into a context that is already on the path has no established form.
   The text makes no calculation of what a recursion returns.

   So the form of a site is a function of the program, the offer and the
   path, and nothing provisional exists. What a context returned is kept for
   another call only where that cannot differ: when its evaluation met no
   context open above it, and then only for a path that holds none of the
   contexts the evaluation read. On such a path the evaluation would repeat
   step by step. On any other path the context is evaluated again.

   P3, the kinds. Every formation operand is classified on every path the
   written calls give from the entry, by the form it has there, in written
   order; the kinds present are those found on any path. A context kept as
   above is not walked again where it is reused: it would find the same. The
   walk enters a rule body only where a run could select the rule. *)
let operand_forms s =
  let has_formation =
    List.exists (fun d ->
      List.exists (function _, (Tuple _ | Case _) -> true | _ -> false) d.sites)
      s.definitions
  in
  if s.profile <> "b4-pair" || not has_formation then no_forms
  else begin
    (* A root's form is read from the catalogue only where admission holds the
       root: each case in it, at every depth, names one choice of the program
       and carries that choice's count and a number below it (CHOICE.md, the
       roots). Any other root is refused, and no form is asserted of a value
       that does not exist. The document check allows a compound entry only
       with admission_mode, so the test asks nothing outside that trial. It
       reads the catalogue and writes nothing: none is option's alternative
       zero. *)
    let held = Hashtbl.create 16 in
    let rec holds r =
      match Hashtbl.find_opt held r with
      | Some answer -> answer
      | None ->
        let answer =
          match List.assoc r s.pool with
          | Nat_entry _ -> true
          | Tuple_entry slots -> List.for_all holds slots
          | Case_entry (_, count, alternative, payload, Resolved choice) ->
            Nat.equal choice.c_count count && Nat.compare alternative count < 0 && holds payload
          | Case_entry (_, _, _, _, (Undeclared | Unavailable)) -> false
        in
        Hashtbl.add held r answer;
        answer
    in
    let root_form r =
      if not (holds r) then Unknown
      else
        match List.assoc r s.pool with
        | Nat_entry _ -> Natural
        | Tuple_entry [] -> Empty_tuple
        | Tuple_entry _ -> Full_tuple
        | Case_entry (_, _, alternative, payload, Resolved choice)
          when choice.c_token = s.none_tag.choice_token && Nat.equal alternative Nat.zero ->
          (match List.assoc payload s.pool with Tuple_entry [] -> None_case | _ -> Other_case)
        | Case_entry _ -> Other_case
    in
    (* The first diagnostic of either kind and the first of an uncovered
       operand, in the walk's order. The frozen ground's own operand is P1's,
       in the entry's own context, and is no diagnostic here. *)
    let first = ref None and uncovered = ref None in
    let note kept fmt = Printf.ksprintf (fun m -> List.iter (fun r -> if !r = None then r := Some m) kept) fmt in
    let context_text context =
      match List.rev context with
      | [] -> "entry"
      | sites -> String.concat " -> " (List.map (fun (d, o) -> site_id d o) sites)
    in
    let frozen = frozen_missing_contribution s in
    let classify context d operation operand position form =
      if context = [] && d.name = s.entry && frozen = Some (operation, operand) then ()
      else
        match operand_kind form with
        | Covered -> ()
        | Uncovered ->
          note [first; uncovered]
            "uncovered argument contribution at %s.%s, operand %s.%s (position %d), call context %s"
            d.name operation d.name operand position (context_text context)
        | Not_established ->
          note [first] "argument form not established at %s.%s, operand %s.%s (position %d), call context %s"
            d.name operation d.name operand position (context_text context)
    in
    (* The form of one site. [context] is the call sites from the entry, for
       the diagnostics; [call] answers what a call returns. *)
    let rec expression call context d env occurrence =
      match site_node d occurrence with
      | Local binder -> List.assoc binder env
      | Literal r -> root_form r
      | Call (target, arguments) ->
        let forms = in_order call context d env arguments in
        call ((d.name, occurrence) :: context) (find_definition s target) forms
      | Let (initializer_, body) ->
        let bound = expression call context d env initializer_ in
        expression call context d ((Let_of (d.name, occurrence), bound) :: env) body
      | Tuple members ->
        List.iteri (fun k member ->
          classify context d occurrence member (k + 1) (expression call context d env member)) members;
        if members = [] then Empty_tuple else Full_tuple
      | Case (_, alternative, resolved, payload) ->
        let form = expression call context d env payload in
        classify context d occurrence payload 1 form;
        (match resolved, form with
         | Tag tag, _ when Nat.compare alternative tag.count >= 0 -> Unknown
         | (No_choice | No_count), _ -> Unknown
         | Tag tag, Empty_tuple when tag.option_zero -> None_case
         | Tag tag, Unknown when tag.option_zero -> Any_case
         | Tag _, _ -> Other_case)
      | Case_of (subject, _, _, branches, otherwise) ->
        ignore (expression call context d env subject);
        List.iter (fun (position, _, body) ->
          ignore (expression call context d ((Branch_of (d.name, occurrence, position), Unknown) :: env) body))
          (Branch_map.entries branches);
        Option.iter (fun body -> ignore (expression call context d env body)) otherwise;
        Unknown
    and in_order call context d env = function
      | [] -> []
      | occurrence :: rest ->
        let form = expression call context d env occurrence in
        form :: in_order call context d env rest
    in
    (* The form one context returns. Only a selectable rule's body can run, so
       only it is read; the index is the rule's written position. *)
    let returned call context d forms =
      match d.shape with
      | Plain root ->
        let env = List.map2 (fun p form -> Parameter_of (d.name, p), form) d.parameters forms in
        expression call context d env root
      | Ruled rules ->
        List.iteri (fun index rule ->
          let env =
            List.map (fun x -> Variable_of (d.name, index, x), Unknown)
              (List.concat_map pattern_variables rule.patterns)
          in
          ignore (expression call context d env rule.body)) (selectable d rules);
        Unknown
    in
    (* [enter path context d forms] gives what the context returns on [path],
       with the contexts its evaluation read and those it met open. [kept]
       holds a context's form and the contexts read, once an evaluation of it
       met nothing open above it. Without rule_mode a call into an open
       context is also a diagnostic of a form not established, as in the
       installed text, whatever takes its result. *)
    let kept = Hashtbl.create 16 and evaluations = ref 0 in
    let rec enter path context d forms =
      let key = d.name, forms in
      if List.mem key path then begin
        if not s.rule_mode then
          note [first] "unresolved argument forms at recursive definition %s, call context %s"
            d.name (context_text context);
        Unknown, [], [key]
      end
      else
        match Hashtbl.find_opt kept key with
        | Some (form, read) when not (List.exists (fun k -> List.mem k path) read) -> form, read, []
        | _ ->
          incr evaluations;
          if !evaluations > form_bound then
            bad "the argument forms reached their bound of %d context evaluations" form_bound;
          let read = ref [key] and met = ref [] in
          let call context target forms =
            let form, r, m = enter (key :: path) context target forms in
            read := List.sort_uniq compare (r @ !read);
            met := List.sort_uniq compare (m @ !met);
            form
          in
          let form = returned call context d forms in
          let above = List.filter (fun k -> k <> key) !met in
          if above = [] then Hashtbl.replace kept key (form, !read);
          form, !read, above
    in
    let entry = find_definition s s.entry in
    (* An unadmitted handle is a ground of P1's. No input is known then, so
       the entry's parameter has no established form: the text invents no
       natural for it, and holds an uncovered contribution only where one
       stands whatever is offered. *)
    let offered =
      match List.assoc_opt (List.hd s.offered) s.admissions with
      | Some r -> root_form r
      | None -> Unknown
    in
    ignore (enter [] [] entry [offered]);
    { first = !first; uncovered = !uncovered }
  end

(* ---- the run ----------------------------------------------------------- *)

type reference = Pool of string | Formed of int | Builtin_none | Builtin_empty

exception Failed of string * reference list  (* the failing definition and its arguments in order *)

type key_header = Tuple_header | Case_header of int

let reference_json = function
  | Pool r -> str r
  | Formed k -> Json.Arr [str "formed"; i k]
  | Builtin_none -> Json.Arr [str "builtin"; str "none"]
  | Builtin_empty -> Json.Arr [str "builtin"; str "empty-tuple"]

(* What a value's header says, and the value itself: a header, its slots and,
   for a natural, its payload. A natural has no slot; a case has one.
   [contribution] is the validated argument contribution when the value has
   one, and [empty] marks the empty tuple, so a formation reads neither a
   payload nor a slot. *)
type header = Natural_node | Tuple_node of int | Case_node of admitted_tag

type stored = {
  header : header;
  slots : reference list;
  contribution : int option;
  empty : bool;
  payload : Core.value option;
}

let header_json = function
  | Natural_node -> obj ["kind", str "natural"]
  | Tuple_node arity -> obj ["arity", i arity; "kind", str "tuple"]
  | Case_node tag -> obj (("kind", str "case") :: tag.fields)

(* The run's values, by reference. Outside this module a stored value can be
   read only through the four reads below, and each of them reports to the
   probe hook before it answers: a read the hook does not see cannot be
   written against this signature. [add] and [holds] read no content; [add]
   reports the new value to the step hook before it inserts it: its header,
   its slots, a natural's payload, and the phase its caller is in. *)
module Values : sig
  type t
  val create : unit -> t
  val on_read : (Json.t -> unit) -> unit
  val add : t -> phase:string -> reference -> stored -> unit
  val holds : t -> reference -> bool
  val header : t -> phase:string -> reference -> header
  val slot : t -> phase:string -> reference -> int -> reference
  val contribution : t -> phase:string -> reference -> int option * bool
  val payload : t -> phase:string -> reference -> string
end = struct
  type t = (reference, stored) Hashtbl.t
  let create () = Hashtbl.create 16
  let hook : (Json.t -> unit) option ref = ref None
  let on_read f = hook := Some f
  let add values ~phase reference stored =
    if probing () then
      step "value-write"
        ([ "header", header_json stored.header; "phase", str phase; "reference", reference_json reference;
           "slots", Json.Arr (List.map reference_json stored.slots) ]
         @ (match stored.payload with Some v -> ["natural", Json.Num_ref (Core.id v)] | None -> []));
    Hashtbl.add values reference stored
  let holds = Hashtbl.mem
  (* [position] is a slot's position, or 0 for a read that has none: the
     line's members are made only when the read hook is installed. *)
  let read values phase access reference position =
    (match !hook with
     | None -> ()
     | Some report ->
       report (obj ([ "access", str access; "phase", str phase; "reference", reference_json reference ]
                    @ (if position > 0 then ["position", i position] else []))));
    Hashtbl.find values reference
  let header values ~phase reference = (read values phase "header" reference 0).header
  let slot values ~phase reference position =
    List.nth (read values phase "slot" reference position).slots (position - 1)
  let contribution values ~phase reference =
    let v = read values phase "contribution" reference 0 in
    v.contribution, v.empty
  let payload values ~phase reference =
    match (read values phase "natural-payload" reference 0).payload with
    | Some v -> Core.id v
    | None -> failwith "Program: payload read of a value that is no natural"
end

let on_read = Values.on_read

(* The content index: tuples and cases by header and slot references, so that
   equal content has one reference. Admission uses [find] and [admit] while
   the starting pool is built; [close] ends admission, and either of them
   after it is a fault of this text. A paid formation's Stage uses [intern]
   alone, after [close]: one query of the table and, when no node holds the
   content, one write of the reference [fresh] gives. So a formation cannot
   query twice, and cannot write over content already held. Each query
   reports to the step hook once it has its answer, and each write before it
   inserts, both with the key as [key_json] renders it from [tags], the
   decoder's table from a token to its tag, which exists only when a step
   hook is installed. *)
let key_json tags (header, slots) =
  let tag_at token =
    match tags with
    | None -> failwith "Program: a step line without the step hook's table of tags"
    | Some table ->
      (match Hashtbl.find_opt table token with
       | Some tag -> tag
       | None -> failwith "Program: a token that names no tag")
  in
  obj [ "header", header_json (match header with
                               | Tuple_header -> Tuple_node (List.length slots)
                               | Case_header token -> Case_node (tag_at token));
        "slots", Json.Arr (List.map reference_json slots) ]

module Index : sig
  type t
  type key = key_header * reference list
  val create : tags:(int, admitted_tag) Hashtbl.t option -> t
  val find : t -> key -> reference option
  val admit : t -> key -> reference -> unit
  val close : t -> unit
  val intern : t -> key -> fresh:(unit -> reference) -> bool * reference
end = struct
  type key = key_header * reference list
  type t = { table : (key, reference) Hashtbl.t; tags : (int, admitted_tag) Hashtbl.t option; mutable closed : bool }
  let create ~tags = { table = Hashtbl.create 16; tags; closed = false }
  let query index phase key =
    let found = Hashtbl.find_opt index.table key in
    if probing () then
      step "index-lookup"
        [ "found", (match found with Some reference -> reference_json reference | None -> Json.Null);
          "key", key_json index.tags key; "phase", str phase ];
    found
  let write index phase key reference =
    if probing () then
      step "index-write" ["key", key_json index.tags key; "phase", str phase; "reference", reference_json reference];
    Hashtbl.replace index.table key reference
  let find index key =
    if index.closed then failwith "Program: an admission lookup in the content index after admission";
    query index "Admission" key
  let admit index key reference =
    if index.closed then failwith "Program: an admission write to the content index after admission";
    write index "Admission" key reference
  let close index = index.closed <- true
  let intern index key ~fresh =
    if not index.closed then failwith "Program: a formation's lookup in the content index before entry";
    match query index "Stage" key with
    | Some reference -> true, reference
    | None ->
      let reference = fresh () in
      write index "Stage" key reference;
      false, reference
end

(* The two admitted constants, as references fixed at admission. *)
type constants = { c_empty : reference; c_none : reference }

type paid = { p_activation : int; p_ordinal : int; p_definition : string; p_occurrence : string; p_visit : int;
              run_token : unit ref; mutable ticket : ticket }
and ticket = Uncommitted | Available of paid | Assigned

(* Where an obtained value comes from: its paid event, or the analysis that
   returned the constant none. *)
type witness = Paid of paid | Structural of Json.t

type obtained = { reference : reference; witness : witness }

type binding =
  | Parameter of reference * int            (* bound by the commit with this ordinal *)
  | Let_bound of reference * witness * string * int * int  (* let site, activation, prefix at the binding *)
  | Selected of reference * Json.t          (* a branch binder or a rule variable, with its private evidence *)

type env = {
  activation : int;
  d : binder definition;
  bindings : (binder * binding) list;
  pending_arguments : Json.t list;      (* outermost first *)
  pending_construction : Json.t list;   (* outermost first *)
}

type ending = Returned of reference | Cut of string | Failure of string * reference list

let paid_json p =
  obj [ "activation", i p.p_activation; "commit_ordinal", i p.p_ordinal;
        "definition", str p.p_definition; "occurrence", str p.p_occurrence;
        "site", str (site_id p.p_definition p.p_occurrence); "visit", i p.p_visit ]

let paid_of o =
  match o.witness with
  | Paid p -> p
  | Structural _ -> failwith "Program: a value without a paid event where one is required"

let tag_triple tag = Json.Arr [str tag.display_name; Json.Num tag.count; Json.Num tag.alternative]

(* The starting pool: every natural of the catalogue, and the tuples and cases
   that a root - the admitted input or a literal - reaches. Admission has
   checked them; their descriptors are tags of this program. The index
   interns tuples and cases by content: a header and the slots' references.
   This is the only place that carries the document's pool into a run, and
   the only place that fixes the two admitted constants.

   The constants (ANALYSIS.md: "the bare none, the admitted constant"). Under
   admission_mode a root that holds a constant's content is that constant.
   Otherwise the constant has its reserved reference and a stored value of
   its own, made here, before entry, and the index holds it like any admitted
   value. So the run holds both constants from entry on, and a paid formation
   of the same content finds the constant (TUPLE.md, equal content: "A paid
   tuple formation whose content equals a node already held commits its full
   quote and returns that node's reference"; CASE.md applies it unchanged).
   Nothing after this function makes or changes a constant. Without
   admission_mode there is no constant, and a run's first formation of the
   empty tuple makes a node. *)
let starting_pool s =
  let values = Values.create () in
  let index = Index.create ~tags:s.by_token in
  let phase = "Admission" in
  List.iter (fun (r, e) ->
    match e with
    | Nat_entry v ->
      Values.add values ~phase (Pool r)
        { header = Natural_node; slots = []; contribution = Some (Core.width v); empty = false; payload = Some v }
    | Tuple_entry _ | Case_entry _ -> ())
    s.pool;
  let rec root r =
    if not (Values.holds values (Pool r)) then
      match List.assoc r s.pool with
      | Nat_entry _ -> ()
      | Tuple_entry slots ->
        List.iter root slots;
        let slots = List.map (fun x -> Pool x) slots in
        Values.add values ~phase (Pool r)
          { header = Tuple_node (List.length slots); slots; contribution = Some 1; empty = slots = []; payload = None };
        Index.admit index (Tuple_header, slots) (Pool r)
      | Case_entry (_, _, alternative, payload, Resolved choice) ->
        root payload;
        (* Tokens start at zero and are never removed. The probe's reverse
           table has one entry per tag, so its old size is the next fresh
           token. Both tests fold away in the regular build. *)
        let next_tag =
          if Probe_switch.enabled then
            (match s.by_token with Some tags -> Hashtbl.length tags | None -> -1)
          else -1 in
        let tag = s.tag_of choice alternative in
        let none = tag.option_zero && (match List.assoc payload s.pool with Tuple_entry [] -> true | _ -> false) in
        let stored =
          { header = Case_node tag; slots = [Pool payload]; contribution = (if none then Some 1 else None);
            empty = false; payload = None } in
        (if Probe_switch.enabled && tag.token = next_tag then
           match !step_hook with Some sink -> sink.tag_inserted <- true | None -> ());
        Values.add values ~phase (Pool r) stored;
        Index.admit index (Case_header tag.token, [Pool payload]) (Pool r)
      | Case_entry _ -> failwith "Program: an unresolved case passed admission"
  in
  List.iter (fun handle -> root (List.assoc handle s.admissions)) s.offered;
  List.iter (fun d -> List.iter (function _, Literal r -> root r | _ -> ()) d.sites) s.definitions;
  let constants =
    if not s.admission_mode then None
    else begin
      let constant key reserved stored =
        match Index.find index key with
        | Some reference -> reference
        | None ->
          Values.add values ~phase reserved stored;
          Index.admit index key reserved;
          reserved
      in
      let c_empty =
        constant (Tuple_header, []) Builtin_empty
          { header = Tuple_node 0; slots = []; contribution = Some 1; empty = true; payload = None }
      in
      let c_none =
        constant (Case_header s.none_tag.token, [c_empty]) Builtin_none
          { header = Case_node s.none_tag; slots = [c_empty]; contribution = Some 1; empty = false; payload = None }
      in
      Some { c_empty; c_none }
    end
  in
  Index.close index;
  values, index, constants

let run s observer out =
  let grant = List.assoc "W" s.grant, List.assoc "C" s.grant in
  let a : paid Core.account = Core.account grant in
  let run_token = ref () in
  let visits : (string, int) Hashtbl.t = Hashtbl.create 16 in
  let analysis_visits : (string, int) Hashtbl.t = Hashtbl.create 16 in
  let commits = ref 0 and activations = ref 0 and formed = ref 0 in
  let values, index, constants = starting_pool s in
  let header_of phase reference = Values.header values ~phase reference in
  let slot_of phase reference position = Values.slot values ~phase reference position in
  let contribution_of phase reference = Values.contribution values ~phase reference in
  let payload_of phase reference = Values.payload values ~phase reference in
  let sample = ref None in
  let selected_definition, selected_occurrence, selected_visit = s.selection in
  let choices = s.declarations @ builtins in
  let manifest =
    if not s.rule_mode then []
    else
      let coverage =
        List.filter_map (fun d ->
          match d.shape with
          | Plain _ -> None
          | Ruled rules ->
            let all_variables rule = List.for_all (function Var _ -> true | Con _ -> false) rule.patterns in
            Some (d.name, if List.exists all_variables rules then "all-variable-head" else "coverage-unestablished"))
          s.definitions
      in
      let effects =
        if List.exists (fun (_, c) -> c = "coverage-unestablished") coverage then [str "unmatched-call"] else []
      in
      [ "meaning_manifest",
        obj [ "head_coverage", obj (List.map (fun (d, c) -> d, str c) coverage);
              "possible_effects", Json.Arr effects ] ]
  in
  let start_context =
    obj (s.context
         @ [ "offered", Json.Arr (List.map str s.offered);
             "selection", Json.Arr [str selected_definition; str selected_occurrence; Json.Num selected_visit] ]
         @ (if List.mem "case" (rows s.profile)
            then ["choices", obj (List.map (fun (choice, count) -> choice, Json.Num count) choices)]
            else [])
         @ manifest)
  in
  let common = ["batch", str s.batch; "observer", str observer; "start", str s.id] in

  (* A structural line: evidence of a step that has no event and no price. *)
  let structure_line transition members =
    emit out (obj (common @ [ "kind", str "private-structure"; "start_context", start_context;
                              "transition", str transition ] @ members))
  in
  let ledger () = ["available", pair (Core.available a); "committed_prefix", i !commits] in

  (* One reached event: quote, check, and on payment hold, stage and commit.
     [activation] is None for the top entry, whose paid event belongs to
     activation 1. [stage] runs only on payment, with the commit's ordinal. *)
  let event ~definition ~occurrence ~kind ~activation ~source ~pending_arguments
      ~pending_construction ~q ~quote ~pair_check ~stage =
    let site = site_id definition occurrence in
    let visit = 1 + Option.value (Hashtbl.find_opt visits site) ~default:0 in
    Hashtbl.replace visits site visit;
    let (bw, bc) as before = Core.available a in
    let qw, qc = q in
    let prefix_before = !commits in
    let record paid ~phase ~fragments ~terminal =
      let held = if paid then [pair q] else [] in
      let cw, cc = Core.committed a in
      obj (common @ [
        "activation", (match activation with Some n -> i n | None -> Json.Null);
        "attempted_debit", (if paid then pair q else Json.Null);
        "balances_before", pair before;
        "committed_pair", pair (if paid then (Nat.add cw qw, Nat.add cc qc) else (cw, cc));
        "committed_prefix_after", i (if paid then prefix_before + 1 else prefix_before);
        "committed_prefix_before", i prefix_before;
        "debit_attempted", Json.Bool paid;
        "deficits", pair (if paid then zero else (Nat.sub_trunc qw bw, Nat.sub_trunc qc bc));
        "definition", str definition;
        "event", str kind;
        "event_debit", pair (if paid then q else zero);
        "fragments", Json.Arr fragments;
        "held_account", Json.Arr [];
        "holds_consumed", Json.Arr held;
        "holds_reached", Json.Arr held;
        "holds_released", Json.Arr [];
        "initial", pair grant;
        "kind", str "private-event";
        "latest_debit", pair (if paid then q else Core.last a);
        "occurrence", str occurrence;
        "outstanding", pair zero;
        "pending_arguments", Json.Arr pending_arguments;
        "phase", str phase;
        "request_prefix", Json.Arr [];
        "requested", pair q;
        "settled", pair (Core.available a);
        "site", str site;
        "source", source;
        "start_context", start_context;
        "terminal", terminal;
        "trail_prefix", Json.Arr [];
        "visit", i visit ]
        @ (if pending_construction = [] then []
           else ["pending_construction", Json.Arr pending_construction]))
    in
    let work_ok = Nat.compare qw bw <= 0 in
    let construction_ok = work_ok && (not pair_check || Nat.compare qc bc <= 0) in
    let check =
      if pair_check then
        obj ([ "phase", str "PairCheck"; "work_affordable", Json.Bool work_ok ]
             @ (if work_ok then ["construction_affordable", Json.Bool construction_ok] else []))
      else obj ["affordable", Json.Bool work_ok; "phase", str "WorkCheck"]
    in
    let quoted = obj (["phase", str "Quote"; "requested", pair q] @ quote) in
    let view = Core.view a site [] in
    if not (work_ok && construction_ok) then begin
      (* Work is tested first and is the primary axis when both fail. Nothing
         is held, staged or debited. *)
      let phase = if pair_check then "PairCheck" else "WorkCheck" in
      let axis = if work_ok then "construction" else "work" in
      let stop =
        obj [ "axis", str axis; "definition", str definition; "limiting_scope", str s.scope;
              "occurrence", str occurrence; "phase", str phase; "site", str site; "visit", i visit ]
      in
      Core.stop view;
      emit out (record false ~phase ~fragments:[quoted; check] ~terminal:(obj ["stop", stop]));
      raise (Stopped (axis, stop, visit))
    end else begin
      let hold = Core.hold_work view qw in
      Core.reserve view hold qc;
      let held = obj ["pair", pair q; "phase", str "Hold"; "unreserved", pair (Core.available a)] in
      let ordinal = prefix_before + 1 in
      let publication, result = stage ordinal in
      let paid = {
        p_activation = (match activation with Some n -> n | None -> 1);
        p_ordinal = ordinal; p_definition = definition; p_occurrence = occurrence; p_visit = visit;
        run_token; ticket = Uncommitted } in
      let where = paid_json paid in
      (* The record is made inside the commit, while the hold is live, and
         written once the commit stands. The ledger keeps the paid event's
         identity only, so a long run does not retain its records. *)
      let line = ref Json.Null in
      Core.commit view hold site (fun () ->
        line := record true ~phase:"Commit"
          ~fragments:[ quoted; check; held; obj (("phase", str "Stage") :: publication);
                       obj [ "debit", pair q; "paid_event", where; "phase", str "Commit";
                             "publication", obj publication ] ]
          ~terminal:(obj ["commit", where]);
        paid);
      paid.ticket <- Available paid;
      commits := ordinal;
      emit out !line;
      (* Linked-exact sampling: the selected commit's debit and the pair
         available right after it. *)
      if definition = selected_definition && occurrence = selected_occurrence
         && Nat.equal (Nat.of_int visit) selected_visit then
        sample := Some (q, Core.available a);
      paid, result
    end
  in

  let contribution_read position reference width =
    obj [ "access", str "argument-contribution"; "contribution", i width;
          "phase", str "OperandObtained"; "position", i position; "reference", reference_json reference ]
  in
  let assign p =
    match p.ticket with
    | Available committed when committed == p && p.run_token == run_token
                              && p.p_ordinal <= !commits ->
      p.ticket <- Assigned
    | _ -> failwith "Program: invalid or reused argument witness at call Quote"
  in
  let completed_argument position o =
    obj ["paid_event", paid_json (paid_of o); "position", i position; "reference", reference_json o.reference]
  in
  let completed_operand definition position (child, o) =
    obj [ "paid_event", paid_json (paid_of o); "position", i position;
          "reference", reference_json o.reference; "site", site_json definition child ]
  in

  (* The analyses whose subject is running, innermost first: the identity each
     wrote when it was entered. A cut inside a subject is recorded for each. *)
  let pending_subjects : (string * Json.t) list list ref = ref [] in

  (* The evaluator is written with an explicit continuation [k], so a run of
     any depth uses no native stack: every call below is a tail call. A refusal
     raises [Stopped] from its own site, an unmatched call [Failed]. *)
  let read env occurrence kind source reference k =
    let paid, () =
      event ~definition:env.d.name ~occurrence ~kind ~activation:(Some env.activation) ~source
        ~pending_arguments:env.pending_arguments ~pending_construction:env.pending_construction
        ~q:one ~quote:[] ~pair_check:false
        ~stage:(fun _ -> ["reference", reference_json reference], ())
    in
    k { reference; witness = Paid paid }
  in
  let rec eval env occurrence (k : obtained -> unit) : unit =
    match site_node env.d occurrence with
    | Local binder ->
      (match List.assoc binder env.bindings with
       | Parameter (reference, ordinal) ->
         read env occurrence "local"
           (obj ["binder", str (spelling binder); "bound_by_commit", i ordinal; "reference", reference_json reference])
           reference k
       | Let_bound (reference, witness, let_site, activation, prefix) ->
         let origin =
           match witness with
           | Paid p -> "initializer_paid_event", paid_json p
           | Structural origin -> "initializer_origin", origin
         in
         read env occurrence "local"
           (obj ([ "activation", i activation; "binder", str (spelling binder); origin;
                   "let_site", site_json env.d.name let_site; "reference", reference_json reference ]
                 @ (if s.admission_mode then ["bound_at_prefix", i prefix] else [])))
           reference k
       | Selected (reference, evidence) -> read env occurrence "local" evidence reference k)
    | Literal r ->
      read env occurrence "literal" (obj ["literal", str r; "reference", str r]) (Pool r) k
    | Let (initializer_, body) ->
      eval env initializer_ (fun o ->
        let prefix = !commits in
        if s.admission_mode then
          structure_line "let-extension"
            (ledger ()
             @ [ "activation", i env.activation; "binder", str (site_id env.d.name occurrence);
                 "bound_at_prefix", i prefix; "definition", str env.d.name;
                 (match o.witness with
                  | Paid p -> "initializer_paid_event", paid_json p
                  | Structural origin -> "initializer_origin", origin);
                 "let_site", site_json env.d.name occurrence; "occurrence", str occurrence;
                 "reference", reference_json o.reference; "site", str (site_id env.d.name occurrence) ]);
        let bound = Let_bound (o.reference, o.witness, occurrence, env.activation, prefix) in
        eval { env with bindings = (Let_of (env.d.name, occurrence), bound) :: env.bindings } body k)
    | Call (target, arguments) ->
      let callee = find_definition s target in
      arguments_in_order env arguments 1 []
        (fun position completed child ->
           obj [ "activation", i env.activation; "child", str child;
                 "completed", Json.Arr (List.mapi (fun n (_, o) -> completed_argument (n + 1) o) completed);
                 "definition", str env.d.name; "occurrence", str occurrence; "position", i position;
                 "site", str (site_id env.d.name occurrence); "target", str target ])
        (fun completed ->
           List.iter (fun (_, o) -> assign (paid_of o)) completed;
           let prepayment = List.mapi (fun n (_, o) -> completed_argument (n + 1) o) completed in
           (* The private matcher line of a call to a definition by rules. *)
           let selection visit members =
             structure_line "rule-selection"
               (ledger ()
                @ [ "activation", i env.activation; "definition", str env.d.name; "occurrence", str occurrence;
                    "ready_arguments", Json.Arr prepayment; "site", str (site_id env.d.name occurrence);
                    "target", str target; "visit", i visit ]
                @ members)
           in
           let paid, fresh =
             try
               event ~definition:env.d.name ~occurrence ~kind:"call" ~activation:(Some env.activation)
                 ~source:(obj [ "child_sites", Json.Arr (List.map str arguments);
                                "formals", Json.Arr (List.map (fun p -> str (site_id target p)) callee.parameters);
                                "target", str target ])
                 ~pending_arguments:env.pending_arguments ~pending_construction:env.pending_construction
                 ~q:one ~quote:["prepayment", Json.Arr prepayment] ~pair_check:false
                 ~stage:(fun ordinal ->
                   incr activations;
                   [ "activation", i !activations;
                     "bindings", Json.Arr (List.map2 (fun p (_, o) ->
                       obj [ "binder", str (site_id target p); "bound_by_commit", i ordinal;
                             "reference", reference_json o.reference ]) callee.parameters completed);
                     "definition", str target ], !activations)
             with Stopped (_, _, visit) as stop ->
               (* An unaffordable quote leaves selection unreached. *)
               (match callee.shape with
                | Ruled _ -> selection visit ["phase", str "WorkCheck"; "selection", str "unreached"]
                | Plain _ -> ());
               raise stop
           in
           (* The body runs in the fresh activation; the call's own commit is
              the witness of what it returns. *)
           let return o = k { reference = o.reference; witness = Paid paid } in
           match callee.shape with
           | Plain root ->
             let bindings =
               List.map2 (fun p (_, o) -> Parameter_of (target, p), Parameter (o.reference, paid.p_ordinal))
                 callee.parameters completed
             in
             eval { activation = fresh; d = callee; bindings;
                    pending_arguments = env.pending_arguments;
                    pending_construction = env.pending_construction }
               root return
           | Ruled rules ->
             let arguments = List.map snd completed in
             let reached members =
               selection paid.p_visit
                 ([ "call_commit_ordinal", i paid.p_ordinal; "callee_activation", i fresh;
                    "phase", str "RuleSelection" ] @ members)
             in
             let rec attempt index rejected = function
               | [] ->
                 let references = List.map (fun o -> o.reference) arguments in
                 if env.pending_construction <> [] then
                   failwith "Program: a failure under a pending formation passed the document check";
                 reached [ "failure", obj [ "argument_references", Json.Arr (List.map reference_json references);
                                            "definition", str target; "held", Json.Arr [] ];
                           "rejected", Json.Arr (List.rev rejected); "selection", str "unmatched" ];
                 raise (Failed (target, references))
               | rule :: rest ->
                 let accesses = ref [] and bound = ref [] in
                 let access name position depth reference extra =
                   accesses :=
                     obj ([ "access", str name; "parameter_position", i position; "payload_depth", i depth;
                            "phase", str "RuleSelection"; "reference", reference_json reference ] @ extra)
                     :: !accesses
                 in
                 (* One pattern against one reference: None when it matches. *)
                 let rec matches position depth p argument reference =
                   match p with
                   | Var x ->
                     let binder = Variable_of (target, index, x) in
                     let evidence =
                       obj [ "activation", i fresh; "argument_paid_event", paid_json (paid_of argument);
                             "argument_reference", reference_json argument.reference; "binder", str (spelling binder);
                             "bound_at_prefix", i paid.p_ordinal; "parameter_position", i position;
                             "payload_depth", i depth; "reference", reference_json reference; "rule", i index ]
                     in
                     bound := (binder, reference, evidence) :: !bound;
                     None
                   | Con (_, _, resolved, subpatterns) ->
                     let expected =
                       match resolved with
                       | Tag tag -> tag
                       | No_choice | No_count -> failwith "Program: an unresolved pattern passed admission"
                     in
                     let header = header_of "RuleSelection" reference in
                     access "pattern-header" position depth reference ["header", header_json header];
                     (match header with
                      | Case_node tag when tag.token = expected.token ->
                        let payload = slot_of "RuleSelection" reference 1 in
                        access "pattern-payload-reference" position depth reference
                          ["obtained_reference", reference_json payload];
                        (match subpatterns with
                         | [] ->
                           (* A constructor that holds nothing: its case holds the empty tuple. *)
                           let inner = header_of "RuleSelection" payload in
                           access "empty-payload-header" position (depth + 1) payload ["header", header_json inner];
                           (match inner with
                            | Tuple_node 0 -> None
                            | _ -> Some (obj ["payload_depth", i (depth + 1); "reason", str "non-empty-payload"]))
                         | [sub] -> matches position (depth + 1) sub argument payload
                         | _ -> failwith "Program: a malformed pattern passed the document check")
                      | Case_node tag ->
                        Some (obj [ "expected", tag_triple expected; "observed", tag_triple tag;
                                    "payload_depth", i depth; "reason", str "different-tag" ])
                      | Natural_node | Tuple_node _ ->
                        Some (obj ["payload_depth", i depth; "reason", str "non-case"]))
                 in
                 (* The whole head, in parameter order, to the first failing position. *)
                 let rec head position patterns arguments =
                   match patterns, arguments with
                   | p :: later, argument :: others ->
                     (match matches position 0 p argument argument.reference with
                      | None -> head (position + 1) later others
                      | Some failure -> Some (position, failure))
                   | _ -> None
                 in
                 let outcome = head 1 rule.patterns arguments in
                 let bound = List.rev !bound and accesses = Json.Arr (List.rev !accesses) in
                 let evidence = Json.Arr (List.map (fun (_, _, e) -> e) bound) in
                 (match outcome with
                  | Some (position, failure) ->
                    attempt (index + 1)
                      (obj [ "accesses", accesses; "discarded_bindings", evidence;
                             "failing_position", i position; "failure", failure; "rule", i index ] :: rejected)
                      rest
                  | None ->
                    reached [ "rejected", Json.Arr (List.rev rejected);
                              "selected", obj [ "accesses", accesses; "body", site_json target rule.body;
                                                "rule", i index; "substitution", evidence ];
                              "selection", str "matched" ];
                    eval { activation = fresh; d = callee;
                           bindings = List.map (fun (binder, reference, e) -> binder, Selected (reference, e)) bound;
                           pending_arguments = env.pending_arguments;
                           pending_construction = env.pending_construction }
                      rule.body return)
             in
             attempt 0 [] rules)
    | Tuple members ->
      construct env occurrence "tuple" members Tuple_header
        ["arity", i (List.length members); "kind", str "tuple"] []
        (fun slots _ ->
           { header = Tuple_node (List.length slots); slots; contribution = Some 1; empty = slots = [];
             payload = None }) k
    | Case (_, _, resolved, payload) ->
      let tag =
        match resolved with
        | Tag tag -> tag
        | No_choice | No_count -> failwith "Program: an unresolved constructor passed admission"
      in
      construct env occurrence "case" [payload] (Case_header tag.token)
        (("kind", str "case") :: tag.fields) tag.fields
        (fun slots empty_payload ->
           { header = Case_node tag; slots; empty = false; payload = None;
             contribution = (if tag.option_zero && empty_payload then Some 1 else None) }) k
    | Case_of (subject, _, resolution, branches, otherwise) ->
      let choice =
        match resolution with
        | Resolved choice -> choice
        | Undeclared | Unavailable -> failwith "Program: an unresolved analysis passed admission"
      in
      let site = site_id env.d.name occurrence in
      let visit = 1 + Option.value (Hashtbl.find_opt analysis_visits site) ~default:0 in
      Hashtbl.replace analysis_visits site visit;
      let identity =
        [ "activation", i env.activation; "choice", Json.Arr [str choice.c_name; Json.Num choice.c_count];
          "definition", str env.d.name; "occurrence", str occurrence; "site", str site;
          "subject_prefix_before", i !commits; "subject_site", site_json env.d.name subject; "visit", i visit ]
      in
      structure_line "analysis-enter" (ledger () @ identity);
      pending_subjects := identity :: !pending_subjects;
      eval env subject (fun o ->
        pending_subjects := List.tl !pending_subjects;
        let origin = paid_json (paid_of o) in
        let subject_reference = reference_json o.reference in
        let header = header_of "AnalysisSelection" o.reference in
        let read_header =
          obj ["access", str "subject-header"; "phase", str "AnalysisSelection"; "reference", subject_reference]
        in
        let select accesses selection =
          structure_line "analysis-select"
            (ledger () @ identity
             @ [ "accesses", Json.Arr accesses; "selection", obj selection; "subject_header", header_json header;
                 "subject_origin", origin; "subject_reference", subject_reference ])
        in
        match header with
        | Case_node tag when tag.choice_token = choice.c_token ->
          (* The branch map retained since the document was resolved: the case
             number's written position and body. Nothing is prepared here. *)
          (match Branch_map.find branches tag.alternative, otherwise with
           | Some (position, body), _ ->
             let payload = slot_of "AnalysisSelection" o.reference 1 in
             let binder = Branch_of (env.d.name, occurrence, position) in
             let evidence =
               obj [ "activation", i env.activation; "analysis_site", site_json env.d.name occurrence;
                     "analysis_visit", i visit; "binder", str (spelling binder); "bound_at_prefix", i !commits;
                     "branch_position", i position; "reference", reference_json payload;
                     "subject_origin", origin; "subject_reference", subject_reference ]
             in
             select
               [ read_header;
                 obj [ "access", str "payload-reference"; "obtained_reference", reference_json payload;
                       "phase", str "AnalysisSelection"; "reference", subject_reference ] ]
               [ "binding", evidence; "body", site_json env.d.name body; "kind", str "branch";
                 "position", i position ];
             eval { env with bindings = (binder, Selected (payload, evidence)) :: env.bindings } body k
           | None, Some body ->
             select [read_header] ["body", site_json env.d.name body; "kind", str "else"];
             eval env body k
           | None, None -> failwith "Program: an analysis without full coverage passed admission")
        | Case_node _ | Natural_node | Tuple_node _ ->
          (* A subject outside the analysis's choice: the constant none, fixed
             at admission. This selects its reference and touches nothing. *)
          let reference =
            match constants with
            | Some c -> c.c_none
            | None -> failwith "Program: an analysis without admission_mode passed the document check"
          in
          select [read_header] ["kind", str "Q-CaseNone"; "reference", reference_json reference];
          k { reference;
              witness = Structural (obj [ "activation", i env.activation; "definition", str env.d.name;
                                          "occurrence", str occurrence; "origin", str "Q-CaseNone";
                                          "site", str site; "visit", i visit ]) })

  (* Children in written order, each in the current activation. [frame] is the
     pending entry shown while the child at [position] is evaluated. *)
  and arguments_in_order env children position done_ frame k =
    match children with
    | [] -> k (List.rev done_)
    | child :: rest ->
      let pending = frame position (List.rev done_) child in
      let inner = { env with pending_arguments = env.pending_arguments @ [pending] } in
      eval inner child (fun o -> arguments_in_order env rest (position + 1) ((child, o) :: done_) frame k)

  and construct env occurrence kind children key_header header tag content k =
    let shown completed = List.mapi (fun n operand -> completed_operand env.d.name (n + 1) operand) completed in
    let rec obtain position reversed reads total empty_payload = function
      | child :: rest ->
        let pending =
          obj [ "activation", i env.activation; "child", str child;
                "completed", Json.Arr (shown (List.rev reversed));
                "contribution_reads", Json.Arr (List.rev reads);
                "definition", str env.d.name; "event", str kind; "occurrence", str occurrence;
                "position", i position; "site", str (site_id env.d.name occurrence) ]
        in
        let inner = { env with pending_construction = env.pending_construction @ [pending] } in
        eval inner child (fun o ->
          let width, empty = contribution_of "OperandObtained" o.reference in
          match width with
          | None -> failwith "Program: operand without admitted contribution"
          | Some width ->
            let read = contribution_read position o.reference width in
            obtain (position + 1) ((child, o) :: reversed) (read :: reads)
              (Nat.add total (Nat.of_int width)) empty rest)
      | [] ->
         let completed = List.rev reversed and j = position - 1 in
         let q =
           if kind = "tuple" then Nat.add total (Nat.of_int (j + 1)), Nat.of_int (j + 1)
           else Nat.add total (Nat.of_int 2), Nat.of_int 2
         in
         let paid, reference =
           event ~definition:env.d.name ~occurrence ~kind ~activation:(Some env.activation)
             ~source:(obj (tag @ ["operands", Json.Arr (shown completed)]))
             ~pending_arguments:env.pending_arguments ~pending_construction:env.pending_construction
             ~q ~quote:["arity", i j; "contribution_reads", Json.Arr (List.rev reads)] ~pair_check:true
             ~stage:(fun _ ->
               let slots = List.map (fun (_, o) -> o.reference) completed in
               let slot_json = Json.Arr (List.map reference_json slots) in
               let key = key_header, slots in
               (* Equal content has one reference; the formation still pays in
                  full. One query of the index decides, and only a first node
                  is written and stored. *)
               let interned, reference =
                 Index.intern index key ~fresh:(fun () -> incr formed; Formed !formed)
               in
               if not interned then Values.add values ~phase:"Stage" reference (content slots empty_payload);
               [ "header", obj header; "interned", Json.Bool interned;
                 "reference", reference_json reference; "slots", slot_json ], reference)
         in
         k { reference; witness = Paid paid }
    in
    obtain 1 [] [] Nat.zero false children
  in

  (* A cut inside a subject: each pending analysis records it, innermost
     first, and selects nothing. *)
  let subjects_cut cause =
    List.iter (fun identity -> structure_line "analysis-subject-cut" (ledger () @ identity @ [cause]))
      !pending_subjects
  in
  let result =
    try
      let entry = find_definition s s.entry in
      let root =
        match entry.shape with
        | Plain root -> root
        | Ruled _ -> failwith "Program: an entry by rules passed the document check"
      in
      let binder = Parameter_of (entry.name, List.hd entry.parameters) in
      let parameter = spelling binder in
      let handle = List.hd s.offered in
      let reference = Pool (List.assoc handle s.admissions) in
      let paid, first =
        event ~definition:entry.name ~occurrence:"entry" ~kind:"entry" ~activation:None
          ~source:(obj ["binder", str parameter; "handle", str handle; "reference", reference_json reference])
          ~pending_arguments:[] ~pending_construction:[] ~q:one ~quote:[] ~pair_check:false
          ~stage:(fun ordinal ->
            incr activations;
            [ "activation", i !activations;
              "bindings", Json.Arr [obj [ "binder", str parameter; "bound_by_commit", i ordinal;
                                          "reference", reference_json reference ]];
              "definition", str entry.name ], !activations)
      in
      let final = ref None in
      eval { activation = first; d = entry;
             bindings = [binder, Parameter (reference, paid.p_ordinal)];
             pending_arguments = []; pending_construction = [] }
        root (fun o -> final := Some o.reference);
      (match !final with
       | Some reference -> Returned reference
       | None -> failwith "Program: the body returned no value")
    with
    | Stopped (axis, stop, _) ->
      subjects_cut ("stop", stop);
      Cut axis
    | Failed (definition, arguments) ->
      if !pending_subjects <> [] then failwith "Program: a failure under a pending analysis subject passed the document check";
      Failure (definition, arguments)
  in

  (* The boundary reads what it shows: a natural's payload, and a tuple's or
     case's header and slots, to every depth. *)
  let accesses = ref [] in
  let access extra members =
    accesses := obj (["observer", str observer; "phase", str "Projection"] @ members @ extra) :: !accesses
  in
  let rec view extra reference =
    match header_of "Projection" reference with
    | Natural_node ->
      access extra ["access", str "natural-payload"; "reference", reference_json reference];
      `Natural (payload_of "Projection" reference)
    | Tuple_node arity ->
      access extra ["access", str "construction-header"; "reference", reference_json reference];
      let rec each position =
        if position > arity then []
        else let shown = slot extra reference position in shown :: each (position + 1)
      in
      `Text ("\xE2\x9F\xA8" ^ String.concat "," (each 1) ^ "\xE2\x9F\xA9")
    | Case_node tag ->
      access extra ["access", str "construction-header"; "reference", reference_json reference];
      let shown = slot extra reference 1 in
      `Text (tag.display_name ^ "." ^ Nat.to_decimal tag.alternative ^ "(" ^ shown ^ ")")
  and slot extra reference position =
    let inner = slot_of "Projection" reference position in
    access extra [ "access", str "construction-slot"; "obtained_reference", reference_json inner;
                   "position", i position; "reference", reference_json reference ];
    match view extra inner with
    | `Natural id -> String.sub id 4 (String.length id - 4)
    | `Text shown -> shown
  in
  (* A natural is shown as a number, any other value as its full text. *)
  let shown extra reference =
    match view extra reference with
    | `Natural id -> Json.Num_ref id
    | `Text shown -> str shown
  in
  let outcome =
    match result with
    | Cut axis -> ["stop", obj ["axis", str axis]]
    | Returned reference -> ["result", shown [] reference]
    | Failure (definition, arguments) ->
      let arguments = List.mapi (fun n reference -> shown ["failure_argument", i (n + 1)] reference) arguments in
      [ "failure", obj [ "held", Json.Arr [];
                         "payload", obj ["arguments", Json.Arr arguments; "definition", str definition] ] ]
  in
  let exact =
    if observer = "ordinary" then []
    else
      (* With no selected commit: no debit, and the pair available at the end,
         after any refusal's cleanup. *)
      let debit, available = match !sample with Some x -> x | None -> zero, Core.available a in
      ["available", pair available; "selected_debit", pair debit]
  in
  emit out (obj [
    "batch", str s.batch; "kind", str "public-projection"; "observer", str observer;
    "private_projection_accesses", Json.Arr (List.rev !accesses);
    "projection", obj (["later_readable_state", obj []; "public_actions", Json.Arr []] @ outcome @ exact);
    "start", str s.id ])

let main ~key ~observer document out =
  try
    if observer <> "ordinary" && observer <> "linked-exact" then bad "unknown observer %s" observer;
    let written = decode document in
    if key <> written.batch ^ "/" ^ written.id then bad "the key differs from the document's batch and start";
    let s = structure written in
    check_call_scope s;
    (* P1, then P2 and P3: neither reads the other's answer. A diagnostic of
       P3 is no ground: it says this text could not settle the offer. P4
       weighs the two. *)
    let established = grounds s observer in
    let forms = operand_forms s in
    match decide established forms with
    | Enter ->
      (* No ground: only now do the limits on what may run apply. *)
      pending_limits s;
      run s observer out
    | Unsettled diagnostic ->
      (* No ground, and no entry either. Which of this text's own limits is
         named carries no meaning; one on what may run is named first. *)
      pending_limits s;
      raise (Malformed diagnostic)
    | Withheld diagnostic -> raise (Malformed diagnostic)
    | Refused ground ->
      (* A pre-entry report: no event, no witness, no cut and no projection. *)
      let report =
        match (if s.rule_mode then ground.located else ground.flat) with
        | Some report -> report
        | None -> bad "the pages define no report of this pre-entry fault for this trial's record convention"
      in
      emit out (obj [ "batch", str s.batch; "kind", str "pre-entry"; "observer", str observer;
                      "report", report; "start", str s.id ])
    | Several count ->
      bad "the start has %d pre-entry faults; the pages fix no order among them, so no report is defined" count
  with Malformed m ->
    prerr_endline ("program: " ^ m);
    exit 2
