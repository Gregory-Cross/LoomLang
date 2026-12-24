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
     no debit and ends the run.
   - A start with a reading (FUELED-RUN.md) admits metered addition on a1-add-pair, or subtraction
     and, on b13-pair only, the counted loop. Arithmetic quotes its work from the two operand
     widths, holds that work while it measures the result, and takes the
     construction check on the measured width. A loop's entry and its bound
     have no price. The charge before one pass through its body, a turn, has
     no price in b13-pair: reading A ends a run that reaches one at a
     conditional boundary, and reading B refuses the program before entry. *)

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

exception Delivery
exception Storage of string
let serialize buffer record =
  Buffer.clear buffer;
  Json.add_to_buffer buffer record;
  Buffer.add_char buffer '\n';
  Buffer.contents buffer
let deliver chan bytes =
  try output_string chan bytes; flush chan with Sys_error _ -> raise Delivery
let busy = ref false
let strict_output = ref false
let sending_strictly () = !strict_output
let emit out record =
  let b = Buffer.create 2048 in
  Json.add_to_buffer b record;
  Buffer.add_char b '\n';
  if !strict_output then deliver out (Buffer.contents b) else output_string out (Buffer.contents b)

(* ---- the probe's step hook --------------------------------------------- *)

(* Besides the reads of stored values (Values below), the probe image is told
   of every step that prepares or changes what a run keeps: the preparation of
   a branch map, a lookup in the content index, a write to it, and the
   creation of a stored value. Each line says what the step holds: a map's
   entries, a lookup's key and answer, a write's key and reference, a stored
   value's header and slots. A lookup reports once it has its answer; a
   write reports before it inserts. These lines are a diagnostic of this
   text, not an encoding of values.

   Staging removes hook state, registration, tests and diagnostic-only
   arguments from the regular profile. The probe installs its hook before
   decoding the document so each reached preparation can be observed. *)
(* The probe carries one pending marker on the installed hook. Its next
   Admission value-write consumes it before the callback receives the line. *)
(* probe only *)type step_sink = { report : Json.t -> unit; mutable tag_inserted : bool }
let step_hook : step_sink option ref = ref None
let on_step report = if !busy then invalid_arg "active probe"; step_hook := Some { report; tag_inserted = false }
let prepare_hook : (Json.t -> unit -> unit) option ref = ref None
let on_prepare f =
  if !busy then invalid_arg "active probe";
  prepare_hook := Some f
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

(* end probe only *)(* ---- the start document ------------------------------------------------ *)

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
  | Counter_of of string * string         (* definition, the loop's site *)
  | Accumulator_of of string * string     (* definition, the loop's site *)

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
  val prepare : (* probe only *)definition:string -> occurrence:string -> (* end probe only *)(Nat.t * string) list -> t
  val entries : t -> (int * Nat.t * string) list
  val find : t -> Nat.t -> (int * string) option
end = struct
  type t = (int * Nat.t * string) list
  let prepare (* probe only *)~definition ~occurrence (* end probe only *)branches =
    let map = List.mapi (fun position (alternative, body) -> position, alternative, body) branches in
(* probe only *)    if probing () then
      step "branch-map-prepare"
        (let _loom_order_9395_0 = ("branches", i (List.length map)) in
         let _loom_order_9395_1 = ("entries", Json.Arr (List.map (fun (position, alternative, body) ->
            Json.Arr [i position; Json.Num alternative; str body]) map)) in
         [ (_loom_order_9395_0);
          (_loom_order_9395_1);
          "site", str (definition ^ "." ^ occurrence) ]);
(* end probe only *)    map
  let entries map = map
  let rec find map alternative =
    match map with
    | [] -> None
    | (position, number, body) :: rest ->
      if Nat.equal number alternative then Some (position, body) else find rest alternative
end

(* A site's form. ['b] is what a local holds: its written spelling in a
   decoded document, its binder once the document check has resolved it. *)
type bitwise = Shl | Shr | And | Or | Xor
type primitive = Divmod | Compare | Mul | Bitwise of bitwise

let bitwise_name = function Shl -> "shl" | Shr -> "shr" | And -> "and" | Or -> "or" | Xor -> "xor"
let primitive_name = function Divmod -> "divmod" | Compare -> "compare" | Mul -> "mul" | Bitwise op -> bitwise_name op

type callee = { position : int; label : string }
  (* A resolved definition: its place in the start's definitions, and its
     written name for records. The document check makes it. *)

(* ['c] is what a call's target holds, in the same way: the written name in a
   decoded document, the resolved definition after the document check. *)
type ('b, 'c) node =
  | Primitive of primitive * (string * string)
  | Local of 'b                      (* the binder: a parameter, a let, a branch or a rule variable *)
  | Literal of string                (* a pool reference *)
  | Call of 'c * string list         (* target definition, argument sites in order *)
  | Let of string * string           (* initializer site, body site *)
  | Tuple of string list             (* field sites in order *)
  | Case of string * Nat.t * tag_resolution * string  (* choice, alternative, payload site *)
  | Case_of of string * string * resolution * Branch_map.t * string option
      (* subject site, choice, the retained branch map, else *)
  | Get of string * string
  | Length of string
  | Sum of string * string
  | Subtract of string * string      (* left and right operand sites, in order *)
  | For of string * string * string  (* bound site, seed site, body site *)

type rule = { patterns : pattern list; body : string }

type shape = Plain of string | Ruled of rule list  (* a root site, or rules in written order *)

type result_disposition = Accept | Reject | Exhaust
type check_tag = Membership of int | Condition of int | Result_check

let check_name = function
  | Membership index -> Printf.sprintf "membership(%d)" (index + 1)
  | Condition index -> Printf.sprintf "condition(%d)" (index + 1)
  | Result_check -> "result"

let check_json = function
  | Membership n -> obj ["kind", str "membership"; "position", i (n + 1)]
  | Condition n -> obj ["kind", str "condition"; "position", i (n + 1)]
  | Result_check -> obj ["kind", str "result"]

(* The sites of a definition by name, for lookup alone: every walk, report and
   record goes by the list. The names are distinct, since the reader refuses a
   repeated member. A balanced tree and no hash table: no choice of names makes
   it slow. *)
module By_name = struct include Map.Make (String) end
let index_sites sites = By_name.of_seq (List.to_seq sites)

type ('b, 'c) definition = {
  name : string;
  parameters : string list;
  memberships : (string * (int * string option) list) list;
  conditions : (string * int list) list;
  result_check : (string * (string * result_disposition) list) option;
  shape : shape;
  sites : (string * ('b, 'c) node) list;
  site_index : ('b, 'c) node By_name.t;  (* [index_sites sites] *)
}

(* A catalogue entry: a natural, a tuple of pool references, or a case with
   its own choice name and count, its alternative and its payload reference. *)
type entry =
  | Nat_entry of Core.value
  | Tuple_entry of string list
  | Case_entry of string * Nat.t * Nat.t * string * resolution

type intervention = { target : string * string * Nat.t; before_quote : bool; after_commit : bool; cause : string }

(* The reading of a B13 start (FUELED-RUN.md, "Missing turn price"). A program
   that writes no counted loop needs no turn price and is [Metered]; one that
   writes a loop is offered under A and under B, each from its own start. *)
type reading = Metered | Reading_a | Reading_b

let reading_name = function Metered -> "metered" | Reading_a -> "A" | Reading_b -> "B"

(* The statement whose answer the returned natural codes. *)
type statement = { claim_text : string; accept_code : Nat.t; reject_code : Nat.t }

(* Only the tuple edition carries these two document indexes. Completion
   order is reversed, so every parent precedes its children during marking. *)
type tuple_input = {
  entries : (string, entry) Hashtbl.t;
  targets : (string, string) Hashtbl.t;
  parents_first : string list;
}

let tuple_profile = function "a2-tuple-pair" | "a2-pair" -> true | _ -> false
(* E4 is read as E3 with rules and analyses, and has more operations. *)
let e4 = function "a4-pair" -> true | _ -> false
let e3_rules profile = profile = "a3b-pair" || e4 profile
let e3 profile = profile = "a3a-pair" || e3_rules profile

type ('b, 'c) start = {
  intervention : intervention option;
  reading : reading option;          (* present exactly in a B13 start *)
  statement : statement option;
  builtin_pool : string list option;
  order_choice : choice option;
  batch : string;
  id : string;
  context : (string * Json.t) list;  (* the members of start_context that the document fixes *)
  profile : string;
  program : string;
  scope : string;
  admission_mode : bool;             (* choice admission over the roots, and the structural lines *)
  rule_mode : bool;                  (* definitions by rules, and located pre-entry reports *)
  tuple_input : tuple_input option;
  pool : (string * entry) list;
  admissions : (string * string) list;
  offered : string list;
  grant : (string * Nat.t) list;     (* the members present among W and C *)
  guard_mode : bool;
  fixture_key : string option;
  result_maps : (string * (string * result_disposition) list) list;
  truth_choice : choice;
  declarations : (string * Nat.t) list;
  declaration_list : bool;
  tag_of : choice -> Nat.t -> admitted_tag;
  tags : (int * string, admitted_tag) Hashtbl.t;
  resolve_tag : (int * string, admitted_tag) Hashtbl.t ->
    (* probe only *)(int, admitted_tag) Hashtbl.t option -> (* end probe only *)choice -> Nat.t -> admitted_tag;
  (* probe only *)by_token : (int, admitted_tag) Hashtbl.t option;(* end probe only *)  (* a token's tag, for step lines; None without a step hook *)
  none_tag : admitted_tag;
  entry : string;                    (* its written name *)
  first_callee : callee option;      (* the entry's definition, from the document check on *)
  selected_callee : callee option;   (* the selection's definition, in a start with a reading; none when no definition has the name *)
  written_selection : [ `Missing | `Structural | `Priced ] option;
  definitions : ('b, 'c) definition list;
  selection : string * string * Nat.t;
}

(* probe only *)
(* Logical intake observations in the probe. Operations keep the supplied identity
   and result at the read site, including the last read of a refused input. *)
let pre_read operation fields =
  step "pre-entry-read" (("operation", str operation) :: fields)

let read_count label (n:int) =
  pre_read label ["count",i n]; n
let read_optional_int label (result:int option) =
  pre_read label ["value",(match result with None -> Json.Null | Some n -> i n)]; result
let strings xs = Json.Arr (List.map str xs)
let optional f = function Some x -> f x | None -> Json.Null
let resolution_json = function
  | Resolved c -> obj ["choice", str c.c_name; "count", Json.Num c.c_count; "token", i c.c_token]
  | Undeclared -> str "undeclared"
  | Unavailable -> str "unavailable"
let entry_json = function
  | Nat_entry v -> Json.Num_ref (Core.id v)
  | Tuple_entry slots -> Json.Arr [str "tuple"; strings slots]
  | Case_entry (name, count, alternative, payload, _) ->
      Json.Arr [str "case"; str name; Json.Num count; Json.Num alternative; str payload]
let entry_kind = function
  | Nat_entry _ -> "natural" | Tuple_entry _ -> "tuple" | Case_entry _ -> "case"
let conditions_json conditions = Json.Arr (List.map (fun (name, positions) ->
  obj ["test", str name; "on", Json.Arr (List.map i positions)]) conditions)

(* end probe only *)(* probe only *)
(* Source observations contain only scalars available at this expression.
   A compound result is identified by the reached site; its fields are
   observed separately when the evaluator consumes them. *)
let intake_open = ref false
module Intake_site = struct
  let payload = function
    | None -> []
    | Some seen -> ["value",Probe_switch.Seen.wire seen]
  let value site seen =
    if !intake_open then pre_read "source-site" (("site",i site)::payload seen)
  let arm site bindings =
    if !intake_open then pre_read "source-arm" ["site",i site;"bindings",
      obj (List.map (fun (k,seen) -> k,Probe_switch.Seen.wire seen) bindings)]
  let item site position seen =
    if !intake_open then pre_read "source-scan" ((let _loom_order_16940_0 = ("site",i site) in
                                                  let _loom_order_16940_1 = ("position",i position) in
                                                  [(_loom_order_16940_0);(_loom_order_16940_1)]) @ payload seen)
  let pair site position left right =
    if !intake_open then pre_read "source-pair" (let _loom_order_17080_0 = ("site",i site) in
                                                 let _loom_order_17080_1 = ("position",i position) in
                                                 [(_loom_order_17080_0);(_loom_order_17080_1);
      "left",obj (payload left);"right",obj (payload right)])
  let option site present seen =
    if !intake_open then pre_read "source-option" (["site",i site;"present",Json.Bool present] @ payload seen)
end
(* end probe only *)

let builtins = ["option", Nat.of_int 2; "order", Nat.of_int 3; "truth", Nat.of_int 2]

(* The operations each paired trial descriptor has a row for. A case analysis
   has no price; it belongs to the descriptor that prices case formation. *)
let rows = function
  | "a4-pair" -> ["entry"; "local"; "literal"; "call"; "let"; "tuple"; "case"; "add"; "sub"; "compare"; "get"; "length"; "analysis"; "rule-selection";
                  "shl"; "shr"; "and"; "or"; "xor"; "mul"; "divmod"]
  | "a3b-pair" -> ["entry"; "local"; "literal"; "call"; "let"; "tuple"; "case"; "add"; "sub"; "compare"; "get"; "length"; "analysis"; "rule-selection"]
  | "a3a-pair" -> ["entry"; "local"; "literal"; "call"; "let"; "tuple"; "case"; "add"; "sub"; "compare"; "get"; "length"]
  | "a2-pair" -> ["entry"; "local"; "literal"; "call"; "let"; "tuple"; "add"; "sub"; "get"; "length"]
  | "a2-tuple-pair" -> ["entry"; "local"; "literal"; "call"; "let"; "tuple"]
  | "b2-pair" -> ["entry"; "local"; "literal"]
  | "b3-pair" -> ["entry"; "local"; "literal"; "call"; "let"]
  | "b8-pair" -> ["entry"; "local"; "literal"; "let"; "tuple"; "case"; "analysis"; "divmod"; "compare"]
  | "b11-pair" -> ["entry"; "local"; "literal"; "tuple"; "case"; "add"; "get"; "length"]
  | "b4-pair" -> ["entry"; "local"; "literal"; "call"; "let"; "tuple"; "case"; "analysis"]
  | "b13-pair" -> ["entry"; "local"; "literal"; "call"; "let"; "sub"]
  | "a1-add-pair" -> ["entry"; "local"; "literal"; "call"; "let"; "sub"; "add"]
  | _ -> []

(* A location is a JSON Pointer from the root purchase. It remains attached
   to a field or element even when another value has identical contents. *)
module Input = struct
  type t = { path : string; raw : Json.t }

  let path parent key =
    let escaped = Buffer.create (String.length key) in
    String.iter (function
      | '~' -> Buffer.add_string escaped "~0"
      | '/' -> Buffer.add_string escaped "~1"
      | c -> Buffer.add_char escaped c) key;
    parent ^ "/" ^ Buffer.contents escaped

  let fail at fmt =
    Printf.ksprintf (fun message -> bad "%s at %s" message (if at = "" then "<document>" else at)) fmt

  (* probe only *)
  let fault sink guard operand facts phase suppressed context =
    pre_read "rejecting-operand" ["sink",str sink;"guard",str guard;"operand",operand;
      "facts",obj facts;"phase",str phase;"first_suppressed",str suppressed;"context",str context]

  let use_value site at value =
    let value = match value with Json.Dict _ -> obj ["kind",str "object"]
      | Json.Arr _ -> obj ["kind",str "array"] | scalar -> scalar in
    pre_read "decoded-use" ["site",str site;"path",str at;"value",value]

  let report check at result =
    pre_read "input-read" ["check", str check; "path", str at; "result", result]
  (* end probe only *)

  let dictionary j = match (* probe only *)((fun _seen -> use_value "dictionary" j.path _seen; _seen) ((* end probe only *)j.raw(* probe only *)))(* end probe only *) with
    | Json.Dict members -> members
    | _ -> fail j.path "expected an object"

  let fields j =
    let members = dictionary j in
    List.map (fun (k,raw) ->
      let at = path j.path k in
      (* probe only *)report "field" at (str k);(* end probe only *)
      k,{path=at;raw}) members

  let items j = match (* probe only *)((fun _seen -> use_value "items" j.path _seen; _seen) ((* end probe only *)j.raw(* probe only *)))(* end probe only *) with
    | Json.Arr values ->
        List.mapi (fun n raw ->
          let at = path j.path (string_of_int n) in
          (* probe only *)report "element" at (i n);(* end probe only *)
          {path=at;raw}) values
    | _ -> fail j.path "expected an array"

  let optional_field name j =
    let at = path j.path name in
    let found = List.assoc_opt name (dictionary j) in
    match found with
    | None -> (* probe only *)report "optional-field" at (obj ["present",Json.Bool false]);(* end probe only *) None
    | Some raw ->
        (* probe only *)let witness = Probe_switch.Seen.of_json raw in
        report "optional-field" at (obj ["present",Json.Bool true;"value",Probe_switch.Seen.wire witness]);(* end probe only *)
        Some {path=at;raw}

  let member name j = match optional_field name j with
    | Some field -> field
    | None ->
        (* probe only *)pre_read "missing-input-field" ["field", str name; "present", Json.Bool false];(* end probe only *)
        fail (path j.path name) "missing member %s" name

  let only ?(extension = fun _ -> false) names j =
    List.iter (fun (k, _) ->
      if not (List.mem k names) && not (extension k) then begin
        (* probe only *)pre_read "unknown-input-field" ["field", str k; "allowed", strings names];(* end probe only *)
        fail (path j.path k) "unknown member %s" k
      end) (dictionary j)

  let text j = match (* probe only *)((fun _seen -> use_value "text" j.path _seen; _seen) ((* end probe only *)j.raw(* probe only *)))(* end probe only *) with
    | Json.Str x -> (* probe only *)report "string" j.path (str x);(* end probe only *) x
    | _ -> fail j.path "expected a string"

  let natural j = match (* probe only *)((fun _seen -> use_value "natural" j.path _seen; _seen) ((* end probe only *)j.raw(* probe only *)))(* end probe only *) with
    | Json.Num n -> (* probe only *)report "natural" j.path (Json.Num n);(* end probe only *) n
    | _ -> fail j.path "expected a natural"

  let arity j expected xs =
    let count = List.length xs in
    if ((* guard Int array-arity *)count (* compare *)<>(* with *) expected(* end guard *)) then fail (* probe only *)((fun _seen -> fault "Input.arity" "count <> expected" (str j.path) (let _loom_order_22047_0 = ("count",i count) in
                                                             let _loom_order_22047_1 = ("expected",i expected) in
                                                             let _loom_order_22047_2 = ("boundary",i (min count expected)) in
                                                             ([(_loom_order_22047_0);(_loom_order_22047_1);(_loom_order_22047_2)])) "program/decode" "unpack requested form operands" _seen; _seen) ((* end probe only *)(path j.path (string_of_int (min count expected)))(* probe only *)))(* end probe only *)
      "expected %d elements, found %d" expected count

  (* A shape describes the spine needed to bind a form's fields. Successful
     unpacking returns those same fields without a second traversal. The
     existing arity failure measures the full length only on a mismatch. *)
  type _ slots = End : unit slots | Next : 'a slots -> (t * 'a) slots
  let two = Next (Next End)
  let three = Next two
  let four = Next three
  let five = Next four

  let unpack : type a. t -> a slots -> t list -> a =
    fun input requested_shape cells ->
      let rec length : type b. b slots -> int = function End -> 0 | Next tail -> 1 + length tail in
      let rec take : type b. b slots -> t list -> b = fun shape rest ->
        let want_cell = match shape with End -> false | Next _ -> true in
        let have_cell = match rest with [] -> false | _ :: _ -> true in
        if ((* guard Bool form-spine *)have_cell (* compare *)=(* with *) want_cell(* end guard *)) then
          match shape,rest with
          | End,[] -> ()
          | Next tail,x::xs -> x,take tail xs
          | _ -> assert false
        else (arity input (length requested_shape) cells; assert false)
      in take requested_shape cells

  let tag j xs = match xs with
    | x :: _ -> text x
    | [] -> fail (* probe only *)((fun _seen -> fault "Input.tag" "empty sequence" (str j.path) (["count",i 0;"head_exists",Json.Bool false]) "program/decode" "decode slot 0 as tag" _seen; _seen) ((* end probe only *)(path j.path "0")(* probe only *)))(* end probe only *) "missing form"
end

open Input

let name_ok x = x <> "" && not (String.contains x '.')

(* The marks of the printed form: . ( ) , and U+27E8 and U+27E9. The reader has
   checked that the name is UTF-8, so these three bytes are always one mark and
   a look-alike is another scalar. *)
let has_print_mark name =
  let rec scan = function
    | [] -> false
    | ('.' | '(' | ')' | ',') :: _ -> true
    | '\xe2' :: '\x9f' :: ('\xa8' | '\xa9') :: _ -> true
    | _ :: rest -> scan rest
  in scan (List.of_seq (String.to_seq name))

(* These searches bind each examined key before deciding to advance. *)
let lookup_key operation key pairs =
  let rec search = function
    | [] -> None
    | (actual,value)::rest ->
        if ((* guard Text $operation *)actual (* compare *)=(* with *) key(* end guard *)) then Some value else search rest
  in search pairs

let has_key operation key pairs =
  let rec search = function
    | [] -> false
    | (actual, _) :: rest ->
        if ((* guard Text $operation *)actual (* compare *)=(* with *) key(* end guard *)) then true else search rest
  in search pairs

let has_text operation key values =
  let rec search = function
    | [] -> false
    | actual :: rest ->
        if ((* guard Text $operation *)actual (* compare *)=(* with *) key(* end guard *)) then true else search rest
  in search values

let equal_domain left right =
  let tail = function [] -> true | _::_ -> false in
  let rec same xs ys =
    if ((* guard Bool domain-spine *)tail xs (* compare *)=(* with *) tail ys(* end guard *)) then
      match xs,ys with
      | [],[] -> true
      | x::xs,y::ys -> if ((* guard Text domain-key *)x (* compare *)=(* with *) y(* end guard *)) then same xs ys else false
      | _ -> assert false
    else false
  in same left right

let prefix_matches prefix text =
  let size = String.length prefix in
  let rec bytes i =
    if ((* guard Int prefix-end *)i (* compare *)=(* with *) size(* end guard *)) then true
    else if (let _loom_order_25367_0 = (prefix.[i]) in
             let _loom_order_25367_1 = (text.[i]) in
             ((* guard Byte prefix-byte *)(_loom_order_25367_0) (* compare *)=(* with *) (_loom_order_25367_1)(* end guard *))) then bytes (i+1)
    else false in
  if ((* guard Int prefix-fit *)size (* compare *)<=(* with *) String.length text(* end guard *)) then bytes 0 else false

let rec distinct_at operation = function
  | [] -> true
  | x :: rest ->
      not (List.exists (fun other -> ((* guard Text $operation *)x (* compare *)=(* with *) other(* end guard *))) rest)
      && distinct_at operation rest

let rec pattern resolve j =
  let xs = items j in
  match tag j xs with
  | spelling when ((* guard Text form-tag *)spelling (* compare *)=(* with *) "var"(* end guard *)) ->
      let (_,(x,())) = unpack j two xs in Var (text x)
  | spelling when ((* guard Text form-tag *)spelling (* compare *)=(* with *) "con"(* end guard *)) ->
      let (_,(choice,(alternative,(subpatterns,())))) = unpack j four xs in
      (let _loom_order_26261_0 = (text choice) in
       let _loom_order_26261_1 = (natural alternative) in
       let name = (_loom_order_26261_0) and n = (_loom_order_26261_1) in
      Con (name, n, resolve name n, List.map (pattern resolve) (items subpatterns)))
  | _ -> fail (path j.path "0") "unknown pattern form"

let node ~e3_mode ~e4_mode ~tuple_mode ~b11 ~is_b8 ~is_fueled ~guard_mode ~definition ~occurrence resolve resolve_choice j =
  let xs = items j in
  let tag = tag j xs in
  match tag with
  | spelling when ((* guard Text form-tag *)spelling (* compare *)=(* with *) "local"(* end guard *)) ->
      let (_,(binder,())) = unpack j two xs in Local (text binder)
  | spelling when ((* guard Text form-tag *)spelling (* compare *)=(* with *) "literal"(* end guard *)) ->
      let (_,(reference,())) = unpack j two xs in Literal (text reference)
  | spelling when ((* guard Text form-tag *)spelling (* compare *)=(* with *) "call"(* end guard *)) && ((* guard Bool form-guard-mode *)guard_mode (* compare *)=(* with *) true(* end guard *)) ->
      let (_,(target,(arguments,(positions,())))) = unpack j four xs in
      ignore (dictionary positions);
      let callee = text target in Call (callee, List.map text (items arguments))
  | spelling when ((* guard Text form-tag *)spelling (* compare *)=(* with *) "call"(* end guard *)) && ((* guard Bool form-guard-mode *)guard_mode (* compare *)=(* with *) false(* end guard *)) ->
      let (_,(target,(arguments,()))) = unpack j three xs in
      let callee = text target in Call (callee, List.map text (items arguments))
  | spelling when ((* guard Text form-tag *)spelling (* compare *)=(* with *) "let"(* end guard *)) ->
      let (_,(initializer_,(body,()))) = unpack j three xs in
      let bound = text initializer_ in Let (bound, text body)
  | spelling when ((* guard Text form-tag *)spelling (* compare *)=(* with *) "tuple"(* end guard *)) ->
      let (_,(members,())) = unpack j two xs in Tuple (List.map text (items members))
  | spelling when ((* guard Text form-tag *)spelling (* compare *)=(* with *) "case"(* end guard *)) ->
      let (_,(choice,(alternative,(payload,())))) = unpack j four xs in
      (let _loom_order_28289_0 = (text choice) in
       let _loom_order_28289_1 = (natural alternative) in
       let name = (_loom_order_28289_0) and n = (_loom_order_28289_1) in
      (let _loom_order_28349_0 = (resolve name n) in
       let _loom_order_28349_1 = (text payload) in
       Case (name, n, (_loom_order_28349_0), (_loom_order_28349_1))))
  | spelling when ((* guard Text form-tag *)spelling (* compare *)=(* with *) "case_of"(* end guard *)) ->
      let (_,(subject,(choice,(branches,(otherwise,()))))) = unpack j five xs in
      let branch entry =
        let pair = items entry in
        let (number,(body,())) = unpack entry two pair in
            let n = natural number in
            let body = text body in
            (* probe only *)report "branch" entry.path (Json.Arr [Json.Num n; str body]);(* end probe only *)
            n, body in
      let otherwise = match (* probe only *)((fun _seen -> use_value "case-else" otherwise.path _seen; _seen) ((* end probe only *)otherwise.raw(* probe only *)))(* end probe only *) with
        | Json.Null -> None | Json.Str _ -> Some (text otherwise)
        | _ -> fail (* probe only *)((fun _seen -> fault "node.else" "not a string or null" (str _seen) (["value",otherwise.raw]) "program/decode" "read choice string" _seen; _seen) ((* end probe only *)otherwise.path(* probe only *)))(* end probe only *) "an else is a site or null" in
      let name = text choice in
      (let _loom_order_29485_0 = (text subject) in
       let _loom_order_29485_1 = (resolve_choice name) in
       let _loom_order_29485_2 = (Branch_map.prepare (* probe only *)~definition ~occurrence (* end probe only *)(List.map branch (items branches))) in
       Case_of ((_loom_order_29485_0), name, (_loom_order_29485_1),
               (_loom_order_29485_2), otherwise))
  | "prim" when e3_mode ->
      let _, (operation, (arguments, ())) = unpack j three xs in
      let first, (second, ()) = unpack arguments two (items arguments) in
      let left = text first in
      let right = text second in
      (match text operation with
       | "add" -> Sum (left, right)
       | "sub" -> Subtract (left, right)
       | "compare" -> Primitive (Compare, (left, right))
       | "shl" when e4_mode -> Primitive (Bitwise Shl, (left, right))
       | "shr" when e4_mode -> Primitive (Bitwise Shr, (left, right))
       | "and" when e4_mode -> Primitive (Bitwise And, (left, right))
       | "or" when e4_mode -> Primitive (Bitwise Or, (left, right))
       | "xor" when e4_mode -> Primitive (Bitwise Xor, (left, right))
       | "mul" when e4_mode -> Primitive (Mul, (left, right))
       | "divmod" when e4_mode -> Primitive (Divmod, (left, right))
       | _ -> fail operation.path "unknown E3 primitive")
  | ("add" | "sub") as op when tuple_mode ->
      let _, (x, (y, ())) = unpack j three xs in
      let left = text x in
      let right = text y in
      if op = "add" then Sum (left, right) else Subtract (left, right)
  | spelling when is_b8 && ((* guard Text b8-primitive-form *)spelling (* compare *)=(* with *) "prim"(* end guard *)) ->
      let _, (operation, (arguments, ())) = unpack j three xs in
      let op = match text operation with
        | name when ((* guard Text b8-divmod-name *)name (* compare *)=(* with *) "divmod"(* end guard *)) -> Divmod
        | name when ((* guard Text b8-compare-name *)name (* compare *)=(* with *) "compare"(* end guard *)) -> Compare
        | _ -> fail operation.path "unknown B8 primitive" in
      let first, (second, ()) = unpack arguments two (items arguments) in
      let left = text first in
      let right = text second in
      Primitive (op, (left,right))
  | spelling when is_fueled && ((* guard Text b13-primitive-form *)spelling (* compare *)=(* with *) "prim"(* end guard *)) ->
      let _, (operation, (arguments, ())) = unpack j three xs in
      let name = text operation in
      let adding = if ((* guard Text b13-sub-name *)name (* compare *)<>(* with *) "sub"(* end guard *)) then
        (match name with "add" -> true | _ -> fail operation.path "unknown B13 primitive")
      else false in
      let first, (second, ()) = unpack arguments two (items arguments) in
      let left = text first in
      let right = text second in
      if adding then Sum (left, right) else Subtract (left, right)
  | spelling when is_fueled && ((* guard Text b13-loop-form *)spelling (* compare *)=(* with *) "for"(* end guard *)) ->
      let _, (bound, (seed, (body, ()))) = unpack j four xs in
      let bound = text bound in
      let seed = text seed in
      let body = text body in
      For (bound, seed, body)
  | "length" when e3_mode || tuple_mode || b11 () ->
      let _, (child, ()) = unpack j two xs in Length (text child)
  | ("get" | "add") when (e3_mode && tag = "get") || tuple_mode || b11 () ->
      let _, (first, (second, ())) = unpack j three xs in
      let left = text first in
      let right = text second in
      (match tag with "get" -> Get (left, right) | _ -> Sum (left, right))
  | _ -> fail (path j.path "0") "unknown site form"


(* A name of a profile that has no rows is still a start: the older routes read
   it, and a complete one gets a report. If it ends in a message, that names some
   fault of those routes, so the message also names the profile. *)
let unknown_profile = ref ""

let decode document =
  let doc =
    try {path = ""; raw = Json_in.parse (* probe only *)~observe:(fun path value -> pre_read "json-value" ["path",str path;"value",(match value with Json.Dict _ -> obj ["kind",str "object"] | Json.Arr _ -> obj ["kind",str "array"] | scalar -> scalar)]) (* end probe only *)document} with Json_in.Malformed m -> bad "start document: %s" m
  in
  let binary_descriptor = ref false in
  let fueled = ref false and stated = ref false in
  let extension key =
    if ((* guard Text b8-builtin-field *)key (* compare *)=(* with *) "builtin_pool"(* end guard *)) then
      (binary_descriptor := true; true)
    else if ((* guard Text b13-reading-field *)key (* compare *)=(* with *) "reading"(* end guard *)) then
      (fueled := true; true)
    else if ((* guard Text b13-statement-field *)key (* compare *)=(* with *) "statement"(* end guard *)) then
      (stated := true; true)
    else false in
  only ~extension ["batch"; "start"; "context"; "pool"; "admissions"; "offered"; "grant";
        "declarations"; "program"; "selection"; "admission_mode"; "rule_mode"; "guard_mode"; "result_maps"; "fixture_key"] doc;
  let is_b8 = !binary_descriptor in
  let is_fueled = !fueled in
  if is_b8 && is_fueled then fail "/reading" "a start has the B8 pool or a B13 reading, not both";
  if !stated && not is_fueled then fail "/statement" "statement belongs to a start with a reading";
  let context = member "context" doc in
  only ["admission"; "admission_map"; "build"; "descriptors"; "export"; "program";
        "schedule"; "scope"] context;
  let descriptors = member "descriptors" context in
  only ["canonical"; "hash"; "profile"] descriptors;
  let word j name = (text (member name j)) in
  (* A silent discriminator. Do not purchase a second observation of
     descriptors on an earlier route or change errors on malformed keys. *)
  let tuple_name = match descriptors.raw with
    | Json.Dict fields ->
        (match List.assoc_opt "profile" fields with
         | Some (Json.Str profile) -> profile
         | _ -> "")
    | _ -> "" in
  if tuple_name <> "" && rows tuple_name = [] then
    unknown_profile := Printf.sprintf "; the profile \"%s\" is unknown, check its spelling" tuple_name;
  let tuple_mode = tuple_profile tuple_name in
  let e3_mode = e3 tuple_name in
  let e4_mode = e4 tuple_name in
  if e3_mode then begin
    if not !binary_descriptor then fail "/builtin_pool" "expected reserved roots";
    List.iter (fun (k, _) -> match k with
      | "reading" | "statement" | "fixture_key" | "admission_mode"
      | "rule_mode" | "guard_mode" | "result_maps" -> fail (path "" k) "field outside %s" tuple_name
      | _ -> ()) (dictionary doc)
  end;
  if tuple_mode then
    List.iter (fun (k, _) ->
      match k with
      | "reading" | "statement" | "builtin_pool" | "fixture_key"
      | "admission_mode" | "rule_mode" | "guard_mode" | "result_maps" ->
          fail (path "" k) "field outside %s" tuple_name
      | _ -> ()) (dictionary doc);
  (* Preserve the old rejection path for unknown site forms. Only B11
     buys the observed profile read at a B11 spelling. *)
  let b11 () =
    match descriptors.raw with
    | Json.Dict fields ->
        (match List.assoc_opt "profile" fields with
         | Some (Json.Str "b11-pair") -> word descriptors "profile" = "b11-pair"
         | _ -> false)
    | _ -> false in
  let mode name value =
    match (optional_field name doc) with
    | None -> false
    | Some {raw = Json.Str x; _} when (let _loom_order_33125_0 = (x) in
                                       let _loom_order_33125_1 = (value) in
                                       (_loom_order_33125_0) = (_loom_order_33125_1)) -> true
    | Some j -> (let _loom_order_33159_0 = (j.path) in
                 let _loom_order_33159_1 = (name) in
                 let _loom_order_33159_2 = (value) in
                 fail (_loom_order_33159_0) "%s, when present, is %S" (_loom_order_33159_1) (_loom_order_33159_2))
  in
  let guard_mode = mode "guard_mode" "supplied-membership" in
  let position at spelling =
    (* probe only *)let conversions = ref (Json.Null,Json.Null) in(* end probe only *)
    match (* probe only *)((fun _seen -> let natural,machine = _seen in Option.iter (fun n -> use_value "parameter-position" at (Json.Num n)) natural; conversions := (let _loom_order_33557_0 = (optional (fun n -> Json.Num n) natural) in
                                                             let _loom_order_33557_1 = (optional (fun z -> str (string_of_int z)) machine) in
                                                             ((_loom_order_33557_0), (_loom_order_33557_1))); _seen) ((* end probe only *)Nat.of_decimal spelling, int_of_string_opt spelling(* probe only *)))(* end probe only *) with
    | Some _, Some n when n >= 0 -> n
    | _ -> fail (* probe only *)((fun _seen -> fault "decode.position" "natural and nonnegative machine integer required" (str _seen) (["key",str spelling;"nat",fst !conversions;"machine",snd !conversions]) "program/decode" "no unique next supplied read; position conversion failed" _seen; _seen) ((* end probe only *)at(* probe only *)))(* end probe only *) "invalid parameter position %s" spelling
  in
  let guard_member name =
    match (optional_field name doc), guard_mode with
    | Some j, true -> Some j
    | None, false -> None
    | _ -> fail (path doc.path name) "%s belongs to a supplied-membership start" name
  in
  let result_maps = match guard_member "result_maps" with
    | None -> []
    | Some j -> List.map (fun (name, records) ->
        let entries = List.map (fun (reference, v) ->
          let spelling = text v in
          let value = match spelling with
            | actual when ((* guard Text accepted-reading *)actual (* compare *)=(* with *) "accepted"(* end guard *)) -> Accept
            | actual when ((* guard Text rejected-reading *)actual (* compare *)=(* with *) "rejected"(* end guard *)) -> Reject
            | actual when ((* guard Text exhausted-reading *)actual (* compare *)=(* with *) "exhausted"(* end guard *)) -> Exhaust
            | _ -> fail v.path "unknown result record in %s" name in
          reference, value) (fields records) in
        (* B15 probe *) if Probe_switch.enabled then step "b15-result-map-prepared"
          ["map", str name; "entries", Json.Arr (List.map (fun (reference, value) ->
            obj ["reference", str reference; "disposition", str (match value with
              | Accept -> "accepted" | Reject -> "rejected" | Exhaust -> "exhausted")]) entries)] (* end probe *);
        name, entries) (fields j)
  in
  let program = member "program" doc in
  only ["entry"; "definitions"] program;
  let declarations, declaration_list =
    let input = (member "declarations" doc) in
    match (* probe only *)((fun _seen -> use_value "declarations" input.path _seen; _seen) ((* end probe only *)input.raw(* probe only *)))(* end probe only *) with
    | Json.Dict _ -> List.map (fun (choice, count) -> choice, natural count) (fields input), false
    | Json.Arr _ ->
        List.map (fun decl -> let pair = items decl in let (choice,(count,())) = unpack decl two pair in (let _loom_order_36164_0 = (text choice) in
                                                             let _loom_order_36164_1 = (natural count) in
                                                             (_loom_order_36164_0), (_loom_order_36164_1)) ) (items input), true
    | _ -> fail input.path "declarations is an object or a list of pairs"
  in
  (* Resolution: every written choice name is replaced here, once, by the
     choice it denotes. Nothing after this function looks a choice up by name. *)
  let built_in = List.mapi (fun n (name, count) -> { c_token = n; c_name = name; c_count = count }) builtins in
  let declared =
    List.mapi (fun n (name, count) -> { c_token = List.length builtins + n; c_name = name; c_count = count })
      (if e3_mode then List.stable_sort (fun (x,_) (y,_) -> String.compare x y) declarations else declarations)
  in
  let resolve_choice spelling =
    let in_built = List.filter (fun c -> ((* guard Text resolve-choice *)c.c_name (* compare *)=(* with *) spelling(* end guard *))) built_in in (match in_built,
          List.filter (fun c -> ((* guard Text resolve-choice *)c.c_name (* compare *)=(* with *) spelling(* end guard *))) declared with
    | [c], [] | [], [c] -> Resolved c
    | [], [] -> Undeclared
    | _ -> Unavailable)  in
  let option_choice = List.find (fun c -> c.c_name = "option") built_in in
  let tags = Hashtbl.create 8 in
  (* From a token back to its tag: kept for the step lines' keys alone, so it
     exists only when a step hook is installed. *)
  (* probe only *)let by_token = if probing () then Some (Hashtbl.create 8) else None in(* end probe only *)
  let resolve_tag tags (* probe only *)by_token (* end probe only *)choice alternative =
    let key = (let _loom_order_37530_0 = (choice.c_token) in
               let _loom_order_37530_1 = (Nat.to_decimal alternative) in
               (_loom_order_37530_0), (_loom_order_37530_1)) in
    let previous = Hashtbl.find_opt tags key in
    let tag = match previous with
    | Some tag -> tag
    | None ->
      let tag = (let _loom_order_37710_0 = (Hashtbl.length tags) in
                 let _loom_order_37710_1 = (choice.c_token) in
                 let _loom_order_37710_2 = (choice.c_name) in
                 let _loom_order_37710_3 = (choice.c_count) in
                 let _loom_order_37710_4 = ((if (let _loom_order_37881_0 = (choice.c_token) in
                           let _loom_order_37881_1 = (option_choice.c_token) in
                           (_loom_order_37881_0) = (_loom_order_37881_1)) then Nat.equal alternative Nat.zero else false)) in
                 let _loom_order_37710_5 = ((let _loom_order_37986_0 = ("choice", str choice.c_name) in
                  let _loom_order_37986_1 = ("count", Json.Num choice.c_count) in
                  ["alternative", Json.Num alternative; (_loom_order_37986_0); (_loom_order_37986_1)])) in
                 {
        token = (_loom_order_37710_0); choice_token = (_loom_order_37710_1); display_name = (_loom_order_37710_2);
        alternative; count = (_loom_order_37710_3);
        option_zero = (_loom_order_37710_4);
        fields = (_loom_order_37710_5)
      }) in
      Hashtbl.add tags key tag;
      (* probe only *)(match by_token with Some table -> Hashtbl.add table tag.token tag | None -> ());(* end probe only *)
      tag in
    (* B15 probe *) if Probe_switch.enabled && guard_mode then step "b15-tag-resolution"
      (let _loom_order_38362_0 = ("choice_token", i choice.c_token) in
       let _loom_order_38362_1 = ("tag_token", i tag.token) in
       [(_loom_order_38362_0); "alternative", Json.Num alternative; (_loom_order_38362_1);
       "inserted", Json.Bool (Option.is_none previous)]) (* end probe *);
    tag
  in
  let tag_of = resolve_tag tags (* probe only *)by_token (* end probe only *)in
  let resolve spelling alternative =
    match resolve_choice spelling with
    | Resolved choice -> Tag (tag_of choice alternative)
    | Undeclared -> No_choice
    | Unavailable -> No_count
  in
  let definition (name, j) =
    only (["parameters"; "root"; "rules"; "sites"] @
      (if guard_mode then ["conditions"; "result_check"] else [])) j;
    let sites = fields (member "sites" j) in
    let memberships = List.filter_map (fun (occurrence, form) -> match (* probe only *)((fun _seen -> use_value "membership-form" form.path _seen; _seen) ((* end probe only *)form.raw(* probe only *)))(* end probe only *) with
      | Json.Arr [Json.Str "call"; _; _; Json.Dict positions] when guard_mode ->
        let positions_path = path form.path "3" in
        let checks = List.map (fun (p, raw) -> let test = {path = path positions_path p; raw} in(* probe only *)
            pre_read "decode-membership" ["definition", str name; "occurrence", str occurrence; "position", str p; "test", test.raw];(* end probe only *)
          (let _loom_order_39577_0 = (position test.path p) in
           let _loom_order_39577_1 = ((match (* probe only *)((fun _seen -> use_value "membership-test" test.path _seen; _seen) ((* end probe only *)test.raw(* probe only *)))(* end probe only *) with Json.Null -> None | _ -> Some (text test))) in
           (_loom_order_39577_0), (_loom_order_39577_1))) positions in
        Some (occurrence, List.sort (fun (left, _) (right, _) -> compare left right) checks)
      | _ -> None) sites in
    let conditions = if not guard_mode then [] else
      List.map (fun condition ->(* probe only *)
        pre_read "decode-condition" ["definition", str name; "input", condition.raw];(* end probe only *)
        only ["test"; "on"] condition;
        (let _loom_order_40194_0 = (text (member "test" condition)) in
         let _loom_order_40194_1 = (List.map (fun n -> (let _loom_order_40253_0 = (n.path) in
                            let _loom_order_40253_1 = ((Nat.to_decimal (natural n))) in
                            position (_loom_order_40253_0) (_loom_order_40253_1))) (items (member "on" condition))) in
         (_loom_order_40194_0),
        (_loom_order_40194_1)))
        (items (member "conditions" j)) in
    (* B15 probe *) if Probe_switch.enabled && guard_mode then step "b15-check-inputs"
      (let _loom_order_40468_0 = ("memberships", Json.Arr (List.map (fun (site, entries) ->
         obj ["occurrence", str site; "entries", Json.Arr (List.map (fun (position, test) ->
           obj ["position", i position; "test", (match test with Some t -> str t | None -> Json.Null)]) entries)]) memberships)) in
       let _loom_order_40468_1 = ("conditions", Json.Arr (List.map (fun (test, positions) ->
         obj ["test", str test; "on", Json.Arr (List.map i positions)]) conditions)) in
       ["definition", str name;
       (_loom_order_40468_0);
       (_loom_order_40468_1)]) (* end probe *);
    let result_check = Option.map (fun field ->(* probe only *)
      pre_read "result-binding-input" ["definition", str name; "name", field.raw];(* end probe only *)
      let id = text field in
      (* B15 probe *) if Probe_switch.enabled then step "b15-result-map-binding"
        ["definition", str name; "map", str id] (* end probe *);
      let found = List.find_opt (fun (candidate, _) ->
        let matched = (let _loom_order_41367_0 = (id) in
                       let _loom_order_41367_1 = (candidate) in
                       String.equal (_loom_order_41367_0) (_loom_order_41367_1)) in
        (* B15 probe *) if Probe_switch.enabled then step "b15-result-map-binding-candidate"
          ["definition", str name; "map", str id; "candidate", str candidate; "matched", Json.Bool matched] (* end probe *);
        matched) result_maps in
      match found with
      | Some bound -> bound
      | None -> fail field.path "unknown result map %s" id) (optional_field "result_check" j) in
    let shape =
      match (let _loom_order_41822_0 = ((* probe only *)((fun _seen -> Option.iter (fun node -> use_value "definition.root" node.path node.raw) _seen; _seen) ((* end probe only *)optional_field "root" j(* probe only *)))(* end probe only *)) in
             let _loom_order_41822_1 = ((* probe only *)((fun _seen -> Option.iter (fun node -> use_value "definition.rules" node.path node.raw) _seen; _seen) ((* end probe only *)optional_field "rules" j(* probe only *)))(* end probe only *)) in
             (_loom_order_41822_0), (_loom_order_41822_1)) with
      | Some ({raw = Json.Str _; _} as root), None -> Plain (text root)
      | None, Some ({raw = Json.Arr _; _} as input) ->
        Ruled (List.map (fun rule ->
          only ["patterns"; "body"] rule;
          (let _loom_order_42448_0 = (List.map (pattern resolve) (items (member "patterns" rule))) in
           let _loom_order_42448_1 = (word rule "body") in
           { patterns = (_loom_order_42448_0);
            body = (_loom_order_42448_1) })) (items input))
      | root, rules ->
          let at = match root,rules with Some x, None | None, Some x -> x.path
            | _,_ -> (let _loom_order_42699_0 = (path j.path "root") in
                      let _loom_order_42699_1 = (" and " ^ path j.path "rules") in
                      (_loom_order_42699_0) ^ (_loom_order_42699_1)) in
          fail at "definition %s has either a root site or a list of rules" name
    in
    (let _loom_order_42845_0 = (List.map text (items (member "parameters" j))) in
     let _loom_order_42845_1 = (List.map (fun (occurrence, form) ->
          occurrence, node ~e3_mode ~e4_mode ~tuple_mode ~b11 ~is_b8 ~is_fueled ~guard_mode ~definition:name ~occurrence resolve resolve_choice form) sites) in
     { name; memberships; conditions; result_check;
      parameters = (_loom_order_42845_0);
      shape;
      sites = (_loom_order_42845_1); site_index = index_sites _loom_order_42845_1 })
  in
  let binary_natural j xs =
    let _, (width_input, (payload_input, ())) = unpack j three xs in
    let width = natural width_input in
    let digits = text payload_input in
    let length = String.length digits in
    if ((* guard Int b8-empty-digits *)length (* compare *)=(* with *) 0(* end guard *)) then
      fail payload_input.path "empty natural backing";
    if ((* guard Natural b8-admitted-width *)width (* compare *)<>(* with *) Nat.of_int length(* end guard *)) then
      fail width_input.path "width differs from the supplied digit extent";
    let bits = Array.init length (fun index ->
      let digit = digits.[index] in
      (* probe only *)pre_read "b8-admission-digit" (let _loom_order_43841_0 = ("digit_index", i index) in
                                                     let _loom_order_43841_1 = ("byte", i (Char.code digit)) in
                                                     ["path", str payload_input.path; (_loom_order_43841_0); (_loom_order_43841_1)]);(* end probe only *)
      match digit with '0' -> false | '1' -> true
      | _ -> fail (path payload_input.path (string_of_int index)) "expected a binary digit") in
    if ((* guard Int b8-long-backing *)length (* compare *)>(* with *) 1(* end guard *)) &&
       ((* guard Bool b8-normalized-backing *)bits.(length-1) (* compare *)=(* with *) false(* end guard *)) then
      fail (path payload_input.path (string_of_int (length-1))) "noncanonical high zero";
    Nat_entry (Core.of_b8_bits bits)
  in
  (* Each slot shares the parent pointer. Materialize its suffix only
     on failure or for the actual probe line, never in an array of paths. *)
  let tuple_slots slots =
    let indexed_path at n = at ^ "/" ^ string_of_int n in
    if not tuple_mode then List.map text (items slots) else
    match slots.raw with
    | Json.Arr xs ->
        (* probe only *)use_value "items" slots.path slots.raw;
        List.iteri (fun n _ -> report "element" (indexed_path slots.path n) (i n)) xs;
        (* end probe only *)List.mapi (fun n raw ->
          match raw with
          | Json.Str r ->
              (* probe only *)let at = indexed_path slots.path n in
              use_value "text" at raw; report "string" at (str r);(* end probe only *)
              r
          | _ -> text {path = indexed_path slots.path n; raw}) xs
    | _ -> List.map text (items slots) in
  let pool_entry j = match (* probe only *)((fun _seen -> use_value "pool-entry" j.path _seen; _seen) ((* end probe only *)j.raw(* probe only *)))(* end probe only *) with
    | Json.Num _ -> Nat_entry (Core.value (Nat.to_decimal (natural j)))
    | Json.Arr _ ->
        let xs = items j in
        let spelling = tag j xs in
        (match spelling with
         | spelling when ((* guard Text form-tag *)spelling (* compare *)=(* with *) "tuple"(* end guard *)) ->
             let (_,(slots,())) = unpack j two xs in Tuple_entry (tuple_slots slots)
         | spelling when ((* guard Text form-tag *)spelling (* compare *)=(* with *) "case"(* end guard *)) ->
             let (_,(choice,(count,(alternative,(payload,()))))) = unpack j five xs in
             let name = text choice in
             (let _loom_order_45245_0 = (natural count) in
              let _loom_order_45245_1 = (natural alternative) in
              let _loom_order_45245_2 = (text payload) in
              let _loom_order_45245_3 = (resolve_choice name) in
              Case_entry (name, (_loom_order_45245_0), (_loom_order_45245_1), (_loom_order_45245_2), (_loom_order_45245_3)))
         | name when is_b8 && ((* guard Text b8-natural-form *)name (* compare *)=(* with *) "natural"(* end guard *)) ->
             binary_natural j xs
         | _ -> fail (* probe only *)((fun _seen -> fault "pool_entry.tag" "tag outside tuple/case" (str _seen) (["value",str spelling]) "program/decode" "decode descriptor fields" _seen; _seen) ((* end probe only *)(path j.path "0")(* probe only *)))(* end probe only *) "unknown pool entry form")
    | _ -> fail (* probe only *)((fun _seen -> fault "pool_entry.variant" "neither natural nor sequence" (str _seen) (["value",j.raw]) "program/decode" "decode descriptor payload" _seen; _seen) ((* end probe only *)j.path(* probe only *)))(* end probe only *) "unknown pool entry form"
  in

  let grant = (member "grant" doc) in
  only ["W"; "C"] grant;
  let selection =
    let selection = member "selection" doc in
    let (d,(occurrence,(visit,()))) = unpack selection three (items selection) in
        (let _loom_order_46297_0 = (text d) in
         let _loom_order_46297_1 = (text occurrence) in
         let _loom_order_46297_2 = (natural visit) in
         (_loom_order_46297_0), (_loom_order_46297_1), (_loom_order_46297_2))
  in
  let intervention, schedule =
    if is_b8 || is_fueled then
      let input = member "schedule" context in
      match input.raw with
      | Json.Str _ -> None, str (text input)
      | Json.Dict _ ->
          only ["selection"; "after"; "cause"] input;
          let selection = member "selection" input in
          let d,(o,(v,())) = unpack selection three (items selection) in
          let definition = text d in let occurrence = text o in let visit = natural v in
          let stage = member "after" input in
          let before_quote, after_commit = match text stage with
            | "commit" when is_b8 -> false, true | "hold" when is_b8 -> false, false
            | "before-quote" when e3_mode || is_fueled -> true, false
            | _ when e3_mode -> fail stage.path "expected before-quote, hold or commit"
            | _ -> fail stage.path "expected %s" (if is_b8 then "commit or hold" else "before-quote") in
          let cause = word input "cause" in
          Some { target = (definition, occurrence, visit); before_quote; after_commit; cause },
          obj ["after", str (if before_quote then "before-quote" else if after_commit then "commit" else "hold");
               "cause", str cause; "selection", Json.Arr [str definition; str occurrence; Json.Num visit]]
      | _ -> fail input.path "expected a schedule string or intervention"
    else None, Json.Null
  in
  let reading = if not is_fueled then None else
    let input = member "reading" doc in
    Some (match text input with
      | name when ((* guard Text b13-metered *)name (* compare *)=(* with *) "metered"(* end guard *)) -> Metered
      | name when ((* guard Text b13-reading-a *)name (* compare *)=(* with *) "A"(* end guard *)) -> Reading_a
      | name when ((* guard Text b13-reading-b *)name (* compare *)=(* with *) "B"(* end guard *)) -> Reading_b
      | _ -> fail input.path "a reading is metered, A or B") in
  let statement = if not is_fueled then None else
    let input = member "statement" doc in
    match input.raw with
    | Json.Null -> None
    | _ ->
        only ["text"; "accept"; "reject"] input;
        let claim_text = word input "text" in
        let accept_code = natural (member "accept" input) in
        let reject_code = natural (member "reject" input) in
        if ((* guard Natural b13-answer-codes *)accept_code (* compare *)=(* with *) reject_code(* end guard *)) then
          fail input.path "one code for both answers";
        Some { claim_text; accept_code; reject_code } in
  { intervention; reading; statement;
    builtin_pool = (if is_b8 then Some (List.map text (items (member "builtin_pool" doc))) else None);
    order_choice = (if is_b8 then
      let rec builtin_order = function
        | [] -> invalid_arg "missing built-in order choice"
        | c :: rest ->
            if ((* guard Text b8-order-descriptor *)c.c_name (* compare *)=(* with *) "order"(* end guard *))
            then Some c else builtin_order rest in
      builtin_order built_in else None);
    batch = word doc "batch";
    id = word doc "start";
    context =
      (let _loom_order_49337_0 = ("admission", str (word context "admission")) in
       let _loom_order_49337_1 = ("admission_map", str (word context "admission_map")) in
       let _loom_order_49337_2 = ("build", str (word context "build")) in
       let _loom_order_49337_3 = ("descriptors", obj (let _loom_order_49517_0 = ("canonical", str (word descriptors "canonical")) in
                            let _loom_order_49517_1 = ("hash", str (word descriptors "hash")) in
                            let _loom_order_49517_2 = ("profile", str (word descriptors "profile")) in
                            [ (_loom_order_49517_0);
                             (_loom_order_49517_1);
                             (_loom_order_49517_2) ])) in
       let _loom_order_49337_4 = ("export", str (word context "export")) in
       let _loom_order_49337_5 = ("program", str (word context "program")) in
       let _loom_order_49337_6 = ("schedule", (if is_b8 || is_fueled then schedule else str (word context "schedule"))) in
       let _loom_order_49337_7 = ("scope", str (word context "scope")) in
       [ (_loom_order_49337_0);
        (_loom_order_49337_1);
        (_loom_order_49337_2);
        (_loom_order_49337_3);
        (_loom_order_49337_4);
        (_loom_order_49337_5);
        (_loom_order_49337_6);
        (_loom_order_49337_7) ]);
    profile = word descriptors "profile";
    program = word context "program";
    scope = word context "scope";
     guard_mode; result_maps;
     fixture_key = (if e3_mode then None else if is_b8 || is_fueled then Some (text (member "fixture_key" doc)) else Option.map text (guard_member "fixture_key"));
     truth_choice = List.find (fun c -> c.c_name = "truth") built_in;
    admission_mode = e3_mode || mode "admission_mode" "program-choice-roots";
    rule_mode = mode "rule_mode" "guard-free-first-match";
    tuple_input = None;
    pool = List.map (fun (r, v) -> r,(* probe only *) (pre_read "decode-pool" ["reference", str r];(* end probe only *) (pool_entry v)(* probe only *))(* end probe only *)) (fields (member "pool" doc));
    admissions = List.map (fun (handle, r) ->(* probe only *) pre_read "decode-admission" ["handle", str handle; "reference", r.raw];(* end probe only *) handle, text r) (fields (member "admissions" doc));
    offered = List.map text ((items (member "offered" doc)));
    grant = List.map (fun (limit, v) ->(* probe only *) pre_read "decode-limit" ["key", str limit; "value", v.raw];(* end probe only *) limit, natural v) (fields grant);
    declarations; declaration_list;
    tags; resolve_tag;
    tag_of;
(* probe only *)    by_token;(* end probe only *)
    none_tag = tag_of option_choice Nat.zero;
    entry = word program "entry";
    first_callee = None;
    selected_callee = None;
    written_selection = None;
    definitions = List.map definition (fields (member "definitions" program));
    selection }

let definition_path name = Input.path "/program/definitions" name
let site_path name occurrence = Input.path (definition_path name ^ "/sites") occurrence
let indexed_path at n = at ^ "/" ^ string_of_int n
let first_duplicate xs =
  let rec find seen n = function
    | [] -> assert false
    | x :: rest -> if List.mem x seen then n else find (x :: seen) (n + 1) rest in
  find [] 0 xs

let find_definition s name =
  match List.find_map (fun d -> if (let _loom_ord4_57883_0 = (d.name) in
                                    let _loom_ord4_57883_1 = (name) in
                                    (_loom_ord4_57883_0) = (_loom_ord4_57883_1)) then Some d else None) s.definitions with
  | Some d -> d
  | None -> fail (definition_path name) "unknown definition %s" name

(* The place of a definition that a name was just resolved to. It is found by
   identity, so the name is searched once. *)
let place_of definitions found =
  let rec place position = function
    | [] -> failwith "Program: a definition from another start"
    | d :: rest -> if d == found then position else place (position + 1) rest in
  place 0 definitions

let definition_at s callee = List.nth s.definitions callee.position

(* The same for code that earlier trials share. A start with a reading goes by
   the resolved place. A start of an earlier trial repeats its search, because
   the search's reads and comparisons are lines of the earlier suites' bound
   probe streams. *)
let resolved_places s = Option.is_some s.reading || e3 s.profile || tuple_profile s.profile

let definition_of s callee name =
  if resolved_places s then definition_at s callee else find_definition s name

let mapped s handle =
  match s.tuple_input with
  | Some t -> Hashtbl.find_opt t.targets handle
  | None -> List.assoc_opt handle s.admissions

let first_callee s = match s.first_callee with
  | Some callee -> callee
  | None -> failwith "Program: a start that the document check has not seen"

let with_sites d sites = { d with sites; site_index = index_sites sites }

let site_node d occurrence =
  match (let _loom_ord4_59029_0 = (occurrence) in
         let _loom_ord4_59029_1 = (d.site_index) in
         By_name.find_opt (_loom_ord4_59029_0) (_loom_ord4_59029_1)) with
  | Some n -> n
  | None -> (let _loom_ord4_59096_0 = ((site_path d.name occurrence)) in
             let _loom_ord4_59096_1 = (d.name) in
             fail (_loom_ord4_59096_0) "unknown site %s.%s" (_loom_ord4_59096_1) occurrence)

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
    (let _loom_ord4_59901_0 = (site_id definition occurrence) in
     let _loom_ord4_59901_1 = (".b" ^ string_of_int position) in
     (_loom_ord4_59901_0) ^ (_loom_ord4_59901_1))
  | Variable_of (definition, index, x) -> definition ^ ".r" ^ (let _loom_ord4_60025_0 = (string_of_int index) in
                                                             let _loom_ord4_60025_1 = ("." ^ x) in
                                                             (_loom_ord4_60025_0) ^ (_loom_ord4_60025_1))
  | Counter_of (definition, occurrence) -> site_id definition occurrence ^ ".x"
  | Accumulator_of (definition, occurrence) -> site_id definition occurrence ^ ".y"

let rec pattern_variables = function
  | Var x -> [x]
  | Con (_, _, _, subpatterns) -> List.concat_map pattern_variables subpatterns

let kind_of = function
  | Primitive (op, _) -> primitive_name op
  | Local _ -> "local" | Literal _ -> "literal" | Call _ -> "call"
  | Let _ -> "let" | Tuple _ -> "tuple" | Case _ -> "case" | Case_of _ -> "analysis"
  | Get _ -> "get" | Length _ -> "length"
  | Sum _ -> "add" | Subtract _ -> "sub" | For _ -> "for"

(* The written content of a catalogue entry, for the document check below. *)
type written =
  | Written_natural of string
  | Written_tuple of int list
  | Written_case of string * string * string * int

(* The stack holds one cursor per unfinished vertex. A parent consumes
   its next slot once. A child supplies its class when it finishes. *)
type catalogue_cursor = {
  pool_label : string;
  descriptor : entry;
  mutable remaining : string list;
  mutable next : int;
  mutable children_rev : int list;
}

let check_tuple_input s =
  let entries = Hashtbl.create (List.length s.pool) in
  List.iter (fun (r,e) ->
    if Hashtbl.mem entries r then fail "/pool" "a pool reference is written twice";
    Hashtbl.add entries r e) s.pool;
  let active = Hashtbl.create 16 in
  let done_ = Hashtbl.create 16 in
  let contents = Hashtbl.create 16 in
  let order = ref [] in
  let stack = ref [] in
  let push label descriptor =
    let remaining = match descriptor with
      | Nat_entry _ -> [] | Tuple_entry xs -> xs
      | Case_entry (_,_,_,child,_) -> [child] in
    Hashtbl.add active label ();
    stack := {pool_label=label;descriptor;remaining;next=0;children_rev=[]} :: !stack in
  let supply frame c = frame.children_rev <- c :: frame.children_rev in
  let rec walk () = match !stack with
    | [] -> ()
    | frame :: tail ->
        let r = frame.pool_label in
        (match frame.remaining with
         | child :: rest ->
             let index = frame.next in
             let edge () =
               let parent = Input.path "/pool" r in
               match frame.descriptor with
               | Case_entry _ -> parent ^ "/4"
               | _ -> indexed_path (parent ^ "/1") index in
             frame.remaining <- rest;
             frame.next <- index + 1;
             (match Hashtbl.find_opt done_ child with
              | Some c -> supply frame c
              | None ->
                  if Hashtbl.mem active child then
                    fail (edge ()) "pool reference %s holds itself" child;
                  (match Hashtbl.find_opt entries child with
                   | None -> fail (edge ()) "unknown pool reference %s" child
                   | Some e -> push child e))
         | [] ->
             let descriptor = match frame.descriptor with
               | Nat_entry v -> Written_natural (Core.id v)
               | Tuple_entry _ -> Written_tuple (List.rev frame.children_rev)
               | Case_entry (choice,count,alt,_,_) ->
                   Written_case (choice,Nat.to_decimal count,Nat.to_decimal alt,
                                 List.hd frame.children_rev) in
             if Hashtbl.mem contents descriptor then
               fail (Input.path "/pool" r)
                 (match descriptor with
                  | Written_natural _ -> "two pool references hold one natural: the pool is interned by content"
                  | _ -> "two pool references hold one value: the pool is interned by content");
             let c = Hashtbl.length contents in
             (* probe only *)pre_read "catalogue-classified" ["reference", str r; "class", i c];(* end probe only *)
             Hashtbl.add contents descriptor c;
             Hashtbl.remove active r;
             Hashtbl.add done_ r c;
             order := r :: !order;
             stack := tail;
             (match tail with parent :: _ -> supply parent c | [] -> ()));
        walk () in
  List.iter (fun (r,e) -> if not (Hashtbl.mem done_ r) then (push r e; walk ())) s.pool;
  let targets = Hashtbl.create (List.length s.admissions) in
  List.iter (fun (handle,r) ->
    if not (Hashtbl.mem entries r) then
      fail (Input.path "/admissions" handle) "admission to an unknown pool reference %s" r;
    Hashtbl.add targets handle r) s.admissions;
  {entries;targets;parents_first= !order}

let walk_bound = 100_000

(* What a resolved program guarantees. A document that breaks one of these is
   not a start: it is a tool error, never a report. The answer is the start
   with every written local replaced by the binder it names. *)
let structure ~has_add s =
  let context name = match ((match (let _loom_ord4_61117_0 = (name) in
                                    let _loom_ord4_61117_1 = (s.context) in
                                    lookup_key "context-check" (_loom_ord4_61117_0) (_loom_ord4_61117_1)) with Some found -> found | None -> raise Not_found)) with Json.Str x -> x | _ -> "" in
  if context "export" <> "b" then fail "/context/export" "this increment defines export b only";
  if Option.is_none s.intervention && context "schedule" <> "no-external-interruption" then
    fail "/context/schedule" "this increment defines the schedule with no external interruption only";
  if (((* guard Text scope-check *)s.scope (* compare *)<>(* with *) "serial-root"(* end guard *))) then fail "/context/scope" "this increment defines the serial root scope only";
  (* A compiled program of edition 3 takes no other labels either. *)
  if e3 s.profile then begin
    let labels = match List.assoc "descriptors" s.context with Json.Dict fields -> fields | _ -> [] in
    List.iter (fun (name, label) ->
      if List.assoc_opt name labels <> Some (Json.Str label) then
        fail ("/context/descriptors/" ^ name) "this edition defines the label %s only" label)
      ["canonical","K0"; "hash","H0"]
  end;
  if s.rule_mode && not s.admission_mode then fail "/rule_mode" "rule_mode needs admission_mode";
  if s.guard_mode && not s.rule_mode then fail "/guard_mode" "supplied membership needs resolved programs and rules";
  if s.guard_mode then begin
    let pool_keys =
      match s.result_maps with
      | [] -> []
      | _ -> List.sort String.compare (List.map fst s.pool) in
    List.iter (fun (name, records) ->
      let keys = List.sort String.compare (List.map fst records) in
      let complete = equal_domain keys pool_keys in
      (* B15 probe *) if Probe_switch.enabled then step "b15-result-map-coverage"
        ["map", str name] (* end probe *);
      if not complete then fail (* probe only *)((fun _seen -> fault "structure.result_map" "sorted key domains differ" (str _seen) (["keys",strings keys;"pool_keys",strings pool_keys;"pool_path",str "/pool"]) "program/structure" "next map or implicit-test validation" _seen; _seen) ((* end probe only *)(Input.path "/result_maps" name)(* probe only *)))(* end probe only *) "a result map must give one supplied record for every pool reference") s.result_maps;
    let test_arity name count supplied reference =
      let test = try (* probe only *)(fun lookup s name -> match lookup s name with
        | answer -> pre_read "implicit-test-definition" ["test", str name; "found", Json.Bool true]; answer
        | exception (Malformed _ as error) -> pre_read "implicit-test-definition" ["test", str name; "found", Json.Bool false]; raise error) (* end probe only *)find_definition s name with Malformed _ -> fail (reference ()) "unknown definition %s" name in

      if ((((* guard Int implicit-test-minimum *)count (* compare *)<(* with *) 1(* end guard *))) ||
        ((((* guard Int implicit-test-maximum *)count (* compare *)>(* with *) 2(* end guard *))) ||
         (let length = List.length test.parameters in

          ((* guard Int implicit-test-count *)length (* compare *)<>(* with *) count(* end guard *))))) then
        fail (if count < 1 || count > 2 then supplied () else definition_path name ^ "/parameters") "unpriced or inconsistent test arity at %s" name;
      let conditions = test.conditions in
      if (((* guard Bool implicit-test-conditions *)(match conditions with [] -> false | _::_ -> true) (* compare *)=(* with *) true(* end guard *))) then
        fail (definition_path name ^ "/conditions") "conditions on an implicitly invoked test (%s) are outside this trial" name in
    List.iter (fun d ->
      if (let _loom_ord4_64216_0 = (d.name) in
          let _loom_ord4_64216_1 = (s.entry) in
          (_loom_ord4_64216_0) = (_loom_ord4_64216_1)) && ((((* guard Bool entry-conditions *)(match d.conditions with [] -> false | _::_ -> true) (* compare *)=(* with *) true(* end guard *))) || (((* guard Bool entry-result-check *)Option.is_some d.result_check (* compare *)=(* with *) true(* end guard *)))) then
        fail (let _loom_ord4_64508_0 = (definition_path d.name) in
              let _loom_ord4_64508_1 = ((if d.conditions <> [] then "/conditions" else "/result_check")) in
              ((_loom_ord4_64508_0) ^ (_loom_ord4_64508_1))) "the trial's top entry has no inserted condition or result check";
      List.iter (function
        | _, (Local _ | Literal _ | Let _ | Call _) -> ()
        | site, _ -> fail (site_path d.name site ^ "/0") "the guarded program uses a form outside the B15 grammar") d.sites;
      List.iteri (fun index (name, positions) ->
        List.iteri (fun position n ->
          let count = List.length d.parameters in
          (* probe only *)if position = 0 then pre_read "condition-positions"
            (let _loom_ord4_65102_0 = ("positions", Json.Arr (List.map i positions)) in
             let _loom_ord4_65102_1 = ("parameters", i count) in
             ["definition", str d.name; "test", str name; (_loom_ord4_65102_0); (_loom_ord4_65102_1)]);(* end probe only *)
          if ((* guard Int condition-position *)n (* compare *)>=(* with *) count(* end guard *)) then
            fail (indexed_path (indexed_path (definition_path d.name ^ "/conditions") index ^ "/on") position) "condition outside parameter vector") positions;
        test_arity name (List.length positions) (fun () -> indexed_path (definition_path d.name ^ "/conditions") index ^ "/on") (fun () -> indexed_path (definition_path d.name ^ "/conditions") index ^ "/test")) d.conditions;
      List.iter (fun (site, checks) ->
        let count = match site_node d site with Call (_, args) -> List.length args | _ -> assert false in
        List.iter (fun (n, name) ->(* probe only *)
          pre_read "membership-position" (let _loom_ord4_65963_0 = ("position", i n) in
                                          let _loom_ord4_65963_1 = ("arity", i count) in
                                          let _loom_ord4_65963_2 = ("test", optional str name) in
                                          ["definition", str d.name; "site", str site; (_loom_ord4_65963_0); (_loom_ord4_65963_1); (_loom_ord4_65963_2); "in_range", Json.Bool (n < count)]);(* end probe only *)
          if (let _loom_ord4_66139_0 = (n) in
              let _loom_ord4_66139_1 = (count) in
              (_loom_ord4_66139_0) >= (_loom_ord4_66139_1)) then (let _loom_ord4_66155_0 = ((indexed_path (site_path d.name site ^ "/3") n)) in
                              let _loom_ord4_66155_1 = (d.name) in
                              fail (_loom_ord4_66155_0) "membership outside parameter vector at %s.%s" (_loom_ord4_66155_1) site);
          Option.iter (fun test -> let source () = indexed_path (site_path d.name site ^ "/3") n in test_arity test 1 source source) name) checks) d.memberships) s.definitions
  end;
  (* A start with a reading: unary definitions over naturals with entry, reads, call, let,
     arithmetic or a legacy counted loop, and nothing of the other
     trials. Its reading must be the one its program calls for, so the two
     loop readings are never given silently for each other. *)
  (match s.reading with
   | None ->
     (* A pattern, not a marked comparison: a start of another descriptor keeps its probe stream. *)
     (match s.profile with
      | "b13-pair" -> fail "/context/descriptors/profile" "the b13-pair trial descriptor needs a reading"
      | "a1-add-pair" -> fail "/context/descriptors/profile" "the a1-add-pair trial descriptor needs a reading"
      | _ -> ())
   | Some reading ->
     if s.admission_mode || s.rule_mode || s.guard_mode then
       fail "/reading" "a start with a reading uses no other trial's mode";
     let loops = ref 0 in
     List.iter (fun d ->
       let count = List.length d.parameters in
       if ((* guard Int b13-unary-definition *)count (* compare *)<>(* with *) 1(* end guard *)) then
         (match s.profile with
          | "a1-add-pair" -> fail (definition_path d.name ^ "/parameters") "a definition of an a1-add-pair start takes one parameter"
          | _ -> fail (definition_path d.name ^ "/parameters") "a definition of a b13-pair start takes one parameter");
       List.iter (function
         | _, (Local _ | Literal _ | Call _ | Let _ | Subtract _) -> ()
         | _, Sum _ -> has_add := true
         | _, For _ -> incr loops
         | site, _ -> fail (site_path d.name site ^ "/0") "the program uses a form outside the B13 grammar") d.sites)
       s.definitions;
     let written = !loops in
     let has_loop = ((* guard Int b13-written-loops *)written (* compare *)>(* with *) 0(* end guard *)) in
     (match reading, s.profile with
      | (Reading_a | Reading_b), "a1-add-pair" ->
          fail "/reading" "a1-add-pair requires metered reading"
      | (Reading_a | Reading_b), _ when !has_add ->
          fail "/reading" "addition requires metered reading"
      | _ -> ());
     (match reading with
      | Metered -> if has_loop then fail "/reading" "a program that writes a counted loop is read under A or B"
      | Reading_a | Reading_b -> if not has_loop then fail "/reading" "a program that writes no counted loop is metered");
     (match s.intervention with
      | None -> ()
      | Some { target = (definition, occurrence, visit); _ } ->
        let at = "/context/schedule/selection" in
        if ((* guard Natural b13-schedule-visit *)visit (* compare *)=(* with *) Nat.zero(* end guard *)) then
          fail (at ^ "/2") "a scheduled visit is positive";
        let d = try find_definition s definition with Malformed _ -> fail (at ^ "/0") "unknown definition %s" definition in
        let priced =
          if ((* guard Text b13-schedule-entry *)occurrence (* compare *)=(* with *) "entry"(* end guard *)) then definition = s.entry
          else match List.assoc_opt occurrence d.sites with
            | Some (Local _ | Literal _ | Call _ | Subtract _) -> true
            | Some (Sum _) -> (match s.profile with "a1-add-pair" -> true | _ -> false)
            | _ -> false in
        if not priced then fail (at ^ "/1") "no priced event at %s.%s" definition occurrence));
  (* The B11 page supplies natural roots and only one case spelling.
     Keeping the syntax closed here ensures every obtained operand has
     a contribution, without guessing a price for other cases. *)
  (match s.profile with
   | "b11-pair" ->
     if not s.admission_mode || s.rule_mode || Option.is_some s.builtin_pool ||
        Option.is_some s.reading || s.declarations <> [] then
       fail "/context/descriptors/profile" "expected the B11 program-choice-roots fragment";
     List.iter (function
       | _, Nat_entry _ -> ()
       | r, _ -> fail (Input.path "/pool" r) "expected a B11 natural") s.pool;
     List.iter (fun d ->
       List.iter (function
         | _, Case ("option", n, _, payload) when Nat.equal n Nat.zero &&
               (match List.assoc_opt payload d.sites with Some (Tuple []) -> true | _ -> false) -> ()
         | occurrence, Case _ ->
             fail (site_path d.name occurrence) "B11 writes only option.0 of an empty tuple"
         | _ -> ()) d.sites) s.definitions
   | _ -> ());
  (* Other descriptors keep their original admission restrictions. *)
  if (((* guard Bool admission-mode *)s.admission_mode (* compare *)=(* with *) true(* end guard *)) && ((* guard Text admission-profile *)s.profile (* compare *)<>(* with *) "b4-pair"(* end guard *))) && Option.is_none s.builtin_pool && (match s.profile with "b11-pair" -> false | _ -> true) then
    fail "/context/descriptors/profile" "admission_mode is defined for the b4-pair trial descriptor only";
  let s =
    if e3 s.profile || tuple_profile s.profile then
      {s with tuple_input = Some (check_tuple_input s)}
    else begin
  (* The catalogue is a finite acyclic graph, and it is interned by content:
     no two references hold one value. Written descriptors are compared here,
     in the document, before any run. *)
  let classes : (written, int) Hashtbl.t = Hashtbl.create 16 in
  let class_of : (string, int) Hashtbl.t = Hashtbl.create 16 in
  let edge_path path r = match path with
    | [] -> Input.path "/pool" r
    | parent :: _ ->
        let at = Input.path "/pool" parent in
        (match (let _loom_ord4_70012_0 = (parent) in
                let _loom_ord4_70012_1 = (s.pool) in
                List.assoc (_loom_ord4_70012_0) (_loom_ord4_70012_1)) with
         | Tuple_entry slots -> (let _loom_ord4_70074_0 = ((at ^ "/1")) in
                                 let _loom_ord4_70074_1 = ((Option.get (List.find_index (String.equal r) slots))) in
                                 indexed_path (_loom_ord4_70074_0) (_loom_ord4_70074_1))
         | Case_entry _ -> at ^ "/4"
         | Nat_entry _ -> at) in
  let rec classify path (* probe only *)_edge(* end probe only *) r =
    match ((* probe only *)read_optional_int "catalogue-class" (* end probe only *)(Hashtbl.find_opt class_of r)) with
    | Some c -> c
    | None ->
      if (has_text "catalogue-cycle" r path) then fail (* probe only *)((fun _seen -> fault "catalogue.cycle" "member of active ancestor list" (str _edge) (["key",str r;"ancestors",strings (List.rev path);"member",Json.Bool true]) "program/catalogue" "descriptor lookup for this edge" _seen; _seen) ((* end probe only *)(edge_path path r)(* probe only *)))(* end probe only *) "pool reference %s holds itself" r;
      let inner = classify (r :: path) in
      let content =
        match (let _loom_ord4_70933_0 = (r) in
               let _loom_ord4_70933_1 = (s.pool) in
               (lookup_key "catalogue-descriptor" (_loom_ord4_70933_0) (_loom_ord4_70933_1))) with
        | None -> fail (* probe only *)((fun _seen -> fault "catalogue.lookup" "descriptor lookup returned None" (str _edge) (["key",str r;"domain",str "/pool";"exists",Json.Bool false]) "program/catalogue" "inspect descriptor from this lookup" _seen; _seen) ((* end probe only *)(edge_path path r)(* probe only *)))(* end probe only *) "unknown pool reference %s" r
        | Some (Nat_entry v) -> Written_natural (Core.id v)
        | Some (Tuple_entry slots) -> Written_tuple ((* probe only *)(fun map f xs -> let index = ref 0 in map (fun x -> let at = (let _loom_ord4_71540_0 = (Input.path "/pool" r) in
                                                             let _loom_ord4_71540_1 = ("/1/" ^ string_of_int !index) in
                                                             (_loom_ord4_71540_0) ^ (_loom_ord4_71540_1)) in incr index; f at x) xs) (* end probe only *)List.map inner slots)
        | Some (Case_entry (choice, count, alternative, payload, _)) ->
          Written_case (choice, Nat.to_decimal count, Nat.to_decimal alternative, inner (* probe only *)(Input.path "/pool" r ^ "/4")(* end probe only *) payload)
      in
      (match ((* probe only *)read_optional_int "catalogue-unique" (* end probe only *)(Hashtbl.find_opt classes content)), content with
       | Some _, Written_natural _ -> fail (Input.path "/pool" r) "two pool references hold one natural: the pool is interned by content"
       | Some _, _ -> fail (Input.path "/pool" r) "two pool references hold one value: the pool is interned by content"
       | None, _ -> ());
      let c = Hashtbl.length classes in(* probe only *)
      pre_read "catalogue-classified" ["reference", str r; "class", i c];(* end probe only *)
      Hashtbl.add classes content c;
      Hashtbl.add class_of r c;
      c
  in
  if not (distinct_at "catalogue-domain" (List.map fst s.pool)) then fail "/pool" "a pool reference is written twice";
  List.iter (fun (r, _) -> ignore (classify [] (* probe only *)(Input.path "/pool" r)(* end probe only *) r)) s.pool;
  List.iter (fun (handle, r) -> if not (let _loom_ord4_72833_0 = (r) in
                                        let _loom_ord4_72833_1 = (s.pool) in
                                        ((has_key "admission-target" (_loom_ord4_72833_0) (_loom_ord4_72833_1)))) then fail (Input.path "/admissions" handle) "admission to an unknown pool reference %s" r)
    s.admissions;
    s
    end in
  (match s.tuple_input with
   | None ->
       if not (distinct_at "offer-domain" s.offered) then
         fail (indexed_path "/offered" (first_duplicate s.offered)) "a handle is offered twice"
   | Some _ ->
       let seen = Hashtbl.create 16 in
       List.iteri (fun index handle ->
         if Hashtbl.mem seen handle then
           fail (indexed_path "/offered" index) "a handle is offered twice";
         Hashtbl.add seen handle ()) s.offered);
  if e3 s.profile then
    List.iteri (fun pos r ->
      if not (Hashtbl.mem (Option.get s.tuple_input).entries r) then
        fail (indexed_path "/builtin_pool" pos) "unknown reserved root %s" r)
      (Option.get s.builtin_pool);
  if tuple_profile s.profile then begin
    if s.declaration_list || s.declarations <> [] then
      fail "/declarations" "%s requires an empty declaration object" s.profile;
    List.iter (function
      | r, Case_entry _ -> fail (Input.path "/pool" r) "case outside %s" s.profile
      | _ -> ()) s.pool
  end else
  if not s.admission_mode then begin
    List.iter (fun (r, e) ->
      let kind = match e with Nat_entry _ -> "natural" | Tuple_entry _ -> "tuple" | Case_entry _ -> "case" in
      (* probe only *)pre_read "catalogue-profile-kind" ["reference", str r; "kind", str kind];(* end probe only *)
      if ((* guard Text catalogue-profile *)kind (* compare *)<>(* with *) "natural"(* end guard *)) then
        fail (Input.path "/pool" r) "the compound pool entry %s needs admission_mode" r) s.pool;
    if not (distinct_at "declaration-domain" (List.map fst s.declarations)) then
      fail (indexed_path "/declarations" (first_duplicate (List.map fst s.declarations)) ^ "/0") "a choice is declared twice";
    List.iteri (fun index (choice, _) -> if (has_key "declaration-builtin" choice builtins) then fail (if s.declaration_list then indexed_path "/declarations" index ^ "/0" else Input.path "/declarations" choice) "declaration %s repeats a built-in choice" choice)
      s.declarations
  end;
  (* The printed form writes the name of a declared choice bare, so two values
     could read alike. The owner's rule of 2026-12-21 may be loosened once such
     names are printed in quotes. *)
  List.iteri (fun index (choice, _) ->
    if has_print_mark choice then begin
      (* probe only *)pre_read "declaration-print-mark" ["choice", str choice];(* end probe only *)
      fail (if s.declaration_list then indexed_path "/declarations" index ^ "/0" else Input.path "/declarations" choice)
        "choice name %s has a mark of the printed form, one of . ( ) , ⟨ ⟩" choice
    end)
    s.declarations;
  if s.definitions = [] then fail "/program/definitions" "no definition";
  if not (distinct_at "definition-domain" (List.map (fun d -> d.name) s.definitions)) then fail "/program/definitions" "a definition is written twice";
  (* Positions survive the order-preserving map below. Defer every
     diagnostic until its original document or observer checkpoint. *)
  let classify name occurrence =
    let rec locate position = function
      | [] -> None, `Missing
      | d :: rest when d.name <> name -> locate (position + 1) rest
      | d :: _ ->
          let kind =
            if occurrence = "entry" then
              (if name = s.entry then `Priced else `Structural)
            else match List.assoc_opt occurrence d.sites with
              | None -> `Missing
              | Some (Let _ | Case_of _ | For _) -> `Structural
              | Some _ -> `Priced in
          Some {position; label = d.name}, kind
    in locate 0 s.definitions in
  let selected_place, written_selection, timer_place =
    if not (e3 s.profile) then None, None, None else
    let name, occurrence, _ = s.selection in
    let ((place, kind) as selected) = classify name occurrence in
    let scheduled = Option.map (fun timer ->
      let target, site, _ = timer.target in
      if target = name && site = occurrence then selected else classify target site)
      s.intervention in
    place, Some kind, scheduled in
  let definitions = List.map (fun d ->
    if not (name_ok d.name) then (let _loom_ord4_74415_0 = ((definition_path d.name)) in
                                  let _loom_ord4_74415_1 = (d.name) in
                                  fail (_loom_ord4_74415_0) "definition name %S" (_loom_ord4_74415_1));
    if not (distinct_at "parameter-domain" d.parameters) then (let _loom_ord4_74536_0 = ((let _loom_ord4_74541_0 = ((definition_path d.name ^ "/parameters")) in
                                                             let _loom_ord4_74541_1 = ((first_duplicate d.parameters)) in
                                                             (indexed_path (_loom_ord4_74541_0) (_loom_ord4_74541_1)))) in
                                                             let _loom_ord4_74536_1 = (d.name) in
                                                             fail (_loom_ord4_74536_0) "repeated parameter in %s" (_loom_ord4_74536_1));
    List.iteri (fun index p ->
      if not (name_ok p) || p = "entry" || (let _loom_ord4_74737_0 = (p) in
                                            let _loom_ord4_74737_1 = (d.sites) in
                                            List.mem_assoc (_loom_ord4_74737_0) (_loom_ord4_74737_1)) then (let _loom_ord4_74767_0 = ((indexed_path (definition_path d.name ^ "/parameters") index)) in
                                                             let _loom_ord4_74767_1 = (d.name) in
                                                             fail (_loom_ord4_74767_0) "parameter name %S in %s" p (_loom_ord4_74767_1)))
      d.parameters;
    List.iter (fun (occurrence, _) ->
      if not (name_ok occurrence) || occurrence = "entry" then (let _loom_ord4_74991_0 = ((site_path d.name occurrence)) in
                                                             let _loom_ord4_74991_1 = (d.name) in
                                                             fail (_loom_ord4_74991_0) "site name %S in %s" occurrence (_loom_ord4_74991_1)))
      d.sites;
    (* First the tree: every site has one parent, and a root reaches it. A
       written local is resolved on the way against the binders in scope. It
       must spell exactly one of them: a spelling that two binders in scope
       share does not say which one the document means. *)
    let seen = Hashtbl.create 16 in
    let resolved : (string, binder) Hashtbl.t = Hashtbl.create 16 in
    let targets : (string, int) Hashtbl.t = Hashtbl.create 16 in
    (* A B8 occurrence can be used by two written positions. Check each distinct
       lexical environment once and reject a cycle before descending again. *)
    let active = Hashtbl.create 8 and checked = Hashtbl.create 16 in
    let rec walk scope occurrence =
      if (e3 s.profile || Option.is_none s.builtin_pool) then walk_site scope occurrence
      else if Hashtbl.mem active occurrence then fail (site_path d.name occurrence) "cyclic occurrence"
      else if not (Hashtbl.mem checked (occurrence,scope)) then begin
        if Hashtbl.length checked >= walk_bound then fail (site_path d.name occurrence) "occurrence walk bound";
        Hashtbl.add active occurrence ();
        walk_site scope occurrence;
        Hashtbl.remove active occurrence;
        Hashtbl.replace checked (occurrence,scope) ()
      end
    and walk_site scope occurrence =
      if (e3 s.profile || Option.is_none s.builtin_pool) && Hashtbl.mem seen occurrence then (let _loom_ord4_76457_0 = ((site_path d.name occurrence)) in
                                                             let _loom_ord4_76457_1 = (d.name) in
                                                             fail (_loom_ord4_76457_0) "site %s.%s has two parents" (_loom_ord4_76457_1) occurrence);
      Hashtbl.replace seen occurrence ();
      let n = site_node d occurrence in
      match n with
      | Local written ->
        (match List.sort_uniq compare (List.filter_map (fun binder -> if (let _loom_ord4_76739_0 = (spelling binder) in
                                                             let _loom_ord4_76739_1 = (written) in
                                                             (_loom_ord4_76739_0) = (_loom_ord4_76739_1)) then Some binder else None) scope) with
         | [binder] ->
           (match Hashtbl.find_opt resolved occurrence with
            | Some prior when prior <> binder -> fail (site_path d.name occurrence ^ "/1") "shared local has incompatible binders"
            | _ -> Hashtbl.replace resolved occurrence binder)
         | [] -> (let _loom_ord4_77099_0 = ((site_path d.name occurrence ^ "/1")) in
                  let _loom_ord4_77099_1 = (d.name) in
                  fail (_loom_ord4_77099_0) "unbound local %s at %s.%s" written (_loom_ord4_77099_1) occurrence)
         | _ ->
           (let _loom_ord4_77222_0 = ((site_path d.name occurrence ^ "/1")) in
            let _loom_ord4_77222_1 = (d.name) in
            fail (_loom_ord4_77222_0) "the local %s at %s.%s is the written name of two binders in scope, a branch binder and a rule variable: the written form does not tell them apart"
             written (_loom_ord4_77222_1) occurrence))
      | Literal r -> if not (match s.tuple_input with Some t -> Hashtbl.mem t.entries r | None -> let _loom_ord4_77480_0 = (r) in
                             let _loom_ord4_77480_1 = (s.pool) in
                             ((has_key "literal-target" (_loom_ord4_77480_0) (_loom_ord4_77480_1)))) then (let _loom_ord4_77523_0 = ((site_path d.name occurrence ^ "/1")) in
                                                             let _loom_ord4_77523_1 = (d.name) in
                                                             fail (_loom_ord4_77523_0) "literal outside the pool at %s.%s" (_loom_ord4_77523_1) occurrence)
      | Call (target, arguments) ->
        let found = (find_definition s target) in
        let expected = List.length found.parameters in
        Hashtbl.replace targets occurrence (place_of s.definitions found);
        let count = List.length arguments in
        if ((* guard Int call-arity *)count (* compare *)<>(* with *) expected(* end guard *)) then
          (let _loom_ord4_77990_0 = ((site_path d.name occurrence ^ "/2")) in
           let _loom_ord4_77990_1 = (d.name) in
           fail (_loom_ord4_77990_0) "argument count at %s.%s" (_loom_ord4_77990_1) occurrence);
        List.iter (walk scope) arguments
      | Let (initializer_, body) ->
        walk scope initializer_;
        walk (Let_of (d.name, occurrence) :: scope) body
      (* One written subtree, two evaluated positions. *)
      | (Primitive (_, (l,r)) | Sum (l,r) | Subtract (l,r)) when e3 s.profile && l = r ->
          walk scope l
      | Primitive (_, (left,right)) -> List.iter (walk scope) [left;right]
      | Length child -> walk scope child
      | Get (left, right) -> List.iter (walk scope) [left;right]
      | Sum (left, right) | Subtract (left, right) -> List.iter (walk scope) [left;right]
      | For (bound, seed, body) ->
        List.iter (walk scope) [bound;seed];
        walk (Counter_of (d.name, occurrence) :: Accumulator_of (d.name, occurrence) :: scope) body
      | Tuple members -> List.iter (walk scope) members
      | Case (_, _, _, payload) -> walk scope payload
      | Case_of (subject, _, _, branches, otherwise) ->
        if not s.admission_mode then (let _loom_ord4_78772_0 = ((site_path d.name occurrence ^ "/0")) in
                                      let _loom_ord4_78772_1 = (d.name) in
                                      fail (_loom_ord4_78772_0) "the case analysis at %s.%s needs admission_mode" (_loom_ord4_78772_1) occurrence);
        walk scope subject;
        List.iter (fun (position, _, body) -> walk (Branch_of (d.name, occurrence, position) :: scope) body)
          (Branch_map.entries branches);
        Option.iter (walk scope) otherwise
    in
    (match d.shape with
     | Plain root -> walk (List.map (fun p -> Parameter_of (d.name, p)) d.parameters) root
     | Ruled rules ->
       if not (e3 s.profile) && not s.rule_mode then (let _loom_ord4_79279_0 = ((definition_path d.name ^ "/rules")) in
                                let _loom_ord4_79279_1 = (d.name) in
                                fail (_loom_ord4_79279_0) "the definition %s by rules needs rule_mode" (_loom_ord4_79279_1));
       List.iteri (fun index rule ->
         let rec grammar at = function
           | Var x -> if not (name_ok x) then (let _loom_ord4_79495_0 = ((* probe only *)((fun _seen -> fault "grammar.variable" "empty or contains dot" (str _seen) (["value",str x]) "program/structure" "next pattern or rule-body walk" _seen; _seen) ((* end probe only *)(at ^ "/1")(* probe only *)))(* end probe only *)) in
                                               let _loom_ord4_79495_1 = (d.name) in
                                               fail (_loom_ord4_79495_0) "pattern variable name %S in %s" x (_loom_ord4_79495_1))
           | Con (_, _, _, subpatterns) ->
             let count = List.length subpatterns in
             if ((* guard Int subpattern-count *)count (* compare *)>(* with *) 1(* end guard *)) then
               (let _loom_ord4_80003_0 = ((* probe only *)((fun _seen -> fault "grammar.children" "subpattern count > 1" (str (at ^ "/3")) (let _loom_ord4_80105_0 = ("count",i count) in
                                                             let _loom_ord4_80105_1 = ("limit",i 1) in
                                                             ([(_loom_ord4_80105_0);(_loom_ord4_80105_1)])) "program/structure" "visit first child pattern" _seen; _seen) ((* end probe only *)(at ^ "/3/1")(* probe only *)))(* end probe only *)) in
                let _loom_ord4_80003_1 = (d.name) in
                fail (_loom_ord4_80003_0) "a constructor pattern in %s holds more than one subpattern" (_loom_ord4_80003_1));
             List.iteri (fun i p -> grammar (indexed_path (at ^ "/3") i) p) subpatterns
         in
         List.iteri (fun i p -> grammar (indexed_path (indexed_path (definition_path d.name ^ "/rules") index ^ "/patterns") i) p) rule.patterns;
         (* A rule body sees its own head's variables and nothing else. *)
         (let _loom_ord4_80671_0 = ((List.map (fun x -> Variable_of (d.name, index, x)) (List.concat_map pattern_variables rule.patterns))) in
          let _loom_ord4_80671_1 = (rule.body) in
          walk (_loom_ord4_80671_0)
           (_loom_ord4_80671_1)))
         rules);
    let d = if (e3 s.profile || Option.is_none s.builtin_pool) then d else
      with_sites d (List.filter (fun (site,_) -> Hashtbl.mem seen site) d.sites) in
    let expected = List.length d.sites in
    let count = Hashtbl.length seen in
    if ((* guard Int reached-site-count *)count (* compare *)<>(* with *) expected(* end guard *)) then begin
      let occurrence, _ = List.find (fun (k,_) -> not (Hashtbl.mem seen k)) d.sites in
      (let _loom_ord4_81243_0 = ((site_path d.name occurrence)) in
       let _loom_ord4_81243_1 = (d.name) in
       fail (_loom_ord4_81243_0) "unreachable site in %s" (_loom_ord4_81243_1))
    end;
    with_sites d
        (List.map (fun (occurrence, n) ->
          occurrence,
          (match n with
           | Local _ -> Local (Hashtbl.find resolved occurrence)
           | Literal r -> Literal r
           | Call (target, arguments) -> Call ({ position = Hashtbl.find targets occurrence; label = target }, arguments)
           | Let (initializer_, body) -> Let (initializer_, body)
           | Primitive (op, members) -> Primitive (op, members)
           | Get (left, right) -> Get (left, right)
           | Length child -> Length child
           | Sum (left, right) -> Sum (left, right)
           | Subtract (left, right) -> Subtract (left, right)
           | For (bound, seed, body) -> For (bound, seed, body)
           | Tuple members -> Tuple members
           | Case (choice, alternative, tag, payload) -> Case (choice, alternative, tag, payload)
           | Case_of (subject, choice, resolution, branches, otherwise) ->
             Case_of (subject, choice, resolution, branches, otherwise)))
          d.sites))
    s.definitions
  in
  let resolved name =
    match List.find_map (fun d -> if (let _loom_ord4_82300_0 = (d.name) in
                                      let _loom_ord4_82300_1 = (name) in
                                      (_loom_ord4_82300_0) = (_loom_ord4_82300_1)) then Some d else None) definitions with
    | Some d -> d
    | None -> fail (definition_path name) "unknown definition %s" name
  in
  let entry = try resolved s.entry with Malformed _ -> fail "/program/entry" "unknown definition %s" s.entry in
  (match entry.shape with
   | Plain _ -> ()
   | Ruled _ -> fail (definition_path entry.name ^ "/rules") "the entry must be a definition with a root, not one by rules");
  let parameters = entry.parameters in
  let entry_count = List.length parameters in
  let reject_entry wrong_entry_arity =
    fail (if wrong_entry_arity then definition_path entry.name ^ "/parameters" else "/offered")
      "this increment defines a unary entry with one offered handle only" in
  if ((* guard Int entry-arity *)entry_count (* compare *)<>(* with *) 1(* end guard *)) then reject_entry true else begin
  let offered = s.offered in
  let count = ((* probe only *)read_count "entry-offer-count" (* end probe only *)(List.length offered)) in
  if ((* guard Int entry-offer-arity *)count (* compare *)<>(* with *) 1(* end guard *)) then reject_entry false;
  let callee_of d = { position = place_of definitions d; label = d.name } in
  (* A reading's selection is resolved here too, once. An unknown name is no
     fault of the document: only the linked-exact observer reports it, from
     this answer. An earlier trial's selection is searched there, for the
     reason at [definition_of]. *)
  let selected_callee =
    if e3 s.profile then selected_place else
    if not (resolved_places s) then None else
      let name, _, _ = s.selection in
      (match resolved name with d -> Some (callee_of d) | exception Malformed _ -> None) in
    if e3 s.profile then Option.iter (fun timer ->
      let name, occurrence, visit = timer.target in
      let at = "/context/schedule/selection" in
      if Nat.equal visit Nat.zero then fail (at ^ "/2") "a scheduled visit is positive";
      match Option.get timer_place with
      | None, _ -> fail (definition_path name) "unknown definition %s" name
      | Some _, `Priced -> ()
      | Some _, _ -> fail (at ^ "/1") "no priced event at %s.%s" name occurrence)
      s.intervention;
  { s with definitions; first_callee = Some (callee_of entry); selected_callee; written_selection } end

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
  let expected = List.length d.parameters in
  let count = List.length rule.patterns in
  (((* guard Int unconditional-head-arity *)count (* compare *)=(* with *) expected(* end guard *)))
  && List.for_all (function Var _ -> true | Con _ -> false) rule.patterns
  && distinct_at "pattern-variable-domain" (List.concat_map pattern_variables rule.patterns)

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
        | Length child -> mark child
        | Get (left, right) | Primitive (_, (left,right)) | Sum (left, right) | Subtract (left,right) -> List.iter mark [left;right]
        | For (bound, seed, body) -> List.iter mark [bound;seed;body]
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

(* Two limits of this tool concern the evidence it can verify and the
   positions through which it can propagate failure. They concern execution
   alone, so [main] applies them only to a start with no established
   pre-entry ground: a start with a ground gets its report, or the
   diagnostic of several grounds, whatever its bodies hold.

   They bind only live sites of reached definitions. A definition is reached
   when a call at a live site leads to it from the entry; a definition that
   no such call reaches runs nothing. *)
(* probe only *)let pre_entry_admission_lookup operation lookup handle admissions =
  let reference = lookup handle admissions in
  if Probe_switch.enabled then pre_read operation
    ["handle", str handle; "found", Json.Bool (Option.is_some reference);
     "reference", (match reference with Some r -> str r | None -> Json.Null)];
  reference

(* end probe only *)let pending_limits s =
  if e3 s.profile then begin
    (* Only after zero grounds. Reach by resolved place, including recursive edges. *)
    let live = Array.of_list (List.map live_sites s.definitions) in
    let reached = Array.make (Array.length live) false in
    let rec reach = function
      | [] -> ()
      | c :: rest when reached.(c.position) -> reach rest
      | c :: rest ->
          reached.(c.position) <- true;
          let d = definition_at s c in
          let rec check child = match site_node d child with
            | Let (_, body) -> check body
            | Case_of _ -> fail (site_path d.name child) "analysis as a live primitive operand"
            | _ -> () in
          let inspect = function
            | _, Call (callee, _) -> Some callee
            | _, Length x -> check x; None
            | _, (Primitive (_, (l,r)) | Get (l,r) | Sum (l,r) | Subtract (l,r)) ->
                check l; check r; None
            | _ -> None in
          reach (List.filter_map inspect live.(c.position) @ rest)
    in reach [first_callee s]
  end else
  let resolved = definition_of s in
  let first = first_callee s in
  let entry = resolved first s.entry in
  let live = List.map (fun d -> (let _loom_ord4_87826_0 = (d.name) in
                                 let _loom_ord4_87826_1 = (live_sites d) in
                                 (_loom_ord4_87826_0), (_loom_ord4_87826_1))) s.definitions in
  let live_of d = List.assoc d.name live in
  let reached : (string, unit) Hashtbl.t = Hashtbl.create 16 in
  let rec reach = function
    | [] -> ()
    | { label = name; _ } :: rest when Hashtbl.mem reached name -> reach rest
    | ({ label = name; _ } as callee) :: rest ->
      Hashtbl.add reached name ();
      reach (List.filter_map (function _, Call ({ label = target; _ } as callee, _) -> Some callee | _ -> None) (live_of (resolved callee name)) @ rest)
  in
  reach [{ first with label = entry.name }];
  let reached_definitions = List.filter (fun d -> Hashtbl.mem reached d.name) s.definitions in
  (* A subject can carry a structural origin. At the other consuming
     positions below this tool screens out an analysis, even through let
     bodies. Each live site still has its own operands checked. *)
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
          (let _loom_ord4_89017_0 = ((site_path d.name child)) in
           let _loom_ord4_89017_1 = (d.name) in
           let _loom_ord4_89017_2 = (d.name) in
           fail (_loom_ord4_89017_0) "site %s.%s takes %s.%s, an analysis after following let bodies: this tool does not verify that operand form"
            (_loom_ord4_89017_1) parent (_loom_ord4_89017_2) child)
      in
      match n with
      | Call (_, arguments) -> List.iter witnessed arguments
      | Length child -> witnessed child
      | Get (left, right) | Primitive (_, (left,right)) | Sum (left, right) | Subtract (left,right) -> List.iter witnessed [left;right]
      | For (bound, seed, _) -> List.iter witnessed [bound;seed]
      | Tuple members -> List.iter witnessed members
      | Case (_, _, _, payload) -> witnessed payload
      | Case_of _ -> ()
      | Local _ | Literal _ | Let _ -> ())
      (live_of d))
    reached_definitions;
  (* UNMATCHED.md also carries a committed failure out of an analysis
     subject, a tuple field or a case payload. The call records the pending
     formations. An open subject has an analysis-enter without a selection.
     No such rule covers an operand of a primitive, arithmetic operation
     or loop. Check those positions even if a profile excludes them today.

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
        let own = match d.shape with Ruled rules -> (if (List.exists (unconditional d) rules) then false else true) | Plain _ -> false in
        let calls = List.exists (fun (_, n) -> match n with Call ({ label = target; _ }, _) -> Hashtbl.mem may_fail target | _ -> false) (live_of d) in
        if own || calls then begin Hashtbl.add may_fail d.name (); changed := true end
      end) s.definitions
  done;
  let entry_is_called =
    List.exists (fun d ->
      (Option.is_some (List.find_map (function _, Call ({ label = target; _ }, _) -> if (let _loom_ord4_91601_0 = (target) in
                                                             let _loom_ord4_91601_1 = (entry.name) in
                                                             (_loom_ord4_91601_0) = (_loom_ord4_91601_1)) then Some () else None | _ -> None) (live_of d))))
      reached_definitions
  in
  let fixed d occurrence =
(* probe only *)    let reference =
(* end probe only *)    match site_node d occurrence with
    | Literal r -> Some r
    | Local (Parameter_of (definition, _)) when (let _loom_ord4_91898_0 = (definition) in
                                                 let _loom_ord4_91898_1 = (entry.name) in
                                                 (_loom_ord4_91898_0) = (_loom_ord4_91898_1)) && not entry_is_called ->
(match s.tuple_input with Some _ -> mapped s (List.hd s.offered) | None -> let _loom_ord4_91948_0 = ((List.hd s.offered)) in
 let _loom_ord4_91948_1 = (s.admissions) in
 (* probe only *)      pre_entry_admission_lookup "limits-fixed-admission"
(* end probe only *)      List.assoc_opt (_loom_ord4_91948_0) (_loom_ord4_91948_1))
    | _ -> None
(* probe only *)    in
    if Probe_switch.enabled then pre_read "limits-fixed-result"
      ["definition", str d.name; "occurrence", str occurrence;
       "reference", (match reference with Some r -> str r | None -> Json.Null)];
    reference
(* end probe only *)  in
  (* One pattern against one catalogue value. [None]: a tag that did not
     resolve, which admission reports, so nothing is decided here. *)
  let rec fits p r =
(* probe only *)    let outcome =
(* end probe only *)    match p, (* probe only *)(let descriptor = (* end probe only *)(let _loom_ord4_92667_0 = (r) in
                                                             let _loom_ord4_92667_1 = (s.pool) in
                                                             List.assoc (_loom_ord4_92667_0) (_loom_ord4_92667_1))(* probe only *) in
        if Probe_switch.enabled then pre_read "limits-fits-pool" ["reference", str r];
        descriptor)(* end probe only *) with
    | Var _, _ -> Some true
    | Con (_, _, Tag expected, subpatterns), Case_entry (_, _, alternative, payload, Resolved choice) ->
      if (let _loom_ord4_92980_0 = (expected.choice_token) in
          let _loom_ord4_92980_1 = (choice.c_token) in
          (_loom_ord4_92980_0) <> (_loom_ord4_92980_1)) || not (let _loom_ord4_93027_0 = (expected.alternative) in
                                                         let _loom_ord4_93027_1 = (alternative) in
                                                         (Nat.equal (_loom_ord4_93027_0) (_loom_ord4_93027_1))) then Some false
      else
        (match subpatterns with
         | [] -> Some (match (* probe only *)(let descriptor = (* end probe only *)(let _loom_ord4_93214_0 = (payload) in
                                                             let _loom_ord4_93214_1 = (s.pool) in
                                                             List.assoc (_loom_ord4_93214_0) (_loom_ord4_93214_1))(* probe only *) in
        if Probe_switch.enabled then pre_read "limits-fits-empty-payload" ["reference", str payload];
        descriptor)(* end probe only *) with Tuple_entry [] -> true | _ -> false)
         | [sub] -> fits sub payload
         | _ -> None)
    | Con (_, _, Tag _, _), (Nat_entry _ | Tuple_entry _) -> Some false
    | Con _, _ -> None
(* probe only *)    in
    if Probe_switch.enabled then begin
      pre_read "limits-fits-result"
        ["reference", str r;
         "result", (match outcome with Some fits -> Json.Bool fits | None -> Json.Null)]
    end;
    outcome
(* end probe only *)  in
  (* The body a call selects when the catalogue decides it; [Some None] when
     every head fails. *)
  let selected d callee target arguments(* probe only *) occurrence(* end probe only *) =
(* probe only *)    let outcome =
(* end probe only *)    match (resolved callee target).shape with
    | Plain _ -> None
    | Ruled rules ->
      let values = List.filter_map (fixed d) arguments in
      let expected = List.length arguments in
      let count = List.length values in
      if ((* guard Int limits-fixed-count *)count (* compare *)<>(* with *) expected(* end guard *)) then None
      else
        let rec first = function
          | [] -> Some None
          | rule :: rest ->
            let expected = count in
            let count = List.length rule.patterns in
            if ((* guard Int limits-head-arity *)count (* compare *)<>(* with *) expected(* end guard *)) then None
            else
              let verdicts = List.map2 (fun pattern value ->
                (* probe only *)pre_read "limits-rule-argument" ["reference", str value];(* end probe only *)
                fits pattern value) rule.patterns values in
              if (Option.is_some (List.find_map (fun verdict ->
                if ((* guard Optional_bool limits-rule-undecided *)verdict (* compare *)=(* with *) None(* end guard *)) then Some () else None) verdicts)) then None
              else if (Option.is_some (List.find_map (fun verdict ->
                if ((* guard Optional_bool limits-rule-miss *)verdict (* compare *)=(* with *) (Some false)(* end guard *)) then Some () else None) verdicts)) then first rest
              else Some (Some rule.body)
        in
        first rules
(* probe only *)    in
    if Probe_switch.enabled then begin
      let status, body =
        match outcome with
        | None -> "undecided", Json.Null
        | Some None -> "unmatched", Json.Null
        | Some (Some body) -> "selected", str body
      in
      pre_read "limits-selected-result"
        ["definition", str d.name; "occurrence", str occurrence; "target", str target;
         "status", str status; "body", body]
    end;
    outcome
(* end probe only *)  in
  let reaches d occurrence =
    (* The selected bodies already under judgement. Meeting one again adds
       nothing: a failure has a first cause, and that body is being searched. *)
    let judged : (string * string, unit) Hashtbl.t = Hashtbl.create 8 in
    let rec reaches d occurrence =
      match site_node d occurrence with
      | Local _ | Literal _ -> false
      | Call ({ label = target; _ } as callee, arguments) ->
        List.exists (reaches d) arguments
        || (match selected d callee target arguments(* probe only *) occurrence(* end probe only *) with
            | None -> Hashtbl.mem may_fail target
            | Some None -> true
            | Some (Some body) ->
              not (Hashtbl.mem judged (target, body))
              && begin
                Hashtbl.add judged (target, body) ();
                (let _loom_ord4_96869_0 = ((resolved callee target)) in
                 let _loom_ord4_96869_1 = (body) in
                 reaches (_loom_ord4_96869_0) (_loom_ord4_96869_1))
              end)
      | Let (initializer_, body) -> reaches d initializer_ || reaches d body
      | Length child -> reaches d child
      | Get (left, right) | Primitive (_, (left,right)) | Sum (left, right) | Subtract (left,right) -> List.exists (reaches d) [left;right]
      | For (bound, seed, body) -> List.exists (reaches d) [bound;seed;body]
      | Tuple members -> List.exists (reaches d) members
      | Case (_, _, _, payload) -> reaches d payload
      | Case_of (subject, _, _, branches, otherwise) ->
        reaches d subject || List.exists (fun (_, _, body) -> reaches d body) (Branch_map.entries branches)
        || (match otherwise with Some body -> reaches d body | None -> false)
    in
    reaches d occurrence
  in
  List.iter (fun d ->
    List.iter (fun (occurrence, n) ->
      let operand child =
        if reaches d child then
          let path = site_path d.name child in
          let definition = d.name in
          let operation = kind_of n in
          fail path "the operand %s.%s of %s at %s.%s may end in an unmatched call: the pages give no rule for propagating failure through this operand"
            definition child operation definition occurrence
      in
      match n with
      | Length child -> operand child
      | Get (left, right) | Primitive (_, (left, right)) | Sum (left, right) | Subtract (left, right) ->
        List.iter operand [left; right]
      | For (bound, seed, body) -> List.iter operand [bound; seed; body]
      | Local _ | Literal _ | Call _ | Let _ | Tuple _ | Case _ | Case_of _ -> ())
      (live_of d))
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
let decide (grounds, repeated) forms =
  (* A positive reuse implies a first occurrence and hence several. *)
  match repeated with
  | 0 -> begin
  match grounds, forms with
  | [], { first = None; _ } -> Enter
  | [], { first = Some diagnostic; _ } -> Unsettled diagnostic
  | [_], { uncovered = Some diagnostic; _ } -> Withheld diagnostic
  | [ground], _ -> Refused ground
  | several, _ -> Several (List.length several)
  end
  | n -> Several (List.length grounds + n)

let site_json definition occurrence =
  obj ["definition", str definition; "occurrence", str occurrence; "site", str (site_id definition occurrence)]

let report category detail extra =
  obj (["category", str category; "detail", str detail] @ extra)

(* Resolve the supplied call obligations once for this start. Positions in
   these tables belong to the complete argument vector of this site. *)
let prepare_guard_calls s =
  if not s.guard_mode then [] else
  let by_id = Hashtbl.create (List.length s.definitions) in
  List.iter (fun d ->
    Hashtbl.add by_id d.name d;
    (* B15 probe *) if Probe_switch.enabled then step "b15-plan-definition-index"
      ["definition", str d.name] (* end probe *)) s.definitions;
  List.concat_map (fun d -> List.map (fun (occurrence, entries) ->
    let resolve name =
      let resolved = Hashtbl.find by_id name in
      (* B15 probe *) if Probe_switch.enabled then step "b15-plan-definition-read"
        ["definition", str d.name; "occurrence", str occurrence; "resolved", str resolved.name] (* end probe *);
      resolved in
    let target = match site_node d occurrence with Call ({ label = name; _ }, _) -> resolve name | _ -> assert false in
    let membership = List.filter_map (fun (n, test) -> match test with
      | Some name -> Some (Membership n, resolve name, [n])
      | None -> None) entries in
    let conditions = List.mapi (fun n (test, positions) ->
      Condition n, resolve test, positions) target.conditions in
    let checks = membership @ conditions in
    (* B15 probe *) if Probe_switch.enabled then step "b15-plan-prepared"
      ["definition", str d.name; "occurrence", str occurrence; "target", str target.name;
       "checks", Json.Arr (List.map (fun (tag, test, positions) ->
         obj (let _loom_ord4_105287_0 = ("check", str (check_name tag)) in
              let _loom_ord4_105287_1 = ("positions", Json.Arr (List.map i positions)) in
              [(_loom_ord4_105287_0); "test", str test.name;
              (_loom_ord4_105287_1)])) checks)] (* end probe *);
    (d.name, occurrence), (target, checks)) d.memberships) s.definitions

(* A written occurrence has no dot. Use the very plans that dispatch uses:
   a spelled suffix alone cannot establish a paid event. Result records
   identify a structural step at either a written call or an implicit test. *)
let selected_call_step plans definition occurrence =
  match String.index_opt occurrence '.' with
  | None -> None
  | Some dot ->
    let site = String.sub occurrence 0 dot in
    let suffix = (let _loom_ord4_105923_0 = ((dot + 1)) in
                  let _loom_ord4_105923_1 = ((String.length occurrence - dot - 1)) in
                  String.sub occurrence (_loom_ord4_105923_0) (_loom_ord4_105923_1)) in
    let plan = Hashtbl.find_opt plans (definition, site) in
    (* B15 probe *) if Probe_switch.enabled then step "b15-selector-plan-read"
      ["definition", str definition; "call", str site; "occurrence", str occurrence;
       "found", Json.Bool (Option.is_some plan)] (* end probe *);
    match plan with
    | None -> None
    | Some (target, checks) ->
      if suffix = "result" && Option.is_some target.result_check then Some `Structural
      else List.find_map (fun (tag, test, _) ->
        let name = check_name tag in
        let found =
          if (let _loom_ord4_106560_0 = (suffix) in
              let _loom_ord4_106560_1 = (name) in
              (_loom_ord4_106560_0) = (_loom_ord4_106560_1)) then Some `Priced
          else if (let _loom_ord4_106610_0 = (suffix) in
                   let _loom_ord4_106610_1 = (name ^ ".result") in
                   (_loom_ord4_106610_0) = (_loom_ord4_106610_1)) && Option.is_some test.result_check then Some `Structural
          else None in
        (* B15 probe *) if Probe_switch.enabled then step "b15-selector-check"
          ["definition", str definition; "call", str site; "occurrence", str occurrence;
           "candidate", str name; "matched", Json.Bool (Option.is_some found)] (* end probe *);
        found) checks

let selection_faults s plans observer =
  if observer = "ordinary" then []
  else
    let definition, occurrence, visit = s.selection in
    let selection = ["selection", Json.Arr [str definition; str occurrence; Json.Num visit]] in
    let configuration detail = [report "configuration" detail selection] in
    let structural () = [report "admission" "structural-selection" selection] in
    (* Two independent grounds: the visit, and the selected occurrence. Each
       is established on its own; a selection with both has two faults. *)
    let occurrence_ok () =
      (* probe only *)pre_read "selection-occurrence" ["definition",str definition;"occurrence",str occurrence;"ground",str "valid"];(* end probe only *)
      [] in
    let unknown_occurrence () =
      (* probe only *)pre_read "selection-occurrence" ["definition",str definition;"occurrence",str occurrence;"ground",str "unknown-selected-occurrence"];(* end probe only *)
      configuration "unknown-selected-occurrence" in
    let structural_occurrence () =
      (* probe only *)pre_read "selection-occurrence" ["definition",str definition;"occurrence",str occurrence;"ground",str "structural-selection"];(* end probe only *)
      structural () in
    let visit_ground =
      if ((* guard Natural selection-visit-zero *)visit (* compare *)=(* with *) Nat.zero(* end guard *)) then configuration "selection-visit-out-of-range" else []
    in
    let occurrence_ground = match s.written_selection with
    | Some `Missing -> unknown_occurrence ()
    | Some `Structural -> structural_occurrence ()
    | Some `Priced -> occurrence_ok ()
    | None ->
    let selected =
      if resolved_places s then Option.map (definition_at s) s.selected_callee
      else List.find_map (fun d -> if (let _loom_ord4_108569_0 = (d.name) in
                                            let _loom_ord4_108569_1 = (definition) in
                                            ((* guard Text selection-definition *)(_loom_ord4_108569_0) (* compare *)=(* with *) (_loom_ord4_108569_1)(* end guard *))) then Some d else None) s.definitions in
    let occurrence_ground =
      match selected with
      | None -> unknown_occurrence ()
      | Some _ when ((* guard Text selection-entry *)occurrence (* compare *)=(* with *) "entry"(* end guard *)) ->
        (match s.selected_callee with
         | Some callee ->
           let first = first_callee s in
           if ((* guard Int b13-selection-entry *)callee.position (* compare *)=(* with *) first.position(* end guard *)) then occurrence_ok () else structural_occurrence ()
         | None ->
        if (let _loom_ord4_109223_0 = (definition) in
            let _loom_ord4_109223_1 = (s.entry) in
            ((* guard Text selection-entry-owner *)(_loom_ord4_109223_0) (* compare *)=(* with *) (_loom_ord4_109223_1)(* end guard *))) then occurrence_ok () else structural_occurrence ())
      | Some d ->
        match (let _loom_ord4_109407_0 = (occurrence) in
               let _loom_ord4_109407_1 = (d.sites) in
               List.assoc_opt (_loom_ord4_109407_0) (_loom_ord4_109407_1)) with
        | None when s.guard_mode ->
          (match selected_call_step plans definition occurrence with
           | Some `Priced -> occurrence_ok () | Some `Structural -> structural_occurrence ()
           | None -> unknown_occurrence ())
        | None -> unknown_occurrence ()
        | Some (Let _ | Case_of _ | For _) -> structural_occurrence ()
        | Some _ -> occurrence_ok ()
    in
      occurrence_ground in
    visit_ground @ occurrence_ground

let profile_faults s =
  match (rows s.profile) with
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
        (let _loom_ord4_110453_0 = ("profile", str s.profile) in
         let _loom_ord4_110453_1 = ("program", str s.program) in
         [(_loom_ord4_110453_0); (_loom_ord4_110453_1); "operations", Json.Arr [operation]]))
      missing

(* The rule trial prices an ordinary call of any positive arity at (1,0). *)
let check_call_scope s =
  if (has_text "call-profile" "call" (rows s.profile)) then
    List.iter (fun d ->
      List.iter (function
        | occurrence, Call (_, []) ->
          (let _loom_ord4_110818_0 = ((site_path d.name occurrence ^ "/2")) in
           let _loom_ord4_110818_1 = (d.name) in
           fail (_loom_ord4_110818_0) "nullary call at %s.%s is outside the priced trial" (_loom_ord4_110818_1) occurrence)
        | occurrence, Call (_, _ :: _ :: _) when s.profile = "b4-pair" && not s.rule_mode ->
          (let _loom_ord4_111033_0 = ((site_path d.name occurrence ^ "/2")) in
           let _loom_ord4_111033_1 = (d.name) in
           fail (_loom_ord4_111033_0) "non-unary call at %s.%s is outside the B4 trial" (_loom_ord4_111033_1) occurrence)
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
(* E3 gives every case contribution one. Other editions keep their own domain. *)
let unit_cases s = e3 s.profile

let case_amount s legacy_none =
  if unit_cases s || legacy_none () then Some 1 else None

let frozen_missing_contribution s =
  if unit_cases s then None else
  let program =
    match (let _loom_ord4_112262_0 = (s.entry) in
           let _loom_ord4_112262_1 = (s.definitions) in
           (_loom_ord4_112262_0), (_loom_ord4_112262_1)) with
    | "d0", [d] when d.name = "d0" && d.parameters = ["p0"] && d.shape = Plain "n0"
                     && (let count = List.length d.sites in
                         ((* guard Int g28-site-count *)count (* compare *)=(* with *) 3(* end guard *))) ->
        (match (let _loom_ord4_112558_0 = (List.assoc_opt "n0" d.sites) in
                let _loom_ord4_112558_1 = (List.assoc_opt "n1" d.sites) in
                let _loom_ord4_112558_2 = (List.assoc_opt "n2" d.sites) in
                (_loom_ord4_112558_0), (_loom_ord4_112558_1), (_loom_ord4_112558_2)) with
         | Some (Case ("ch0", outer, _, "n1")), Some (Case ("ch0", inner, _, "n2")),
           Some (Local (Parameter_of ("d0", "p0")))
           when Nat.equal outer Nat.zero && Nat.equal inner Nat.one -> Some ("n0", "n1")
         | _ -> None)
    | _ -> None in
  match program with
  | Some _ when (((* guard Text g28-profile *)s.profile (* compare *)=(* with *) "b4-pair"(* end guard *))) ->
      (match (s.declarations) with
       | [("ch0", count)] when (let _loom_ord4_113114_0 = (count) in
                                let _loom_ord4_113114_1 = ((Nat.of_int 2)) in
                                Nat.equal (_loom_ord4_113114_0) (_loom_ord4_113114_1)) ->
           let handle = List.hd s.offered in
           (match (let _loom_ord4_113211_0 = (handle) in
                   let _loom_ord4_113211_1 = (s.admissions) in
                   (lookup_key "g28-admission" (_loom_ord4_113211_0) (_loom_ord4_113211_1))) with
            | Some r ->
                (match ((match (let _loom_ord4_113320_0 = (r) in
                                let _loom_ord4_113320_1 = (s.pool) in
                                lookup_key "g28-descriptor" (_loom_ord4_113320_0) (_loom_ord4_113320_1)) with Some found -> found | None -> raise Not_found)) with
                 | Nat_entry _ -> program
                 | Tuple_entry _ | Case_entry _ -> None)
            | None -> None)
       | _ -> None)
  | _ -> None

(* P1. The established grounds, each from the document alone, with no
   priority among them. *)
let grounds ~has_add ~written s plans observer =
  let context name = match ((match (let _loom_ord4_113749_0 = (name) in
                                    let _loom_ord4_113749_1 = (s.context) in
                                    lookup_key "ground-context" (_loom_ord4_113749_0) (_loom_ord4_113749_1)) with Some found -> found | None -> raise Not_found)) with Json.Str x -> x | _ -> "" in
  let located category cause locus extra =
    obj ([ "category", str category; "cause", str cause; "detail", str cause; "locus", obj locus;
           "phase", str "pre-entry";
           "subject", obj ["kind", str "program"; "program", str s.program] ] @ extra)
  in
  let located_only cause locus extra = { flat = None; located = Some (located "admission" cause locus extra) } in
  let configuration =
    if (has_key "grant-presence" "W" s.grant) && (has_key "grant-presence" "C" s.grant) then []
    else [{ flat = Some (obj ["category", str "configuration"; "detail", str "missing-required-grant"]);
            located = Some (located "configuration" "missing-required-grant"
                              ["export", str (context "export"); "kind", str "export"] []) }]
  in
  let handles =
    List.filter_map (fun handle ->
      if (match s.tuple_input with Some _ -> Option.is_some (mapped s handle) | None -> let _loom_ord4_114722_0 = (handle) in
          let _loom_ord4_114722_1 = (s.admissions) in
          (has_key "offered-handle" (_loom_ord4_114722_0) (_loom_ord4_114722_1))) then None
      else Some { flat = Some (obj ["category", str "admission"; "detail", str "unadmitted-handle"]);
                  located = Some (located "admission" "unadmitted-handle"
                                    (let _loom_ord4_114991_0 = ("admission_map", str (context "admission_map")) in
                                     let _loom_ord4_114991_1 = ("offered", Json.Arr (List.map str s.offered)) in
                                     [ (_loom_ord4_114991_0); "kind", str "handle";
                                      (_loom_ord4_114991_1) ]) []) })
      s.offered
  in
  (* CHOICE: declaration names differ from each other and from the built-ins. *)
  let declarations =
    if not s.admission_mode then []
    else
      List.concat (List.mapi (fun position (choice, _) ->
        let fault detail =
        if e3 s.profile then located_only detail
          ["kind",str "declaration"; "declaration_position",i position] ["choice",str choice]
        else
          flat_only (obj (let _loom_ord4_115433_0 = ("declaration_position", i position) in
                          let _loom_ord4_115433_1 = ("program", str s.program) in
                          [ "category", str "admission"; "choice", str choice; (_loom_ord4_115433_0);
                           "detail", str detail; (_loom_ord4_115433_1) ]))
        in
        let earlier = List.filter_mapi (fun n item -> if (let _loom_ord4_115667_0 = (n) in
                                                          let _loom_ord4_115667_1 = (position) in
                                                          (_loom_ord4_115667_0) < (_loom_ord4_115667_1)) then Some item else None) s.declarations in
        (let _loom_ord4_115732_0 = ((if (has_key "ground-declaration-builtin" choice builtins) then [fault "built-in-choice-redeclared"] else [])) in
         let _loom_ord4_115732_1 = ((if (has_key "ground-declaration-duplicate" choice earlier) then [fault "duplicate-choice-declaration"] else [])) in
         (_loom_ord4_115732_0)
        @ (_loom_ord4_115732_1)))
        s.declarations)
  in
  (* CHOICE: every case at any depth of an offered, literal or reserved
     root has a descriptor of this program (the trial's program-only
     admission) and an alternative below its own count. A descriptor whose
     name has no single declaration establishes no domain ground. *)
  let repeated = ref 0 in
  let roots =
    if not s.admission_mode then []
    else if e3 s.profile then begin
      let entries = (Option.get s.tuple_input).entries in
      let steps = ref 0 and total = ref 0 and reserved_total = ref 0 in
      let memo = Hashtbl.create 16 and candidate = ref None in
      let excess r =
        fail (Input.path "/pool" r)
          "the walk of the admitted roots reached its bound of %d entries" walk_bound in
      let charge reserved r n =
        if reserved then begin
          reserved_total := min (walk_bound + 1) (!reserved_total + n);
          if !reserved_total > walk_bound then
            fail (Input.path "/pool" r)
              "the reserved roots have more than %d faults, each counted as often as it is reached" walk_bound
        end;
        total := !total + n in
      let walk reserved root start =
        let pending = ref [`Enter (start, [])] in
        while !pending <> [] do
          match !pending with
          | [] -> assert false
          | frame :: rest ->
            pending := rest;
            match frame with
            | `Finish (r, prior) -> Hashtbl.add memo r (!reserved_total - prior)
            | `Slots ([], _) -> ()
            | `Slots (child :: tail, path) ->
                pending := `Enter (child, path) :: `Slots (tail, path) :: rest
            | `Enter (r, prefix) ->
              let cached = if reserved then Hashtbl.find_opt memo r else None in
              (* probe only *)if reserved then pre_read "builtin-root-visit"
                ["root", root; "reference", str r; "covered", Json.Bool (Option.is_some cached)];(* end probe only *)
              match cached with
              | Some n -> charge true r n
              | None ->
                incr steps;
                if !steps > walk_bound then begin
                  (* probe only *)fault "grounds.check" "steps > walk_bound" Json.Null
                    ["counter",str "steps"; "value",i !steps; "limit",i walk_bound;
                     "member_read",Json.Bool false] "program/grounds" "lookup candidate descriptor"
                    (Input.path "/pool" r);(* end probe only *)
                  excess r
                end;
                let path = r :: prefix in
                if reserved then pending := `Finish (r, !reserved_total) :: rest;
                match Hashtbl.find entries r with
                | Nat_entry _ -> ()
                | Tuple_entry slots -> pending := `Slots (slots, path) :: !pending
                | Case_entry (choice, count, alternative, payload, resolution) ->
                  let note detail =
                    charge reserved r 1;
                    if !total = 1 then candidate := Some (fun () ->
                      let locus = match root with Json.Dict fields -> fields | _ -> assert false in
                      located_only detail locus
                        ["alternative",Json.Num alternative; "catalogue_reference",str r;
                         "choice",str choice; "count",Json.Num count;
                         "path",Json.Arr (List.rev_map str path)]) in
                  let domain = match resolution with
                    | Unavailable -> false
                    | Undeclared -> true
                    | Resolved c -> not (Nat.equal c.c_count count) in
                  if domain then note "choice-descriptor-outside-program";
                  let range = Nat.compare alternative count >= 0 in
                  if range then note "root-case-number-out-of-range";
                  (* probe only *)if probing () then
                    pre_read "root-case" ["root",root; "path",Json.Arr (List.rev_map str path);
                      "reference",str r; "choice",str choice; "count",Json.Num count;
                      "resolution",resolution_json resolution; "alternative",Json.Num alternative;
                      "payload",str payload; "domain_fault",Json.Bool domain; "range_fault",Json.Bool range];(* end probe only *)
                  pending := `Enter (payload, path) :: !pending
        done in
      List.iter (fun handle -> Option.iter (fun r ->
        walk false (obj ["handle",str handle; "kind",str "input"; "reference",str r]) r)
        (mapped s handle)) s.offered;
      List.iter (fun d -> List.iter (function
        | occurrence, Literal r ->
            walk false (obj ["definition",str d.name; "kind",str "literal";
              "occurrence",str occurrence; "reference",str r; "site",str (site_id d.name occurrence)]) r
        | _ -> ()) d.sites) s.definitions;
      steps := 0;
      List.iter (fun r -> walk true (obj ["kind",str "builtin"; "reference",str r]) r)
        (Option.get s.builtin_pool);
      (* decide only inspects individual reports at cardinality one. *)
      match !total with
      | 0 -> []
      | 1 -> [(Option.get !candidate) ()]
      | n -> repeated := n; []
    end
    else begin
      let steps = ref 0 in
      (* Earlier routes retain their per-path walk. For reserved roots the
         catalogue is acyclic. Memoize the increase in the ground count
         across each fresh inspection, including every child slot. Only
         first visits need report data: any positive reuse implies several. *)
      let memo = Hashtbl.create 16 in
      let total = ref 0 in
      let add r n =
        let next = !total + n in
        if ((* guard Int reserved-ground-bound *)next (* compare *)>(* with *) walk_bound(* end guard *)) then
          fail (Input.path "/pool" r)
            "the reserved roots have more than %d faults, each counted as often as it is reached" walk_bound;
        total := next
      in
      let rec check builtin root path r =
        match builtin with
        | None -> inspect builtin root path r
        | Some _ ->
          let cached = Hashtbl.find_opt memo r in
          (* probe only *)pre_read "builtin-root-visit"
            ["root", root; "reference", str r; "covered", Json.Bool (Option.is_some cached)];(* end probe only *)
          match cached with
          | Some n ->
            add r n;
            repeated := !repeated + n;
            []
          | None ->
            let before = !total in
            let reports = inspect builtin root path r in
            Hashtbl.add memo r (!total - before);
            reports
      and inspect builtin root path r =
        incr steps;
        if (let _loom_ord4_116447_0 = (!steps) in
            let _loom_ord4_116447_1 = (walk_bound) in
            (_loom_ord4_116447_0) > (_loom_ord4_116447_1)) then fail (* probe only *)((fun _seen -> fault "grounds.check" "steps > walk_bound" (Json.Null) (let _loom_ord4_116563_0 = ("value",i !steps) in
                                                             let _loom_ord4_116563_1 = ("limit",i walk_bound) in
                                                             (["counter",str "steps";(_loom_ord4_116563_0);(_loom_ord4_116563_1);"member_read",Json.Bool false])) "program/grounds" "lookup candidate descriptor" _seen; _seen) ((* end probe only *)(Input.path "/pool" r)(* probe only *)))(* end probe only *) "the walk of the admitted roots reached its bound of %d entries" walk_bound;
        let path = path @ [r] in
        match (let _loom_ord4_116933_0 = (r) in
                       let _loom_ord4_116933_1 = (s.pool) in
                       lookup_key "root-descriptor" (_loom_ord4_116933_0) (_loom_ord4_116933_1)) with
        | None ->
          (* No descriptor to check. Preserve starting_b8's missing-label
             diagnostic if this start reaches installation. *)
          (match builtin with Some _ -> [] | None -> raise Not_found)
        | Some (Nat_entry _) -> []
        | Some (Tuple_entry slots) -> List.concat_map (check builtin root path) slots
        | Some (Case_entry (choice, count, alternative, payload, resolution)) ->
          let fault detail =
            match builtin with
            | Some locus ->
              add r 1;
              let route = Json.Arr (List.map str path) in
              located_only detail locus
                ["alternative", Json.Num alternative; "catalogue_reference", str r;
                 "choice", str choice; "count", Json.Num count; "path", route]

            | None ->
              flat_only (obj (let _loom_ord4_117258_0 = ("path", Json.Arr (List.map str path)) in
                            let _loom_ord4_117258_1 = ("program", str s.program) in
                            [ "alternative", Json.Num alternative; "catalogue_reference", str r;
                             "category", str "admission"; "choice", str choice; "count", Json.Num count;
                             "detail", str detail; (_loom_ord4_117258_0);
                             (_loom_ord4_117258_1); "root", root ]))
          in
          let domain =
            match resolution with
            | Resolved c when (let _loom_ord4_117692_0 = (c.c_count) in
                               let _loom_ord4_117692_1 = (count) in
                               Nat.equal (_loom_ord4_117692_0) (_loom_ord4_117692_1)) -> []
            | Unavailable -> []
            | Resolved _ | Undeclared -> [fault "choice-descriptor-outside-program"]
          in
          let range =
            if Nat.compare alternative count >= 0 then [fault "root-case-number-out-of-range"] else []
          in
(* probe only *)           pre_read "root-case" ["root", root; "path", strings path; "reference", str r; "choice", str choice; "count", Json.Num count; "resolution", resolution_json resolution; "alternative", Json.Num alternative; "payload", str payload; "domain_fault", Json.Bool (domain <> []); "range_fault", Json.Bool (range <> [])];
(* end probe only *)          domain @ range @ check builtin root path payload
      in
      let inputs =
        List.filter_map (fun handle ->
          Option.map (fun r -> obj ["handle", str handle; "kind", str "input"; "reference", str r], r)
            (let _loom_ord4_118583_0 = (handle) in
             let _loom_ord4_118583_1 = (s.admissions) in
             ((lookup_key "root-admission" (_loom_ord4_118583_0) (_loom_ord4_118583_1)))))
          s.offered
      in
      let literals =
        List.concat_map (fun d ->
          List.filter_map (function
            | occurrence, Literal r ->
              Some (obj (let _loom_ord4_118819_0 = ("definition", str d.name) in
                         let _loom_ord4_118819_1 = ("site", str (site_id d.name occurrence)) in
                         [ (_loom_ord4_118819_0); "kind", str "literal"; "occurrence", str occurrence;
                          "reference", str r; (_loom_ord4_118819_1) ]), r)
            | _ -> None)
            d.sites)
          s.definitions
      in
      let prior = List.concat_map (fun (root, r) -> check None root [] r) (inputs @ literals) in
      match s.builtin_pool with
      | None -> prior
      | Some reserved ->
        (* The per-path budget above belongs to the original walk. A valid
           input at its limit must still admit its reserved constants.
           Bound the separate, label-deduplicated walk by the same limit. *)
        steps := 0;
        let additional = List.concat_map (fun r ->
          let locus = ["kind", str "builtin"; "reference", str r] in
          let root = obj locus in
          check (Some locus) root [] r) reserved in
        prior @ additional
    end
  in
  let constructors =
    List.concat_map (fun d ->
      List.filter_map (fun (occurrence, n) ->
        match n with
        | Case (choice, alternative, resolved, _) ->
          let report detail extra =
              if e3 s.profile then Some (located_only detail
                ["kind",str "constructor"; "definition",str d.name; "occurrence",str occurrence]
                (["choice",str choice; "alternative",Json.Num alternative] @ extra))
              else
            Some (flat_only (obj ((let _loom_ord4_119402_0 = ("definition", str d.name) in
                                   let _loom_ord4_119402_1 = ("program", str s.program) in
                                   let _loom_ord4_119402_2 = ("site", str (site_id d.name occurrence)) in
                                   [ "alternative", Json.Num alternative; "category", str "admission";
                                    "choice", str choice; (_loom_ord4_119402_0); "detail", str detail;
                                    "occurrence", str occurrence; (_loom_ord4_119402_1);
                                    (_loom_ord4_119402_2) ]) @ extra)))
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
            (let _loom_ord4_120702_0 = ("definition", str d.name) in
             let _loom_ord4_120702_1 = ("program", str s.program) in
             let _loom_ord4_120702_2 = ("site", str (site_id d.name occurrence)) in
             [ "category", str "admission"; "choice", str written; (_loom_ord4_120702_0);
              "occurrence", str occurrence; (_loom_ord4_120702_1); (_loom_ord4_120702_2) ])
          in
          let numbered = Branch_map.entries branches in
          (* An unresolved choice leaves its count out of the fault. *)
          let count =
            match resolution with
            | Resolved choice -> ["count", Json.Num choice.c_count]
            | Undeclared | Unavailable -> []
          in
            let locus () = ["kind",str "occurrence"; "definition",str d.name; "occurrence",str occurrence] in
          let at detail (position, alternative) =
              if e3 s.profile then located_only detail (locus ())
                (["choice",str written; "alternative",Json.Num alternative; "position",i position] @ count)
              else
            flat_only (obj (base @ count @ [ "alternative", Json.Num alternative; "detail", str detail;
                                             "position", i position ]))
          in
          let repeated =
            List.filter_map (fun (position, alternative, _) ->
              if (Option.is_some (List.find_map (fun (p, a, _) -> if (let _loom_ord4_121613_0 = (p) in
                                                             let _loom_ord4_121613_1 = (position) in
                                                             (_loom_ord4_121613_0) < (_loom_ord4_121613_1)) && (let _loom_ord4_121629_0 = (a) in
                                                             let _loom_ord4_121629_1 = (alternative) in
                                                             Nat.equal (_loom_ord4_121629_0) (_loom_ord4_121629_1)) then Some () else None) numbered))
              then Some (at "duplicate-branch-number" (position, alternative)) else None)
              numbered
          in
          (match resolution with
           | Unavailable -> repeated
            | Undeclared when e3 s.profile ->
                located_only "undeclared-analysis-choice" (locus ()) ["choice",str written] :: repeated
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
                 (List.filter_map (fun a -> if Nat.compare a choice.c_count < 0 then Some a else None)
                    (List.map (fun (_, alternative, _) -> alternative) numbered))
             in
             let coverage =
               if otherwise = None &&
                  (let count = Nat.of_int (List.length covered) in
                   let expected = choice.c_count in
                   ((* guard Natural branch-coverage-count *)count (* compare *)<(* with *) expected(* end guard *)))
               then let flat = obj (base @ count @ [ "covered", Json.Arr (List.map (fun a -> Json.Num a) covered);
                                                      "detail", str "incomplete-branch-coverage" ]) in
                 if Option.is_none s.builtin_pool then [flat_only flat] else
                 [{flat=Some flat;located=Some (located "admission" "incomplete-case-coverage"
                   ["kind",str "occurrence";"definition",str d.name;"occurrence",str occurrence] [])}]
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
          let head extra = (let _loom_ord4_124037_0 = ("definition", str d.name) in
                            let _loom_ord4_124037_1 = ("rule", i index) in
                            [(_loom_ord4_124037_0); "kind", str "rule-head"; (_loom_ord4_124037_1)]) @ extra in
          let parameters = d.parameters in
          let expected = List.length parameters in
          let patterns = rule.patterns in
          let count = List.length patterns in
          let arity =
            if ((* guard Int rule-head-arity *)count (* compare *)=(* with *) expected(* end guard *)) then []
            else [(let _loom_ord4_124450_0 = ((head [])) in
                   let _loom_ord4_124450_1 = ((let _loom_ord4_124511_0 = ("expected", i expected) in
                     let _loom_ord4_124511_1 = ("observed", i count) in
                     [ (_loom_ord4_124511_0); (_loom_ord4_124511_1) ])) in
                   located_only "rule-head-arity" (_loom_ord4_124450_0)
                    (_loom_ord4_124450_1))]
          in
          let bound = ref [] in
          let rec check position depth p =
            let locus = head (let _loom_ord4_124677_0 = ("parameter_position", i position) in
                              let _loom_ord4_124677_1 = ("payload_depth", i depth) in
                              [(_loom_ord4_124677_0); (_loom_ord4_124677_1)]) in
            match p with
            | Var x ->
              if (let _loom_ord4_124806_0 = (x) in
                  let _loom_ord4_124806_1 = (!bound) in
                  List.mem (_loom_ord4_124806_0) (_loom_ord4_124806_1)) then [located_only "duplicate-pattern-variable" locus ["variable", str x]]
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
      [flat_only (report "profile" "absent-argument-contribution" (let _loom_ord4_126080_0 = ("operand", site_json s.entry operand) in
                                                             let _loom_ord4_126080_1 = ("operation", site_json s.entry operation) in
                                                             let _loom_ord4_126080_2 = ("position", i 1) in
                                                             let _loom_ord4_126080_3 = ("profile", str s.profile) in
                                                             let _loom_ord4_126080_4 = ("program", str s.program) in
                                                             [
         "call_context", Json.Arr [];
         (_loom_ord4_126080_0); (_loom_ord4_126080_1);
         (_loom_ord4_126080_2); (_loom_ord4_126080_3); (_loom_ord4_126080_4) ]))]
  in
  let missing_tests = List.concat_map (fun d ->
    List.concat_map (fun (site, checks) ->
      let target, arguments = match site_node d site with Call ({ label = f; _ }, children) -> f, children | _ -> assert false in
      List.mapi (fun position _ ->
        let supplied = List.assoc_opt position checks in(* probe only *)
          pre_read "membership-premise" (let _loom_ord4_126664_0 = ("position", i position) in
                                         let _loom_ord4_126664_1 = ("test", optional (optional str) supplied) in
                                         ["definition", str d.name; "occurrence", str site; (_loom_ord4_126664_0); "supplied", Json.Bool (Option.is_some supplied); (_loom_ord4_126664_1)]);(* end probe only *)
        (* B15 probe *) if Probe_switch.enabled then step "b15-admission-settlement"
          ["definition", str d.name; "occurrence", str site; "target", str target;
           "parameter_position", i position;
           "settlement", str (match supplied with None -> "sufficient-evidence"
             | Some None -> "missing-test" | Some (Some _) -> "guard");
           "test", (match supplied with Some (Some test) -> str test | _ -> Json.Null)] (* end probe *);
        match supplied with None | Some (Some _) -> None | Some None ->
          Some (let _loom_ord4_127408_0 = ((let _loom_ord4_127460_0 = ("definition", str d.name) in
             let _loom_ord4_127460_1 = ("parameter_position", i (position + 1)) in
             let _loom_ord4_127460_2 = ("site", str (site_id d.name site)) in
             [(_loom_ord4_127460_0); "kind", str "call"; "occurrence", str site;
             (_loom_ord4_127460_1); (_loom_ord4_127460_2); "target", str target])) in
                let _loom_ord4_127408_1 = (["check", check_json (Membership position)]) in
                (located_only "missing-membership-test"
            (_loom_ord4_127408_0)
            (_loom_ord4_127408_1)))) arguments |> List.filter_map Fun.id) d.memberships)
    s.definitions in
  let selection_report flat =
    if Option.is_none s.builtin_pool && Option.is_none s.reading then flat_only flat else
      match flat with
      | Json.Dict fields ->
        let text key = match List.assoc key fields with Json.Str word -> word | _ -> assert false in
        let cause = match text "detail" with
          | "selection-visit-out-of-range" -> "visit-zero"
          | "unknown-selected-occurrence" -> "unknown-occurrence"
          | detail -> detail in
        {flat = Some flat; located = Some (let _loom_ord4_128287_0 = ((text "category")) in
                                           let _loom_ord4_128287_1 = (["kind",str "selection"; "selection",List.assoc "selection" fields]) in
                                           (located (_loom_ord4_128287_0) cause
          (_loom_ord4_128287_1) []))}
      | _ -> assert false in
  let reports = configuration @ (let _loom_ord4_128450_0 = (List.map selection_report
    (match s.builtin_pool with
        | Some _ when e3 s.profile -> selection_faults s plans observer
     | None -> selection_faults s plans observer
     | Some _ -> selection_faults written plans observer)) in
                   let _loom_ord4_128450_1 = (handles @ declarations @ roots
  @ missing_tests @ constructors @ analyses @ heads @
    (match s.builtin_pool with
       | Some _ when e3_rules s.profile -> []
       | Some _ when e3 s.profile ->
           let missing operation locus =
             {flat=None; located=Some (located "profile" "missing-operation-row" locus
               ["operation",str operation; "profile",str s.profile])} in
           List.concat_map (fun d ->
             let defs = match d.shape with
               | Plain _ -> []
               | Ruled _ -> [missing "rule-selection" ["kind",str "definition"; "definition",str d.name]] in
             defs @ List.filter_map (function
               | occurrence, Case_of _ -> Some (missing "analysis"
                   ["kind",str "occurrence"; "definition",str d.name; "occurrence",str occurrence])
               | _ -> None) d.sites) s.definitions
     | None when Option.is_some s.reading ->
         let export = str (context "export") in
         if ((* guard Text b13-profile *)s.profile (* compare *)<>(* with *) "b13-pair"(* end guard *)) &&
            (match s.profile with "a1-add-pair" -> false | _ -> true) then
           [{flat=None; located=Some (located "configuration" "unresolvable-profile"
             ["kind",str "profile";"profile",str s.profile;"export",export] [])}]
         else (match s.reading with
           (* Reading B asks for a row of every written operation, reached or not. *)
           | Some Reading_b -> [{flat=None; located=Some (located "configuration" "missing-price-row"
               ["export",export;"kind",str "export"]
               ["missing_rows",Json.Arr [str "turn"];"profile",str s.profile;
                "validation_scope",str "all-written-operations"])}]
           (* The unary grammar walk has checked every site. Only Add can
              lack a metered row. Keep legacy probe observations unchanged. *)
           | Some Metered when has_add ->
               let faults = profile_faults s in
               List.map (fun flat ->
                 match flat with
                 | Json.Dict fields ->
                     let locus = ["kind",str "profile";"profile",str s.profile;"export",export] in
                     let operations = List.assoc "operations" fields in
                     let detail = located "profile" "missing-operation-row" locus ["operations",operations] in
                     { flat = Some flat; located = Some detail }
                 | _ -> assert false) faults
           | Some (Metered | Reading_a) | None -> [])
     | None -> List.map flat_only (profile_faults s)
     | Some _ when ((* guard Text b8-profile *)s.profile (* compare *)=(* with *) "b8-pair"(* end guard *)) ->
         List.map (fun flat ->
           match flat with
           | Json.Dict fields ->
               {flat = Some flat; located = Some (let _loom_ord4_129882_0 = (["kind", str "profile"; "profile", str s.profile; "export", str (context "export")]) in
                                                  let _loom_ord4_129882_1 = (["operations", List.assoc "operations" fields]) in
                                                  (located "profile" "missing-operation-row"
                 (_loom_ord4_129882_0)
                 (_loom_ord4_129882_1)))}
           | _ -> assert false) (profile_faults s)
     | Some _ -> [{flat=None; located=Some (located "configuration" "unresolvable-profile"
         ["kind",str "profile";"profile",str s.profile;"export",str (context "export")] [])}]) @ frozen) in
                   (_loom_ord4_128450_0) @ (_loom_ord4_128450_1)) in
  reports, !repeated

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
  (* This pass predicts contribution coverage only. Leave the independent
     pending_limits, constructor, declaration and call checks intact. *)
  if unit_cases s then no_forms else
  let has_formation =
    List.exists (fun d ->
      List.exists (function _, (Tuple _ | Case _) -> true | _ -> false) d.sites)
      s.definitions
  in
  if (* probe only *)(let profile = (* end probe only *)s.profile(* probe only *) in
        if Probe_switch.enabled then pre_read "forms-profile"
          ["profile", str profile; "has_formation", Json.Bool has_formation];
        profile)(* end probe only *) <> "b4-pair" || not has_formation then no_forms
  else begin
    (* A root's form is read from the catalogue only where admission holds the
       root: each case in it, at every depth, names one choice of the program
       and carries that choice's count and a number below it (CHOICE.md, the
       roots). Any other root is refused, and no form is asserted of a value
       that does not exist. The document check allows a compound entry only
       with admission_mode, so the test asks nothing outside that trial. It
       reads the catalogue and writes nothing: none is option's alternative
       zero. *)
(* probe only *)    let form_json = function
      | Natural -> str "natural"
      | Empty_tuple -> str "empty-tuple"
      | Full_tuple -> str "full-tuple"
      | None_case -> str "none-case"
      | Other_case -> str "other-case"
      | Any_case -> str "any-case"
      | Unknown -> str "unknown"
    in
(* end probe only *)    let held = Hashtbl.create 16 in
    let rec holds r =
(* probe only *)      let answer =
(* end probe only *)      match Hashtbl.find_opt held r with
      | Some answer -> answer
      | None ->
        let answer =
          match (* probe only *)(let descriptor = (* end probe only *)(let _loom_ord4_134795_0 = (r) in
                                                             let _loom_ord4_134795_1 = (s.pool) in
                                                             List.assoc (_loom_ord4_134795_0) (_loom_ord4_134795_1))(* probe only *) in
        if Probe_switch.enabled then pre_read "forms-holds-pool"
          ["reference", str r; "descriptor", entry_json descriptor];
        descriptor)(* end probe only *) with
          | Nat_entry _ -> true
          | Tuple_entry slots -> List.for_all holds slots
          | Case_entry (_, count, alternative, payload, Resolved choice) ->
            (let _loom_ord4_135191_0 = (choice.c_count) in
             let _loom_ord4_135191_1 = (count) in
             Nat.equal (_loom_ord4_135191_0) (_loom_ord4_135191_1)) && (if Nat.compare alternative count < 0 then holds payload else false)
          | Case_entry (_, _, _, _, (Undeclared | Unavailable)) -> false
        in
        Hashtbl.add held r answer;
        answer
(* probe only *)      in
      if Probe_switch.enabled then pre_read "forms-holds-result"
        ["reference", str r; "held", Json.Bool answer];
      answer
(* end probe only *)    in
    let root_form r =
(* probe only *)      let form =
(* end probe only *)      if not (holds r) then Unknown
      else
        match (* probe only *)(let descriptor = (* end probe only *)(let _loom_ord4_135804_0 = (r) in
                                                             let _loom_ord4_135804_1 = (s.pool) in
                                                             List.assoc (_loom_ord4_135804_0) (_loom_ord4_135804_1))(* probe only *) in
        if Probe_switch.enabled then pre_read "forms-root-pool"
          ["reference", str r; "descriptor", entry_json descriptor];
        descriptor)(* end probe only *) with
        | Nat_entry _ -> Natural
        | Tuple_entry [] -> Empty_tuple
        | Tuple_entry _ -> Full_tuple
        | Case_entry (_, _, alternative, payload, Resolved choice)
          when (let _loom_ord4_136214_0 = (choice.c_token) in
                let _loom_ord4_136214_1 = (s.none_tag.choice_token) in
                (_loom_ord4_136214_0) = (_loom_ord4_136214_1)) && Nat.equal alternative Nat.zero ->
          (match (* probe only *)(let descriptor = (* end probe only *)(let _loom_ord4_136363_0 = (payload) in
                                                             let _loom_ord4_136363_1 = (s.pool) in
                                                             List.assoc (_loom_ord4_136363_0) (_loom_ord4_136363_1))(* probe only *) in
        if Probe_switch.enabled then pre_read "forms-root-option-payload"
          ["reference", str payload; "descriptor", entry_json descriptor];
        descriptor)(* end probe only *) with Tuple_entry [] -> None_case | _ -> Other_case)
        | Case_entry _ -> Other_case
(* probe only *)      in
      if Probe_switch.enabled then pre_read "forms-root-result"
        ["reference", str r; "form", form_json form];
      form
(* end probe only *)    in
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
      if context = [] && (let _loom_ord4_137563_0 = (d.name) in
                          let _loom_ord4_137563_1 = (s.entry) in
                          (_loom_ord4_137563_0) = (_loom_ord4_137563_1)) && frozen = Some (operation, operand) then ()
      else
        match (* probe only *)(let kind = (* end probe only *)operand_kind form(* probe only *) in
          if Probe_switch.enabled then pre_read "forms-operand-result"
            (let _loom_ord4_137819_0 = ("position", i position) in
             let _loom_ord4_137819_1 = ("context", str (context_text context)) in
             ["definition", str d.name; "formation", str operation; "operand", str operand;
             (_loom_ord4_137819_0); (_loom_ord4_137819_1); "form", form_json form;
             "kind", str (match kind with Covered -> "covered" | Uncovered -> "uncovered"
                                        | Not_established -> "not-established")]);
          kind)(* end probe only *) with
        | Covered -> ()
        | Uncovered ->
          (let _loom_ord4_138268_0 = (d.name) in
           let _loom_ord4_138268_1 = (d.name) in
           let _loom_ord4_138268_2 = ((context_text context)) in
           let _loom_ord4_138268_3 = ((site_path d.name operand)) in
           note [first; uncovered]
            "uncovered argument contribution at %s.%s, operand %s.%s (position %d), call context %s at %s"
            (_loom_ord4_138268_0) operation (_loom_ord4_138268_1) operand position (_loom_ord4_138268_2) (_loom_ord4_138268_3))
        | Not_established ->
          (let _loom_ord4_138541_0 = (d.name) in
           let _loom_ord4_138541_1 = (d.name) in
           let _loom_ord4_138541_2 = ((context_text context)) in
           let _loom_ord4_138541_3 = ((site_path d.name operand)) in
           note [first] "argument form not established at %s.%s, operand %s.%s (position %d), call context %s at %s"
            (_loom_ord4_138541_0) operation (_loom_ord4_138541_1) operand position (_loom_ord4_138541_2) (_loom_ord4_138541_3))
    in
    (* The form of one site. [context] is the call sites from the entry, for
       the diagnostics; [call] answers what a call returns. *)
    let rec expression call context d env occurrence =
      match site_node d occurrence with
      | Local binder -> List.assoc binder env
      | Literal r -> root_form r
      | Call ({ label = target; _ } as callee, arguments) ->
        let forms = in_order call context d env arguments in
        (let _loom_ord4_139201_0 = (((d.name, occurrence) :: context)) in
         let _loom_ord4_139201_1 = ((definition_of s callee target)) in
         call (_loom_ord4_139201_0) (_loom_ord4_139201_1) forms)
      | Let (initializer_, body) ->
        let bound = expression call context d env initializer_ in
        expression call context d ((Let_of (d.name, occurrence), bound) :: env) body
      | Primitive (_, (left,right)) -> ignore (in_order call context d env [left;right]); Unknown
      | Get _ | Length _ -> failwith "Program: B11 site in B4 admission"
      | Sum (left, right) | Subtract (left, right) -> ignore (in_order call context d env [left;right]); Natural
      | For (bound, seed, body) ->
        ignore (in_order call context d env [bound;seed]);
        ignore (expression call context d
          ((Counter_of (d.name, occurrence), Natural) :: (Accumulator_of (d.name, occurrence), Unknown) :: env) body);
        Unknown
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
        if not (* probe only *)(let rule_mode = (* end probe only *)s.rule_mode(* probe only *) in
            if Probe_switch.enabled then pre_read "forms-recursion-mode"
              ["definition", str d.name; "enabled", Json.Bool rule_mode];
            rule_mode)(* end probe only *) then
          (let _loom_ord4_142881_0 = (d.name) in
           let _loom_ord4_142881_1 = ((context_text context)) in
           let _loom_ord4_142881_2 = ((definition_path d.name)) in
           note [first] "unresolved argument forms at recursive definition %s, call context %s at %s"
            (_loom_ord4_142881_0) (_loom_ord4_142881_1) (_loom_ord4_142881_2));
        Unknown, [], [key]
      end
      else
        match Hashtbl.find_opt kept key with
        | Some (form, read) when not (List.exists (fun k -> List.mem k path) read) -> form, read, []
        | _ ->
          incr evaluations;
          if (let _loom_ord4_143290_0 = (!evaluations) in
              let _loom_ord4_143290_1 = (form_bound) in
              (_loom_ord4_143290_0) > (_loom_ord4_143290_1)) then
            (let _loom_ord4_143333_0 = ((* probe only *)((fun _seen -> fault "operand_forms.enter" "evaluations > form_bound" (Json.Null) (let _loom_ord4_143436_0 = ("value",i !evaluations) in
                                                             let _loom_ord4_143436_1 = ("limit",i form_bound) in
                                                             (["counter",str "evaluations";(_loom_ord4_143436_0);(_loom_ord4_143436_1);"member_read",Json.Bool false])) "program/forms" "returned call context d forms" _seen; _seen) ((* end probe only *)(definition_path d.name)(* probe only *)))(* end probe only *)) in
             let _loom_ord4_143333_1 = (!evaluations) in
             fail (_loom_ord4_143333_0) "the argument forms reached their bound of %d context evaluations (evaluations=%d > form_bound; phase=forms; first suppressed=returned; member read=false)" form_bound (_loom_ord4_143333_1));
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
    let entry = (let _loom_ord4_144412_0 = ((first_callee s)) in
                 let _loom_ord4_144412_1 = (s.entry) in
                 definition_of s (_loom_ord4_144412_0) (_loom_ord4_144412_1)) in
    (* An unadmitted handle is a ground of P1's. No input is known then, so
       the entry's parameter has no established form: the text invents no
       natural for it, and holds an uncovered contribution only where one
       stands whatever is offered. *)
    let offered =
      match (let _loom_ord4_144748_0 = ((List.hd s.offered)) in
             let _loom_ord4_144748_1 = (s.admissions) in
             (* probe only *)pre_entry_admission_lookup "forms-entry-admission" (* end probe only *)List.assoc_opt (_loom_ord4_144748_0) (_loom_ord4_144748_1)) with
      | Some r -> root_form r
      | None -> Unknown
    in
    ignore (enter [] [] entry [offered]);
    (* probe only *)let result = (* end probe only *){ first = !first; uncovered = !uncovered }(* probe only *) in
    if Probe_switch.enabled then pre_read "forms-result"
      ["first", (match result.first with Some diagnostic -> str diagnostic | None -> Json.Null);
       "uncovered", (match result.uncovered with Some diagnostic -> str diagnostic | None -> Json.Null)];
    result(* end probe only *)
  end

(* ---- the run ----------------------------------------------------------- *)

type reference = Pool of string | Formed of int | Builtin_none | Builtin_empty | Canonical_zero

exception Failed of string * reference list  (* the failing definition and its arguments in order *)

type key_header = Tuple_header | Case_header of int

let reference_json = function
  | Canonical_zero -> Json.Arr [str "canonical"; str "natural-zero"]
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
   its slots, a natural's payload, and the phase its caller is in. [remove]
   forgets a value of edition 3 whose body is dead: only the run's Stage uses
   it, on its private fork. *)
module References = struct include Map.Make(struct type t=reference let compare=Stdlib.compare end) end
module Values : sig
  type t
  val create : unit -> t
  val fork : t -> t
(* probe only *)  val on_read : (Json.t -> unit) -> unit(* end probe only *)
  val add : t -> (* probe only *)phase:string -> (* end probe only *)reference -> stored -> unit
  val remove : t -> reference -> unit
  val holds : t -> reference -> bool
  val header : t -> (* probe only *)phase:string -> (* end probe only *)reference -> header
  val slot : t -> (* probe only *)phase:string -> (* end probe only *)reference -> int -> reference
  val next_slot : t -> reference -> int -> reference list option -> reference * reference list
  val contribution : t -> (* probe only *)phase:string -> (* end probe only *)legacy_empty:bool -> reference -> int option * bool
  val payload : t -> (* probe only *)phase:string -> (* end probe only *)reference -> string
end = struct
  type t = stored References.t ref
  let create () = ref References.empty
  let fork t = ref !t
(* probe only *)  let hook : (Json.t -> unit) option ref = ref None
  let on_read f = if !busy then invalid_arg "active read"; hook := Some f
(* end probe only *)  let add values (* probe only *)~phase (* end probe only *)reference stored =
(* probe only *)    if probing () then
      step "value-write"
        ((let _loom_ord5_167557_0 = ("header", header_json stored.header) in
          let _loom_ord5_167557_1 = ("reference", reference_json reference) in
          let _loom_ord5_167557_2 = ("slots", Json.Arr (List.map reference_json stored.slots)) in
          [ (_loom_ord5_167557_0); "phase", str phase; (_loom_ord5_167557_1);
           (_loom_ord5_167557_2) ])
         @ (match stored.payload with Some v -> ["natural", Json.Num_ref (Core.id v)] | None -> []));
(* end probe only *)    values := References.add reference stored !values
  let remove values key = values := References.remove key !values
  let holds values key = References.mem key !values
  (* [position] is a slot's position, or 0 for a read that has none: the
     line's members are made only when the read hook is installed. *)
  let read values (* probe only *)phase access (* end probe only *)reference(* probe only *) position(* end probe only *) =
(* probe only *)    (match !hook with
     | None -> ()
     | Some report ->
       report (obj (let _loom_ord5_168277_0 = ([ "access", str access; "phase", str phase; "reference", reference_json reference ]) in
                    let _loom_ord5_168277_1 = ((if position > 0 then ["position", i position] else [])) in
                    ((_loom_ord5_168277_0)
                    @ (_loom_ord5_168277_1)))));
(* end probe only *)    References.find reference !values
  let header values (* probe only *)~phase (* end probe only *)reference = (read values (* probe only *)phase "header" (* end probe only *)reference(* probe only *) 0(* end probe only *)).header
  let slot values (* probe only *)~phase (* end probe only *)reference position =
    List.nth (read values (* probe only *)phase "slot" (* end probe only *)reference(* probe only *) position(* end probe only *)).slots (position - 1)
  (* A projection keeps just the unconsumed tail in each open frame.
     Read and report one actual position, never traverse its prefix again. *)
  let next_slot values reference _position tail =
    let value = read values (* probe only *)"Projection" "slot" (* end probe only *)reference(* probe only *) _position(* end probe only *) in
    match (match tail with None -> value.slots | Some rest -> rest) with
    | x :: xs -> x,xs
    | [] -> invalid_arg "missing tuple slot"
  let contribution values (* probe only *)~phase (* end probe only *)~legacy_empty reference =
    let v = read values (* probe only *)phase "contribution" (* end probe only *)reference(* probe only *) 0(* end probe only *) in
    v.contribution, (legacy_empty && v.empty)
  let payload values (* probe only *)~phase (* end probe only *)reference =
    match (read values (* probe only *)phase "natural-payload" (* end probe only *)reference(* probe only *) 0(* end probe only *)).payload with
    | Some v -> Core.id v
    | None -> failwith "Program: payload read of a value that is no natural"
end

(* probe only *)let on_read = Values.on_read(* end probe only *)

(* The content index: tuples and cases by header and slot references, so that
   equal content has one reference. Admission uses [find] and [admit] while
   the starting pool is built; [close] ends admission, and either of them
   after it is a fault of this text. A paid formation's Stage uses [intern]
   alone, after [close]: one query of the table and, when no node holds the
   content, one write of the reference [fresh] gives. So a formation cannot
   query twice, and cannot write over content already held. In edition 3 no
   formation uses the index: the k-th value formed is value k, whether or not
   an equal one was formed before or stands in the document. Each query
   reports to the step hook once it has its answer, and each write before it
   inserts, both with the key as [key_json] renders it from [tags], the
   decoder's table from a token to its tag, which exists only when a step
   hook is installed. *)
(* probe only *)let key_json tags (header, slots) =
  let tag_at token =
    match tags with
    | None -> failwith "Program: a step line without the step hook's table of tags"
    | Some table ->
      (match Hashtbl.find_opt table token with
       | Some tag -> tag
       | None -> failwith "Program: a token that names no tag")
  in
  obj (let _loom_ord5_170682_0 = ("header", header_json (match header with
                               | Tuple_header -> Tuple_node (List.length slots)
                               | Case_header token -> Case_node (tag_at token))) in
       let _loom_ord5_170682_1 = ("slots", Json.Arr (List.map reference_json slots)) in
       [ (_loom_ord5_170682_0);
        (_loom_ord5_170682_1) ])

(* end probe only *)module Index : sig
  type t
  type key = key_header * reference list
  val create : (* probe only *)tags:(int, admitted_tag) Hashtbl.t option -> (* end probe only *)unit -> t
  val find : t -> key -> reference option
  val admit : t -> key -> reference -> unit
  val close : t -> unit
  val intern : t -> key -> fresh:(unit -> reference) -> bool * reference
end = struct
  type key = key_header * reference list
  module Keys = struct include Map.Make(struct type t=key let compare=Stdlib.compare end) end
  type t = { mutable table : reference Keys.t; (* probe only *)tags : (int, admitted_tag) Hashtbl.t option;(* end probe only *) mutable closed : bool }
  let create (* probe only *)~tags(* end probe only *) () = { table = Keys.empty; (* probe only *)tags;(* end probe only *) closed = false }
  let query index (* probe only *)phase (* end probe only *)key =
    let found = Keys.find_opt key index.table in
(* probe only *)    if probing () then
      step "index-lookup"
        (let _loom_ord5_171872_0 = ("found", (match found with Some reference -> reference_json reference | None -> Json.Null)) in
         let _loom_ord5_171872_1 = ("key", key_json index.tags key) in
         [ (_loom_ord5_171872_0);
          (_loom_ord5_171872_1); "phase", str phase ]);
(* end probe only *)    found
  let write index (* probe only *)phase (* end probe only *)key reference =
(* probe only *)    if probing () then
      step "index-write" (let _loom_ord5_172200_0 = ("key", key_json index.tags key) in
                          let _loom_ord5_172200_1 = ("reference", reference_json reference) in
                          [(_loom_ord5_172200_0); "phase", str phase; (_loom_ord5_172200_1)]);
(* end probe only *)    index.table <- Keys.add key reference index.table
  let find index key =
    if index.closed then failwith "Program: an admission lookup in the content index after admission";
    query index (* probe only *)"Admission" (* end probe only *)key
  let admit index key reference =
    if index.closed then failwith "Program: an admission write to the content index after admission";
    write index (* probe only *)"Admission" (* end probe only *)key reference
  let close index = (* probe only *)let previous = index.closed in (* end probe only *)index.closed <- true(* probe only *);
    step "index-close" ["phase", str "Admission"; "previous", Json.Bool previous; "closed", Json.Bool index.closed](* end probe only *)
  let intern index key ~fresh =
    if not index.closed then failwith "Program: a formation's lookup in the content index before entry";
    match query index (* probe only *)"Stage" (* end probe only *)key with
    | Some reference -> true, reference
    | None ->
      let reference = fresh () in
      write index (* probe only *)"Stage" (* end probe only *)key reference;
      false, reference
end

(* The two admitted constants, as references fixed at admission. *)
(* B8 initialization installs just the roots that the program and descriptor admit.
   The catalogue can contain another natural equal to a later result. Its presence
   in the document does not make the charged construction an interning hit. *)
(* The installed naturals by content, and each natural's digits. Before
   edition 3 equal content has one reference, so a result equal to an admitted
   natural is that natural. In edition 3 the two tables hold the document's
   naturals alone, and [formed_digits] the living formed ones. *)
type naturals = {
  mutable formed_digits:Core.value References.t; by_content : (string, reference) Hashtbl.t; digits_of : (reference, Core.value) Hashtbl.t }

let new_naturals () =
  { formed_digits=References.empty; by_content = Hashtbl.create 16; digits_of = Hashtbl.create 16 }

type b8_pool = {
  aliases : (string, reference) Hashtbl.t;
  numbers : naturals;
}

module B8 = struct
  let zero_identity = Core.id (Core.of_b8_bits [||])
  let is_zero value = String.equal (Core.id value) zero_identity
  type route = Wrong_kind | Zero_divisor | Short | Funded | Order | Zero_shift
  type invoice = {route:route; work:Nat.t; construction:int option;
                  bound:int; formula:Json.t}

  let name = function Wrong_kind -> "wrong-kind" | Zero_divisor -> "zero-divisor"
    | Short -> "positive-short" | Funded -> "positive-funded" | Order -> "natural-compare" | Zero_shift -> "shifted-zero"

  (* Exact multiplication by a validated storage extent. Widths fit array indices,
     but a product of two widths need not fit a machine integer. *)
  let rec scale n x =
    if n = 0 then Nat.zero else
    let half = scale (n lsr 1) (Nat.add x x) in
    if n land 1 = 0 then half else Nat.add half x

  (* [zero_mark] is there exactly for E4: it says whether a divisor of one
     digit is zero, by its header, and the row a >= b has its exact count. *)
  let price ?(wrong=name Wrong_kind) ?zero_mark operation right a b naturals =
    let shown route = match route, zero_mark with
      | Wrong_kind, _ -> wrong
      | Zero_divisor, Some _ -> "divmod.zero" | Short, Some _ -> "divmod.short" | Funded, Some _ -> "divmod.funded"
      | Zero_shift, _ -> "shl.zero"
      | _ -> name route in
    let alpha = (let _loom_ord5_174754_0 = ((Nat.of_int a)) in
                 let _loom_ord5_174754_1 = ((Nat.of_int b)) in
                 Nat.add (_loom_ord5_174754_0) (_loom_ord5_174754_1)) in
    let make route c bound temporary gamma fields =
      let work = Nat.add (Nat.add alpha (Nat.of_int bound)) (Nat.add temporary gamma) in
      {route;work;construction=c;bound;
       formula=obj (["route",str (shown route);"alpha",Json.Num alpha;"R",i bound;
                     "T",Json.Num temporary;"gamma",Json.Num gamma] @ fields)} in
    if not naturals then make Wrong_kind (Some 0) 0 Nat.zero Nat.one ["contributions",Json.Arr (let _loom_ord5_175235_0 = (i a) in
                                                             let _loom_ord5_175235_1 = (i b) in
                                                             [(_loom_ord5_175235_0);(_loom_ord5_175235_1)])]
    else
      let p = Nat.bits (scale 2 (Nat.add alpha (Nat.of_int 2))) in
      let common = (let _loom_ord5_175341_0 = ("a",i a) in
                    let _loom_ord5_175341_1 = ("b",i b) in
                    [(_loom_ord5_175341_0);(_loom_ord5_175341_1);"p",Json.Num p]) in
      match Option.get operation with
      | Bitwise Shl -> (* E4, asked only for a left operand 0: one digit is written, whatever the amount *)
        let p = Nat.bits (Nat.of_int 6) in
        make Zero_shift (Some 1) 1 (scale 4 p) Nat.one ["a",i a;"b",i b;"p",Json.Num p]
      | Mul | Bitwise _ -> invalid_arg "Program: a row of E4 priced as B8"
      | Compare ->
        let gamma = if ((* guard Int b8-compare-equal-width *)a (* compare *)=(* with *) b(* end guard *))
          then Nat.add Nat.one (scale 2 (Nat.of_int a)) else Nat.one in
        make Order (Some 2) 3 (scale 4 p) gamma (("m",i (max a b))::common)
      | Divmod ->
        let width_positive = ((* guard Int b8-wide-divisor *)b (* compare *)>=(* with *) 2(* end guard *)) in
        let zero = if width_positive then false else
          match zero_mark with Some mark -> Lazy.force mark | None ->
          let canonical = match right with Canonical_zero -> true | _ -> false in
          (* probe only *)step "b8-divisor-identity" (let _loom_ord5_175994_0 = ("reference",reference_json right) in
                                                      let _loom_ord5_175994_1 = ("canonical_zero",reference_json Canonical_zero) in
                                                      [(_loom_ord5_175994_0);
            (_loom_ord5_175994_1);"equals",Json.Bool canonical]);(* end probe only *)
          canonical in
        let classification = if Option.is_some zero_mark then
            obj ["classification",str (if zero then "zero" else "positive");
                 "method",str (if width_positive then "validated-width" else "zero-mark"); "reference",reference_json right]
          else obj (let _loom_ord5_176195_0 = (["method",str (if width_positive then "validated-width" else "canonical-identity");
          "reference",reference_json right;"classification",str (if zero then "zero" else "positive")]) in
                                  let _loom_ord5_176195_1 = (if width_positive then [] else ["canonical_zero",reference_json Canonical_zero;"equals_zero",Json.Bool zero]) in
                                  ((_loom_ord5_176195_0)
          @ (_loom_ord5_176195_1))) in
        let common = ("divisor_classification",classification)::common in
        if zero then make Zero_divisor (Some 3) 3 Nat.zero Nat.one common else
          let k = max 1 (a-b+1) and low = min a b in
          let bound = 3+k+low in
          let common = ("K",i k)::(if Option.is_none zero_mark then ["L",i low] else [])@common in
          let twice = scale 2 (Nat.of_int bound) in
          if ((* guard Int b8-short-division *)a (* compare *)<(* with *) b(* end guard *))
          then make Short (Some (a+4)) bound (scale 8 p)
            (if Option.is_none zero_mark then twice else Nat.of_int bound (* E4: a digits of the remainder, one 0 and three cells *)) common
          else let span = Nat.of_int (b+1) in
            let steps = if Option.is_none zero_mark then Nat.add (scale 8 (scale a span)) twice
              else (* B + K(B+1) + b + R, with B = b+1 *)
                List.fold_left Nat.add (Nat.of_int (b+bound)) [span; scale k (Nat.add span Nat.one)] in
            let kept = if Option.is_none zero_mark then 0 else k (* E4: the digits of the quotient *) in
            make Funded None bound (Nat.add (Nat.add span (Nat.of_int kept)) (scale 8 p)) steps common

  type pass = {qwidth:int; rwidth:int; digits:(bool array * bool array) option}
  let widths x = obj (let _loom_ord5_177290_0 = ("quotient",i x.qwidth) in
                      let _loom_ord5_177290_1 = ("remainder",i x.rwidth) in
                      [(_loom_ord5_177290_0);(_loom_ord5_177290_1)])
  let construction x = 3+x.qwidth+x.rwidth

  (* Only the emitting pass allocates quotient backing. The same accessor
     consumes both positions in order even when the two references alias. *)
  let division ~quotient_width ~a ~b read =
    let remainder = Array.make (b+1) 0 in
    (* Measurement needs no quotient backing. Emission writes directly into
       the measured normalized width under the full reservation. *)
    let quotient = Option.map (fun width -> Array.make width false) quotient_width in
    let qw = ref 1 in
    for column = a-1 downto 0 do
      for j=b downto 1 do remainder.(j) <- remainder.(j-1) done;
      remainder.(0) <- read 1 column "dividend";
      let relation = ref remainder.(b) in
      for j=b-1 downto 0 do
        let divisor = read 2 j "compare" in
        if ((* guard Int b8-division-equal-prefix *)!relation (* compare *)=(* with *) 0(* end guard *))
        then relation := remainder.(j)-divisor;
        (* probe only *)step "b8-division-prefix" (let _loom_ord5_178334_0 = ("column",i column) in
                                                   let _loom_ord5_178334_1 = ("index",i j) in
                                                   [(_loom_ord5_178334_0);(_loom_ord5_178334_1);"relation",str (string_of_int !relation)]);(* end probe only *)()
      done;
      if ((* guard Int b8-division-subtract *)!relation (* compare *)>=(* with *) 0(* end guard *)) then begin
        let borrow = ref 0 in
        for j=0 to b do
          let divisor = if ((* guard Int b8-divisor-position *)j (* compare *)<(* with *) b(* end guard *))
            then read 2 j "subtract" else 0 in
          let diff = remainder.(j)-divisor- !borrow in
          remainder.(j) <- diff land 1;
          borrow := if ((* guard Int b8-division-borrow *)diff (* compare *)<(* with *) 0(* end guard *)) then 1 else 0;
          (* probe only *)step "b8-subtract-cell" (let _loom_ord5_179028_0 = ("column",i column) in
                                                   let _loom_ord5_179028_1 = ("index",i j) in
                                                   let _loom_ord5_179028_2 = ("borrow",i !borrow) in
                                                   let _loom_ord5_179028_3 = ("bit",i remainder.(j)) in
                                                   [(_loom_ord5_179028_0);(_loom_ord5_179028_1);"difference",str (string_of_int diff);
            (_loom_ord5_179028_2);(_loom_ord5_179028_3)]);(* end probe only *)()
        done;
        qw := max !qw (column+1);
        Option.iter (fun bits -> bits.(column) <- true) quotient;
        (* probe only *)step "b8-column" (let _loom_ord5_179330_0 = ("column",i column) in
                                          let _loom_ord5_179330_1 = ("quotient_width",i !qw) in
                                          [(_loom_ord5_179330_0);"subtracted",Json.Bool true;(_loom_ord5_179330_1)]);(* end probe only *)()
      end else begin
        (* probe only *)step "b8-column" (let _loom_ord5_179486_0 = ("column",i column) in
                                          let _loom_ord5_179486_1 = ("quotient_width",i !qw) in
                                          [(_loom_ord5_179486_0);"subtracted",Json.Bool false;(_loom_ord5_179486_1)]);(* end probe only *)()
      end
    done;
    let rw = ref 1 in
    for j=0 to min a b-1 do
      if ((* guard Int b8-remainder-set *)remainder.(j) (* compare *)=(* with *) 1(* end guard *)) then rw := j+1;
      (* probe only *)step "b8-remainder-width" (let _loom_ord5_179814_0 = ("index",i j) in
                                                 let _loom_ord5_179814_1 = ("bit",i remainder.(j)) in
                                                 let _loom_ord5_179814_2 = ("width",i !rw) in
                                                 [(_loom_ord5_179814_0);(_loom_ord5_179814_1);(_loom_ord5_179814_2)]);(* end probe only *)()
    done;
    let digits = Option.map (fun bits -> bits,
      Array.init !rw (fun j -> remainder.(j) <> 0)) quotient in
    {qwidth= !qw;rwidth= !rw;digits}

  (* The schedule that E4 pays for, division without restoring: load, then
     K = a-b+1 rounds of one sweep and one digit of the quotient, then the
     remainder. The buffer has b+1 places. Its highest digit is the sign, and
     with it the buffer stands for a number from -d to d-1 after each round.
     The sweep of a round shifts and, in the same column, subtracts the
     divisor if the sign was 0 and adds it if it was 1. This is the size pass.
     It keeps the digits of both numbers, and [kept_division] writes them. *)
  let scheduled_division ~a ~b read =
    let rounds = a-b+1 in
    let buffer = Array.make (b+1) 0 in
    for place=b-2 downto 0 do buffer.(place) <- read 1 (place+rounds) "dividend" done;
    let store = Array.make rounds false in
    let qwidth = ref 0 in
    for round=rounds-1 downto 0 do
      let subtract = 1-buffer.(b) in
      let carry = ref subtract and shifted = ref (read 1 round "dividend") in
      for place=0 to b do
        let digit = if place<b then read 2 place "divisor" else 0 in
        let sum = !shifted + (digit lxor subtract) + !carry in
        shifted := buffer.(place);
        buffer.(place) <- sum land 1;
        carry := sum lsr 1
      done;
      let one = buffer.(b)=0 in
      if !qwidth=0 && (one || round=0) then qwidth := round+1;
      store.(round) <- one
    done;
    let rwidth = ref 1 and negative = buffer.(b)=1 and carry = ref 0 in
    for place=0 to b-1 do
      if negative then begin
        let sum = buffer.(place) + read 2 place "divisor" + !carry in
        buffer.(place) <- sum land 1;
        carry := sum lsr 1
      end;
      if buffer.(place)=1 then rwidth := place+1
    done;
    {qwidth= !qwidth; rwidth= !rwidth;
     digits=Some (store, Array.init b (fun place -> buffer.(place)=1))}

  (* The emission: it reads no operand and forms the cells below the widths. *)
  let kept_division pass =
    let store,buffer = Option.get pass.digits in
    {pass with digits=Some (Array.sub store 0 pass.qwidth,Array.sub buffer 0 pass.rwidth)}

  let compare_bits ~a ~b read =
    if ((* guard Int b8-order-width *)a (* compare *)<>(* with *) b(* end guard *)) then
      (let _loom_ord5_180173_0 = ((if ((* guard Int b8-width-order *)a (* compare *)<(* with *) b(* end guard *)) then 0 else 2)) in
       let _loom_ord5_180173_1 = (["method",str "width";"widths",Json.Arr (let _loom_ord5_180308_0 = (i a) in
                                                             let _loom_ord5_180308_1 = (i b) in
                                                             [(_loom_ord5_180308_0);(_loom_ord5_180308_1)])]) in
       (_loom_ord5_180173_0),(_loom_ord5_180173_1))
    else let rec visit j =
      if ((* guard Int b8-order-end *)j (* compare *)<(* with *) 0(* end guard *)) then 1,Json.Null
      else let left = read 1 j "compare" in let right = read 2 j "compare" in
        if ((* guard Int b8-order-digits *)left (* compare *)=(* with *) right(* end guard *)) then visit (j-1)
        else (let _loom_ord5_180649_0 = ((if ((* guard Int b8-digit-order *)left (* compare *)<(* with *) right(* end guard *)) then 0 else 2)) in
              let _loom_ord5_180649_1 = (i j) in
              (_loom_ord5_180649_0),(_loom_ord5_180649_1)) in
      let order,difference = visit (a-1) in order,["method",str "digits";"first_difference",difference]
end

(* Truncated subtraction on two obtained naturals of widths a and b
   (FUELED-RUN.md, "Candidate price"). [read] answers one digit of an operand:
   position 1 is the left one, and index 0 the lowest digit. *)
module Difference = struct
  type price = { m : int; p : Nat.t; t : Nat.t; work : Nat.t }

  let price a b reservation =
    let m = max a b in
    let p = Nat.bits (Nat.of_int (2 * (a + b + 2))) in
    let t = B8.scale 4 p in
    { m; p; t; work = Nat.add (Nat.of_int (a + b + reservation + 2 * (m + 1))) t }

  (* The widths the result can have, from the two operand widths alone. *)
  type widths = Range of int * int | Either of int * int

  let possible a b =
    if ((* guard Int b13-left-narrower *)a (* compare *)<(* with *) b(* end guard *)) then Range (1, 1)
    else if ((* guard Int b13-equal-widths *)a (* compare *)=(* with *) b(* end guard *)) then Range (1, max 1 (a - 1))
    else if ((* guard Int b13-one-wider *)a (* compare *)=(* with *) b + 1(* end guard *)) then Range (1, a)
    else Either (a - 1, a)

  (* One pass from the lowest digit up, the left digit before the right one.
     [keep] receives each digit of left - right. The answer is the width of
     max(left - right, 0) and whether that natural is zero. The state is one
     borrow and the highest position that held a one. *)
  let scan a b read keep =
    let borrow = ref 0 and highest = ref (-1) in
    for index = 0 to max a b - 1 do
      let left = if ((* guard Int b13-left-extent *)index (* compare *)<(* with *) a(* end guard *)) then read 1 index else 0 in
      let right = if ((* guard Int b13-right-extent *)index (* compare *)<(* with *) b(* end guard *)) then read 2 index else 0 in
      let cell = left - right - !borrow in
      borrow := if ((* guard Int b13-borrow *)cell (* compare *)<(* with *) 0(* end guard *)) then 1 else 0;
      let digit = cell land 1 in
      keep index digit;
      if ((* guard Int b13-digit-set *)digit (* compare *)=(* with *) 1(* end guard *)) then highest := index;
      (* probe only *)step "b13-difference-cell" (let _loom_ord5_182910_0 = ("index",i index) in
                                                  let _loom_ord5_182910_1 = ("digit",i digit) in
                                                  let _loom_ord5_182910_2 = ("borrow",i !borrow) in
                                                  [(_loom_ord5_182910_0);(_loom_ord5_182910_1);(_loom_ord5_182910_2);
        "highest",str (string_of_int !highest)]);(* end probe only *)()
    done;
    if ((* guard Int b13-final-borrow *)!borrow (* compare *)=(* with *) 1(* end guard *)) then 1, true
    else if ((* guard Int b13-no-digit *)!highest (* compare *)<(* with *) 0(* end guard *)) then 1, true
    else !highest + 1, false

  (* Add scans the significant bits twice, first with a discard sink.
     The carry is a result digit and never an operand read. *)
  let sum_scan a b read keep =
    let m = max a b in
    let carry = ref 0 in
    for index = 0 to m - 1 do
      let left = if ((* guard Int a1-add-left *)index (* compare *)<(* with *) a(* end guard *)) then read 1 index else 0 in
      let right = if ((* guard Int a1-add-right *)index (* compare *)<(* with *) b(* end guard *)) then read 2 index else 0 in
      let cell = left + right + !carry in
      carry := cell lsr 1;
      keep index (cell land 1)
    done;
    if ((* guard Int a1-add-carry *)!carry (* compare *)=(* with *) 1(* end guard *)) then keep m 1;
    (* No truncation override is needed, even for zero. *)
    m + !carry, false

  let sum_possible a b =
    let m = max a b in
    if ((* guard Int a1-add-equal *)a (* compare *)=(* with *) b(* end guard *)) &&
       ((* guard Int a1-add-wide *)a (* compare *)>=(* with *) 2(* end guard *))
    then Either (m + 1, m + 1) else Either (m, m + 1)
end

(* What one pass read, as ranges. A range has an operand, a sweep, the digit
   read first and the digit read last. It is taken from the reads themselves:
   a digit read again changes nothing, and any other digit must be the next
   one in the range's direction. The order is that of the sweeps, and within
   a sweep that of the operands. *)
module Ranges = struct
  type range = { position : int; sweep : string; first : int; mutable last : int }

  let note ranges sweep position index =
    match List.find_opt (fun r -> r.position = position && r.sweep = sweep) !ranges with
    | None -> ranges := { position; sweep; first = index; last = index } :: !ranges
    | Some r when index >= min r.first r.last && index <= max r.first r.last -> ()
    | Some r when (index = r.last + 1 && r.last >= r.first) || (index = r.last - 1 && r.last <= r.first) -> r.last <- index
    | Some _ -> failwith "Program: the digits of a pass are no range"

  let json ranges reference =
    let read = List.rev !ranges in
    let sweeps = List.fold_left (fun seen r -> if List.mem r.sweep seen then seen else seen @ [r.sweep]) [] read in
    let line r =
      let last = i r.last in
      let name = reference_json (reference r.position) in
      obj ["first",i r.first; "last",last; "position",i r.position; "reference",name; "sweep",str r.sweep] in
    Json.Arr (List.concat_map (fun sweep ->
      List.map line (List.sort (fun x y -> compare x.position y.position)
        (List.filter (fun r -> r.sweep = sweep) read))) sweeps)
end

(* The widths that a result can have as far as the two headers tell, and what
   of them the construction left would not cover. A bound of a certified stop
   is not written out: it means 2^power + plus - minus. *)
module Widths = struct
  type bound = Number of Nat.t | Power of { minus : Nat.t; plus : Nat.t; power : int }
  type t = Set of Nat.t list | Interval of bound * bound

  (* A loop: a power can have as many digits as the grant. *)
  let two_to power =
    let rec go n power = if power = 0 then n else go (Nat.add n n) (power - 1) in
    go Nat.one power

  (* s -> max(0, s-C). An expression stays an expression where it is above 0.
     Its power is formed only if C has at least as many digits. *)
  let short available = function
    | Number n -> Number (Nat.sub_trunc n available)
    | Power { minus; plus; power } ->
      let minus = Nat.add minus available in
      if Nat.compare (Nat.of_int power) (Nat.bits minus) >= 0
         || Nat.compare (Nat.add (two_to power) plus) minus > 0
      then Power { minus; plus; power } else Number Nat.zero

  let image available = function
    | Set members ->
      Set (List.sort_uniq Nat.compare (List.map (fun n -> Nat.sub_trunc n available) members))
    | Interval (low, high) -> Interval (short available low, short available high)

  let sole widths =
    let equal low high =
      if ((* guard Natural b13-singleton *)low (* compare *)=(* with *) high(* end guard *)) then Some low else None in
    match widths with
    | Set members -> equal (List.hd members) (List.hd (List.rev members))
    | Interval (Number low, Number high) -> equal low high
    | Interval _ -> None
  let least = function
    | Set members -> Number (List.hd members) | Interval (low, _) -> low
  let greatest = function
    | Set members -> Number (List.hd (List.rev members)) | Interval (_, high) -> high

  let bound_json = function
    | Number n -> Json.Num n
    | Power { minus; plus; power } -> obj ["minus",Json.Num minus; "plus",Json.Num plus; "power",i power]
  let json = function
    | Set members -> obj ["kind",str "set"; "members",Json.Arr (List.map (fun n -> Json.Num n) members)]
    | Interval (low, high) -> obj ["kind",str "interval"; "lower",bound_json low; "upper",bound_json high]

  let of_ints = function
    | Difference.Range (low, high) -> Interval (Number (Nat.of_int low), Number (Nat.of_int high))
    | Difference.Either (low, high) -> Set (List.sort_uniq Nat.compare [Nat.of_int low; Nat.of_int high])
end

(* The shifts and the three operations digit by digit (SHIFT.md, BITWISE.md,
   E4-b). The quote sees the widths a and b, and for shl the work left. A pass
   reads digits by [read sweep position index]; position 1 is the left
   operand, index 0 the lowest digit. *)
module Bits = struct
  (* A count that the widths of operands bound. *)
  let small n = int_of_string (Nat.to_decimal n)
  (* A limit of this build, and its own choice: a number that a4-pair forms has at
     most as many binary digits as a start can have bytes (input_bound in driver.ml).
     It doesn't depend on the memory at hand. A wider result that was paid for
     is no cut and gets no line of the record: the run ends with exit 4,
     incomplete, and says why on stderr. *)
  let digits_bound = 8_000_000
  let grown ~site ~visit n =
    if Nat.compare n (Nat.of_int digits_bound) <= 0 then small n else begin
      prerr_endline (Printf.sprintf "program: limit of this build: the result at %s, visit %d, has %s binary digits, and it forms at most %d"
        site visit (Nat.to_decimal n) digits_bound);
      raise (Storage "a number wider than this build forms")
    end

  type price = { r : Nat.t; p : Nat.t; t : Nat.t; gamma : Nat.t; work : Nat.t }
  type quote = {
    price : price option;   (* none: certified, the work is above 2^(b-1) and that is above the work left *)
    from_headers : bool;    (* the headers already give the construction: no size pass *)
    widths : Widths.t }

  let row op = bitwise_name op ^ ".natural"

  let quote op a b available_work =
    let n = Nat.of_int in
    let plus = List.fold_left Nat.add Nat.zero in
    let price r scale_of gamma =
      let p = Nat.bits (B8.scale 2 (Nat.add scale_of (n 2))) in
      let t = B8.scale 4 p in
      Some { r; p; t; gamma; work = plus [n a; n b; r; t; gamma] } in
    let interval low high = Widths.Interval (Widths.Number low, Widths.Number high) in
    match op with
    | And | Or | Xor ->
      let widest = max a b in
      let r = match op with And -> min a b | _ -> widest in
      let widths = match op with
        | And -> if a = b then Widths.Set [n a] else interval Nat.one (n r)
        | Xor when a = b -> interval Nat.one (n (max 1 (a - 1)))
        | _ -> Widths.Set [n widest] in
      { price = price (n r) (n (a + b)) (n (r + 1)); from_headers = false; widths }
    | Shr ->
      let wide = Nat.compare (n b) (Nat.bits (n a)) > 0 in
      (* Below, 2^b is at most twice a. *)
      let least = if wide || b = 1 then 0 else 1 lsl (b - 1) in
      let r = if wide then 1 else max 1 (a - least) in
      { price = price (n r) (n a) (n (if wide then 1 else b + r)); from_headers = wide;
        widths = if wide then interval Nat.one Nat.one
                 else interval (n (max 1 (a - (1 lsl b - 1)))) (n r) }
    (* A left operand 0 has the row shl.zero, in B8. *)
    | Shl when Nat.compare (n b) (Nat.add (Nat.bits available_work) (n 2)) >= 0 ->
      let low = Widths.Power { minus = Nat.zero; plus = n a; power = b - 1 }
      and high = Widths.Power { minus = Nat.one; plus = n a; power = b } in
      { price = None; from_headers = false;
        widths = Widths.Interval (low, high) }
    | Shl ->
      let least = if b = 1 then Nat.zero else Widths.two_to (b - 1) in
      let most = Nat.sub_trunc (Widths.two_to b) Nat.one in
      let low = Nat.add (n a) least and r = Nat.add (n a) most in
      { price = price r r (plus [n b; r]); from_headers = false;
        widths = interval low r }

  let fields row a b quote =
    ["a",i a; "alpha",i (a + b); "b",i b; "route",str row]
    @ (match quote.price with
       | None -> []
       | Some price -> ["R",Json.Num price.r; "T",Json.Num price.t; "gamma",Json.Num price.gamma; "p",Json.Num price.p])

  let amount b read =
    let rec down index n =
      if index < 0 then n
      else down (index - 1) (let twice = Nat.add n n in if read "amount" 2 index = 1 then Nat.add twice Nat.one else twice) in
    down (b - 1) Nat.zero

  let combine op x y = match op with
    | And -> x land y | Or -> x lor y | Xor -> x lxor y
    | Shl | Shr -> invalid_arg "Program: a shift digit by digit"

  (* The size pass gives the construction and the emission. The emission writes
     each digit of the result by [keep index digit], what it does not write is
     0, and it answers whether the result is zero whatever it wrote. *)
  let measure op a b read =
    match op with
    | And | Or | Xor ->
      let digit read index =
        let left = if index < a then read "column" 1 index else 0 in
        let right = if index < b then read "column" 2 index else 0 in
        combine op left right in
      let rec top index = if digit read index = 1 || index = 0 then index + 1 else top (index - 1) in
      let width = top ((match op with And -> min a b | _ -> max a b) - 1) in
      Nat.of_int width, (fun read keep -> for index = 0 to width - 1 do keep index (digit read index) done; false)
    | Shr when Nat.compare (Nat.of_int b) (Nat.bits (Nat.of_int a)) > 0 -> Nat.one, (fun _ _ -> true)
    | Shr ->
      let shift = small (amount b read) in
      Nat.of_int (max 1 (a - shift)),
      (fun read keep -> for index = shift to a - 1 do keep (index - shift) (read "copy" 1 index) done; false)
    | Shl ->
      let shift = amount b read in
      Nat.add (Nat.of_int a) shift, (fun read keep ->
        let shift = small shift in
        for index = 0 to a - 1 do keep (index + shift) (read "copy" 1 index) done; false)
end

(* The product (MUL.md), column by column with one carry. The size pass goes
   over all a+b columns and keeps their digits. The emission reads no operand
   and writes the kept digits up to the last column of the result. *)
module Product = struct
  let quote a b =
    let n = Nat.of_int in
    let r = n (a + b) in
    let p = Nat.bits (n (2 * (a + b + 2))) in
    let t = Nat.add r (B8.scale 8 p) in
    let gamma = Nat.add (B8.scale a (n b)) (Nat.add r r) in
    { Bits.price = Some { Bits.r; p; t; gamma; work = List.fold_left Nat.add r [r; t; gamma] };
      from_headers = false;
      widths = Widths.Set (List.sort_uniq Nat.compare
        (if min a b = 1 then [Nat.one; n (max a b)] else [n (a + b - 1); r])) }

  let columns a b read keep =
    let carry = ref 0 in
    for column = 0 to a + b - 1 do
      let sum = ref !carry in
      for left = max 0 (column - b + 1) to min column (a - 1) do
        let x = read "column" 1 left in
        let y = read "column" 2 (column - left) in
        sum := !sum + x * y
      done;
      keep column (!sum land 1);
      carry := !sum lsr 1
    done

  let measure a b read =
    let width = ref 1 and store = Array.make (a + b) 0 in
    columns a b read (fun column digit -> store.(column) <- digit; if digit = 1 then width := column + 1);
    let count = !width in
    Nat.of_int count, (fun _ keep -> for column = 0 to count - 1 do keep column store.(column) done; false)
end

(* The legacy reading admits the entire natural catalogue under Pool names. *)
let starting_naturals s =
  let n = new_naturals () in
  List.iter (function
    | r, Nat_entry value ->
      Hashtbl.add n.by_content (Core.id value) (Pool r);
      Hashtbl.add n.digits_of (Pool r) value
    | _, Tuple_entry _ when s.profile = "a2-pair" -> ()
    | _, (Tuple_entry _ | Case_entry _) -> failwith "Program: a compound entry in a B13 pool passed the document check") s.pool;
  n

(* "nat:" and the canonical decimal digits name a natural. *)
let natural_of_id id = Option.get (Nat.of_decimal (String.sub id 4 (String.length id - 4)))

(* Reading A, the conditional part. A completion adds a finite turn price to
   every index, fixed before the run, with work at least 1 and construction at
   least the index's width (T2, T3). The least completion charges exactly
   that. It is followed here from the start, on naturals and two balances of
   its own: it shares no account, value or record with the run, and nothing it
   finds is an executed step. Every other completion has, at each event of the
   same path, a cumulative price at least as large on both axes, so where the
   least completion cuts, every completion cuts. *)
module Completion = struct
  type ending =
    | Allowance of string * string * string * int  (* axis, definition, occurrence, visit *)
    | Host of string
    | Value of Nat.t
    | Capped                                       (* the event bound came first: no end is known *)

  exception End of ending

  (* A bound on the work of this search, not a rule of the pages: a finite
     grant already ends it, since every event takes at least one unit of
     work. The README gives the measurements behind the figure. Reaching the
     bound loses no evidence: the run's boundary is recorded and says CAPPED. *)
  let event_bound = 4_004

  let least s grant ~first_turn =
    let balance = ref grant and events = ref 0 and met = ref false in
    let visits : (string, int) Hashtbl.t = Hashtbl.create 16 in
    let charge definition occurrence (work, construction) =
      incr events;
      let count = !events in
      if ((* guard Int b13-completion-bound *)count (* compare *)>(* with *) event_bound(* end guard *)) then
        raise (End Capped);
      let site = site_id definition occurrence in
      let visit = 1 + Option.value (Hashtbl.find_opt visits site) ~default:0 in
      Hashtbl.replace visits site visit;
      (match s.intervention with
       | Some { target = (d, o, v); cause; _ } when d = definition && o = occurrence && Nat.equal v (Nat.of_int visit) ->
         raise (End (Host cause))
       | _ -> ());
      let left_work, left_construction = !balance in
      let cut axis = raise (End (Allowance (axis, definition, occurrence, visit))) in
      if ((* guard Natural b13-completion-work *)work (* compare *)>(* with *) left_work(* end guard *)) then cut "work";
      if ((* guard Natural b13-completion-construction *)construction (* compare *)>(* with *) left_construction(* end guard *)) then
        cut "construction";
      balance := Nat.sub_trunc left_work work, Nat.sub_trunc left_construction construction
    in
    let twice n = Nat.add n n in
    let rec eval d env occurrence k =
      match site_node d occurrence with
      | Local binder -> charge d.name occurrence one; k (List.assoc binder env)
      | Literal r ->
        charge d.name occurrence one;
        (match List.assoc r s.pool with
         | Nat_entry value -> k (natural_of_id (Core.id value))
         | Tuple_entry _ | Case_entry _ -> failwith "Program: a compound literal in a B13 start")
      | Let (initializer_, body) ->
        eval d env initializer_ (fun v -> eval d ((Let_of (d.name, occurrence), v) :: env) body k)
      | Call (callee, [argument]) ->
        eval d env argument (fun v -> charge d.name occurrence one; enter (definition_at s callee) v k)
      | Subtract (left, right) ->
        eval d env left (fun x -> eval d env right (fun y ->
          let a = Nat.bits x and b = Nat.bits y in
          let sum = Nat.add a b in
          let p = Nat.bits (twice (Nat.add sum (Nat.of_int 2))) in
          let work = List.fold_left Nat.add sum [a; twice (twice p); twice (Nat.add (Nat.max a b) Nat.one)] in
          charge d.name occurrence (work, Nat.diff_bits x y);
          k (Nat.sub_trunc x y)))
      | For (bound, seed, body) ->
        let turn_occurrence = occurrence ^ ".turn" in
        eval d env bound (fun n -> eval d env seed (fun first ->
          let rec turn index value =
            if ((* guard Natural b13-completion-turn *)index (* compare *)>=(* with *) n(* end guard *)) then k value
            else begin
              if not !met then begin met := true; first_turn d.name turn_occurrence !balance end;
              charge d.name turn_occurrence (Nat.one, Nat.bits index);
              eval d ((Counter_of (d.name, occurrence), index) :: (Accumulator_of (d.name, occurrence), value) :: env) body
                (turn (Nat.add index Nat.one))
            end in
          turn Nat.zero first))
      | Get _ | Length _ | Sum _ | Call _ | Primitive _ | Tuple _ | Case _ | Case_of _ -> failwith "Program: a form outside the B13 grammar"
    and enter d value k =
      match d.shape, d.parameters with
      | Plain root, [parameter] -> eval d [Parameter_of (d.name, parameter), value] root k
      | _ -> failwith "Program: a B13 definition that is not unary with a root"
    in
    let entry = definition_at s (first_callee s) in
    let input = match List.assoc (List.assoc (List.hd s.offered) s.admissions) s.pool with
      | Nat_entry value -> natural_of_id (Core.id value)
      | Tuple_entry _ | Case_entry _ -> failwith "Program: a compound input in a B13 start" in
    match charge entry.name "entry" one; enter entry input (fun value -> raise (End (Value value))) with
    | () -> failwith "Program: the least completion ended without an end"
    | exception End ending -> ending
end

type constants = { c_empty : reference; c_none : reference }

type paid = { p_activation : int; p_ordinal : int; p_definition : string; p_occurrence : string; p_visit : int;
              run_token : unit ref; ticket : ticket ref option }
and ticket = Uncommitted | Available of paid | Assigned

(* Where an obtained value comes from: its paid event, or the analysis that
   returned the constant none. *)
type witness = Paid of paid | Structural of Json.t * paid option

type obtained = { reference : reference; witness : witness }

(* Evidence for a reached implicit invocation. Commit supplies the fresh
   activation. The checked body's own origin is retained before forwarding. *)
type test_record = {
  source_fields : (string * Json.t) list;
  state_fields : (string * Json.t) list;
  reused_arguments : Json.t;
  mutable committed_test : (int * paid) option;
  mutable body_origin : witness option;
}

type binding =
  | Parameter of reference * int            (* bound by the commit with this ordinal *)
  | Let_bound of reference * witness * string * int * int  (* let site, activation, prefix at the binding *)
  | Selected of reference * Json.t          (* a branch binder or a rule variable, with its private evidence *)

type env = {
  activation : int;
  d : (binder, callee) definition;
  bindings : (binder * binding) list;
  pending_arguments : Json.t list;      (* outermost first *)
  pending_construction : Json.t list;   (* outermost first *)
  return : obtained -> unit;            (* to whoever made the call; a jump keeps it *)
}

exception Boundary of string * Json.t
exception Unpriced_turn of (string * Json.t) list  (* what the reader's line says *)

type ending = Returned of reference | Interrupted of string | Cut of string | Failure of string * check_tag option * reference list
            | Conditional of (string * Json.t) list
exception Rejected_check of string * check_tag * reference list


let paid_json p =
  obj (let _loom_ord5_191290_0 = ("activation", i p.p_activation) in
       let _loom_ord5_191290_1 = ("commit_ordinal", i p.p_ordinal) in
       let _loom_ord5_191290_2 = ("site", str (site_id p.p_definition p.p_occurrence)) in
       let _loom_ord5_191290_3 = ("visit", i p.p_visit) in
       [ (_loom_ord5_191290_0); (_loom_ord5_191290_1);
        "definition", str p.p_definition; "occurrence", str p.p_occurrence;
        (_loom_ord5_191290_2); (_loom_ord5_191290_3) ])

let paid_of o =
  match o.witness with
  | Paid p -> p
  | Structural (_, Some p) -> p
  | Structural (_, None) -> failwith "Program: a value without a paid event where one is required"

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
(* Membership follows the validated graph. Installation has its own
   order: offered root, then written literals, children before parent. *)
let install_tuples s t values index =
  let marked = Hashtbl.create 16 in
  let mark r = Hashtbl.replace marked r () in
  let offered f = List.iter (fun h -> f (Hashtbl.find t.targets h)) s.offered in
  let literals f = List.iter (fun d -> List.iter (function
    | _, Literal r -> f r
    | _ -> ()) d.sites) s.definitions in
  offered mark;
  literals mark;
  List.iter (fun r ->
    if Hashtbl.mem marked r then
      match Hashtbl.find t.entries r with
      | Tuple_entry xs -> List.iter mark xs
      | Nat_entry _ -> ()
      | Case_entry _ -> assert false) t.parents_first;
  let install r =
    let rec descend r stack =
      if Values.holds values (Pool r) then resume stack
      else begin
        if not (Hashtbl.mem marked r) then invalid_arg "unmarked tuple";
        match Hashtbl.find t.entries r with
        | Tuple_entry xs -> resume ((r,xs,xs) :: stack)
        | _ -> assert false
      end
    and resume = function
      | [] -> ()
      | (r,all,x :: xs) :: tail -> descend x ((r,all,xs) :: tail)
      | (r,all,[]) :: tail ->
          let slots = List.map (fun x -> Pool x) all in
          let size = List.length slots in
          let stored = { header = Tuple_node size; slots; contribution = Some 1;
                         empty = size = 0; payload = None } in
          Values.add values (* probe only *)~phase:"Admission"(* end probe only *) (Pool r) stored;
          Index.admit index (Tuple_header,slots) (Pool r);
          resume tail
    in descend r [] in
  offered install;
  literals install

let starting_pool s =
  let values = Values.create () in
  let index = Index.create (* probe only *)~tags:s.by_token(* end probe only *) () in
  (* probe only *)let phase = "Admission" in(* end probe only *)
  List.iter (fun (r, e) ->(* probe only *)
    pre_read "natural-installation" ["reference", str r; "kind", str (entry_kind e); "install", Json.Bool (match e with Nat_entry _ -> true | _ -> false)];(* end probe only *)
    match e with
    | Nat_entry v ->
      Values.add values (* probe only *)~phase (* end probe only *)(Pool r)
        { header = Natural_node; slots = []; contribution = Some (Core.width v); empty = false; payload = Some v }
    | Tuple_entry _ | Case_entry _ -> ())
    s.pool;
  (match s.tuple_input with
   | Some t -> install_tuples s t values index
   | None ->
  let rec root r =
    if not ((((* guard Bool stored-membership *)Values.holds values (Pool r) (* compare *)=(* with *) true(* end guard *)))) then
      match ((match lookup_key "installation-descriptor" r s.pool with Some found -> found | None -> raise Not_found)) with
      | Nat_entry _ -> ()
      | Tuple_entry slots ->
        List.iter root slots;
        let slots = List.map (fun x -> Pool x) slots in
        Values.add values (* probe only *)~phase (* end probe only *)(Pool r)
          (let _loom_ord5_194198_0 = (Tuple_node (List.length slots)) in
           let _loom_ord5_194198_1 = (slots = []) in
           { header = (_loom_ord5_194198_0); slots; contribution = Some 1; empty = (_loom_ord5_194198_1); payload = None });
        Index.admit index (Tuple_header, slots) (Pool r)
      | Case_entry (_, _, alternative, payload, Resolved choice) ->
        root payload;
        (* Tokens start at zero and are never removed. The probe's reverse
           table has one entry per tag, so its old size is the next fresh
           token. Both tests fold away in the regular build. *)
(* probe only *)        let next_tag =
          if Probe_switch.enabled then
            (match s.by_token with Some tags -> Hashtbl.length tags | None -> -1)
          else -1 in
(* end probe only *)        let tag = s.tag_of choice alternative in
        let none () = tag.option_zero && (match ((match lookup_key "installation-option-payload" payload s.pool with Some found -> found | None -> raise Not_found)) with Tuple_entry [] -> true | _ -> false) in
        let stored =
          { header = Case_node tag; slots = [Pool payload]; contribution = case_amount s none;
            empty = false; payload = None } in
(* probe only *)        (if Probe_switch.enabled && (let _loom_ord5_195354_0 = (tag.token) in
                                                     let _loom_ord5_195354_1 = (next_tag) in
                                                     (_loom_ord5_195354_0) = (_loom_ord5_195354_1)) then
           match !step_hook with Some sink -> sink.tag_inserted <- true | None -> ());
(* end probe only *)        Values.add values (* probe only *)~phase (* end probe only *)(Pool r) stored;
        Index.admit index (Case_header tag.token, [Pool payload]) (Pool r)
      | Case_entry _ -> failwith "Program: an unresolved case passed admission"
  in
  List.iter (fun handle -> root (((match (let _loom_ord5_195774_0 = (handle) in
                                          let _loom_ord5_195774_1 = (s.admissions) in
                                          lookup_key "installation-admission" (_loom_ord5_195774_0) (_loom_ord5_195774_1)) with Some found -> found | None -> raise Not_found)))) s.offered;
  List.iter (fun d -> List.iter (function _, Literal r -> root r | _ -> ()) d.sites) s.definitions);
  let constants =
    if not s.admission_mode && s.profile <> "a2-pair" then None
    else begin
      let constant key reserved stored =
        match Index.find index key with
        | Some reference -> reference
        | None ->
          Values.add values (* probe only *)~phase (* end probe only *)reserved stored;
          Index.admit index key reserved;
          reserved
      in
      let c_empty =
        constant (Tuple_header, []) Builtin_empty
          { header = Tuple_node 0; slots = []; contribution = Some 1; empty = true; payload = None }
      in
      let c_none =
        (let _loom_ord5_196569_0 = ((Case_header s.none_tag.token, [c_empty])) in
         let _loom_ord5_196569_1 = ({ header = Case_node s.none_tag; slots = [c_empty]; contribution = Some 1; empty = false; payload = None }) in
         constant (_loom_ord5_196569_0) Builtin_none
          (_loom_ord5_196569_1))
      in
      Some { c_empty; c_none }
    end
  in
  Index.close index;
  values, index, constants

(* Both catalogues answer with an immutable reference. Record the actual lookup
   in probe builds, including a reached absence before a new value is staged. *)
let b8_lookup table key (* probe only *)~phase ~catalogue (* end probe only *)=
  let found = Hashtbl.find_opt table key in
  (* probe only *)step "b8-lookup" ["phase",str phase;"catalogue",str catalogue;"key",str key;
    "found",optional reference_json found];(* end probe only *)
  found

let starting_b8 s reserved =
  let values = Values.create () in
  let index = Index.create (* probe only *)~tags:s.by_token(* end probe only *) () in
  let aliases = Hashtbl.create 16 in
  let numbers = new_naturals () in
  let p = {aliases; numbers} in
  let put reference content =
    Values.add values (* probe only *)~phase:"Admission" (* end probe only *)reference content in
  let natural label value =
          let reference = if B8.is_zero value then Canonical_zero else Pool label in
          Hashtbl.add p.numbers.by_content (Core.id value) reference;
          Hashtbl.add p.numbers.digits_of reference value;
          put reference {header=Natural_node; slots=[]; contribution=Some (Core.width value);
                         empty=false; payload=Some value};
          reference
  in
  let tuple label slots =
          let reference = Pool label in
          put reference {header=Tuple_node (List.length slots); slots; contribution=Some 1;
                         empty=slots=[]; payload=None};
          Index.admit index (Tuple_header, slots) reference; reference
  in
  let case label choice ordinal payload =
(* probe only *)          let next_tag =
            if Probe_switch.enabled && e3 s.profile then
              (match s.by_token with Some tags -> Hashtbl.length tags | None -> -1)
            else -1 in
(* end probe only *)          let tag = s.tag_of choice ordinal in
          let reference = Pool label in
          let empty = not (unit_cases s) && match Values.header values (* probe only *)~phase:"Admission" (* end probe only *)payload with
            | Tuple_node 0 -> true | _ -> false in
(* probe only *)          (if next_tag >= 0 && tag.token = next_tag then
             match !step_hook with Some sink -> sink.tag_inserted <- true | None -> ());
(* end probe only *)          put reference {header=Case_node tag; slots=[payload];
                         contribution=case_amount s (fun () -> tag.option_zero && empty);
                         empty=false; payload=None};
          Index.admit index (Case_header tag.token,[payload]) reference; reference
  in
  let alias label reference =
    Hashtbl.add p.aliases label reference; reference in
  let known label =
    b8_lookup p.aliases label (* probe only *)~phase:"Admission" ~catalogue:"roots" (* end probe only *)in
  let rec legacy label =
    match known label with
    | Some reference -> reference
    | None ->
      let input = match lookup_key "b8-admitted-root" label s.pool with
        | Some entry -> entry | None -> fail (Input.path "/pool" label) "missing B8 root" in
      let reference = match input with
        | Nat_entry value -> natural label value
        | Tuple_entry children -> tuple label (List.map legacy children)
        | Case_entry (_,_,ordinal,child,Resolved choice) -> case label choice ordinal (legacy child)
        | Case_entry _ -> fail (Input.path "/pool" label) "unresolved choice at B8 admission"
      in alias label reference
  in
  let install = if not (e3 s.profile) then legacy else
    let entries = (Option.get s.tuple_input).entries in
    fun root ->
      let last = ref None and pending = ref [`Enter root] in
      let finish label reference = last := Some (alias label reference) in
      while !pending <> [] do
        match !pending with
        | [] -> assert false
        | frame :: rest ->
          pending := rest;
          match frame with
          | `Slots (label, [], rev) -> finish label (tuple label (List.rev rev))
          | `Slots (label, child :: tail, rev) ->
              pending := `Enter child :: `Take (label, tail, rev) :: rest
          | `Take (label, tail, rev) ->
              pending := `Slots (label, tail, Option.get !last :: rev) :: rest
          | `Case (label, choice, ordinal) ->
              finish label (case label choice ordinal (Option.get !last))
          | `Enter label ->
            match known label with
            | Some reference -> last := Some reference
            | None ->
              match Hashtbl.find entries label with
              | Nat_entry value -> finish label (natural label value)
              | Tuple_entry children -> pending := `Slots (label, children, []) :: rest
              | Case_entry (_,_,ordinal,child,Resolved choice) ->
                  pending := `Enter child :: `Case (label, choice, ordinal) :: rest
              | Case_entry _ -> fail (Input.path "/pool" label) "unresolved choice at B8 admission"
      done;
      Option.get !last
  in
  if e3 s.profile then List.iter (function
    | label, Nat_entry _ -> ignore (install label)
    | _ -> ()) s.pool;
  List.iter (fun handle ->
    match lookup_key "b8-offered-root" handle s.admissions with
    | Some label -> ignore (install label)
    | None -> fail (Input.path "/admissions" handle) "missing admitted handle") s.offered;
  List.iter (fun d -> List.iter (function _, Literal label -> ignore (install label) | _ -> ()) d.sites) s.definitions;
  List.iter (fun label -> ignore (install label)) reserved;
  let builtin at key reserved stored = match Index.find index key with Some r -> r
    | None when e3 s.profile ->
        put reserved stored;
        Index.admit index key reserved;
        reserved
    | None -> fail at "the B8 descriptor requires the empty tuple and none" in
  let c_empty = builtin "/builtin_pool" (Tuple_header,[]) Builtin_empty
    {header=Tuple_node 0; slots=[]; contribution=Some 1; empty=true; payload=None} in
  let c_none = builtin "/builtin_pool" (Case_header s.none_tag.token,[c_empty]) Builtin_none
    {header=Case_node s.none_tag; slots=[c_empty]; contribution=Some 1; empty=false; payload=None} in
  Index.close index;
  (values,index,Some {c_empty;c_none}),p

let check_fields (tag, test, positions) =
  (let _loom_ord5_200422_0 = ("check", check_json tag) in
   let _loom_ord5_200422_1 = ("on", Json.Arr (List.map (fun n -> i (n + 1)) positions)) in
   let _loom_ord5_200422_2 = ("test", str test.name) in
   ["charging_rule", str "T1"; (_loom_ord5_200422_0);
   (_loom_ord5_200422_1); (_loom_ord5_200422_2)])

(* In E3 each formation makes one body and one name, the next number. A run
   body is keyed by the producing payment. Zero denotes pool. When the body is
   dead, nothing asks for its name again: the next Stage forgets the stored
   value and its digits, on its private tables. *)
module Bodies = struct include Map.Make(Int) end
type body = { body_name:reference; mutable uses:int; children:int array; mutable cursor:int;
              valid_edge:bool array;
              mutable shadow:int; mutable parent:int; mutable dead_next:int }
type use = { held_name:reference; body_id:int; mutable binding:(int * binder) option;
             mutable supplier:paid option; mutable assigned:bool; mutable older:use list;
             mutable live:bool; mutable valid_ticket:bool }
type ownership = { mutable top:use list; mutable bodies:body Bodies.t;
                   mutable dying:int; mutable dead:int }
type action =
  | Acquire of reference * int * int
  | Make of reference * int array * int
  (* A value and the parts that the same event formed for its slots, by name. *)
  | Divide of reference * reference array * int
  | Bind of reference * binder
  (* The arguments' holders, the last one first, each with its parameter; and
     at a jump the activation that is left behind. *)
  | Transfer of (use * (int * binder) option) array * int option
  | Vacant
type snapshot = {
  store:Values.t; nums:naturals option;
  names:(int * string,admitted_tag) Hashtbl.t;
  (* probe only *)inverse:(int,admitted_tag) Hashtbl.t option;(* end probe only *)
  owners:ownership; mutable number:int; mutable activation_id:int;
  mutable count:int; mutable selected:(Core.pair * Core.pair) option;
  mutable wire:string; mutable action:action;
  mutable destination:(paid option array * int * paid option) option
}
type Core.payload += E3 of snapshot

let rec position n = function
  | [] -> invalid_arg "missing owner"
  | u::_ when n=0 && u.live -> u
  | u::_ when n>0 -> position (n-1) u.older
  | _ -> invalid_arg "stale owner"

exception Invalid_retirement
type recovery = {
  mutable latched:bool; mutable first:exn; mutable failed_prefix:int;
  mutable failed_site:string; mutable failed_body:int;
  mutable failed_phase:int; mutable failed_cursor:int; mutable failed_hold:int;
  mutable secondary:bool; mutable scanned:bool;
  mutable tickets:int; mutable slots:int; mutable abandoned:int; mutable missing:int;
  mutable unwinding:bool; mutable closed:bool
}
let rec advance_drop owners =
  if owners.dying <> 0 then begin
    let id = owners.dying in
    let b = Bodies.find id owners.bodies in
    if b.cursor = 0 then begin
      owners.dying <- b.parent;
      b.dead_next <- owners.dead;
      owners.dead <- id
    end else begin
      let slot = b.cursor - 1 in
      let child = b.children.(slot) in
      if child <> 0 then begin
        let c = Bodies.find child owners.bodies in
        if c.uses <= 0 then raise Invalid_retirement;
        c.uses <- c.uses - 1;
        if c.uses = 0 then (c.parent <- id; owners.dying <- child)
      end;
      b.cursor <- slot
    end;
    advance_drop owners
  end

let retire owners u =
  if not u.live || owners.dying <> 0 then raise Invalid_retirement;
  if u.body_id <> 0 then begin
    let b = Bodies.find u.body_id owners.bodies in
    if b.uses <= 0 then raise Invalid_retirement;
    b.uses <- b.uses - 1;
    if b.uses = 0 then owners.dying <- u.body_id
  end;
  u.live <- false

let rec drain owners =
  advance_drop owners;
  match owners.top with
  | [] -> ()
  | u::_ ->
      retire owners u;
      owners.top <- u.older;
      drain owners

let rec drop_below owners result n =
  if n > 0 then begin
    let u = position 0 result.older in
    retire owners u;
    result.older <- u.older;
    advance_drop owners;
    drop_below owners result (n-1)
  end

let rec purge owners forget =
  if owners.dead <> 0 then begin
    let id = owners.dead in
    let b = Bodies.find id owners.bodies in
    owners.dead <- b.dead_next;
    owners.bodies <- Bodies.remove id owners.bodies;
    forget b.body_name;
    purge owners forget
  end

let retain owners id n =
  if id <> 0 then begin
    let old = Bodies.find id owners.bodies in
    if old.uses <= 0 || n<=0 || old.uses > max_int-n then invalid_arg "owner count";
    owners.bodies <- Bodies.add id {old with uses=old.uses+n} owners.bodies
  end
let acquire supplier owners name body_id binding =
  owners.top <- [{supplier=Some supplier;assigned=false;held_name=name;body_id;binding;older=owners.top;live=true;valid_ticket=false}]

let call_sources owners moves =
  Array.iter (fun (u,_) ->
    if not u.live || not u.assigned || u.binding <> None ||
       (u.body_id<>0 && (Bodies.find u.body_id owners.bodies).uses<=0)
    then invalid_arg "call source") moves

(* E3-c. What a jump lets go: every binder of the activation it leaves, the
   innermost first, then the parameters from the last to the first. They lie
   directly below the arguments. The caller's holders lie below them and stay. *)
let rec leave_activation owners arguments activation =
  match arguments.older with
  | {binding=Some (holder,_); _}::_ when holder=activation ->
      drop_below owners arguments 1;
      leave_activation owners arguments activation
  | _ -> ()

let prepare_owners paid w =
  let owners = w.owners in
  let embody id name children =
    let b = {body_name=name;uses=1;children;valid_edge=Array.make (Array.length children) false;
             cursor=Array.length children;shadow=0;parent=0;dead_next=0} in
    owners.bodies <- Bodies.add id b owners.bodies in
  let rec check n stack =
    if n>0 then begin
      let u=position 0 stack in
      if u.binding<>None || (Option.get u.supplier).run_token != paid.run_token ||
         (Option.get u.supplier).p_ordinal>=paid.p_ordinal then invalid_arg "operand authority";
      check (n-1) u.older
    end in
  (match w.action with
   | Acquire (_,_,n) | Make (_,_,n) | Divide (_,_,n) -> check n owners.top
   | Transfer (moves,_) -> check (Array.length moves) owners.top
   | Bind _ | Vacant -> ());
  match w.action with
  | Vacant -> invalid_arg "unplanned payment"
  | Transfer (moves,_) -> call_sources owners moves
  | Bind (name,binder) -> acquire paid owners name 0 (Some (w.activation_id,binder))
  | Acquire (name,id,_) -> retain owners id 1; acquire paid owners name id None
  | Make (name,children,_) ->
      let increments = Array.fold_left (fun counts id ->
        if id=0 then counts else
        let n=Option.value (Bodies.find_opt id counts) ~default:0 in
        Bodies.add id (n+1) counts) Bodies.empty children in
      Bodies.iter (retain owners) increments;
      embody w.count name children;
      acquire paid owners name w.count None
  | Divide (name,parts,_) ->
      (* One payment makes several bodies. The value is keyed by the payment as
         ever, part k of n by -(n*payment+k); the value's slot is its one use. *)
      let children = Array.mapi (fun k part ->
        let id = -(Array.length parts * w.count + k) in embody id part [||]; id) parts in
      embody w.count name children;
      acquire paid owners name w.count None

let finish_owners w =
  (match w.action with
   | Transfer (moves,left) ->
       Option.iter (leave_activation w.owners (fst moves.(Array.length moves - 1))) left;
       call_sources w.owners moves;
       for i=0 to Array.length moves - 1 do
         let u,binding = moves.(i) in u.binding <- binding
       done
   | Acquire (_,_,n) | Make (_,_,n) | Divide (_,_,n) -> drop_below w.owners (position 0 w.owners.top) n
   | Bind _ -> ()
   | Vacant -> invalid_arg "duplicate transfer");
  w.action <- Vacant

(* B09. The calls that are jumps in E3, decided once from the text: a call to
   the enclosing definition whose value is the value of the whole body. *)
let jump_sites s =
  let jumps = Hashtbl.create 16 in
  List.iter (fun d ->
    let rec last site = match site_node d site with
      | Call ({ label; _ } as callee, _) ->
          if definition_of s callee label == d then Hashtbl.replace jumps (d.name, site) ()
      | Let (_, body) -> last body
      | Case_of (_, _, _, branches, otherwise) ->
          List.iter (fun (_, _, body) -> last body) (Branch_map.entries branches);
          Option.iter last otherwise
      | _ -> () in
    match d.shape with
    | Plain root -> last root
    | Ruled rules -> List.iter (fun rule -> last rule.body) rules) s.definitions;
  jumps

let run s guard_calls call_plans observer out =
  let grant = (let _loom_ord5_200622_0 = (List.assoc "W" s.grant) in
               let _loom_ord5_200622_1 = (List.assoc "C" s.grant) in
               (_loom_ord5_200622_0), (_loom_ord5_200622_1)) in(* probe only *)
  pre_read "account-grant" ["W", Json.Num (fst grant); "C", Json.Num (snd grant)];(* end probe only *)
  let a : paid Core.account = if e3 s.profile then Core.strict_account grant else Core.account grant in
  (* probe only *)pre_read "account-created" ["remaining",pair grant;"status",str "idle"];(* end probe only *)
  let run_token = ref () in
  (* A position owns a destination for a producing Commit, independent of
     the witness returned later. Nested argument lists temporarily take over
     the destination. A callee activation cannot overwrite its caller's. *)
  let producer = ref None in

  let at_quote = ref None in
  let visits : (string, int) Hashtbl.t = Hashtbl.create 16 in
  let analysis_visits : (string, int) Hashtbl.t = Hashtbl.create 16 in
  (* B11. Unsigned 64-bit counter, bounded by L before conversion for JSON. *)
  let analysis_counts = if e3_rules s.profile then Some (Hashtbl.create 16) else None in
  let commits = ref 0 and activations = ref 0 and formed = ref 0 in
  (* B11's catalogue includes unused numbers. Install the admitted
     argument first, then literals in written order, once per name.
     The document check has already ruled out equal distinct entries. *)
  let initial = match s.profile with
    | "b11-pair" ->
      let seen = Hashtbl.create 16 and roots = ref [] in
      let add r =
        if not (Hashtbl.mem seen r) then begin
          Hashtbl.add seen r ();
          roots := (r, List.assoc r s.pool) :: !roots
        end in
      List.iter (fun h -> add (List.assoc h s.admissions)) s.offered;
      List.iter (fun d -> List.iter (function _, Literal r -> add r | _ -> ()) d.sites) s.definitions;
      { s with pool = List.rev !roots }
    | _ -> s in
  let (values, index, constants), b8_pool = match s.builtin_pool with
    | None -> starting_pool initial, None
    | Some reserved -> let result,p = starting_b8 s reserved in result,Some p in
  let reference_of name = match b8_pool with None -> Pool name
    | Some p -> Option.get (b8_lookup p.aliases name (* probe only *)~phase:"Obtain" ~catalogue:"roots"(* end probe only *)) in
  (* An admitted-root pool already owns both directions. Never rebuild its
     index from the document or give canonical zero a second identity. *)
  let naturals = match b8_pool with
    | Some p -> Some p.numbers
    | None when (match s.profile with "b11-pair" | "a2-pair" -> true | _ -> false) ->
      Some (starting_naturals initial)
    | None -> Option.map (fun _ -> starting_naturals s) s.reading in
  let primitive_frames = ref [] in
  let loop_frames = ref [] in
  let loop_visits : (string, int) Hashtbl.t = Hashtbl.create 8 in
  let mixed = e3 s.profile in
  let jumps = if mixed then jump_sites s else Hashtbl.create 1 in
  let seed = {store=values;nums=naturals;names=s.tags;
    (* probe only *)inverse=s.by_token;(* end probe only *)
    owners={top=[];bodies=Bodies.empty;dying=0;dead=0};
    number=0;activation_id=0;count=0;selected=None;wire="";action=Vacant;destination=None} in
  let current () = match Core.publication a with
    | Core.Empty -> seed | Core.Published (E3 w) -> w
    | _ -> invalid_arg "foreign root" in
  let phase = ref 0 in
  let reached_site = ref "" in
  let attempt = ref None in
  let private_root () = match !attempt with
    | Some (expected,w) when expected == Core.publication a -> w
    | _ -> invalid_arg "stale Stage" in
  let begin_stage view hold =
    if mixed then begin
      Core.require_live view hold;
      phase := 2;
      if Option.is_some !attempt then invalid_arg "nested Stage";
      let old = current () in
      if old.count=max_int then invalid_arg "payment counter";
      let owners={old.owners with top=old.owners.top} in
      (* Private from here on: a failed Stage leaves the published tables. *)
      let store = Values.fork old.store in
      let nums = Option.map (fun n -> {n with formed_digits=n.formed_digits}) old.nums in
      purge owners (fun name ->
        Values.remove store name;
        Option.iter (fun n -> n.formed_digits <- References.remove name n.formed_digits) nums);
      let w={old with owners;store;nums;count=old.count+1;wire="";destination=None;action=Vacant} in
      attempt := Some (Core.publication a,w)
    end in
  let fresh_name () =
    if mixed then begin
      let w = private_root () in
      if w.number=max_int then invalid_arg "formation counter";
      w.number <- w.number+1; Formed w.number
    end else (incr formed; Formed !formed) in
  let stage_action action = if mixed then (private_root ()).action <- action in
  let operands n =
    let us = ref (current ()).owners.top in
    let ids = Array.make n 0 in
    for j=n-1 downto 0 do
      let u = position 0 !us in
      if u.binding<>None then invalid_arg "occupied operand";
      ids.(j) <- u.body_id; us := u.older
    done; ids in
  (* Where a Stage writes. In E3 begin_stage has made these tables private. *)
  let staged_values () = if mixed then (private_root ()).store else values in
  let staged_numbers old = if mixed then Option.get (private_root ()).nums else old in
  let digits numbers key =
    match References.find_opt key numbers.formed_digits with
    | Some value -> value | None -> Hashtbl.find numbers.digits_of key in
  let insert numbers key reference value =
    if mixed then numbers.formed_digits <- References.add reference value numbers.formed_digits
    else begin
      Hashtbl.add numbers.by_content key reference;
      Hashtbl.add numbers.digits_of reference value
    end in
  (* Editions 1 and 2 tell whether the content was there before. *)
  let hit_field hit = if mixed then [] else ["interned",Json.Bool hit] in
  (* A comparison may be the first to name a constructor of its order. *)
  let fork_tags () =
    if mixed then begin
      let w = private_root () in
      let names = Hashtbl.copy w.names in
      (* probe only *)let inverse = Option.map Hashtbl.copy w.inverse in(* end probe only *)
      attempt := Some (Core.publication a,{w with names;(* probe only *)inverse;(* end probe only *)})
    end in
  let prefix () = if mixed then (current ()).count else !commits in
  (* Reserve closures and counters before the first ownership change.
     The persistent directory is read only throughout recovery. *)
  let r = {first=Exit;latched=false;failed_site="";failed_body=0;
           failed_prefix=0;failed_phase=0;failed_cursor=0;failed_hold=0;
           secondary=false;scanned=false;tickets=0;slots=0;
           abandoned=0;missing=0;unwinding=false;closed=false} in
  let latch exn =
    if mixed && not r.latched then begin
      r.latched <- true;
      r.first <- exn;
      r.failed_site <- !reached_site;
      r.failed_phase <- !phase;
      r.failed_hold <- Core.failure_reservation a;
      let w=current () in
      r.failed_prefix <- w.count;
      let id=w.owners.dying in
      r.failed_body <- id;
      if id<>0 then
        match Bodies.find id w.owners.bodies with
        | b -> r.failed_cursor <- b.cursor
        | exception Not_found -> r.secondary <- true
    end in
  let mark id =
    if id=0 then true else
      match Bodies.find id (current ()).owners.bodies with
      | b when b.uses>0 && b.shadow<b.uses -> b.shadow <- b.shadow+1; true
      | _ | exception Not_found -> r.abandoned <- r.abandoned+1; false in
  let count_body _ b =
    for j=b.cursor-1 downto 0 do
      r.slots <- r.slots+1;
      b.valid_edge.(j) <- mark b.children.(j)
    done in
  let reconcile _ b =
    if b.uses>b.shadow then r.missing <- r.missing+(b.uses-b.shadow);
    b.uses <- b.shadow in
  let rec tickets = function
    | [] -> ()
    | u::_ ->
        if u.live then (r.tickets <- r.tickets+1; u.valid_ticket <- mark u.body_id);
        tickets u.older in
  let clear id =
    if id<>0 then match Bodies.find id (current ()).owners.bodies with
      | b when b.uses>0 -> b.uses <- b.uses-1
      | _ | exception Not_found -> () in
  let rescan _ b =
    while b.cursor>0 do
      let j=b.cursor-1 in
      if b.valid_edge.(j) then clear b.children.(j);
      b.cursor <- j
    done in
  let rec abandon owners = match owners.top with
    | [] -> ()
    | u::_ ->
        if u.live then (if u.valid_ticket then clear u.body_id; u.live <- false);
        owners.top <- u.older; abandon owners in
  let check_zero _ b = if b.uses<>0 || b.cursor<>0 then r.secondary <- true in
  let recover owners =
    if not r.scanned then begin
      r.scanned <- true;
      tickets owners.top;
      Bodies.iter count_body owners.bodies;
      Bodies.iter reconcile owners.bodies;
      Bodies.iter rescan owners.bodies;
      owners.dying <- 0;
      abandon owners;
      Bodies.iter check_zero owners.bodies;
      r.closed <- true
    end in
  (* Only this path enters S1. A failing drain never restarts. *)
  let finish ~ordered =
    if mixed && not r.scanned then begin
      Core.abort a;
      attempt := None;
      let owners=(current ()).owners in
      if ordered && not r.unwinding then begin
        r.unwinding <- true;
        phase := 6;
        drain owners
      end;
      phase := 7;
      recover owners;
      if ordered && (r.tickets<>0 || r.slots<>0 || r.secondary) then
        raise Invalid_retirement
    end in
  let failed exn =
    if mixed then begin
      if r.latched then r.secondary <- true else latch exn;
      let ordered = match exn with
        | Delivery | Storage _ | Out_of_memory -> not r.unwinding
        | _ -> false in
      (try finish ~ordered with _ ->
         r.secondary <- true;
         if not r.scanned then
           (try finish ~ordered:false with _ -> r.secondary <- true))
    end;
    raise exn in
  let leave_scope n = if mixed then
    let owners = (current ()).owners in drop_below owners (position 0 owners.top) n in
  (* While a head is tried: the reference it stands at and the body behind it,
     reached by slots from an argument that its parameter still holds. *)
  let borrowed = ref None in
  let active_store reference =
    let w=current () in
    if mixed then begin
      if r.closed || w.owners.dying<>0 then invalid_arg "retired access";
      (* Projection starts with a checked result and follows only its immutable
         descendant links. During evaluation require a current holder. *)
      if !phase<>5 then begin
        let rec seek = function
          | _ when (match !borrowed with Some (name,_) -> name=reference | None -> false) ->
              let id = match !borrowed with Some (_,id) -> id | None -> 0 in
              if id<>0 && (Bodies.find id w.owners.bodies).uses<=0 then invalid_arg "poisoned read"
          | [] -> invalid_arg "unowned read"
          | u::_ when u.live && u.held_name=reference && (match u.supplier with Some p -> p.run_token==run_token | None -> u.binding<>None) ->
              if u.body_id<>0 && (Bodies.find u.body_id w.owners.bodies).uses<=0
              then invalid_arg "poisoned read"
          | u::_ -> seek u.older in
        seek w.owners.top
      end
    end;
    w.store in
  let header_of (* probe only *)phase (* end probe only *)reference = Values.header (active_store reference) (* probe only *)~phase (* end probe only *)reference in
  let slot_of (* probe only *)phase (* end probe only *)reference position = Values.slot (active_store reference) (* probe only *)~phase (* end probe only *)reference position in
  let contribution_of (* probe only *)phase (* end probe only *)reference = Values.contribution (active_store reference) (* probe only *)~phase (* end probe only *)~legacy_empty:(not (unit_cases s)) reference in
  let payload_of (* probe only *)phase (* end probe only *)reference = Values.payload (active_store reference) (* probe only *)~phase (* end probe only *)reference in
  let sample = ref None in
  let selected_definition, selected_occurrence, selected_visit = s.selection in
  let choices = s.declarations @ builtins in
  let ready_visits = Hashtbl.create 8 in
  let checked_definitions = List.filter_map (fun d ->
    Option.map (fun record -> d.name, record) (d.result_check)) s.definitions in
  let manifest =
    if not s.rule_mode && not (e3_rules s.profile) then []
    else
      let coverage =
        List.filter_map (fun d ->
          match d.shape with
          | Plain _ -> None
          | Ruled rules ->
            let all_variables rule = List.for_all (function Var _ -> true | Con _ -> false) rule.patterns in
            Some (let _loom_ord5_203030_0 = (d.name) in
                  let _loom_ord5_203030_1 = (if List.exists all_variables rules then "all-variable-head" else "coverage-unestablished") in
                  ((_loom_ord5_203030_0), (_loom_ord5_203030_1))))
          s.definitions
      in
      let effects =
        if List.exists (fun (_, c) -> c = "coverage-unestablished") coverage then [str "unmatched-call"] else []
      in
      let inserted_guards =
        List.concat_map (fun ((definition, site), (_, checks)) ->
          List.filter_map (fun ((tag, _, _) as check) -> match tag with
            | Membership _ -> Some (obj (let _loom_ord5_203512_0 = (("call", site_json definition site)) in
                                         let _loom_ord5_203512_1 = (check_fields check) in
                                         ((_loom_ord5_203512_0) :: (_loom_ord5_203512_1))))
            | Condition _ | Result_check -> None) checks) guard_calls in
      let checked_actions = List.map (fun (definition, (name, _)) -> obj [
        "definition", str definition; "check", str "result"; "map", str name;
        "timing", str "after-body-before-use"; "possible", Json.Arr [str "rejected"; str "exhausted"]
      ]) checked_definitions in
      let has_tests = List.exists (fun (_, (_, checks)) -> checks <> []) guard_calls in
      let effects = effects @ (let _loom_ord5_204051_0 = ((if has_tests then [str "guard-rejection"] else [])) in
                               let _loom_ord5_204051_1 = ((if checked_actions = [] then [] else [str "result-rejection"; str "result-check-exhaustion"])) in
                               (_loom_ord5_204051_0)
        @ (_loom_ord5_204051_1)) in
      ["meaning_manifest", obj (let _loom_ord5_204242_0 = (["head_coverage", obj (List.map (fun (d, c) -> d, str c) coverage);
                                "possible_effects", Json.Arr effects]) in
                                let _loom_ord5_204242_1 = ((if s.guard_mode then ["checked_actions", Json.Arr checked_actions;
                               "inserted_guards", Json.Arr inserted_guards] else [])) in
                                ((_loom_ord5_204242_0) @
        (_loom_ord5_204242_1)))]
  in
  let start_context =
    obj (let _loom_ord5_204581_0 = (s.context) in
         let _loom_ord5_204581_1 = ((let _loom_ord5_204603_0 = ([ "offered", Json.Arr (List.map str s.offered);
             "selection", Json.Arr [str selected_definition; str selected_occurrence; Json.Num selected_visit] ]) in
            let _loom_ord5_204603_1 = ((let _loom_ord5_204775_0 = ((if List.mem "case" (rows s.profile)
            then ["choices", obj (List.map (fun (choice, count) -> choice, Json.Num count) choices)]
            else [])) in
            let _loom_ord5_204775_1 = ((let _loom_ord5_204945_0 = ((match b8_pool with None -> [] | Some _ ->
             (let _loom_ord5_205001_0 = ("canonical_zero", reference_json Canonical_zero) in
              let _loom_ord5_205001_1 = ("admitted_input", reference_json (reference_of (List.assoc (List.hd s.offered) s.admissions))) in
              ["entry",str s.entry; "grant",obj (List.map (fun (n,v) -> n,Json.Num v) s.grant)] @
              (if e3 s.profile && not (Hashtbl.mem (Option.get naturals).digits_of Canonical_zero)
         then [] else [(_loom_ord5_205001_0)]) @ [
              (_loom_ord5_205001_1)]))) in
            let _loom_ord5_204945_1 = ((match s.reading with
             | None -> []
             | Some reading when Option.is_some b8_pool ->
               (* Entry, grant and admitted_input already came from the root pool. *)
               ["reading", str (reading_name reading)]
             | Some reading ->
             ["reading", str (reading_name reading); "entry", str s.entry;
              "grant", obj (List.map (fun (n, v) -> n, Json.Num v) s.grant);
              "admitted_input", reference_json (reference_of (List.assoc (List.hd s.offered) s.admissions))])
         @ manifest) in
            (_loom_ord5_204945_0)
         @ (_loom_ord5_204945_1))) in
            (_loom_ord5_204775_0)
         @ (_loom_ord5_204775_1))) in
            (_loom_ord5_204603_0)
         @ (_loom_ord5_204603_1))) in
         ((_loom_ord5_204581_0)
         @ (_loom_ord5_204581_1)))
  in
(* probe only *)  pre_read "start-context" ["offered", strings s.offered; "selection", Json.Arr [str selected_definition; str selected_occurrence; Json.Num selected_visit]; "rule_mode", Json.Bool s.rule_mode];
(* end probe only *)  let reading_field = match s.reading with None -> [] | Some reading -> ["reading", str (reading_name reading)] in
  let common = (let _loom_ord5_205966_0 = ("batch", str s.batch) in
                let _loom_ord5_205966_1 = ("start", str s.id) in
                [(_loom_ord5_205966_0); "observer", str observer; (_loom_ord5_205966_1)]) @ reading_field in

  (* A structural line: evidence of a step that has no event and no price. *)
  let structure_line transition members =
    let record = obj (common @ ["kind", str "private-structure"; "start_context", start_context;
                                "transition", str transition] @ members) in
    emit out record;
    (* B15 probe *) if Probe_switch.enabled && s.guard_mode then step "b15-structural-record" ["record", record] (* end probe *)
  in
  let ledger () = ["available", pair (Core.available a); "committed_prefix", i (prefix ())] in

  let guard_state test state members =
    let entry = match test.committed_test with
      | None -> []
      | Some (fresh, paid) -> (let _loom_ord5_206730_0 = ("test_activation", i fresh) in
                               let _loom_ord5_206730_1 = ("test_call_commit", paid_json paid) in
                               [(_loom_ord5_206730_0); (_loom_ord5_206730_1)]) in
    let fields = ledger () @ test.state_fields @ entry @ members in
    structure_line "guard-test" (("state", str state) :: fields);
    (* B15 probe *) if Probe_switch.enabled then step "b15-state"
      (("disposition", str state) :: fields) (* end probe *)
  in
  (* A test remains pending only until its own return. CPS continuations
     may run the rest of the program before returning to OCaml. *)
  let pending_tests = ref [] in
  let propagate cause original =
    List.iter (fun test ->
      let state = if cause = "failure" then "propagated-failure"
        else if Option.is_some test.body_origin then "result-check-exhausted"
        else if Option.is_some test.committed_test then "body-cut" else "unpaid-quote" in
      guard_state test state [cause, original]) !pending_tests
  in
  (* One reached event: quote, check, and on payment hold, stage and commit.
     [activation] is None for the top entry, whose paid event belongs to
     activation 1. [stage] runs only on payment, with the commit's ordinal. *)
  let scheduled definition occurrence visit after_commit = match s.intervention with
      | Some timer when not timer.before_quote && ((* guard Bool b8-schedule-stage *)timer.after_commit (* compare *)=(* with *) after_commit(* end guard *)) ->
        let d,o,v = timer.target in
        if ((* guard Text b8-timer-definition *)d (* compare *)=(* with *) definition(* end guard *)) &&
           ((* guard Text b8-timer-occurrence *)o (* compare *)=(* with *) occurrence(* end guard *)) &&
           ((* guard Natural b8-timer-visit *)v (* compare *)=(* with *) Nat.of_int visit(* end guard *)) then Some timer.cause else None
      | _ -> None in
  let host_stop definition occurrence visit after_commit cause =
      let site = site_id definition occurrence in
      let after,stage = if after_commit then "commit","after_commit" else "hold","after_full_hold" in
      obj (let _loom_ord5_208704_0 = ("visit",i visit) in
           let _loom_ord5_208704_1 = ("committed_prefix",i (prefix ())) in
           ["after",str after;"scheduled_stage",str stage;"cause",str cause;"phase",str "HostStop";
           "site",str site;"definition",str definition;"occurrence",str occurrence;(_loom_ord5_208704_0);
           (_loom_ord5_208704_1);"committed_pair",pair (Core.committed a);"outstanding_at_stop",pair (Core.outstanding a)]) in
  (* The scheduled stop before a quote (FUELED-RUN.md, "Private evidence"): the
     visit is reached, and the attempted event has no quote, hold, stage or
     debit. Its record keeps the committed prefix and the enclosing frames. *)
  let before_quote ~definition ~occurrence ~kind ~visit ~activation ~source ~pending_arguments ~pending_construction =
    match s.intervention with
    | Some { target = (d, o, v); before_quote = true; cause; _ }
      when ((* guard Text b13-timer-definition *)d (* compare *)=(* with *) definition(* end guard *)) &&
           ((* guard Text b13-timer-occurrence *)o (* compare *)=(* with *) occurrence(* end guard *)) &&
           ((* guard Natural b13-timer-visit *)v (* compare *)=(* with *) Nat.of_int visit(* end guard *)) ->
      let site = site_id definition occurrence in
      let balance = pair (Core.available a) and committed = pair (Core.committed a) in
      let stop = obj (let _loom_ord5_209934_0 = ("committed_prefix", i (prefix ())) in
                      let _loom_ord5_209934_1 = ("visit", i visit) in
                      [ "after", str "before-quote"; "cause", str cause; "committed_pair", committed;
                       (_loom_ord5_209934_0); "definition", str definition; "occurrence", str occurrence;
                       "outstanding_at_stop", pair (Core.outstanding a); "phase", str "HostStop"; "site", str site;
                       (_loom_ord5_209934_1) ]) in
      Core.stop (Core.view a site []);
      emit out (obj (common @ (let _loom_ord5_210359_0 = ("activation", (match activation with Some n -> i n | None -> Json.Null)) in
                               let _loom_ord5_210359_1 = ("committed_prefix_after", i (prefix ())) in
                               let _loom_ord5_210359_2 = ("committed_prefix_before", i (prefix ())) in
                               let _loom_ord5_210359_3 = ("visit", i visit) in
                               [
        (_loom_ord5_210359_0); "attempted_debit", Json.Null;
        "balances_before", balance; "committed_pair", committed; (_loom_ord5_210359_1);
        (_loom_ord5_210359_2); "debit_attempted", Json.Bool false; "deficits", Json.Null;
        "definition", str definition; "event", str kind; "event_debit", pair zero; "fragments", Json.Arr [];
        "held_account", Json.Arr []; "holds_consumed", Json.Arr []; "holds_reached", Json.Arr [];
        "holds_released", Json.Arr []; "initial", pair grant; "kind", str "private-event";
        "latest_debit", pair (Core.last a); "occurrence", str occurrence; "outstanding", pair (Core.outstanding a);
        "pending_arguments", Json.Arr pending_arguments; "pending_loops", Json.Arr (List.rev !loop_frames);
        "pending_primitives", Json.Arr (List.rev !primitive_frames); "phase", str "HostStop";
        "request_prefix", Json.Arr []; "requested", Json.Null; "settled", pair (Core.settled a); "site", str site;
        "source", source; "start_context", start_context; "terminal", obj ["stop", stop];
        "trail_prefix", Json.Arr []; (_loom_ord5_210359_3) ])
        @ (match pending_construction with [] -> []
           | fields -> ["pending_construction", Json.Arr fields])));
      raise (Boundary (cause, stop))
    | _ -> ()
  in
  let plus (a,b) (c,d) = Nat.add a c,Nat.add b d in
  let minus (a,b) (c,d) = Nat.sub_trunc a c,Nat.sub_trunc b d in
  let stop_storage = Storage "stop record storage" in
  let stop_buffer = Buffer.create 256 in
  let prepared = ref "" in
  let prepare_stop definition occurrence visit q build =
    if not mixed then None else
    try
      phase := 1;
      let target = scheduled definition occurrence visit false in
      let cause = Option.value target ~default:"timer" in
      let stop = obj ["site",str (site_id definition occurrence);"definition",str definition;
        "occurrence",str occurrence;"visit",i visit;"after",str "hold";
        "scheduled_stage",str "after_full_hold";"cause",str cause;"phase",str "HostStop";
        "committed_prefix",i (prefix ());"committed_pair",pair (Core.committed a);
        "outstanding_at_stop",pair q] in
      let bytes = serialize stop_buffer (build cause stop) in
      prepared := bytes;
      match target with None -> None | Some _ -> Some (Boundary (cause,stop),bytes)
    with Out_of_memory -> raise stop_storage
       | Invalid_argument why when why="Buffer.add: cannot grow buffer" ->
      raise stop_storage in
  let take_hold view = function
    | None -> ()
    | Some (boundary,bytes) ->
        Core.stop view; deliver out bytes; raise boundary in
  let paid_stop paid q =
    Option.map (fun cause ->
      let definition=paid.p_definition and occurrence=paid.p_occurrence in
      cause,obj ["site",str (site_id definition occurrence);"definition",str definition;
        "occurrence",str occurrence;"visit",i paid.p_visit;"after",str "commit";
        "scheduled_stage",str "after_commit";"cause",str cause;"phase",str "HostStop";
        "committed_prefix",i paid.p_ordinal;"committed_pair",pair (plus (Core.committed a) q);
        "outstanding_at_stop",pair zero])
      (scheduled paid.p_definition paid.p_occurrence paid.p_visit true) in
  let publish_paid view hold site paid q stopped line =
    Core.require_live view hold;
    let w=private_root () in
    if w.count <> paid.p_ordinal || paid.run_token != run_token ||
       Option.is_some paid.ticket || Core.outstanding a <> q then invalid_arg "payment preflight";
    prepare_owners paid w;
    (match !producer with
     | Some (activation,sites,cells,pos)
       when activation=paid.p_activation && List.mem paid.p_occurrence sites ->
         if pos<0 || pos>=Array.length cells ||
            (not (e3_rules s.profile) && Option.is_some cells.(pos)) then
           invalid_arg "producer destination";
         w.destination <- Some (cells,pos,Some paid)
     | _ -> ());
    if paid.p_definition=selected_definition && paid.p_occurrence=selected_occurrence &&
       Nat.equal selected_visit (Nat.of_int paid.p_visit) then
      w.selected <- Some (q, Core.available a);
    w.wire <- serialize (Buffer.create 512) line;
    (* probe only *)let prepared_probe =
      match w.destination, !prepare_hook with
      | None,_ -> ignore
      | Some (_,pos,_),prepare ->
          let fields = ["activation",i paid.p_activation;
            "position",i (pos+1);"commit",paid_json paid] in
          (match prepare with
           | Some f -> f (obj (("step",str "e3-producer")::fields))
           | None -> (fun () -> step "e3-producer" fields)) in(* end probe only *)
    let boundary=Option.map (fun (cause,stop) -> Boundary (cause,stop)) stopped in
    let expected,_ = Option.get !attempt in
    phase := 3;
    Core.publish view hold site expected (E3 w) paid;
    phase := 4;
    attempt := None; prepared := "";
    (* The root already owns the producer. Materialize its prechecked cell
       before any callback. No observation between these two operations. *)
    (match w.destination with
     | None -> ()
     | Some (cells,pos,value) ->
         cells.(pos) <- value;
         w.destination <- None;
         (* probe only *)prepared_probe ();(* end probe only *)
         ());
    deliver out w.wire;
    match boundary with Some signal -> raise signal
    | None -> finish_owners w; phase := 0 in
  let event_with_check ~inputs ~definition ~occurrence ~kind ~activation ~source ~pending_arguments
      ~pending_construction ~q ~quote ~pair_check ~stage =
    let site = site_id definition occurrence in
    reached_site := site;
    let visit = 1 + Option.value (Hashtbl.find_opt visits site) ~default:0 in
    Hashtbl.replace visits site visit;(* probe only *)
    if !intake_open then pre_read "visit-write" (let _loom_ord5_211986_0 = ("previous",i (visit-1)) in
                                                 let _loom_ord5_211986_1 = ("visit",i visit) in
                                                 ["site",str site;(_loom_ord5_211986_0);(_loom_ord5_211986_1)]);(* end probe only *)
    before_quote ~definition ~occurrence ~kind ~visit ~activation ~source ~pending_arguments ~pending_construction;
    let quote = match !at_quote with
      | None -> quote
      | Some designate -> at_quote := None; designate () in
    let (bw, bc) as before = Core.available a in
    let qw, qc = q in
    let prefix_before = (prefix ()) in
    let record ?(released=[]) paid ~phase ~fragments ~terminal =
      let held = if paid then [pair q] else [] in
      let cw, cc = Core.committed a in
      obj (common @ (let _loom_ord5_212439_0 = ((let _loom_ord5_212439_0 = ("activation", (match activation with Some n -> i n | None -> Json.Null)) in
                     let _loom_ord5_212439_1 = ("attempted_debit", (if paid then pair q else Json.Null)) in
                     let _loom_ord5_212439_2 = ("committed_pair", pair (if paid then (let _loom_ord5_212672_0 = (Nat.add cw qw) in
                                              let _loom_ord5_212672_1 = (Nat.add cc qc) in
                                              ((_loom_ord5_212672_0), (_loom_ord5_212672_1))) else (cw, cc))) in
                     let _loom_ord5_212439_3 = ("committed_prefix_after", i (if paid then prefix_before + 1 else prefix_before)) in
                     let _loom_ord5_212439_4 = ("committed_prefix_before", i prefix_before) in
                     let _loom_ord5_212439_5 = ("deficits", pair (if paid then zero else (let _loom_ord5_212952_0 = (Nat.sub_trunc qw bw) in
                                                  let _loom_ord5_212952_1 = (Nat.sub_trunc qc bc) in
                                                  ((_loom_ord5_212952_0), (_loom_ord5_212952_1))))) in
                     let _loom_ord5_212439_6 = ("event_debit", pair (if paid then q else zero)) in
                     let _loom_ord5_212439_7 = ("latest_debit", pair (if paid then q else Core.last a)) in
                     let _loom_ord5_212439_8 = ("settled", pair (Core.available a)) in
                     let _loom_ord5_212439_9 = ("visit", i visit) in
                     [
        (_loom_ord5_212439_0);
        (_loom_ord5_212439_1);
        "balances_before", pair before;
        (_loom_ord5_212439_2);
        (_loom_ord5_212439_3);
        (_loom_ord5_212439_4);
        "debit_attempted", Json.Bool paid;
        (_loom_ord5_212439_5);
        "definition", str definition;
        "event", str kind;
        (_loom_ord5_212439_6);
        "fragments", Json.Arr fragments;
        "held_account", Json.Arr [];
        "holds_consumed", Json.Arr held;
        "holds_reached", Json.Arr (held @ released);
        "holds_released", Json.Arr released;
        "initial", pair grant;
        "kind", str "private-event";
        (_loom_ord5_212439_7);
        "occurrence", str occurrence;
        "outstanding", pair zero;
        "pending_arguments", Json.Arr pending_arguments;
        "phase", str phase;
        "request_prefix", Json.Arr [];
        "requested", pair q;
        (_loom_ord5_212439_8);
        "site", str site;
        "source", source;
        "start_context", start_context;
        "terminal", terminal;
        "trail_prefix", Json.Arr [];
        (_loom_ord5_212439_9) ])) in
                     let _loom_ord5_212439_1 = ((let _loom_ord5_213932_0 = ((match !primitive_frames with [] -> [] | stack -> ["pending_primitives",Json.Arr (List.rev stack)])) in
           let _loom_ord5_213932_1 = ((let _loom_ord5_214042_0 = ((match !loop_frames with [] -> [] | stack -> ["pending_loops",Json.Arr (List.rev stack)])) in
           let _loom_ord5_214042_1 = ((if pending_construction = [] then []
           else ["pending_construction", Json.Arr pending_construction])) in
           (_loom_ord5_214042_0)
        @ (_loom_ord5_214042_1))) in
           (_loom_ord5_213932_0)
        @ (_loom_ord5_213932_1))) in
                     (_loom_ord5_212439_0)
        @ (_loom_ord5_212439_1)))
    in
    let prepare_check work_ok =
      (* probe only *)intake_open := false;(* end probe only *)
      let b8_pair = pair_check && Option.is_some b8_pool in
      let construction_ok =
        if b8_pair then Nat.compare qc bc <= 0
        else work_ok && (not pair_check || Nat.compare qc bc <= 0) in
      let check =
        if pair_check then
          obj ([ "phase", str "PairCheck"; "work_affordable", Json.Bool work_ok ]
               @ (if b8_pair || work_ok then ["construction_affordable", Json.Bool construction_ok] else []))
        else obj ["affordable", Json.Bool work_ok; "phase", str "WorkCheck"]
      in
      let quoted = obj (["phase", str "Quote"; "requested", pair q] @ quote) in
      let view = Core.view a site inputs in
      construction_ok, check, quoted, view
    in
    let refuse axis check quoted view =
      (* Work is tested first and is the primary axis when both fail. Nothing
         is held, staged or debited. *)
      let phase = if pair_check then "PairCheck" else "WorkCheck" in
      let stop =
        obj [ "axis", str axis; "definition", str definition; "limiting_scope", str s.scope;
              "occurrence", str occurrence; "phase", str phase; "site", str site; "visit", i visit ]
      in
      Core.stop view;
      let refused = record false ~phase ~fragments:[quoted; check] ~terminal:(obj ["stop", stop]) in
      emit out refused;
      (* B15 probe *) if Probe_switch.enabled && s.guard_mode then step "b15-event"
        ["record", refused] (* end probe *);
      raise (Stopped (axis, stop, visit))
    in
    let check, quoted, view =
      if ((* guard Natural program-first-work *)qw (* compare *)<=(* with *) bw(* end guard *)) then
        let construction_ok, check, quoted, view = prepare_check true in
        if construction_ok then check, quoted, view
        else refuse "construction" check quoted view
      else
        let _, check, quoted, view = prepare_check false in
        refuse "work" check quoted view
    in
    begin
      let ready = prepare_stop definition occurrence visit q (fun cause stop ->
        let held = obj ["pair",pair q;"phase",str "FullHold";"unreserved",pair (minus before q)] in
        let fragments = [quoted;check;held;
          obj ["phase",str "HostStop";"after",str "hold";"cause",str cause;"outstanding",pair q];
          obj ["phase",str "Release";"pair",pair q]] in
        record ~released:[pair q] false ~phase:"HostStop" ~fragments ~terminal:(obj ["stop",stop])) in
      let hold = Core.hold_work view qw in
      Core.reserve view hold qc;
      take_hold view ready;
      let held = obj ["pair", pair q; "phase", str (if Option.is_some b8_pool then "FullHold" else "Hold"); "unreserved", pair (Core.available a)] in
      (match if mixed then None else scheduled definition occurrence visit false with
       | None -> ()
       | Some cause ->
         let stop = host_stop definition occurrence visit false cause in
         let released = pair (Core.outstanding a) in
         Core.stop view;
         let fragments = [quoted;check;held;
           obj ["phase",str "HostStop";"after",str "hold";"cause",str cause;"outstanding",pair q];
           obj ["phase",str "Release";"pair",released]] in
         emit out (record ~released:[released] false ~phase:"HostStop" ~fragments ~terminal:(obj ["stop",stop]));
         raise (Boundary (cause,stop)));
      let ordinal = prefix_before + 1 in
      begin_stage view hold;
      let checks, publication, result = stage view hold ordinal in
      let paid = {
        p_activation = (match activation with Some n -> n | None -> 1);
        p_ordinal = ordinal; p_definition = definition; p_occurrence = occurrence; p_visit = visit;
        run_token; ticket=(if mixed then None else Some (ref Uncommitted)) } in
      let where = paid_json paid in
      if mixed then begin
        let stopped = paid_stop paid q in
        let terminal = obj (["commit",where] @
          (match stopped with None -> [] | Some (_,stop) -> ["stop",stop])) in
        let row = record true ~phase:"Commit" ~terminal
          ~fragments:([quoted;check;held] @ checks @ [obj (("phase",str "Stage")::publication);
             obj ["debit",pair q;"paid_event",where;"phase",str "Commit";
                  "publication",obj publication]]) in
        publish_paid view hold site paid q stopped row;
        paid,result
      end else begin
      (* The record is made inside the commit, while the hold is live, and
         written once the commit stands. The ledger keeps the paid event's
         identity only, so a long run does not retain its records. *)
      let line = ref Json.Null in
      Core.commit view hold site (fun () ->
        line := record true ~phase:"Commit"
          ~fragments:([quoted; check; held] @ checks @ [obj (("phase", str "Stage") :: publication);
                       obj [ "debit", pair q; "paid_event", where; "phase", str "Commit";
                             "publication", obj publication ] ])
          ~terminal:(obj ["commit", where]);
        paid);
      Option.get paid.ticket := Available paid;

      commits := ordinal;
      let stopped = Option.map (fun cause ->
        let stop = host_stop definition occurrence visit true cause in
        (match !line with
         | Json.Dict fields -> line := obj (("terminal",obj ["commit",where;"stop",stop]) :: List.remove_assoc "terminal" fields)
         | _ -> assert false);
        cause,stop) (scheduled definition occurrence visit true) in
      emit out !line;
      (* B15 probe *) if Probe_switch.enabled && s.guard_mode then step "b15-event"
        ["record", !line] (* end probe *);
      (* Linked-exact sampling: the selected commit's debit and the pair
         available right after it. *)
      if definition = selected_definition && occurrence = selected_occurrence
         && Nat.equal (Nat.of_int visit) selected_visit then
        sample := Some (q, Core.available a);
      (match stopped with Some (cause,stop) -> raise (Boundary (cause,stop)) | None -> ());
      paid, result
      end
    end
  in

  let event ~definition ~occurrence ~kind ~activation ~source ~pending_arguments
      ~pending_construction ~q ~quote ~pair_check ~stage =
    event_with_check ~inputs:[] ~definition ~occurrence ~kind ~activation ~source
      ~pending_arguments ~pending_construction ~q ~quote ~pair_check
      ~stage:(fun _ _ ordinal ->
        let publication, result = stage ordinal in [], publication, result)
  in

  let contribution_read position reference width =
    obj (let _loom_ord5_219174_0 = ("contribution", i width) in
         let _loom_ord5_219174_1 = ("position", i position) in
         let _loom_ord5_219174_2 = ("reference", reference_json reference) in
         [ "access", str "argument-contribution"; (_loom_ord5_219174_0);
          "phase", str "OperandObtained"; (_loom_ord5_219174_1); (_loom_ord5_219174_2) ])
  in
  let assign p =
    match !(Option.get p.ticket) with
    | Available committed when committed == p && p.run_token == run_token
                              && p.p_ordinal <= (prefix ()) ->
      Option.get p.ticket := Assigned
    | _ -> failwith "Program: invalid or reused argument witness at call Quote"
  in
  let origin_fields o = match o.witness with
    | Structural (origin, Some _) -> ["origin",origin]
    | _ -> [] in
  (* ANALYSIS.md: a pending operand and a formation's operand keep the paid
     witness or, for a bare none, its origin. Only a call's Quote keeps both. *)
  let evidence ~quoted o = match o.witness with
    | Structural (origin, Some _) when not quoted -> "origin",origin
    | _ -> "paid_event", paid_json (paid_of o) in
  let completed_argument ?(quoted=true) position o =
    obj (let _loom_ord5_219684_0 = (evidence ~quoted o) in
         let _loom_ord5_219684_1 = ("position", i position) in
         let _loom_ord5_219684_2 = ("reference", reference_json o.reference) in
         (if quoted then origin_fields o else []) @ [(_loom_ord5_219684_0); (_loom_ord5_219684_1); (_loom_ord5_219684_2)])
  in
  let completed_operand definition position (child, o) =
    obj (let _loom_ord5_219857_0 = (evidence ~quoted:false o) in
         let _loom_ord5_219857_1 = ("position", i position) in
         let _loom_ord5_219857_2 = ("reference", reference_json o.reference) in
         let _loom_ord5_219857_3 = ("site", site_json definition child) in
         [ (_loom_ord5_219857_0); (_loom_ord5_219857_1);
          (_loom_ord5_219857_2); (_loom_ord5_219857_3) ])
  in

  (* The analyses whose subject is running, innermost first: the identity each
     wrote when it was entered. A cut inside a subject is recorded for each. *)
  let pending_subjects : (string * Json.t) list list ref = ref [] in

  (* The evaluator is written with an explicit continuation [k], so a run of
     any depth uses no native stack: every call below is a tail call. A refusal
     raises [Stopped] from its own site, an unmatched call [Failed]. *)
  let read ?owner env occurrence kind source reference k =
    let source_id () =
          let rec find binder = function
            | [] -> invalid_arg "missing binding"
            | u::_ when u.binding = Some (env.activation,binder) ->
                if not u.live || u.held_name<>reference then invalid_arg "stale binding";
                u.body_id
            | u::_ -> find binder u.older in
          match owner with None -> 0 | Some b -> find b (current ()).owners.top in
    let checked = if e3_rules s.profile then Some (source_id ()) else None in
    let paid, () =
      event ~definition:env.d.name ~occurrence ~kind ~activation:(Some env.activation) ~source
        ~pending_arguments:env.pending_arguments ~pending_construction:env.pending_construction
        ~q:one ~quote:[] ~pair_check:false
        ~stage:(fun _ ->
        if mixed then begin
          let id = match checked with Some id -> id | None -> source_id () in
          stage_action (Acquire (reference,id,0))
        end; ["reference", reference_json reference], ())
    in
    k { reference; witness = Paid paid }
  in
  (* What a refused work check of a sized row knows of the construction. *)
  let width_evidence widths available_construction symbolic =
    let nullable = function None -> Json.Null | Some n -> Json.Num n in
    let image = Widths.image available_construction widths in
    let least = Widths.least image and most = Widths.greatest image in
    let exact_width = Widths.sole widths in
    let exact_deficit = Widths.sole image in
    let sufficient = match most with
      | Widths.Number most -> ((* guard Natural b13-widths-sufficient *)most (* compare *)=(* with *) Nat.zero(* end guard *))
      | Widths.Power _ -> false in
    let classification =
      if sufficient then "sufficient"
      else match least with
        | Widths.Number least when ((* guard Natural b13-widths-open *)least (* compare *)=(* with *) Nat.zero(* end guard *)) -> "undetermined"
        | _ -> "short" in
    exact_width, exact_deficit,
    obj ["classification",str classification;"deficit_image",Widths.json image;
         "exact_deficit",nullable exact_deficit;"exact_width",nullable exact_width;"minimum",Widths.bound_json least;
         "possible_widths",Widths.json widths;"symbolic_deficit",symbolic] in
  let finish_binary env occurrence kind visit left right source numbers constants
      left_tag right_tag ?wrong ~price_field ~op () =
    let definition = env.d.name in
    let site = site_id definition occurrence in
    reached_site := site;
    let header position reference h =
      let n,_ = contribution_of (* probe only *)"Quote" (* end probe only *)reference in
      let amount = match n with Some width -> width | None -> bad "B8 operand outside the priced domain" in
      let natural,fields = match h with
        | Natural_node -> true,["kind",str "natural";"width",i amount]
        | Tuple_node _ -> false,["kind",str "tuple"]
        | Case_node _ -> false,if e3 s.profile then ["kind",str "case"] else ["kind",str "case";"builtin_none",Json.Bool (reference = constants.c_none)] in
      let evidence = obj ((let _loom_ord5_222238_0 = ("position",i position) in
                           let _loom_ord5_222238_1 = ("reference",reference_json reference) in
                           let _loom_ord5_222238_2 = ("contribution",i amount) in
                           [(_loom_ord5_222238_0);(_loom_ord5_222238_1);
                           "phase",str "Quote";"access",str "operand-header";(_loom_ord5_222238_2)]) @ fields) in
      (* probe only *)step "b8-quote-operand" ["site",str site;"visit",i visit;"metadata",evidence];(* end probe only *)
      natural,amount,evidence in
    let lx,x,hx = header 1 left left_tag in
    let ry,y,hy = header 2 right right_tag in
    let natural_domain = lx && ry in
    let zero_mark = if e4 s.profile then Some (lazy (B8.is_zero (digits numbers right))) else None in
    let plan = B8.price ?wrong ?zero_mark op right x y natural_domain in
    let body reference (* probe only *)position (* end probe only *)=
      let value = digits numbers reference in
      (* probe only *)step "b8-backing-reference" (let _loom_ord5_222923_0 = ("visit",i visit) in
                                                   let _loom_ord5_222923_1 = ("position",i position) in
                                                   let _loom_ord5_222923_2 = ("reference",reference_json reference) in
                                                   ["phase",str "Quote";"site",str site;(_loom_ord5_222923_0);
        (_loom_ord5_222923_1);(_loom_ord5_222923_2)]);(* end probe only *)
      value in
    let operand_bodies = operands in
    let operands = if natural_domain then
      let first = body left (* probe only *)1(* end probe only *) in
      let second = body right (* probe only *)2(* end probe only *) in [first;second] else [] in
    let view = Core.view a site operands in
    let before = Core.available a and prefix = (prefix ()) in
    let work = plan.work in
    let requested = ref (Option.map Nat.of_int plan.construction) in
    let nullable = function None -> Json.Null | Some n -> Json.Num n in
    let request () = Json.Arr [Json.Num work;nullable !requested] in
    let fragments = ref [] and holds = ref [] and releases = ref [] in
    let fragment phase fields = fragments := obj (("phase",str phase)::fields):: !fragments in
    let route = match plan.route, wrong with
      | B8.Wrong_kind, Some name -> name
      | B8.Zero_divisor, _ when e4 s.profile -> "divmod.zero"
      | B8.Short, _ when e4 s.profile -> "divmod.short"
      | B8.Funded, _ when e4 s.profile -> "divmod.funded"
      | B8.Zero_shift, _ -> "shl.zero"
      | _ -> B8.name plan.route in
    fragment "Quote" [price_field,plan.formula;"operand_headers",Json.Arr [hx;hy];"requested",request ()];
    let insufficient = Nat.sub_trunc work (fst before) in
    let deficit c = Nat.sub_trunc c (snd before) in
    let pending = match !primitive_frames with [] -> [] | stack -> ["pending_primitives",Json.Arr (List.rev stack)] in
    let make_record phase primitive dw dc paid terminal =
      let after,settled,total,latest,outstanding =
        if not mixed then !commits,Core.settled a,Core.committed a,Core.last a,Core.outstanding a
        else match paid with
        | None -> prefix, before, Core.committed a, Core.last a, zero
        | Some debit -> prefix+1, minus before debit, plus (Core.committed a) debit, debit, zero in
      let debit = match paid with Some q -> q | None -> zero in
      let consumed = match paid with Some q -> [pair q] | None -> [] in
      let row = obj (common @ (let _loom_ord5_224388_0 = ("activation",i env.activation) in
                               let _loom_ord5_224388_1 = ("visit",i visit) in
                               let _loom_ord5_224388_2 = ("committed_prefix_before",i prefix) in
                               let _loom_ord5_224388_3 = ("committed_prefix_after",i after) in
                               [
        "start_context",start_context;"kind",str "private-event";(_loom_ord5_224388_0);
        "definition",str definition;"occurrence",str occurrence;"site",str site;"event",str kind;(_loom_ord5_224388_1);
        "source",source;"phase",str phase;"requested",request ();
        "deficits",Json.Arr [Json.Num dw;nullable dc];"balances_before",pair before;"initial",pair grant;
        "settled",pair settled;"committed_pair",pair total;
        (_loom_ord5_224388_2);(_loom_ord5_224388_3);
        "latest_debit",pair latest;"outstanding",pair outstanding;
        "debit_attempted",Json.Bool (Option.is_some paid);"attempted_debit",(match paid with None -> Json.Null | Some q -> pair q);
        "event_debit",pair debit;"fragments",Json.Arr (List.rev !fragments);
        "holds_reached",Json.Arr (List.rev !holds);"holds_released",Json.Arr (List.rev !releases);
        "holds_consumed",Json.Arr consumed;"held_account",Json.Arr [];"request_prefix",Json.Arr [];"trail_prefix",Json.Arr [];
        "pending_arguments",Json.Arr env.pending_arguments;"terminal",obj terminal;"primitive",primitive])
        @ pending @ (match env.pending_construction with [] -> [] | fields -> ["pending_construction",Json.Arr fields])) in
      row in
    let record phase primitive dw dc paid terminal =
      emit out (make_record phase primitive dw dc paid terminal) in
    let unreached = obj ["route",str "unreached";"position_check",str "unreached";"result_source",str "unreached"] in
    let refuse phase axis dc =
      let stop = obj ["axis",str axis;"definition",str definition;"limiting_scope",str s.scope;
                      "occurrence",str occurrence;"phase",str phase;"site",str site;"visit",i visit] in
      record phase unreached insufficient dc None ["stop",stop];
      raise (Stopped (axis,stop,visit)) in
    let range lo hi = obj ["lower",Json.Num lo;"upper",Json.Num hi] in
    let exact low high =
      if ((* guard Natural b8-singleton *)low (* compare *)=(* with *) high(* end guard *)) then Some low else None in
    let check_work affordable = match plan.construction with
     | None when not affordable && e4 s.profile ->
       let bound n = Widths.Number (Nat.of_int n) in
       let widths = if y = 1 then Widths.Interval (bound (x+4), bound (x+4)) else Widths.Interval (bound (max 5 (x-y+4)), bound plan.bound) in
       let exact_width, exact_deficit, evidence = width_evidence widths (snd before)
         (obj ["C",Json.Num (snd before);"definition",str definition;
               "expression",str "max(0,3+bits(quotient)+bits(remainder)-C)";"occurrence",str occurrence;
               "operands",Json.Arr [reference_json left;reference_json right];"price_row",str route;
               "profile",str s.profile;"site",str site;"visit",i visit]) in
       requested := exact_width;
       fragment "WorkCheck" ["affordable",Json.Bool false;"size_pass",str "unreached";"width_evidence",evidence];
       Core.stop view; refuse "WorkCheck" "work" exact_deficit
     | None when not affordable ->
       let lo,hi = if ((* guard Int b8-unit-divisor-width *)y (* compare *)=(* with *) 1(* end guard *))
         then x+4,x+4 else 5,plan.bound in
       (let _loom_ord5_226627_0 = (Nat.of_int lo) in
        let _loom_ord5_226627_1 = (Nat.of_int hi) in
        let low = (_loom_ord5_226627_0) and high = (_loom_ord5_226627_1) in
       let lower = deficit low and upper = deficit high in
       let classification = if ((* guard Natural b8-upper-zero *)upper (* compare *)=(* with *) Nat.zero(* end guard *)) then "sufficient"
         else if ((* guard Natural b8-lower-zero *)lower (* compare *)=(* with *) Nat.zero(* end guard *)) then "undetermined" else "short" in
       requested := exact low high;
       let dc = exact lower upper in
       let evidence = obj ["classification",str classification;"minimum",Json.Num lower;
         "exact_construction",nullable !requested;"exact_deficit",nullable dc;
         "demand_enclosure",range low high;"deficit_image",range lower upper] in
       fragment "WorkCheck" ["affordable",Json.Bool false;"size_pass",str "unreached";"width_evidence",evidence];
       Core.stop view; refuse "WorkCheck" "work" dc)
     | None -> fragment "WorkCheck" ["affordable",Json.Bool true]
     | Some count ->
       let c = Nat.of_int count in
       let check_pair c_ok =
         let phase = match plan.route with B8.Wrong_kind -> "WorkCheck" | _ -> "PairCheck" in
         fragment phase (match plan.route with B8.Wrong_kind -> ["affordable",Json.Bool affordable]
           | _ -> ["construction_affordable",Json.Bool c_ok;"work_affordable",Json.Bool affordable]);
         if not affordable || not c_ok then begin
           Core.stop view; refuse phase (if affordable then "construction" else "work") (Some (deficit c))
         end in
       if ((* guard Natural b8-pair-construction *)c (* compare *)<=(* with *) snd before(* end guard *)) then check_pair true else check_pair false in
    (if ((* guard Natural b8-work-affordable *)work (* compare *)<=(* with *) fst before(* end guard *)) then check_work true else check_work false);
    let replaced () = match !holds with [first] -> ["replaces",first] | _ -> [] in
    let prepare construction =
      let q = work,construction in
      let reached = !holds in
      prepare_stop definition occurrence visit q (fun cause stop ->
        let saved = !fragments in
        fragment "FullHold" (["pair",pair q;"unreserved",pair (minus before q)] @ replaced ());
        holds := pair q :: reached; releases := [pair q];
        fragment "HostStop" ["after",str "hold";"cause",str cause;"outstanding",pair q];
        fragment "Release" ["pair",pair q];
        let row = make_record "HostStop" unreached Nat.zero (Some Nat.zero) None ["stop",stop] in
        fragments := saved; holds := reached; releases := []; row) in
    (* A sized row has its construction only after the size pass. *)
    let early = match plan.construction with Some c when mixed -> prepare (Nat.of_int c) | _ -> None in
    let hold = Core.hold_work view work in
    let reads = ref [] and ranges = ref [] in
    let digit phase position address sweep =
      let reference = if position=1 then left else right in
      (* probe only *)Core.phase phase;(* end probe only *)
      let bit = if Core.bit view hold position address then 1 else 0 in
      let row = obj (let _loom_ord5_228756_0 = ("digit",i bit) in
                     let _loom_ord5_228756_1 = ("index",i address) in
                     let _loom_ord5_228756_2 = ("position",i position) in
                     let _loom_ord5_228756_3 = ("reference",reference_json reference) in
                     [(_loom_ord5_228756_0);(_loom_ord5_228756_1);(_loom_ord5_228756_2);(_loom_ord5_228756_3);"sweep",str sweep]) in
      if e4 s.profile then Ranges.note ranges sweep position address else reads := row :: !reads;
      (* probe only *)step "b8-digit" ["site",str site;"visit",i visit;"phase",str phase;"read",row];(* end probe only *)
      bit in
    let take_reads () = let rows = List.rev !reads in reads := []; Json.Arr rows in
    let shown_reads () =
      if e4 s.profile then begin
        let shown = Ranges.json ranges (fun position -> if position = 1 then left else right) in
        ranges := []; "digit_ranges",shown
      end else "digit_reads",take_reads () in
    let c,measured_pass = match plan.construction with
      | Some c -> Nat.of_int c,None
      | None ->
        let work_only = pair (work,Nat.zero) in
        holds := [work_only]; fragment "WorkHold" ["pair",work_only;"unreserved",pair (Core.available a)];
        let measured = if e4 s.profile
          then B8.scheduled_division ~a:x ~b:y (digit "SizePass")
          else B8.division ~quotient_width:None ~a:x ~b:y (digit "SizePass") in
        let cost = Nat.of_int (B8.construction measured) in
        requested := Some cost;
        fragment "SizePass" (let _loom_ord5_229591_0 = ("widths",B8.widths measured) in
                             let _loom_ord5_229591_1 = shown_reads () in
                             [(_loom_ord5_229591_0);(_loom_ord5_229591_1);"construction",Json.Num cost]);
        if ((* guard Natural b8-measured-short *)cost (* compare *)>(* with *) snd before(* end guard *)) then begin
          fragment "ConstructionCheck" ["affordable",Json.Bool false;"deficit",Json.Num (deficit cost)];
          let released = pair (Core.outstanding a) in
          Core.stop view; releases := [released]; fragment "Release" ["pair",released];
          refuse "ConstructionCheck" "construction" (Some (deficit cost))
        end;
        cost,Some measured in
    let ready = match plan.construction with None when mixed -> prepare c | _ -> early in
    Core.reserve view hold c;
    take_hold view ready;
    let q = work,c in
    let previous = replaced () in
    holds := pair q :: !holds;
    fragment "FullHold" (["pair",pair q;"unreserved",pair (Core.available a)] @ previous);
    (match if mixed then None else scheduled definition occurrence visit false with
     | None -> ()
     | Some cause ->
       let stop = host_stop definition occurrence visit false cause in
       fragment "HostStop" ["after",str "hold";"cause",str cause;"outstanding",pair q];
       let released = pair (Core.outstanding a) in
       Core.stop view; releases := [released]; fragment "Release" ["pair",released];
       record "HostStop" unreached Nat.zero (Some Nat.zero) None ["stop",stop]; raise (Boundary (cause,stop)));
    (* A decimal admission can exceed the binary formation ceiling.
       Charge both division widths individually, not the tuple or total price.
       The zero-divisor case shares the admitted dividend, forming no large natural. *)
    (if e4 s.profile then match plan.route with
     | B8.Short -> ignore (Bits.grown ~site ~visit (Nat.of_int x))
     | B8.Funded -> let {B8.qwidth=qw;rwidth=rw;_} = Option.get measured_pass in
         ignore (Bits.grown ~site ~visit (Nat.of_int qw));
         ignore (Bits.grown ~site ~visit (Nat.of_int rw))
     | _ -> ());
    let result_source label ref_ = obj ["kind",str label;"reference",reference_json ref_] in
    begin_stage view hold;
    let fresh = fresh_name in
    if natural_domain then fork_tags ();
    let formation ?(edges=if mixed then [|0|] else [||]) ?parts key slots header content extras =
      let hit,result = if mixed then false,fresh () else Index.intern index (key,slots) ~fresh in
      if not hit then Values.add (staged_values ()) (* probe only *)~phase:"Stage" (* end probe only *)result content;
      if mixed then stage_action (match parts with
        | None -> Make (result,edges,2) | Some parts -> Divide (result,parts,2));
      result,(let _loom_ord5_231324_0 = ("slots",Json.Arr (List.map reference_json slots)) in
              let _loom_ord5_231324_1 = ("reference",reference_json result) in
              ["header",header;(_loom_ord5_231324_0);
              (_loom_ord5_231324_1);"construction",Json.Num c]) @ hit_field hit @ extras in
    let tuple ?edges ?parts slots extras = formation ?edges ?parts Tuple_header slots (obj ["kind",str "tuple";"arity",i 2])
      {header=Tuple_node 2; slots; contribution=Some 1;empty=false;payload=None} extras in
    let unread_position = if e4 s.profile then ["position_check",str "unreached"] else [] in
    let result,publication,primitive_fields = match plan.route with
      | B8.Wrong_kind ->
        if mixed then stage_action (Acquire (constants.c_none,0,2));
        let r = constants.c_none in (let _loom_ord5_231820_0 = ((let _loom_ord5_231822_0 = ("construction",i 0) in
                                       let _loom_ord5_231822_1 = ("reference",reference_json r) in
                                       [(_loom_ord5_231822_0);(_loom_ord5_231822_1)])) in
                                     let _loom_ord5_231820_1 = (["position_check",str "unreached";"result_source",result_source "admitted-none" r]) in
                                     r,(_loom_ord5_231820_0),
          (_loom_ord5_231820_1))
      | B8.Zero_divisor ->
        let origin src ref_ = obj ["reference",reference_json ref_;"source",str src] in
        (* The zero of this row is the standing constant, whether or not the
           pool has a zero. It is stored here and is not found by its content. *)
        if mixed && not (Values.holds (private_root ()).store Canonical_zero) then begin
          let zero = Core.of_b8_bits [|false|] in
          insert (staged_numbers numbers) (Core.id zero) Canonical_zero zero;
          Values.add (staged_values ()) (* probe only *)~phase:"Stage" (* end probe only *)Canonical_zero
            {header=Natural_node;slots=[];contribution=Some 1;empty=false;payload=Some zero}
        end;
        let edges = if mixed then [|0; (operand_bodies 2).(0)|] else [||] in
        let r,fields = tuple ~edges [Canonical_zero;left] ["slot_origins",Json.Arr (let _loom_ord5_232157_0 = (origin "descriptor-canonical-zero" Canonical_zero) in
                                                             let _loom_ord5_232157_1 = (origin "obtained-dividend" left) in
                                                             [
          (_loom_ord5_232157_0); (_loom_ord5_232157_1)])] in
        r,fields,unread_position @ ["result_source",result_source "formed-tuple" r]
      | B8.Zero_shift ->
        (* A formed zero, like any number that a run computes. *)
        let zero = Core.of_b8_bits [|false|] in
        let key = Core.id zero and r = fresh () in
        insert (staged_numbers numbers) key r zero;
        Values.add (staged_values ()) (* probe only *)~phase:"Stage" (* end probe only *)r
          {header=Natural_node;slots=[];contribution=Some 1;empty=false;payload=Some zero};
        stage_action (Make (r,[||],2));
        r,[shown_reads ();"binary_digits",str "0";"natural",Json.Num_ref key;"reference",reference_json r;"width",i 1],
          unread_position @ ["result_source",result_source "constructed-shift" r]
      | B8.Order ->
        let ordinal,witness = B8.compare_bits ~a:x ~b:y (digit "Stage") in
        let tag = (let _loom_ord5_232436_0 = ((Option.get s.order_choice)) in
                   let _loom_ord5_232436_1 = ((Nat.of_int ordinal)) in
                   (if mixed then let w = private_root () in s.resolve_tag w.names (* probe only *)w.inverse (* end probe only *)else s.tag_of) (_loom_ord5_232436_0) (_loom_ord5_232436_1)) and empty = constants.c_empty in
        let slots = [empty] in
        let r,fields = (let _loom_ord5_232581_0 = ((header_json (Case_node tag))) in
                        let _loom_ord5_232581_1 = ((let _loom_ord5_232745_0 = ("order_witness",obj (shown_reads ()::witness)) in
           let _loom_ord5_232745_1 = ("payload_source",result_source "admitted-empty-tuple" empty) in
           [(_loom_ord5_232745_0);
           (_loom_ord5_232745_1)])) in
                        formation (Case_header tag.token) slots (_loom_ord5_232581_0)
          {header=Case_node tag; slots; contribution=case_amount s (fun () -> false);empty=false;payload=None}
          (_loom_ord5_232581_1)) in
        r,fields,["result_source",result_source "order-case" r]
      | B8.Short | B8.Funded ->
        let pass = match plan.route with
          | B8.Funded ->
            let measured = Option.get measured_pass in
            let qw,rw = measured.qwidth,measured.rwidth in
            let pass = if e4 s.profile then B8.kept_division measured
              else B8.division ~quotient_width:(Some qw) ~a:x ~b:y (digit "Stage") in
            if (pass.qwidth,pass.rwidth) <> (qw,rw) then failwith "B8 emission differs from its size pass";
            pass
          | _ ->
            let remainder = Array.make x false in
            for j=x-1 downto 0 do remainder.(j) <- digit "Stage" 1 j "remainder-emission"=1 done;
            {B8.qwidth=1;rwidth=x;digits=Some ([|false|],remainder)} in
        if not (Nat.equal c (Nat.of_int (B8.construction pass))) then failwith "B8 inconsistent measured construction";
        let qbits,rbits = Option.get pass.digits in
        let new_children = Hashtbl.create 2 in
        let binary_digits bits = String.init (Array.length bits) (fun k -> if bits.(Array.length bits-1-k) then '1' else '0') in
        let stage_natural role bits =
          if mixed then begin
            let value = Core.of_b8_bits bits in let key = Core.id value in
            let reference = fresh () in
            insert (staged_numbers numbers) key reference value;
            Values.add (staged_values ()) (* probe only *)~phase:"Stage" (* end probe only *)reference
              {header=Natural_node;slots=[];contribution=Some (Core.width value);empty=false;payload=Some value};
            reference,obj ["role",str role;"reference",reference_json reference;"natural",Json.Num_ref key;
              "width",i (Core.width value);"binary_digits",str (binary_digits bits)]
          end else
          let value = Core.of_b8_bits bits in let key = Core.id value in
          let staged = b8_lookup new_children key (* probe only *)~phase:"Stage" ~catalogue:"staged-children"(* end probe only *) in
          let duplicate = Option.is_some staged in
          let hit,r = match staged with Some reference -> false,reference | None ->
            match b8_lookup numbers.by_content key (* probe only *)~phase:"Stage" ~catalogue:"natural-values"(* end probe only *) with
            | Some r -> true,r
            | None ->
              let next = fresh () in
              let r = if B8.is_zero value then Canonical_zero else next in
              Hashtbl.add new_children key r; Hashtbl.add numbers.by_content key r; Hashtbl.add numbers.digits_of r value;
              Values.add values (* probe only *)~phase:"Stage" (* end probe only *)r
                {header=Natural_node;slots=[];contribution=Some (Core.width value);empty=false;payload=Some value};
              false,r in
          let binary = binary_digits bits in
          r,obj (let _loom_ord5_234908_0 = ("reference",reference_json r) in
                 let _loom_ord5_234908_1 = ("width",i (Core.width value)) in
                 ["role",str role;(_loom_ord5_234908_0);"natural",Json.Num_ref key;
                 (_loom_ord5_234908_1);"binary_digits",str binary;"interned",Json.Bool hit;
                 "alias_of_staged_child",Json.Bool duplicate]) in
        let qr,qs = stage_natural "quotient" qbits in let rr,rs = stage_natural "remainder" rbits in
        let r,fields = tuple ?parts:(if mixed then Some [|qr;rr|] else None) [qr;rr] (let _loom_ord5_235284_0 = ("widths",B8.widths pass) in
                                      let _loom_ord5_235284_1 = if e4 s.profile then shown_reads () else "emission_digit_reads",take_reads () in
                                      [(_loom_ord5_235284_0);"natural_stages",Json.Arr [qs;rs];
                                     (_loom_ord5_235284_1)]) in
        r,fields,unread_position @ ["result_source",result_source "formed-tuple" r] in
    let paid = {p_activation=env.activation;p_ordinal=prefix+1;p_definition=definition;p_occurrence=occurrence;
                p_visit=visit; run_token;ticket=(if mixed then None else Some (ref Uncommitted))} in
    let where = paid_json paid in
    fragment "Stage" publication;
    if mixed then begin
      let stopped = paid_stop paid q in
      fragment "Commit" ["paid_event",where;"debit",pair q;"publication",obj publication];
      let primitive = obj (("route",str route)::primitive_fields) in
      let terminal = ["commit",where] @ (match stopped with None -> [] | Some (_,stop) -> ["stop",stop]) in
      publish_paid view hold site paid q stopped
        (make_record "Commit" primitive Nat.zero (Some Nat.zero) (Some q) terminal)
    end else begin
    Core.commit view hold site (fun () -> paid);
    Option.get paid.ticket := Available paid;
    commits := prefix+1;
    fragment "Commit" ["paid_event",where;"debit",pair q;"publication",obj publication];
    if selected_definition=definition && selected_occurrence=occurrence && Nat.equal selected_visit (Nat.of_int visit)
    then sample := Some (q,Core.available a);
    let primitive = obj (("route",str route)::primitive_fields) in
    (match scheduled definition occurrence visit true with
     | Some cause -> let stop = host_stop definition occurrence visit true cause in
       record "Commit" primitive Nat.zero (Some Nat.zero) (Some q) ["commit",where;"stop",stop];
       raise (Boundary (cause,stop))
     | None -> record "Commit" primitive Nat.zero (Some Nat.zero) (Some q) ["commit",where]);
    end;
    {reference=result;witness=Paid paid}
  in
  let run_primitive env occurrence op left right source =
    (let _loom_ord5_220962_0 = (Option.get b8_pool) in
     let _loom_ord5_220962_1 = (Option.get constants) in
     let p = (_loom_ord5_220962_0) and constants = (_loom_ord5_220962_1) in
    let numbers = if mixed then Option.get (current ()).nums else p.numbers in
    let kind = primitive_name op and definition = env.d.name in
    let site = site_id definition occurrence in
    reached_site := site;
    let visit = 1 + Option.value (Hashtbl.find_opt visits site) ~default:0 in
    Hashtbl.replace visits site visit;
    if e3 s.profile then before_quote ~definition ~occurrence ~kind ~visit
      ~activation:(Some env.activation) ~source ~pending_arguments:env.pending_arguments
      ~pending_construction:env.pending_construction;
    (* probe only *)Core.on_probe (fun phase position identity access address ->
      step "b8-backing" (let _loom_ord5_221363_0 = ("visit",i visit) in
                         let _loom_ord5_221363_1 = ("position",i position) in
                         ["phase",str phase;"site",str site;(_loom_ord5_221363_0);(_loom_ord5_221363_1);
                         "identity",str identity;"access",str access;"index",str (string_of_int address)]));(* end probe only *)
    let left_tag = header_of (* probe only *)"Quote" (* end probe only *)left in
    let right_tag = header_of (* probe only *)"Quote" (* end probe only *)right in
    finish_binary env occurrence kind visit left right source numbers constants
      left_tag right_tag ?wrong:(match op with Divmod when e4 s.profile -> Some "divmod.wrong-kind" | _ -> None)
      ~price_field:(match op with Divmod when e4 s.profile -> "e4_price" | _ -> "b8_price") ~op:(Some op) ())
  in
  (* The edition must supply a quote field and admitted none together.
     B11 supplies Add. A2 also supplies Sub. *)
  let arithmetic_wrong_kind_field s adding = match s.profile with
    | "a4-pair" | "a3b-pair" | "a3a-pair" | "a2-pair" -> Some (if adding then "wrong_kind_add_price" else "wrong_kind_sub_price")
    | "b11-pair" -> Some "wrong_kind_add_price"
    | _ -> None in

  (* Metered arithmetic on the run's own account. The quote reads the two
     headers only. At a work refusal nothing is held and no digit is read. On
     work credit the work alone is held while one pass measures the result;
     the construction check is made on that width, and the hold is either
     released or extended to the full pair, under which the digits are written. *)
  let run_arithmetic row operation env occurrence left right source =
    let expression, result_kind, route, price_row = match row with
      | `Add -> "max(0,bits(left+right)-C)", "constructed-sum", "natural-add", operation
      | `Sub -> "max(0,bits(max(left-right,0))-C)", "constructed-difference", "natural-sub", operation
      | `Mul -> "max(0,bits(left*right)-C)", "constructed-product", "mul.natural", "mul.natural"
      | `Bits op ->
        let result, kind = match op with
          | Shl -> "left<<right", "constructed-shift" | Shr -> "left>>right", "constructed-shift"
          | And -> "left&right", "constructed-bits" | Or -> "left|right", "constructed-bits"
          | Xor -> "left^right", "constructed-bits" in
        "max(0,bits(" ^ result ^ ")-C)", kind, Bits.row op, Bits.row op in
    let naturals = Option.get (current ()).nums in
    let definition = env.d.name in
    let site = site_id definition occurrence in
    reached_site := site;
    let visit = 1 + Option.value (Hashtbl.find_opt visits site) ~default:0 in
    Hashtbl.replace visits site visit;
    before_quote ~definition ~occurrence ~kind:operation ~visit ~activation:(Some env.activation) ~source
      ~pending_arguments:env.pending_arguments ~pending_construction:env.pending_construction;
    (* probe only *)Core.on_probe (fun phase position identity access address ->
      step "b13-backing" (let _loom_ord5_237520_0 = ("visit",i visit) in
                          let _loom_ord5_237520_1 = ("position",i position) in
                          ["phase",str phase;"site",str site;(_loom_ord5_237520_0);(_loom_ord5_237520_1);
                          "identity",str identity;"access",str access;"index",str (string_of_int address)]));(* end probe only *)
    let wrong_kind_field = match row with
      | `Add -> arithmetic_wrong_kind_field s true
      | `Sub -> arithmetic_wrong_kind_field s false
      | `Mul | `Bits _ -> Some "e4_price" in
    let tags = match wrong_kind_field with
      | None -> None
      | Some field ->
        let l = header_of (* probe only *)"Quote" (* end probe only *)left in
        let r = header_of (* probe only *)"Quote" (* end probe only *)right in
        Some (field,l,r) in
    match tags with
    | Some (field,l,r) when (match l,r with Natural_node,Natural_node -> false | _ -> true) ->
      let builtin = Option.get constants in
      finish_binary env occurrence operation visit left right source naturals builtin
        l r ?wrong:(match row with `Mul | `Bits _ -> Some (operation ^ ".wrong-kind") | `Add | `Sub -> None)
        ~price_field:field ~op:None ()
    | Some (field,l,r) when row = `Bits Shl && B8.is_zero (digits naturals left) ->
      finish_binary env occurrence operation visit left right source naturals (Option.get constants)
        l r ~price_field:field ~op:(Some (Bitwise Shl)) ()
    | _ ->
    let header position reference =
      (match tags with
       | Some _ -> ()
       | None ->
         match header_of (* probe only *)"Quote" (* end probe only *)reference with
         | Natural_node -> ()
         | Tuple_node _ | Case_node _ -> failwith "Program: a compound operand in a B13 subtraction");
      match contribution_of (* probe only *)"Quote" (* end probe only *)reference with
      | None, _ -> failwith "Program: a natural without its validated width"
      | Some width, _ ->
        width, obj (let _loom_ord5_238178_0 = ("contribution",i width) in
                    let _loom_ord5_238178_1 = ("position",i position) in
                    let _loom_ord5_238178_2 = ("reference",reference_json reference) in
                    let _loom_ord5_238178_3 = ("width",i width) in
                    ["access",str "operand-header";(_loom_ord5_238178_0);"kind",str "natural";"phase",str "Quote";
                    (_loom_ord5_238178_1);(_loom_ord5_238178_2);(_loom_ord5_238178_3)]) in
    let left_width, left_header = header 1 left in
    let right_width, right_header = header 2 right in
    let (available_work, available_construction) as before = Core.available a in
    (* The row's own part: its price, or none on a certified stop; whether the
       headers already give the construction; the widths that the result can
       have; and the size pass, which returns the construction and the emission. *)
    let price_fields, price, from_headers, widths, measure = match row with
      | (`Add | `Sub) as row ->
        let price_name, reservation, possible, scan = match row with
          | `Add -> "natural_add_price", max left_width right_width + 1, Difference.sum_possible, Difference.sum_scan
          | `Sub -> "natural_sub_price", left_width, Difference.possible, Difference.scan in
        let price = Difference.price left_width right_width reservation in
        [price_name,obj ["R",i reservation; "T",Json.Num price.Difference.t; "left_width",i left_width;
                         "m",i price.Difference.m; "p",Json.Num price.Difference.p; "right_width",i right_width;
                         "work",Json.Num price.Difference.work]],
        Some price.Difference.work, false,
        (fun () -> Widths.of_ints (possible left_width right_width)),
        (fun read ->
          let width, _ = scan left_width right_width (read "column") (fun _ _ -> ()) in
          Nat.of_int width, (fun read keep ->
            let emitted, is_zero = scan left_width right_width (read "column") keep in
            if ((* guard Int b13-emission-width *)emitted (* compare *)<>(* with *) width(* end guard *)) then
              failwith "Program: a subtraction's emission differs from its size pass";
            is_zero))
      | (`Mul | `Bits _) as row ->
        let quote, measure = match row with
          | `Mul -> Product.quote left_width right_width, Product.measure left_width right_width
          | `Bits op -> Bits.quote op left_width right_width available_work, Bits.measure op left_width right_width in
        ("e4_price",obj (Bits.fields route left_width right_width quote))
        :: (if quote.Bits.from_headers
            then ["header_size",obj ["basis",str "headers"; "construction",i 1; "size_pass",str "unreached"]] else []),
        Option.map (fun price -> price.Bits.work) quote.Bits.price, quote.Bits.from_headers,
        (fun () -> quote.Bits.widths), measure in
    let left_digits = digits naturals left in
    let right_digits = digits naturals right in
    let view = Core.view a site [left_digits; right_digits] in
    let prefix = (prefix ()) in
    let nullable = function None -> Json.Null | Some n -> Json.Num n in
    let fragments = ref [] in
    let fragment phase fields = fragments := obj (("phase",str phase)::fields) :: !fragments in
    let construction_short c = Nat.sub_trunc c available_construction in
    fragment "Quote"
      (price_fields @ ["operand_headers",Json.Arr [left_header;right_header];
       "requested",Json.Arr [nullable price;Json.Null]]);
    let make_record phase ~requested ~deficits ~reached ~released ~paid ~primitive ~terminal =
      let after,settled,total,latest,outstanding =
        if not mixed then !commits,Core.settled a,Core.committed a,Core.last a,Core.outstanding a
        else match paid with
        | None -> prefix, before, Core.committed a, Core.last a, zero
        | Some debit -> prefix+1, minus before debit, plus (Core.committed a) debit, debit, zero in
      let consumed = match paid with None -> [] | Some q -> [pair q] in
      (obj (common @ (let _loom_ord5_239850_0 = ("activation",i env.activation) in
                               let _loom_ord5_239850_1 = ("committed_prefix_after",i after) in
                               let _loom_ord5_239850_2 = ("committed_prefix_before",i prefix) in
                               let _loom_ord5_239850_3 = ("visit",i visit) in
                               [
        (_loom_ord5_239850_0);"attempted_debit",(match paid with None -> Json.Null | Some q -> pair q);
        "balances_before",pair before;"committed_pair",pair total;
        (_loom_ord5_239850_1);(_loom_ord5_239850_2);
        "debit_attempted",Json.Bool (Option.is_some paid);
        "deficits",Json.Arr [nullable (fst deficits);nullable (snd deficits)];
        "definition",str definition;"event",str operation;
        "event_debit",pair (Option.value paid ~default:zero);"fragments",Json.Arr (List.rev !fragments);
        "held_account",Json.Arr [];"holds_consumed",Json.Arr consumed;"holds_reached",Json.Arr reached;
        "holds_released",Json.Arr released;"initial",pair grant;"kind",str "private-event";
        "latest_debit",pair latest;"occurrence",str occurrence;"outstanding",pair outstanding;
        "pending_arguments",Json.Arr env.pending_arguments;"phase",str phase;"primitive",primitive;
        "request_prefix",Json.Arr [];"requested",Json.Arr [nullable price;nullable requested];
        "settled",pair settled;"site",str site;"source",source;"start_context",start_context;
        "terminal",obj terminal;"trail_prefix",Json.Arr [];(_loom_ord5_239850_3) ])
        @ (match !primitive_frames with [] -> [] | stack -> ["pending_primitives",Json.Arr (List.rev stack)])
        @ (match env.pending_construction with [] -> []
           | fields -> ["pending_construction", Json.Arr fields])
        @ (match !loop_frames with [] -> [] | stack -> ["pending_loops",Json.Arr (List.rev stack)]))) in
    let record phase ~requested ~deficits ~reached ~released ~paid ~primitive ~terminal =
      emit out (make_record phase ~requested ~deficits ~reached ~released ~paid ~primitive ~terminal) in
    (* Called once the account is terminal: no hold is outstanding. *)
    let refuse phase axis ~requested ~deficits ~reached ~released =
      let stop = obj ["axis",str axis;"definition",str definition;"limiting_scope",str s.scope;
                      "occurrence",str occurrence;"phase",str phase;"site",str site;"visit",i visit] in
      record phase ~requested ~deficits ~reached ~released ~paid:None
        ~primitive:(obj ["position_check",str "unreached";"result_source",str "unreached";"route",str "unreached"])
        ~terminal:["stop",stop];
      raise (Stopped (axis,stop,visit)) in
    let cut_for_work work_short certificate =
      let symbolic limit available expression =
        obj [limit,Json.Num available;"definition",str definition;"expression",str expression;
             "occurrence",str occurrence;"operands",Json.Arr [reference_json left;reference_json right];
             "price_row",str price_row;"profile",str s.profile;"site",str site;"visit",i visit] in
      let exact_width, exact_deficit, evidence =
        let possible = widths () in
        let short = symbolic "C" available_construction expression in
        width_evidence possible available_construction short in
      fragment "WorkCheck" (["affordable",Json.Bool false;"size_pass",str "unreached";"width_evidence",evidence]
        @ (if certificate then
             ["work_certificate",obj ["available",Json.Num available_work;"power",i (right_width - 1);
                "row",str price_row;"width",i right_width;
                "symbolic_deficit",symbolic "W" available_work "a+b+R+T+gamma-W"]] else []));
      Core.stop view;
      refuse "WorkCheck" "work" ~requested:exact_width ~deficits:(work_short,exact_deficit) ~reached:[] ~released:[] in
    let work = match price with
      | None -> cut_for_work None true
      | Some work ->
        if ((* guard Natural b13-work-short *)work (* compare *)>(* with *) available_work(* end guard *))
        then cut_for_work (Some (Nat.sub_trunc work available_work)) false else work in
    fragment "WorkCheck" ["affordable",Json.Bool true];
    let hold = Core.hold_work view work in
    let work_only = pair (work,Nat.zero) in
    fragment "WorkHold" ["pair",work_only;"unreserved",pair (Core.available a)];
    let reads = ref [] and ranges = ref [] in
    let digit sweep position index =
      let bit = if Core.bit view hold position index then 1 else 0 in
      let reference = if ((* guard Int b13-digit-operand *)position (* compare *)=(* with *) 1(* end guard *)) then left else right in
      if e4 s.profile then Ranges.note ranges sweep position index
      else reads := obj ["digit",i bit;"index",i index;"position",i position;"reference",reference_json reference] :: !reads;
      bit in
    let shown_ranges () =
      let shown = Ranges.json ranges (fun position -> if position = 1 then left else right) in
      ranges := []; "digit_ranges",shown in
    (* probe only *)Core.phase "SizePass";(* end probe only *)
    let construction, emit_digits = measure digit in
    if not from_headers then
      fragment "SizePass" ["construction",Json.Num construction;
        if e4 s.profile then shown_ranges () else "digit_reads",Json.Arr (List.rev !reads)];
    if ((* guard Natural b13-construction-short *)construction (* compare *)>(* with *) available_construction(* end guard *)) then begin
      let short = construction_short construction in
      fragment "ConstructionCheck" ["affordable",Json.Bool false;"deficit",Json.Num short];
      let released = pair (Core.outstanding a) in
      Core.stop view;
      fragment "Release" ["pair",released];
      refuse "ConstructionCheck" "construction" ~requested:(Some construction) ~deficits:(Some Nat.zero,Some short)
        ~reached:[work_only] ~released:[released]
    end;
    let q=work,construction in
    (* Only the two old operations name their route before Commit. *)
    let row_at_hold = match row with `Add | `Sub -> Some route | `Mul | `Bits _ -> None in
    let ready = prepare_stop definition occurrence visit q (fun cause stop ->
      let saved = !fragments in
      fragment "FullHold" ["pair",pair q;"replaces",work_only;"unreserved",pair (minus before q)];
      fragment "HostStop" ["after",str "hold";"cause",str cause;"outstanding",pair q];
      fragment "Release" ["pair",pair q];
      let row = make_record "HostStop" ~requested:(Some construction) ~deficits:(Some Nat.zero,Some Nat.zero)
        ~reached:[work_only;pair q] ~released:[pair q] ~paid:None
        ~primitive:(obj ["route",str (match row_at_hold with Some route -> route | None -> "unreached");
          "position_check",str "unreached";"result_source",str "unreached"])
        ~terminal:["stop",stop] in
      fragments := saved; row) in
    Core.reserve view hold construction;
    take_hold view ready;
    let q = work, construction in
    fragment "FullHold" ["pair",pair q;"replaces",work_only;"unreserved",pair (Core.available a)];
    (* E4-e: an allowance refusal or a planned hold stop has priority.
       Check the actual result width, before any Stage allocation or publication.
       E3 keeps its established unbounded-by-this-policy behavior. *)
    let width = if e4 s.profile then Bits.grown ~site ~visit construction else Bits.small construction in
    begin_stage view hold;
    (* probe only *)Core.phase "Stage";(* end probe only *)
    let cells = Array.make width false in
    let is_zero = emit_digits digit (fun index digit ->
      if ((* guard Int b13-emitted-extent *)index (* compare *)<(* with *) width(* end guard *)) then cells.(index) <- digit <> 0) in
    if is_zero then cells.(0) <- false;
    let value = Core.of_b8_bits cells in
    if ((* guard Int b13-result-width *)Core.width value (* compare *)<>(* with *) width(* end guard *)) then
      failwith "Program: a subtraction's result differs from its measured width";
    let key = Core.id value in
    let found = if mixed then None else Hashtbl.find_opt naturals.by_content key in
    (* probe only *)if not mixed then step "b13-natural-lookup" ["key",str key;"found",optional reference_json found];(* end probe only *)
    let reference = match found with
      | Some reference -> reference
      | None ->
          let reference = if mixed then fresh_name () else begin
            incr formed;
            if Option.is_some b8_pool && B8.is_zero value then Canonical_zero else Formed !formed
          end in
        insert (staged_numbers naturals) key reference value;
        Values.add (staged_values ()) (* probe only *)~phase:"Stage" (* end probe only *)reference
          { header = Natural_node; slots = []; contribution = Some width; empty = false; payload = Some value };
        reference in
    if mixed then stage_action (Make (reference,[||],2));
    let access position reference =
      obj ["access",str "natural-payload";"phase",str "Stage";"position",i position;"reference",reference_json reference] in
    let publication = (let _loom_ord5_247553_0 = if e4 s.profile then shown_ranges ()
                         else "accesses",Json.Arr [access 1 left;access 2 right] in
                       let _loom_ord5_247553_1 = ("binary_digits",str (String.init width (fun k -> if cells.(width - 1 - k) then '1' else '0'))) in
                       let _loom_ord5_247553_2 = ("reference",reference_json reference) in
                       let _loom_ord5_247553_3 = ("width",i width) in
                       [(_loom_ord5_247553_0);
      (_loom_ord5_247553_1);
      "natural",Json.Num_ref key;(_loom_ord5_247553_2);
      (_loom_ord5_247553_3)]) @ hit_field (Option.is_some found) in
    fragment "Stage" publication;
    let paid = { p_activation = env.activation; p_ordinal = prefix + 1; p_definition = definition;
                 p_occurrence = occurrence; p_visit = visit; run_token; ticket=(if mixed then None else Some (ref Uncommitted)) } in
    let where = paid_json paid in
    if mixed then begin
      let stopped = paid_stop paid q in
      fragment "Commit" ["debit",pair q;"paid_event",where;"publication",obj publication];
      let row = make_record "Commit" ~requested:(Some construction) ~deficits:(Some Nat.zero,Some Nat.zero)
        ~reached:[work_only;pair q] ~released:[] ~paid:(Some q)
        ~primitive:(obj ["position_check",str "unreached";
          "result_source",obj ["kind",str result_kind;"reference",reference_json reference];
          "route",str route])
        ~terminal:(["commit",where] @ (match stopped with None -> [] | Some (_,stop) -> ["stop",stop])) in
      publish_paid view hold site paid q stopped row
    end else begin
    Core.commit view hold site (fun () -> paid);
    Option.get paid.ticket := Available paid;

    commits := prefix + 1;
    fragment "Commit" ["debit",pair q;"paid_event",where;"publication",obj publication];
    if ((* guard Text b13-sample-definition *)definition (* compare *)=(* with *) selected_definition(* end guard *)) &&
       ((* guard Text b13-sample-occurrence *)occurrence (* compare *)=(* with *) selected_occurrence(* end guard *)) &&
       ((* guard Natural b13-sample-visit *)Nat.of_int visit (* compare *)=(* with *) selected_visit(* end guard *)) then
      sample := Some (q, Core.available a);
    let stopped = if e3 s.profile then
      Option.map (fun cause -> cause, host_stop definition occurrence visit true cause)
        (scheduled definition occurrence visit true)
      else None in
    record "Commit" ~requested:(Some construction) ~deficits:(Some Nat.zero,Some Nat.zero) ~reached:[work_only;pair q]
      ~released:[] ~paid:(Some q)
      ~primitive:(obj ["position_check",str "unreached";
        "result_source",obj ["kind",str result_kind;"reference",reference_json reference];
        "route",str route])
      ~terminal:(["commit",where] @ (match stopped with None -> [] | Some (_,stop) -> ["stop",stop]));
    Option.iter (fun (cause,stop) -> raise (Boundary (cause,stop))) stopped;
    end;
    { reference; witness = Paid paid }
  in
  (* A reached turn under reading A. b13-pair gives it no price, so there is no
     quote, fragment or debit: the line keeps what the run established before
     it, and beside that what T1 to T4 give for every completion. *)
  let unpriced_turn env occurrence bound seed =
    let definition = env.d.name in
    let turn_occurrence = occurrence ^ ".turn" in
    let site = site_id definition turn_occurrence in
    let visit = 1 + Option.value (Hashtbl.find_opt visits site) ~default:0 in
    Hashtbl.replace visits site visit;
    let index = Nat.zero in
    let (work, construction) as balance = Core.available a in
    let construction_minimum = Nat.bits index in
    let no_work = ((* guard Natural b13-turn-work *)work (* compare *)=(* with *) Nat.zero(* end guard *)) in
    let construction_is_short, sufficiency =
      if ((* guard Natural b13-turn-construction *)construction (* compare *)<(* with *) construction_minimum(* end guard *)) then true, "short"
      else false, "undetermined" in
    let all_refuse = no_work || construction_is_short in
    let axes = if no_work then ["work"] else ["work"; "construction"] in
    let axes_json = Json.Arr (List.map str axes) in
    let single axis_field = match axes with [axis] -> axis_field axis | _ -> [] in
    let conditional = ["outcome", str "allowance-stop"; "possible_primary_axes", axes_json; "status", str "conditional"]
                      @ single (fun axis -> ["stop", obj ["axis", str axis]]) in
    let answer = ["answer", obj (["kind", str "unknown"; "possible_primary_axes", axes_json]
                                 @ single (fun axis -> ["axis", str axis])); "status", str "conditional"] in
    (* What the least completion adds, what may be purchased, and the
       reader's line. Where it returns or meets the host stop, a higher first
       price still cuts at this turn, so no one end holds under every
       completion. The pages give no conditional answer for that: the line
       keeps the boundary and names no answer. *)
    let continuation, purchase, reader =
      if all_refuse then [], conditional, answer
      else begin
        let first_turn d o left =
          if d <> definition || o <> turn_occurrence || left <> balance then
            failwith "Program: the least completion and the run differ before the first turn" in
        match Completion.least s grant ~first_turn with
        | Completion.Allowance (axis, d, o, v) ->
          ["continuation", obj [
            "minimum_completion", obj ["end", str "allowance-stop";
              "stop", obj ["axis", str axis; "definition", str d; "occurrence", str o; "visit", i v]];
            "possible_ends", Json.Arr [str "allowance-stop"];
            "turn_price", obj ["construction", str "bits(index)"; "work", Json.Num Nat.one]]], conditional, answer
        | Completion.Host _ | Completion.Value _ ->
          let status = "status", str "conditional answer undecided" in
          ["continuation", obj [status]], [status], ["answer", Json.Null; status]
        | Completion.Capped ->
          let capped = ["event_bound", i Completion.event_bound; "status", str "CAPPED"] in
          ["continuation", obj capped], capped, ("answer", Json.Null) :: capped
      end in
    let refusal =
      if not all_refuse then []
      else ["under_completion", obj (["debit", pair zero; "remaining", pair balance]
              @ (if no_work then ["phases", Json.Arr [str "Quote"; str "WorkCheck"]] else []))] in
    let exact = if observer = "ordinary" then [] else match !sample with
      | Some (debit, available) -> ["available", pair available; "selected_debit", pair debit]
      | None when all_refuse -> ["available", pair balance; "selected_debit", pair zero]
      | None -> [] in
    Core.stop (Core.view a site []);
    emit out (obj (common @ (let _loom_ord5_252962_0 = ("activation", i env.activation) in
                             let _loom_ord5_252962_1 = ("committed_pair", pair (Core.committed a)) in
                             let _loom_ord5_252962_2 = ("earlier_prefix", Json.Arr (List.map paid_json (Core.records a))) in
                             let _loom_ord5_252962_3 = ("earlier_selection", (match !sample with
        | Some (debit, available) -> Json.Arr [pair debit; pair available] | None -> Json.Null)) in
                             let _loom_ord5_252962_4 = ("latest_debit", pair (Core.last a)) in
                             let _loom_ord5_252962_5 = ("outstanding", pair (Core.outstanding a)) in
                             let _loom_ord5_252962_6 = ("visit", i visit) in
                             [
      (_loom_ord5_252962_0); "available", pair balance; "bound", bound;
      (_loom_ord5_252962_1);
      "conditional", obj ([
        "construction_deficit_minimum", Json.Num (Nat.sub_trunc construction_minimum construction);
        "construction_short_under_every_completion", Json.Bool construction_is_short;
        "construction_sufficiency", str sufficiency;
        "end_under_completion", str (if all_refuse then "all-completions-refuse" else "payment-or-refusal");
        "possible_primary_axes", axes_json;
        "premises", obj ["T1", str "quote at the obtained index before its body";
                         "T2", obj ["work_minimum", Json.Num Nat.one];
                         "T3", obj ["construction_minimum", Json.Num construction_minimum];
                         "T4", str "zero bound reaches no turn"; "finite_price_fixed_before_run", Json.Bool true];
        "work_deficit_minimum", Json.Num (Nat.sub_trunc Nat.one work) ] @ refusal @ continuation);
      "conditional_purchase", obj (purchase @ exact);
      "definition", str definition;
      (_loom_ord5_252962_2);
      (_loom_ord5_252962_3);
      "event", str "turn"; "held_account", Json.Arr []; "index", Json.Num index; "kind", str "unpriced-boundary";
      (_loom_ord5_252962_4); "occurrence", str turn_occurrence; (_loom_ord5_252962_5);
      "seed", seed; "site", str site; "start_context", start_context; (_loom_ord5_252962_6) ])));
    raise (Unpriced_turn reader)
  in
  (* B11. Metadata belongs to Quote. The index is the only backing
     operand of the view, so backing slot 1 denotes source position 2. *)
  let access_header position reference =
    let tag = header_of (* probe only *)"Quote" (* end probe only *)reference in
    let amount = match tag with
      | Natural_node ->
        let width, _ = contribution_of (* probe only *)"Quote" (* end probe only *)reference in
        Option.get width
      | Tuple_node _ | Case_node _ -> 1 in
    let description = match tag with
      | Natural_node -> ["kind",str "natural";"width",i amount]
      | Tuple_node _ -> ["kind",str "tuple"]
      | Case_node _ -> if e3 s.profile then ["kind",str "case"] else ["kind",str "case";"builtin_none",Json.Bool true] in
    let header = ["phase",str "Quote";"access",str "operand-header";
                  "position",i position;"reference",reference_json reference;
                  "contribution",i amount] in
    tag, amount, header @ description
  in
  let run_access env occurrence kind source first second =
    (if e3 s.profile then
       let definition = env.d.name in
       let site = site_id definition occurrence in
       reached_site := site;
       let visit = 1 + Option.value (Hashtbl.find_opt visits site) ~default:0 in
       before_quote ~definition ~occurrence ~kind ~visit ~activation:(Some env.activation) ~source
         ~pending_arguments:env.pending_arguments ~pending_construction:env.pending_construction);
    let none = (Option.get constants).c_none in
    let numbers = Option.get (current ()).nums in
    let tag, amount, header = access_header 1 first in
    let perform inputs q pair_check headers stage =
      let paid, reference =
        event_with_check ~inputs ~definition:env.d.name ~occurrence ~kind
          ~activation:(Some env.activation) ~source ~pending_arguments:env.pending_arguments
          ~pending_construction:env.pending_construction ~q
          ~quote:["operand_headers",Json.Arr headers] ~pair_check ~stage in
      { reference; witness = Paid paid } in
    let publish checks route origin accesses reference extras =
      let provenance = obj ["kind",str origin;"reference",reference_json reference] in
      checks, ["reference",reference_json reference;"route",str route;
               "result_source",provenance;"accesses",Json.Arr accesses] @ extras, reference in
    let wrong _ _ _ = (if mixed then stage_action (Acquire (none,0,if Option.is_some second then 2 else 1))); publish [] "wrong-kind" "admitted-none" [] none [] in
    match second with
    | None ->
      (match tag with
       | Natural_node | Case_node _ ->
         perform [] (Nat.add (Nat.of_int amount) Nat.one, Nat.zero) false [obj header] wrong
       | Tuple_node arity ->
         let size = Nat.bits (Nat.of_int arity) in
         let q = Nat.add Nat.one size, size in
         let measured = obj (("arity",i arity) :: header) in
         perform [] q true [measured] (fun _ _ _ ->
           (* Before E3 a hit still consumes both components of the full price. *)
           let value = Core.value (string_of_int arity) in
           let key = Core.id value in
           let hit, reference = match if mixed then None else Hashtbl.find_opt numbers.by_content key with
             | Some r -> true, r
             | None ->
               let r = fresh_name () in
               insert (staged_numbers numbers) key r value;
               Values.add (staged_values ()) (* probe only *)~phase:"Stage" (* end probe only *)r
                 {header=Natural_node; slots=[]; contribution=Some (Core.width value);
                  empty=false; payload=Some value};
               false, r in
           if mixed then stage_action (Make (reference,[||],1));
           publish [] "tuple" "arity" [] reference
             (hit_field hit @ ["arity",i arity;"width",Json.Num size])))
    | Some index_reference ->
      let other, width, other_header = access_header 2 index_reference in
      let work = Nat.add (Nat.add (Nat.of_int amount) (Nat.of_int width)) Nat.one in
      let headers = [obj header;obj other_header] in
      match tag, other with
      | Tuple_node _, Natural_node ->
        let operand = digits numbers index_reference in
        perform [operand] (work,Nat.zero) false headers (fun view hold _ ->
          let arity = match header_of (* probe only *)"PositionCheck" (* end probe only *)first with
            | Tuple_node j -> j | _ -> assert false in
          let index, reads =
            if arity = 0 || Nat.compare (Nat.of_int width) (Nat.bits (Nat.of_int arity)) > 0
            then None, []
            else begin
              (* The width bound above makes every prefix fit an OCaml int. *)
              (* probe only *)Core.on_probe (fun phase _ identity access address ->
                step "b11-backing" ["phase",str phase;"position",i 2;"identity",str identity;
                  "access",str access;"index",str (string_of_int address)]);
              Core.phase "PositionCheck";(* end probe only *)
              let n = ref 0 in
              for bit = width - 1 downto 0 do
                let digit = Core.bit view hold 1 bit in
                n := (!n lsl 1) lor (if digit then 1 else 0)
              done;
              let read = obj ["phase",str "PositionCheck";"access",str "index-value";
                "position",i 2;"reference",reference_json index_reference;"value",i !n] in
              Some !n, [read]
            end in
          let inside = match index with Some n -> n < arity | None -> false in
          let checked = obj ["phase",str "PositionCheck";"arity",i arity;
            "tuple",reference_json first;"index",reference_json index_reference;
            "in_range",Json.Bool inside;"accesses",Json.Arr reads] in
          if not inside then (if mixed then stage_action (Acquire (none,0,2)); publish [checked] "out-of-range" "admitted-none" [] none [])
          else
            let n = Option.get index in
            let result = slot_of (* probe only *)"Stage" (* end probe only *)first (n+1) in
            if mixed then begin
              let owners = (current ()).owners in
              let container = position 1 owners.top in
              let id = if container.body_id=0 then 0 else
                (Bodies.find container.body_id owners.bodies).children.(n) in
              stage_action (Acquire (result,id,2))
            end;
            let read = obj ["phase",str "Stage";"access",str "field-slot";"position",i 1;
              "reference",reference_json first;"index",i n;"obtained_reference",reference_json result] in
            publish [checked] "in-range" "field-slot" [read] result [])
      | _ -> perform [] (work,Nat.zero) false headers wrong
  in
  let rec eval env occurrence (k : obtained -> unit) : unit =
    match site_node env.d occurrence with
    | (Get _ | Length _) as operation ->
      let kind = kind_of operation in
      let first, second = match operation with
        | Get (l,r) -> l, Some r | Length t -> t, None | _ -> assert false in
      let obtain position child completed consume =
        let frame = obj ["activation",i env.activation;"definition",str env.d.name;
          "occurrence",str occurrence;"site",str (site_id env.d.name occurrence);
          "event",str kind;"position",i position;"child",str child;
          "completed",Json.Arr completed] in
        let previous = !primitive_frames in
        primitive_frames := frame :: previous;
        eval env child (fun value -> primitive_frames := previous; consume value) in
      obtain 1 first [] (fun left ->
        let origin = completed_operand env.d.name 1 (first,left) in
        let finish origins right =
          let source = obj ["operands",Json.Arr origins] in
          k (run_access env occurrence kind source left.reference right) in
        match second with
        | None -> finish [origin] None
        | Some child ->
          obtain 2 child [origin] (fun right ->
            let other = completed_operand env.d.name 2 (child,right) in
            finish [origin;other] (Some right.reference)))

    | Primitive (op, (first,second)) ->
      let obtain position child completed consume =
        let frame = obj (let _loom_ord5_254862_0 = ("activation",i env.activation) in
                         let _loom_ord5_254862_1 = ("site",str (site_id env.d.name occurrence)) in
                         let _loom_ord5_254862_2 = ("position",i position) in
                         [(_loom_ord5_254862_0);"definition",str env.d.name;"occurrence",str occurrence;
          (_loom_ord5_254862_1);"event",str (primitive_name op);
          (_loom_ord5_254862_2);"child",str child;"completed",Json.Arr completed]) in
        let previous = !primitive_frames in
        primitive_frames := frame :: previous;
        eval env child (fun value -> primitive_frames := previous; consume value) in
      obtain 1 first [] (fun left ->
        let left_origin = completed_operand env.d.name 1 (first,left) in
        obtain 2 second [left_origin] (fun right ->
          let right_origin = completed_operand env.d.name 2 (second,right) in
          let source = obj ["operands",Json.Arr [left_origin;right_origin]] in
          k (match op with
             | Bitwise op -> run_arithmetic (`Bits op) (bitwise_name op) env occurrence left.reference right.reference source
             | Mul -> run_arithmetic `Mul "mul" env occurrence left.reference right.reference source
             | Divmod | Compare -> run_primitive env occurrence op left.reference right.reference source)))
    | (Sum (first, second) | Subtract (first, second)) as arithmetic ->
      let row = match arithmetic with Sum _ -> `Add | _ -> `Sub in
      let operation = kind_of arithmetic in
      let obtain position child completed consume =
        let frame = obj (let _loom_ord5_255812_0 = ("activation",i env.activation) in
                         let _loom_ord5_255812_1 = ("site",str (site_id env.d.name occurrence)) in
                         let _loom_ord5_255812_2 = ("position",i position) in
                         [(_loom_ord5_255812_0);"definition",str env.d.name;"occurrence",str occurrence;
          (_loom_ord5_255812_1);"event",str operation;
          (_loom_ord5_255812_2);"child",str child;"completed",Json.Arr completed]) in
        let previous = !primitive_frames in
        primitive_frames := frame :: previous;
        eval env child (fun value -> primitive_frames := previous; consume value) in
      obtain 1 first [] (fun left ->
        let left_origin = completed_operand env.d.name 1 (first,left) in
        obtain 2 second [left_origin] (fun right ->
          let right_origin = completed_operand env.d.name 2 (second,right) in
          let source = obj ["operands",Json.Arr [left_origin;right_origin]] in
          k (run_arithmetic row operation env occurrence left.reference right.reference source)))
    | For (bound, seed, body) ->
      (* Entry and the bound decision have no event and no price. The bound is
         obtained first, then the seed, each once. *)
      let site = site_id env.d.name occurrence in
      let visit = 1 + Option.value (Hashtbl.find_opt loop_visits site) ~default:0 in
      Hashtbl.replace loop_visits site visit;
      let identity = (let _loom_ord5_257004_0 = ("activation",i env.activation) in
                      let _loom_ord5_257004_1 = ("loop_visit",i visit) in
                      [(_loom_ord5_257004_0);"body_site",str body;"bound_site",str bound;
        "definition",str env.d.name;(_loom_ord5_257004_1);"occurrence",str occurrence;"seed_site",str seed;
        "site",str site]) in
      let origin o = obj (let _loom_ord5_257240_0 = ("origin",paid_json (paid_of o)) in
                          let _loom_ord5_257240_1 = ("reference",reference_json o.reference) in
                          [(_loom_ord5_257240_0);(_loom_ord5_257240_1)]) in
      structure_line "loop-enter" (ledger () @ identity);
      let previous = !loop_frames in
      loop_frames := obj (("premise",str "bound") :: identity) :: previous;
      eval env bound (fun obtained_bound ->
        let bound_json = origin obtained_bound in
        loop_frames := obj (("premise",str "seed") :: ("bound",bound_json) :: identity) :: previous;
        eval env seed (fun obtained_seed ->
          loop_frames := previous;
          let seed_json = origin obtained_seed in
          let width = match fst (contribution_of (* probe only *)"LoopBound" (* end probe only *)obtained_bound.reference) with
            | Some width -> width | None -> failwith "Program: a loop bound without its validated width" in
          (* A canonical natural of two or more digits is positive by its width
             alone. At one digit the digit decides, and only then is it read. *)
          let low_digit =
            if ((* guard Int b13-bound-width *)width (* compare *)>(* with *) 1(* end guard *)) then None
            else
              let content = payload_of (* probe only *)"LoopBound" (* end probe only *)obtained_bound.reference in
              Some (if ((* guard Text b13-bound-zero *)content (* compare *)=(* with *) "nat:0"(* end guard *)) then 0 else 1) in
          let positive = low_digit <> Some 0 in
          structure_line "loop-bound-decision"
            (let _loom_ord5_258708_0 = (ledger ()) in
             let _loom_ord5_258708_1 = (identity @ (let _loom_ord5_258732_0 = ("bound_width",i width) in
                                     let _loom_ord5_258732_1 = ("one_bit_bound_digit",(match low_digit with None -> Json.Null | Some digit -> i digit)) in
                                     ["bound",bound_json;"bound_kind",str "natural";(_loom_ord5_258732_0);
              (_loom_ord5_258732_1);
              "positive",Json.Bool positive;"seed",seed_json])) in
             ((_loom_ord5_258708_0) @ (_loom_ord5_258708_1)));
          if positive then unpriced_turn env occurrence bound_json seed_json
          else k obtained_seed))
    | Local binder ->
      (match List.assoc binder env.bindings with
       | Parameter (reference, ordinal) ->
         read ~owner:binder env occurrence "local"
           (obj (let _loom_ord5_259245_0 = ("binder", str (spelling binder)) in
                 let _loom_ord5_259245_1 = ("bound_by_commit", i ordinal) in
                 let _loom_ord5_259245_2 = ("reference", reference_json reference) in
                 [(_loom_ord5_259245_0); (_loom_ord5_259245_1); (_loom_ord5_259245_2)]))
           reference k
       | Let_bound (reference, witness, let_site, activation, prefix) ->
         let origin =
           match witness with
           | Paid p -> "initializer_paid_event", paid_json p
           | Structural (origin, _) -> "initializer_origin", origin
         in
         read ~owner:binder env occurrence "local"
           (obj (let _loom_ord5_259686_0 = ((let _loom_ord5_259687_0 = ("activation", i activation) in
                  let _loom_ord5_259687_1 = ("binder", str (spelling binder)) in
                  let _loom_ord5_259687_2 = ("let_site", site_json env.d.name let_site) in
                  let _loom_ord5_259687_3 = ("reference", reference_json reference) in
                  [ (_loom_ord5_259687_0); (_loom_ord5_259687_1); origin;
                   (_loom_ord5_259687_2); (_loom_ord5_259687_3) ])) in
                 let _loom_ord5_259686_1 = ((if s.admission_mode then ["bound_at_prefix", i prefix] else [])) in
                 ((_loom_ord5_259686_0)
                 @ (_loom_ord5_259686_1))))
           reference k
       | Selected (reference, evidence) -> read ~owner:binder env occurrence "local" evidence reference k)
    | Literal r ->
      let reference = reference_of r in
      read env occurrence "literal" (obj ["literal", str r; "reference", reference_json reference]) reference k
    | Let (initializer_, body) ->
      eval env initializer_ (fun o ->
        let prefix = (prefix ()) in
         let label=Let_of (env.d.name,occurrence) in
         let bound=Let_bound (o.reference,o.witness,occurrence,env.activation,prefix) in
         let inner={env with bindings=(label,bound)::env.bindings} in
         let move = if mixed then begin
           let u=position 0 (current ()).owners.top in
           if u.held_name<>o.reference || u.binding<>None then invalid_arg "let source";
           let target=Some (env.activation,label) in (fun () -> u.binding <- target)
         end else (fun () -> ()) in
        if s.admission_mode then
          structure_line "let-extension"
            (let _loom_ord5_260424_0 = (ledger ()) in
             let _loom_ord5_260424_1 = ((let _loom_ord5_260450_0 = ("activation", i env.activation) in
                let _loom_ord5_260450_1 = ("binder", str (site_id env.d.name occurrence)) in
                let _loom_ord5_260450_2 = ("bound_at_prefix", i prefix) in
                let _loom_ord5_260450_3 = ((match o.witness with
                  | Paid p -> "initializer_paid_event", paid_json p
                  | Structural (origin, _) -> "initializer_origin", origin)) in
                let _loom_ord5_260450_4 = ("let_site", site_json env.d.name occurrence) in
                let _loom_ord5_260450_5 = ("reference", reference_json o.reference) in
                let _loom_ord5_260450_6 = ("site", str (site_id env.d.name occurrence)) in
                [ (_loom_ord5_260450_0); (_loom_ord5_260450_1);
                 (_loom_ord5_260450_2); "definition", str env.d.name;
                 (_loom_ord5_260450_3);
                 (_loom_ord5_260450_4); "occurrence", str occurrence;
                 (_loom_ord5_260450_5); (_loom_ord5_260450_6) ])) in
             ((_loom_ord5_260424_0)
             @ (_loom_ord5_260424_1)));
         move ();
         eval inner body (fun result -> leave_scope 1; k result))
    | Call ({ label = target; _ } as callee, arguments) ->
        let suppliers = if e3 s.profile then Some (Array.make (List.length arguments) None) else None in
       arguments_in_order suppliers env arguments 1 []
        (fun position completed child ->
           obj (let _loom_ord5_261340_0 = ("activation", i env.activation) in
                let _loom_ord5_261340_1 = ("completed", Json.Arr (List.mapi (fun n (_, o) -> completed_argument ~quoted:false (n + 1) o) completed)) in
                let _loom_ord5_261340_2 = ("position", i position) in
                let _loom_ord5_261340_3 = ("site", str (site_id env.d.name occurrence)) in
                [ (_loom_ord5_261340_0); "child", str child;
                 (_loom_ord5_261340_1);
                 "definition", str env.d.name; "occurrence", str occurrence; (_loom_ord5_261340_2);
                 (_loom_ord5_261340_3); "target", str target ]))
        (fun completed ->
           if s.guard_mode then
             let callee, checks = Hashtbl.find call_plans (env.d.name, occurrence) in
             (* B15 probe *) if Probe_switch.enabled then step "b15-plan-read"
               (let _loom_ord5_261928_0 = ("activation", i env.activation) in
                let _loom_ord5_261928_1 = ("check_count", i (List.length checks)) in
                ["definition", str env.d.name; "occurrence", str occurrence; "target", str callee.name;
                (_loom_ord5_261928_0); (_loom_ord5_261928_1)]) (* end probe *);
             run_checks env occurrence callee completed checks k
           else invoke suppliers env occurrence (definition_of s callee target) arguments completed None None k)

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
             contribution = case_amount s (fun () -> tag.option_zero && empty_payload) }) k
    | Case_of (subject, _, resolution, branches, otherwise) ->
      let choice =
        match resolution with
        | Resolved choice -> choice
        | Undeclared | Unavailable -> failwith "Program: an unresolved analysis passed admission"
      in
      let site = site_id env.d.name occurrence in
      let visit = match analysis_counts with
        | None ->
            let n = 1 + Option.value (Hashtbl.find_opt analysis_visits site) ~default:0 in
            Hashtbl.replace analysis_visits site n;
            n
        | Some counts ->
            let n = Option.value (Hashtbl.find_opt counts site) ~default:0L in
            if Int64.unsigned_compare n 0x3fff_ffff_ffff_ffffL >= 0 then
              invalid_arg "analysis visit overflow";
            let next = Int64.succ n in
            Hashtbl.replace counts site next;
            Int64.to_int next in
      let identity =
        (let _loom_ord5_263620_0 = ("activation", i env.activation) in
         let _loom_ord5_263620_1 = ("subject_prefix_before", i (prefix ())) in
         let _loom_ord5_263620_2 = ("subject_site", site_json env.d.name subject) in
         let _loom_ord5_263620_3 = ("visit", i visit) in
         [ (_loom_ord5_263620_0); "choice", Json.Arr [str choice.c_name; Json.Num choice.c_count];
          "definition", str env.d.name; "occurrence", str occurrence; "site", str site;
          (_loom_ord5_263620_1); (_loom_ord5_263620_2); (_loom_ord5_263620_3) ])
      in
      structure_line "analysis-enter" (ledger () @ identity);
      pending_subjects := identity :: !pending_subjects;
      eval env subject (fun o ->
        pending_subjects := List.tl !pending_subjects;
        let origin = match o.witness with Paid p -> paid_json p | Structural (origin, _) -> origin in
        let subject_reference = reference_json o.reference in
        (* Validate this temporary, even when another holder has equal content. *)
        let subject_owner = if not mixed then None else begin
          let owners = (current ()).owners in
          let u = position 0 owners.top in
          if u.binding<>None || u.assigned || u.held_name<>o.reference ||
             Option.get u.supplier != paid_of o || owners.dying<>0 ||
             (u.body_id<>0 && (Bodies.find u.body_id owners.bodies).uses<=0)
          then invalid_arg "analysis subject";
          Some (owners,u)
        end in
        (* Allocate and check privately. Publication precedes the two pointer
           stores. Retire the subject only after installing the new holder. *)
        let prepare destination = match subject_owner with
          | None -> ignore
          | Some (owners,u) ->
              let staged = {owners with top=u.older} in
              (match destination with
               | None -> ()
               | Some (name,binding) ->
                   let body_id = match binding with
                     | None -> 0
                     | Some _ when u.body_id=0 -> 0
                     | Some _ ->
                         let slots=(Bodies.find u.body_id owners.bodies).children in
                         if Array.length slots<>1 then invalid_arg "analysis payload";
                         slots.(0) in
                   retain staged body_id 1;
                   let supplier = match binding with None -> u.supplier | Some _ -> None in
                   staged.top <- [{held_name=name;body_id;binding;supplier;assigned=false;
                     older=u.older;live=true;valid_ticket=false}]);
              fun () ->
                owners.bodies <- staged.bodies;
                owners.top <- staged.top;
                retire owners u;
                advance_drop owners in
        let header = header_of (* probe only *)"AnalysisSelection" (* end probe only *)o.reference in
        let read_header =
          obj ["access", str "subject-header"; "phase", str "AnalysisSelection"; "reference", subject_reference]
        in
        let select accesses selection =
          structure_line "analysis-select"
            (let _loom_ord5_264590_0 = (ledger ()) in
             let _loom_ord5_264590_1 = (identity
             @ [ "accesses", Json.Arr accesses; "selection", obj selection; "subject_header", header_json header;
                 "subject_origin", origin; "subject_reference", subject_reference ]) in
             ((_loom_ord5_264590_0) @ (_loom_ord5_264590_1)))
        in
        match header with
        | Case_node tag when tag.choice_token = choice.c_token ->
          (* The branch map retained since the document was resolved: the case
             number's written position and body. Nothing is prepared here. *)
          (match Branch_map.find branches tag.alternative, otherwise with
           | Some (position, body), _ ->
             let payload = slot_of (* probe only *)"AnalysisSelection" (* end probe only *)o.reference 1 in
             let binder = Branch_of (env.d.name, occurrence, position) in
             let evidence =
               obj (let _loom_ord5_265415_0 = ("activation", i env.activation) in
                    let _loom_ord5_265415_1 = ("analysis_site", site_json env.d.name occurrence) in
                    let _loom_ord5_265415_2 = ("analysis_visit", i visit) in
                    let _loom_ord5_265415_3 = ("binder", str (spelling binder)) in
                    let _loom_ord5_265415_4 = ("bound_at_prefix", i (prefix ())) in
                    let _loom_ord5_265415_5 = ("branch_position", i position) in
                    let _loom_ord5_265415_6 = ("reference", reference_json payload) in
                    [ (_loom_ord5_265415_0); (_loom_ord5_265415_1);
                     (_loom_ord5_265415_2); (_loom_ord5_265415_3); (_loom_ord5_265415_4);
                     (_loom_ord5_265415_5); (_loom_ord5_265415_6);
                     "subject_origin", origin; "subject_reference", subject_reference ])
             in
             let install = prepare (Some (payload,Some (env.activation,binder))) in
             (let _loom_ord5_265817_0 = ([ read_header;
                 obj [ "access", str "payload-reference"; "obtained_reference", reference_json payload;
                       "phase", str "AnalysisSelection"; "reference", subject_reference ] ]) in
              let _loom_ord5_265817_1 = ((let _loom_ord5_266065_0 = ("body", site_json env.d.name body) in
                let _loom_ord5_266065_1 = ("position", i position) in
                [ "binding", evidence; (_loom_ord5_266065_0); "kind", str "branch";
                 (_loom_ord5_266065_1) ])) in
              select
               (_loom_ord5_265817_0)
               (_loom_ord5_265817_1));
             install ();
             eval { env with bindings = (binder, Selected (payload, evidence)) :: env.bindings }
               body (if mixed then (fun result -> leave_scope 1; k result) else k)
           | None, Some body ->
             let install = prepare None in
             select [read_header] ["body", site_json env.d.name body; "kind", str "else"];
             install ();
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
          let install = prepare (Some (reference,None)) in
          let result = { reference;
              witness = Structural (obj (let _loom_ord5_267126_0 = ("activation", i env.activation) in
                                         let _loom_ord5_267126_1 = ("visit", i visit) in
                                         [ (_loom_ord5_267126_0); "definition", str env.d.name;
                                          "occurrence", str occurrence; "origin", str "Q-CaseNone";
                                          "site", str site; (_loom_ord5_267126_1) ]),
                            (if mixed then Some (paid_of o) else None)) } in
          select [read_header] ["kind", str "Q-CaseNone"; "reference", reference_json reference];
          install ();
          k result)

  and run_checks env occurrence callee completed checks k =
    let site = site_id env.d.name occurrence in
    let visit = 1 + Option.value (Hashtbl.find_opt ready_visits site) ~default:0 in
    Hashtbl.replace ready_visits site visit;
    let ready = Array.of_list completed in
    let origin = (let _loom_ord5_267671_0 = ("activation", i env.activation) in
                  let _loom_ord5_267671_1 = ("visit", i visit) in
                  [(_loom_ord5_267671_0); "definition", str env.d.name; "occurrence", str occurrence;
                  "site", str site; "target", str callee.name; (_loom_ord5_267671_1)]) in
    let ready_fields = (let _loom_ord5_267871_0 = ("checks", Json.Arr (List.map (fun c -> obj (check_fields c)) checks)) in
                        let _loom_ord5_267871_1 = ("ready_arguments", Json.Arr (List.mapi (fun n (_, o) -> completed_argument (n + 1) o) completed)) in
                        [(_loom_ord5_267871_0);
      (_loom_ord5_267871_1)]) in
    let facts = ledger () @ origin @ ready_fields in
    structure_line "call-ready" facts;
    (* B15 probe *) if Probe_switch.enabled then step "b15-state"
      (("disposition", str "arguments-ready") :: facts) (* end probe *);
    let rec next = function
      | [] -> invoke None env occurrence callee (List.map fst completed) completed None (Some visit) k
      | (tag, test, positions) :: later ->
        let check = check_name tag in
        let supplied = List.map (fun n ->
          let child, obtained = ready.(n) in
          (* B15 probe *) if Probe_switch.enabled then step "b15-vector-read"
            ((let _loom_ord5_268665_0 = ("position", i n) in
              let _loom_ord5_268665_1 = ("reference", reference_json obtained.reference) in
              ["check", str check; (_loom_ord5_268665_0); "source_site", str child;
              (_loom_ord5_268665_1)]) @ origin) (* end probe *);
          child, obtained) positions in
        let test_occurrence = occurrence ^ "." ^ check in
        let test_site = site_id env.d.name test_occurrence in
        let test_visit = 1 + Option.value (Hashtbl.find_opt visits test_site) ~default:0 in
        let reused = Json.Arr (List.mapi (fun index (position, (_, o)) ->
          obj (let _loom_ord5_269158_0 = ("position", i (index + 1)) in
               let _loom_ord5_269158_1 = ("guarded_position", i (position + 1)) in
               let _loom_ord5_269158_2 = ("origin", paid_json (paid_of o)) in
               let _loom_ord5_269158_3 = ("reference", reference_json o.reference) in
               [(_loom_ord5_269158_0); (_loom_ord5_269158_1);
               (_loom_ord5_269158_2); (_loom_ord5_269158_3)]))
          (List.combine positions supplied)) in
        let source_fields = ["check", check_json tag; "test", str test.name; "trigger", obj origin;
                             "reused_arguments", reused] in
        let identity = (let _loom_ord5_269545_0 = ("visit", i test_visit) in
                        let _loom_ord5_269545_1 = ("activation", i env.activation) in
                        ["definition", str env.d.name; "occurrence", str test_occurrence; "site", str test_site;
                        (_loom_ord5_269545_0); (_loom_ord5_269545_1)]) @ source_fields in
        let invocation = { source_fields; state_fields = identity; reused_arguments = reused;
                           committed_test = None; body_origin = None } in
        pending_tests := invocation :: !pending_tests;
        guard_state invocation "invoked" [];
        invoke None env test_occurrence test [] supplied (Some invocation) None (fun returned ->
          pending_tests := List.tl !pending_tests;
          let reference = returned.reference in
          let header = header_of (* probe only *)"GuardVerdict" (* end probe only *)reference in
          (* B15 probe *) if Probe_switch.enabled then step "b15-truth-choice"
            ((let _loom_ord5_270380_0 = ("returned", reference_json reference) in
              let _loom_ord5_270380_1 = ("header", header_json header) in
              [(_loom_ord5_270380_0); (_loom_ord5_270380_1)]) @ identity) (* end probe *);
          let yes, accesses = match header with
            | Case_node tag when tag.choice_token = s.truth_choice.c_token &&
                (Nat.equal tag.alternative Nat.zero || Nat.equal tag.alternative Nat.one) ->
              let payload = slot_of (* probe only *)"GuardVerdict" (* end probe only *)reference 1 in
              let inner = header_of (* probe only *)"GuardVerdict" (* end probe only *)payload in
              (* B15 probe *) if Probe_switch.enabled then step "b15-truth-payload"
                ((let _loom_ord5_270998_0 = ("payload", reference_json payload) in
                  let _loom_ord5_270998_1 = ("header", header_json inner) in
                  [(_loom_ord5_270998_0); (_loom_ord5_270998_1)]) @ identity) (* end probe *);
              (match inner with Tuple_node 0 ->
                 let read name reference fields = obj (["access", str name; "phase", str "GuardVerdict";
                   "reference", reference_json reference] @ fields) in
                 Nat.equal tag.alternative Nat.one, (let _loom_ord5_271368_0 = (read "truth-header" reference ["header", header_json header]) in
                                                     let _loom_ord5_271368_1 = (read "truth-payload-reference" reference ["obtained_reference", reference_json payload]) in
                                                     let _loom_ord5_271368_2 = (read "truth-payload-header" payload ["header", header_json inner]) in
                                                     [
                   (_loom_ord5_271368_0);
                   (_loom_ord5_271368_1);
                   (_loom_ord5_271368_2)])

               | _ -> bad "a supplied test returned truth with a nonempty payload")
            | _ -> bad "a supplied test returned outside the two trial truth cases" in
          let result_origin = match invocation.body_origin with
            | Some (Paid p) -> paid_json p | Some (Structural (origin, _)) -> origin
            | None -> failwith "Program: test returned without its result origin" in
          guard_state invocation (if yes then "accepted" else "rejected")
            ["accesses", Json.Arr accesses; "result_reference", reference_json reference; "result_origin", result_origin];
          if yes then next later
          else raise (Rejected_check (callee.name, tag, List.map (fun (_, o) -> o.reference) completed))) in
    next checks

  and invoke suppliers env occurrence callee arguments completed implicit written_visit k =
    let target = callee.name in
    let ready = ref None in
    let ready_field, quote_field = match implicit with
      | Some test ->
        ("reused_arguments", test.reused_arguments), ("reused_arguments", test.reused_arguments)
      | None ->
        let witnesses () = Json.Arr (List.mapi (fun n (_, obtained) ->
          let ticket = paid_of obtained in
          if Option.is_none suppliers then assign ticket;
          (* B15 probe *) if Probe_switch.enabled && s.guard_mode then step "b15-witness-assigned"
            (let _loom_ord5_272952_0 = ("activation", i env.activation) in
             let _loom_ord5_272952_1 = ("position", i n) in
             let _loom_ord5_272952_2 = ("witness", paid_json ticket) in
             ["definition", str env.d.name; "occurrence", str occurrence; (_loom_ord5_272952_0);
             (_loom_ord5_272952_1); (_loom_ord5_272952_2)]) (* end probe *);
          completed_argument (n + 1) obtained) completed) in
        (match suppliers with
         | None ->
             let evidence = witnesses () in
             ("ready_arguments", evidence), ("prepayment", evidence)
         | Some cells ->
             (* Build the ordered vector only on the far side of before_quote.
                Save that same vector for any later matcher record. *)
             at_quote := Some (fun () ->
            let rec collect k stack acc =
              if k=0 then acc else
              let u=position 0 stack in collect (k-1) u.older (u::acc) in
            let cursor = ref (collect (Array.length cells) (current ()).owners.top []) in
              let holders = !cursor in
            let checked = List.mapi (fun pos (_,obtained) ->
              (match !cursor with
               | u::us when u.live && not u.assigned && Option.get u.supplier == paid_of obtained && u.binding=None && u.held_name=obtained.reference -> cursor:=us
               | _ -> invalid_arg "argument holder");
                let p = paid_of obtained in
                match p.ticket, cells.(pos) with
                | None, Some producer when p.run_token == run_token
                    && p.p_activation = env.activation && p.p_ordinal <= (prefix ())
                    && producer == p -> p
                | _ -> failwith "Program: invalid argument producer") completed in
              let distinct = Hashtbl.create (Array.length cells) in
              List.iter (fun p ->
                if Hashtbl.mem distinct p.p_ordinal then failwith "Program: duplicate argument ticket";
                Hashtbl.add distinct p.p_ordinal ()) checked;
              let evidence = witnesses () in
              List.iter (fun u -> u.assigned <- true) holders;
              ready := Some ("ready_arguments",evidence);
              (* probe only *)step "e3-designate" ["activation",i env.activation;
                "occurrence",str occurrence; "arguments",evidence];(* end probe only *)
              ["prepayment",evidence]);
             ("ready_arguments",Json.Null), ("prepayment",Json.Null))
    in
    (* The private matcher line of a call to a definition by rules. *)
    let selection visit members =
      structure_line "rule-selection"
        (let _loom_ord5_273406_0 = (ledger ()) in
         let _loom_ord5_273406_1 = ((let _loom_ord5_273428_0 = ("activation", i env.activation) in
            let _loom_ord5_273428_1 = ("site", str (site_id env.d.name occurrence)) in
            let _loom_ord5_273428_2 = ("visit", i visit) in
            [ (_loom_ord5_273428_0); "definition", str env.d.name; "occurrence", str occurrence;
             Option.value !ready ~default:ready_field;
             (_loom_ord5_273428_1);
             "target", str target; (_loom_ord5_273428_2) ])
         @ members) in
         ((_loom_ord5_273406_0)
         @ (_loom_ord5_273406_1)))
    in
    let staged_bindings = ref None in
    let jump = Hashtbl.mem jumps (env.d.name, occurrence) in
    let paid, fresh =
      try
        event ~definition:env.d.name ~occurrence ~kind:(if Option.is_none implicit then "call" else "test-call") ~activation:(Some env.activation)
          ~source:(obj (match implicit with
            | Some test -> test.source_fields
            | None -> (let _loom_ord5_273978_0 = (["child_sites", Json.Arr (List.map str arguments);
                       "formals", Json.Arr (List.map (fun p -> str (site_id target p)) callee.parameters);
                       "target", str target]) in
                       let _loom_ord5_273978_1 = ((match written_visit with None -> [] | Some v -> ["ready_visit", i v])) in
                       (_loom_ord5_273978_0) @
                      (_loom_ord5_273978_1))))
          ~pending_arguments:env.pending_arguments ~pending_construction:env.pending_construction
          ~q:one ~quote:[quote_field] ~pair_check:false
          ~stage:(fun ordinal ->
          let id = if not mixed then (incr activations; !activations) else begin
            let w=private_root () in
            if w.activation_id=max_int then invalid_arg "activation overflow";
            w.activation_id <- w.activation_id+1;
            let targets = List.map2 (fun p (_,o) ->
              Parameter_of (target,p),Parameter (o.reference,ordinal)) callee.parameters completed in
            staged_bindings := Some targets;
            let cursor = ref w.owners.top in
            let moves = Array.of_list (List.map (fun (binder,_) ->
              let u = position 0 !cursor in cursor:=u.older;
              u,Some (w.activation_id,binder)) (List.rev targets)) in
            stage_action (Transfer (moves, if jump then Some env.activation else None));
            w.activation_id
          end in
            (let _loom_ord5_274507_0 = ((let _loom_ord5_274507_0 = ("activation", i id) in
             let _loom_ord5_274507_1 = ("bindings", Json.Arr (List.map2 (fun p (_, o) ->
                obj (let _loom_ord5_274622_0 = ("binder", str (site_id target p)) in
                     let _loom_ord5_274622_1 = ("bound_by_commit", i ordinal) in
                     let _loom_ord5_274622_2 = ("reference", reference_json o.reference) in
                     [ (_loom_ord5_274622_0); (_loom_ord5_274622_1);
                      (_loom_ord5_274622_2) ])) callee.parameters completed)) in
             [ (_loom_ord5_274507_0);
              (_loom_ord5_274507_1);
              "definition", str target ])) in
             let _loom_ord5_274507_1 = (id) in
             (_loom_ord5_274507_0), (_loom_ord5_274507_1)))
      with Stopped (_, _, visit) as stop ->
        (* An unaffordable quote leaves selection unreached. *)
        (match callee.shape with
         | Ruled _ -> selection visit ["phase", str "WorkCheck"; "selection", str "unreached"]
         | Plain _ -> ());
        raise stop
    in
    (* The body runs in the fresh activation; the call's own commit is
       the witness of what it returns. *)
    (match implicit with None -> () | Some test ->
       test.committed_test <- Some (fresh, paid);
       (* B15 probe *) if Probe_switch.enabled then step "b15-state"
         (let _loom_ord5_275420_0 = ((let _loom_ord5_275421_0 = ("test_activation", i fresh) in
           let _loom_ord5_275421_1 = ("test_call_commit", paid_json paid) in
           ["disposition", str "test-committed"; (_loom_ord5_275421_0); (_loom_ord5_275421_1)])) in
          let _loom_ord5_275420_1 = (["committed_prefix", i paid.p_ordinal] @ test.state_fields) in
          ((_loom_ord5_275420_0)
          @ (_loom_ord5_275420_1))) (* end probe *));
    (* A jump returns where the activation it leaves would have returned. *)
    let return = if jump then env.return else fun o ->
      leave_scope (List.length completed);
      if mixed then begin
        let u = position 0 (current ()).owners.top in
        if u.held_name<>o.reference then invalid_arg "call return";
        u.supplier <- Some paid; u.assigned <- false
      end;
      (* Only this invocation has returned. Outer pending tests can still
         be inside their bodies when this result's own allowance runs out. *)
      Option.iter (fun test -> test.body_origin <- Some o.witness) implicit;
      let forward () = k { reference = o.reference; witness = Paid paid } in
      match callee.result_check with
      | None -> forward ()
      | Some (map, records) ->
        let record = match o.reference with
          | Pool r ->
            let rec lookup = function
              | [] -> bad "incomplete result map %s" map
              | (candidate, record) :: rest ->
                let found = String.equal r candidate in
                (* B15 probe *) if Probe_switch.enabled then step "b15-result-candidate"
                  (let _loom_ord5_276404_0 = ("reference", reference_json o.reference) in
                   let _loom_ord5_276404_1 = ("activation", i fresh) in
                   ["definition", str target; "map", str map; "candidate_pool_id", str candidate;
                   (_loom_ord5_276404_0); "matched", Json.Bool found; (_loom_ord5_276404_1)]) (* end probe *);
                if found then record else lookup rest in
            lookup records
          | _ -> bad "the result map has no record for a non-pooled result" in
        let outcome = match record with Accept -> "accepted" | Reject -> "rejected" | Exhaust -> "exhausted" in
        let result_occurrence = occurrence ^ ".result" in
        let result_origin = match o.witness with Paid p -> paid_json p | Structural (origin, _) -> origin in
        let evidence = (let _loom_ord5_277071_0 = ("site", str (site_id env.d.name result_occurrence)) in
                        let _loom_ord5_277071_1 = ("activation", i env.activation) in
                        let _loom_ord5_277071_2 = ("visit", i paid.p_visit) in
                        let _loom_ord5_277071_3 = ("call", paid_json paid) in
                        let _loom_ord5_277071_4 = ("check", check_json Result_check) in
                        let _loom_ord5_277071_5 = ("result_reference", reference_json o.reference) in
                        ["definition", str env.d.name; "occurrence", str result_occurrence;
          (_loom_ord5_277071_0); (_loom_ord5_277071_1);
          (_loom_ord5_277071_2); "target", str target; "phase", str "ResultCheck";
          (_loom_ord5_277071_3); (_loom_ord5_277071_4); "map", str map;
          (_loom_ord5_277071_5); "result_origin", result_origin; "verdict", str outcome]) in
        let result_fields = ledger () @ evidence in
        structure_line "result-check" result_fields;
        (* B15 probe *) if Probe_switch.enabled then step "b15-state"
          (("disposition", str "result-record") :: result_fields) (* end probe *);
        match record with
        | Accept -> forward ()
        | Reject -> raise (Rejected_check (target, Result_check, [o.reference]))
        | Exhaust ->
          let stop = obj (("axis", str "result-check") :: evidence) in
          raise (Stopped ("result-check", stop, paid.p_visit))
    in
    match callee.shape with
    | Plain root ->
      let bindings = if mixed then Option.get !staged_bindings else
        List.map2 (fun p (_, o) -> Parameter_of (target, p), Parameter (o.reference, paid.p_ordinal))
          callee.parameters completed
      in
      eval { activation = fresh; d = callee; bindings;
             pending_arguments = env.pending_arguments;
             pending_construction = env.pending_construction; return }
        root return
    | Ruled rules ->
      let arguments = List.map snd completed in
      (* E3-c. The Commit moved the argument holders to the parameters of the
         fresh activation, the last one on top. The heads borrow from them and
         move none. The whole vector is checked against this call before a head
         reads anything, and again before a failure names the arguments. *)
      let incoming () = if not mixed then [] else begin
        let owners = (current ()).owners in
        if owners.dying<>0 then invalid_arg "incoming call";
        let rec collect n stack held = if n=0 then held else
          let u=position 0 stack in collect (n-1) u.older (u::held) in
        let held = collect (List.length arguments) owners.top [] in
        List.iter2 (fun p (argument,u) ->
          if u.binding<>Some (fresh,Parameter_of (target,p)) || not u.assigned || u.held_name<>argument.reference ||
             (match u.supplier with Some q -> q != paid_of argument | None -> true) ||
             (u.body_id<>0 && (Bodies.find u.body_id owners.bodies).uses<=0)
          then invalid_arg "incoming call") callee.parameters (List.combine arguments held);
        List.map (fun u -> u.body_id) held
      end in
      let held_bodies = if mixed then incoming () else List.map (fun _ -> 0) arguments in
      let reached members =
        selection paid.p_visit
          ((let _loom_ord5_278628_0 = ("call_commit_ordinal", i paid.p_ordinal) in
            let _loom_ord5_278628_1 = ("callee_activation", i fresh) in
            [ (_loom_ord5_278628_0); (_loom_ord5_278628_1);
             "phase", str "RuleSelection" ]) @ members)
      in
      let rec attempt index rejected = function
        | [] ->
          ignore (incoming ());
          let references = List.map (fun o -> o.reference) arguments in
          reached [ "failure", obj [ "argument_references", Json.Arr (List.map reference_json references);
                                     "definition", str target; "held", Json.Arr [] ];
                    "rejected", Json.Arr (List.rev rejected); "selection", str "unmatched" ];
          raise (Failed (target, references))
        | rule :: rest ->
          let accesses = ref [] and bound = ref [] in
          let access name position depth reference extra =
            accesses :=
              obj ((let _loom_ord5_279560_0 = ("parameter_position", i position) in
                    let _loom_ord5_279560_1 = ("payload_depth", i depth) in
                    let _loom_ord5_279560_2 = ("reference", reference_json reference) in
                    [ "access", str name; (_loom_ord5_279560_0); (_loom_ord5_279560_1);
                     "phase", str "RuleSelection"; (_loom_ord5_279560_2) ]) @ extra)
              :: !accesses
          in
          (* One pattern against one reference: None when it matches. *)
          let rec matches position depth p argument reference body =
            let at reference body = if mixed then borrowed := Some (reference,body) in
            match p with
            | Var x ->
              let binder = Variable_of (target, index, x) in
              let evidence =
                obj (let _loom_ord5_280077_0 = ("activation", i fresh) in
                     let _loom_ord5_280077_1 = ("argument_paid_event", paid_json (paid_of argument)) in
                     let _loom_ord5_280077_2 = ("argument_reference", reference_json argument.reference) in
                     let _loom_ord5_280077_3 = ("binder", str (spelling binder)) in
                     let _loom_ord5_280077_4 = ("bound_at_prefix", i paid.p_ordinal) in
                     let _loom_ord5_280077_5 = ("parameter_position", i position) in
                     let _loom_ord5_280077_6 = ("payload_depth", i depth) in
                     let _loom_ord5_280077_7 = ("reference", reference_json reference) in
                     let _loom_ord5_280077_8 = ("rule", i index) in
                     (match argument.witness with
                      | Structural (origin, Some _) -> ["argument_origin", origin]
                      | _ -> []) @
                     [ (_loom_ord5_280077_0); (_loom_ord5_280077_1);
                      (_loom_ord5_280077_2); (_loom_ord5_280077_3);
                      (_loom_ord5_280077_4); (_loom_ord5_280077_5);
                      (_loom_ord5_280077_6); (_loom_ord5_280077_7); (_loom_ord5_280077_8) ])
              in
              bound := (binder, reference, evidence, body) :: !bound;
              None
            | Con (_, _, resolved, subpatterns) ->
              let expected =
                match resolved with
                | Tag tag -> tag
                | No_choice | No_count -> failwith "Program: an unresolved pattern passed admission"
              in
              at reference body;
              let header = header_of (* probe only *)"RuleSelection" (* end probe only *)reference in
              access "pattern-header" position depth reference ["header", header_json header];
              (match header with
               | Case_node tag when tag.token = expected.token ->
                 let payload = slot_of (* probe only *)"RuleSelection" (* end probe only *)reference 1 in
                 access "pattern-payload-reference" position depth reference
                   ["obtained_reference", reference_json payload];
                 let inside = if body=0 then 0 else begin
                   let slots = (Bodies.find body (current ()).owners.bodies).children in
                   if Array.length slots<>1 then invalid_arg "pattern payload";
                   slots.(0) end in
                 (match subpatterns with
                  | [] ->
                    (* A constructor that holds nothing: its case holds the empty tuple. *)
                    at payload inside;
                    let inner = header_of (* probe only *)"RuleSelection" (* end probe only *)payload in
                    access "empty-payload-header" position (depth + 1) payload ["header", header_json inner];
                    (match inner with
                     | Tuple_node 0 -> None
                     | _ -> Some (obj ["payload_depth", i (depth + 1); "reason", str "non-empty-payload"]))
                  | [sub] -> matches position (depth + 1) sub argument payload inside
                  | _ -> failwith "Program: a malformed pattern passed the document check")
               | Case_node tag ->
                 Some (obj [ "expected", tag_triple expected; "observed", tag_triple tag;
                             "payload_depth", i depth; "reason", str "different-tag" ])
               | Natural_node | Tuple_node _ ->
                 Some (obj ["payload_depth", i depth; "reason", str "non-case"]))
          in
          (* The whole head, in parameter order, to the first failing position. *)
          let rec head position patterns arguments bodies =
            match patterns, arguments, bodies with
            | p :: later, argument :: others, body :: rest ->
              (match matches position 0 p argument argument.reference body with
               | None -> head (position + 1) later others rest
               | Some failure -> Some (position, failure))
            | _ -> None
          in
          let outcome = head 1 rule.patterns arguments held_bodies in
          borrowed := None;
          let bound = List.rev !bound and accesses = Json.Arr (List.rev !accesses) in
          let evidence = Json.Arr (List.map (fun (_, _, e, _) -> e) bound) in
          (match outcome with
           | Some (position, failure) ->
             let candidate = obj (let _loom_ord5_283247_0 = ("failing_position", i position) in
                                  let _loom_ord5_283247_1 = ("rule", i index) in
                                  ["accesses", accesses; "discarded_bindings", evidence;
                  (_loom_ord5_283247_0); "failure", failure; (_loom_ord5_283247_1)]) in
              (* B15 probe *) if Probe_switch.enabled && s.guard_mode then step "b15-rule-rejection"
                (let _loom_ord5_283509_0 = ("activation", i fresh) in
                 let _loom_ord5_283509_1 = ("call", paid_json paid) in
                 ["definition", str target; (_loom_ord5_283509_0); "candidate", candidate;
                 (_loom_ord5_283509_1)]) (* end probe *);
              attempt (index + 1) (candidate :: rejected) rest
           | None ->
             (* Every variable gets a holder of its own, with no payment, in the
                order of the head. The whole group is prepared before the line is
                sent and installed after it. *)
             let install = if not mixed then ignore else begin
               let owners = (current ()).owners in
               let staged = {owners with top=owners.top} in
               List.iter (fun (binder, reference, _, body_id) ->
                 retain staged body_id 1;
                 staged.top <- [{held_name=reference;body_id;binding=Some (fresh,binder);supplier=None;
                   assigned=false;older=staged.top;live=true;valid_ticket=false}]) bound;
               fun () ->
                 owners.bodies <- staged.bodies;
                 owners.top <- staged.top
             end in
             reached [ "rejected", Json.Arr (List.rev rejected);
                       "selected", obj (let _loom_ord5_283829_0 = ("body", site_json target rule.body) in
                                        let _loom_ord5_283829_1 = ("rule", i index) in
                                        [ "accesses", accesses; (_loom_ord5_283829_0);
                                         (_loom_ord5_283829_1); "substitution", evidence ]);
                       "selection", str "matched" ];
             install ();
             eval { activation = fresh; d = callee;
                    bindings = List.map (fun (binder, reference, e, _) -> binder, Selected (reference, e)) bound;
                    pending_arguments = env.pending_arguments;
                    pending_construction = env.pending_construction; return }
               rule.body (if mixed then (fun result -> leave_scope (List.length bound); return result) else return))
      in
      attempt 0 [] rules
  (* Children run in written order in the caller's activation. [frame] records
     the enclosing argument while that child runs. *)
  and arguments_in_order suppliers env children position done_ frame k =
    match children with
    | [] -> k (List.rev done_)
    | child :: rest ->
      let pending = frame position (List.rev done_) child in
      let inner = { env with pending_arguments = env.pending_arguments @ [pending] } in
        let outer = !producer in
        Option.iter (fun cells ->
          let rec supplying site = match site_node env.d site with
            | Let (_,body) -> supplying body
            | Case_of (subject,_,_,branches,otherwise) ->
                supplying subject @
                List.concat_map (fun (_,_,body) -> supplying body) (Branch_map.entries branches) @
                (match otherwise with None -> [] | Some body -> supplying body)
            | _ -> [site] in
          producer := Some (env.activation, supplying child, cells, position - 1)) suppliers;
      eval inner child (fun o -> producer := outer; arguments_in_order suppliers env rest (position + 1) ((child, o) :: done_) frame k)

  and construct env occurrence kind children key_header header tag content k =
    let shown completed = List.mapi (fun n operand -> completed_operand env.d.name (n + 1) operand) completed in
    let rec obtain position reversed reads total empty_payload = function
      | child :: rest ->
        let pending =
          obj (let _loom_ord5_285249_0 = ("activation", i env.activation) in
               let _loom_ord5_285249_1 = ("completed", Json.Arr (shown (List.rev reversed))) in
               let _loom_ord5_285249_2 = ("position", i position) in
               let _loom_ord5_285249_3 = ("site", str (site_id env.d.name occurrence)) in
               [ (_loom_ord5_285249_0); "child", str child;
                (_loom_ord5_285249_1);
                "contribution_reads", Json.Arr (List.rev reads);
                "definition", str env.d.name; "event", str kind; "occurrence", str occurrence;
                (_loom_ord5_285249_2); (_loom_ord5_285249_3) ])
        in
        let inner = { env with pending_construction = env.pending_construction @ [pending] } in
        eval inner child (fun o ->
          let width, empty = contribution_of (* probe only *)"OperandObtained" (* end probe only *)o.reference in
          match width with
          | None -> failwith "Program: operand without admitted contribution"
          | Some width ->
            let read = contribution_read position o.reference width in
            obtain (position + 1) ((child, o) :: reversed) (read :: reads)
              (Nat.add total (Nat.of_int width)) empty rest)
      | [] ->
         let completed = List.rev reversed and j = position - 1 in
         let q =
           if kind = "tuple" then (let _loom_ord5_286342_0 = (Nat.add total (Nat.of_int (j + 1))) in
                                   let _loom_ord5_286342_1 = (Nat.of_int (j + 1)) in
                                   (_loom_ord5_286342_0), (_loom_ord5_286342_1))
           else Nat.add total (Nat.of_int 2), Nat.of_int 2
         in
         let paid, reference =
           (let _loom_ord5_286510_0 = ((obj (tag @ ["operands", Json.Arr (shown completed)]))) in
            let _loom_ord5_286510_1 = (["arity", i j; "contribution_reads", Json.Arr (List.rev reads)]) in
            event ~definition:env.d.name ~occurrence ~kind ~activation:(Some env.activation)
             ~source:(_loom_ord5_286510_0)
             ~pending_arguments:env.pending_arguments ~pending_construction:env.pending_construction
             ~q ~quote:(_loom_ord5_286510_1) ~pair_check:true
             ~stage:(fun _ ->
               let slots = List.map (fun (_, o) -> o.reference) completed in
              let edges = if mixed then operands j else [||] in
               let slot_json = Json.Arr (List.map reference_json slots) in
               let key = key_header, slots in
               (* In E3 each formation has the next number. Before E3 equal
                  content has one reference: one query of the index decides,
                  and only a first node is written and stored. Either way the
                  formation pays in full. *)
               let interned, reference =
                 if mixed then false, fresh_name ()
                 else Index.intern index key ~fresh:fresh_name
               in
               if not interned then Values.add (staged_values ()) (* probe only *)~phase:"Stage" (* end probe only *)reference (content slots empty_payload);
              if mixed then stage_action (Make (reference,edges,j));
               hit_field interned @ [ "header", obj header;
                 "reference", reference_json reference; "slots", slot_json ], reference))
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
  let execute () =
  let result =
    try
      let entry = (let _loom_ord5_288176_0 = ((first_callee s)) in
                   let _loom_ord5_288176_1 = (s.entry) in
                   definition_of s (_loom_ord5_288176_0) (_loom_ord5_288176_1)) in
      let root =
        match entry.shape with
        | Plain root -> root
        | Ruled _ -> failwith "Program: an entry by rules passed the document check"
      in
      let binder = (let _loom_ord5_288410_0 = (entry.name) in
                    let _loom_ord5_288410_1 = (List.hd entry.parameters) in
                    Parameter_of ((_loom_ord5_288410_0), (_loom_ord5_288410_1))) in
      let parameter = spelling binder in
      let handle = List.hd s.offered in
      let reference = reference_of (match s.tuple_input with Some t -> Hashtbl.find t.targets handle | None -> let _loom_ord5_288581_0 = (handle) in
                                    let _loom_ord5_288581_1 = (s.admissions) in
                                    (List.assoc (_loom_ord5_288581_0) (_loom_ord5_288581_1))) in(* probe only *)
      pre_read "entry-admission" ["handle", str handle; "reference", reference_json reference; "binder", str parameter];(* end probe only *)
      let paid, first =
        (let _loom_ord5_288806_0 = (entry.name) in
         let _loom_ord5_288806_1 = ((obj ["binder", str parameter; "handle", str handle; "reference", reference_json reference])) in
         event ~definition:(_loom_ord5_288806_0) ~occurrence:"entry" ~kind:"entry" ~activation:None
          ~source:(_loom_ord5_288806_1)
          ~pending_arguments:[] ~pending_construction:[] ~q:one ~quote:[] ~pair_check:false
          ~stage:(fun ordinal ->
          let id = if not mixed then (incr activations; !activations) else begin
            let w=private_root () in
            w.activation_id <- 1;
            stage_action (Bind (reference,binder)); 1
          end in
            (let _loom_ord5_289164_0 = ("activation", i id) in
             let _loom_ord5_289164_1 = ("bindings", Json.Arr [obj (let _loom_ord5_289236_0 = ("bound_by_commit", i ordinal) in
                                         let _loom_ord5_289236_1 = ("reference", reference_json reference) in
                                         [ "binder", str parameter; (_loom_ord5_289236_0);
                                          (_loom_ord5_289236_1) ])]) in
             [ (_loom_ord5_289164_0);
              (_loom_ord5_289164_1);
              "definition", str entry.name ]), id))
      in
      let final = ref None in
      let return o =
        if mixed then begin
          let u=position 0 (current ()).owners.top in
          if u.held_name<>o.reference || Option.get u.supplier != paid_of o || u.assigned then
            invalid_arg "returned holder"
        end;
        final := Some o.reference in
      eval { activation = first; d = entry;
             bindings = [binder, Parameter (reference, paid.p_ordinal)];
             pending_arguments = []; pending_construction = []; return }
        root return;
      (match !final with
       | Some reference -> Returned reference
       | None -> failwith "Program: the body returned no value")
    with
    | (Boundary (cause, stop) as signal) ->
      latch signal; subjects_cut ("stop", stop); Interrupted cause
    | Unpriced_turn fields -> Conditional fields
    | (Stopped (axis, stop, _) as signal) ->
      latch signal;
      propagate "stop" stop;
      subjects_cut ("stop", stop);
      Cut axis
    | Failed (definition, arguments) ->
      propagate "failure" (obj ["definition", str definition; "argument_references", Json.Arr (List.map reference_json arguments);
                                "held", Json.Arr []]);
      Failure (definition, None, arguments)
    | Rejected_check (definition, tag, arguments) ->
      propagate "failure" (obj (let _loom_ord5_290576_0 = ("check", check_json tag) in
                                let _loom_ord5_290576_1 = ("argument_references", Json.Arr (List.map reference_json arguments)) in
                                ["definition", str definition; (_loom_ord5_290576_0);
                                (_loom_ord5_290576_1); "held", Json.Arr []]));
      Failure (definition, Some tag, arguments)
  in

  (* The boundary reads what it shows: a natural's payload, and a tuple's or
     case's header and slots, to every depth. *)
  (match result with Interrupted _ | Cut _ -> finish ~ordered:true | _ -> ());
  phase := 5;
  let accesses = ref [] in
  let access extra members =
    accesses := obj (["observer", str observer; "phase", str "Projection"] @ members @ extra) :: !accesses
  in
  let rec view extra reference =
    match header_of (* probe only *)"Projection" (* end probe only *)reference with
    | Natural_node ->
      access extra ["access", str "natural-payload"; "reference", reference_json reference];
      `Natural (payload_of (* probe only *)"Projection" (* end probe only *)reference)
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
    let inner = slot_of (* probe only *)"Projection" (* end probe only *)reference position in
    access extra (let _loom_ord5_292187_0 = ("obtained_reference", reference_json inner) in
                  let _loom_ord5_292187_1 = ("position", i position) in
                  let _loom_ord5_292187_2 = ("reference", reference_json reference) in
                  [ "access", str "construction-slot"; (_loom_ord5_292187_0);
                   (_loom_ord5_292187_1); (_loom_ord5_292187_2) ]);
    match view extra inner with
    | `Natural id -> String.sub id 4 (String.length id - 4)
    | `Text shown -> shown
  in
  (* A natural is shown as a number, any other value as its full text. *)
  (* The access array is flat. Emit the tuple text into one buffer and
     retain only one forward slot cursor per active tuple, even on aliases. *)
  let tuple_view extra root =
    let b = Buffer.create 128 in
    let rec visit reference stack =
      match header_of (* probe only *)"Projection" (* end probe only *)reference with
      | Natural_node ->
          access extra ["access", str "natural-payload"; "reference", reference_json reference];
          let id = payload_of (* probe only *)"Projection" (* end probe only *)reference in
          if stack = [] then Json.Num_ref id
          else (Buffer.add_substring b id 4 (String.length id - 4); advance stack)
      | Tuple_node arity ->
          access extra ["access", str "construction-header"; "reference", reference_json reference];
          Buffer.add_string b "⟨";
          advance (`Tuple (reference,arity,1,None) :: stack)
      | Case_node tag when e3 s.profile ->
          access extra ["access", str "construction-header"; "reference", reference_json reference];
          Buffer.add_string b tag.display_name;
          Buffer.add_char b '.';
          Buffer.add_string b (Nat.to_decimal tag.alternative);
          Buffer.add_char b '(';
          let inner = slot_of (* probe only *)"Projection" (* end probe only *)reference 1 in
          access extra ["access", str "construction-slot"; "obtained_reference", reference_json inner;
                        "position", i 1; "reference", reference_json reference];
          visit inner (`Close_case :: stack)
      | Case_node tag ->
          (* Only admitted none can occur here. Its single payload is empty,
             so the existing slot renderer adds bounded depth. *)
          access extra ["access", str "construction-header"; "reference", reference_json reference];
          let payload = slot extra reference 1 in
          Buffer.add_string b (tag.display_name ^ "." ^ Nat.to_decimal tag.alternative ^ "(" ^ payload ^ ")");
          advance stack
    and advance = function
      | [] -> str (Buffer.contents b)
      | `Close_case :: stack -> Buffer.add_char b ')'; advance stack
      | `Tuple (_,arity,pos,_) :: stack when pos > arity ->
          Buffer.add_string b "⟩"; advance stack
      | `Tuple (reference,arity,pos,cursor) :: stack ->
          if pos > 1 then Buffer.add_char b ',';
          let inner,rest = Values.next_slot (active_store reference) reference pos cursor in
          access extra ["access", str "construction-slot"; "obtained_reference", reference_json inner;
                        "position", i pos; "reference", reference_json reference];
          visit inner (`Tuple (reference,arity,pos+1,Some rest) :: stack)
    in visit root []
  in
  let shown extra reference =
    if e3 s.profile || tuple_profile s.profile then tuple_view extra reference else
    match view extra reference with
    | `Natural id when not (e3 s.profile) && Option.is_some b8_pool -> str (String.sub id 4 (String.length id - 4))
    | `Natural id -> Json.Num_ref id
    | `Text shown -> str shown
  in
  let outcome =
    match result with
    | Conditional _ -> []
    | Interrupted cause -> ["stop", obj ["cause", str cause]]
    | Cut axis -> ["stop", obj ["axis", str axis]]
    | Returned reference -> ["result", shown [] reference]
    | Failure (definition, check, arguments) ->
      let arguments = List.mapi (fun n reference -> shown ["failure_argument", i (n + 1)] reference) arguments in
      [ "failure", obj [ "held", Json.Arr [];
                         "payload", obj (["arguments", Json.Arr arguments; "definition", str definition]
                            @ (match check with None -> [] | Some tag -> ["check", check_json tag])) ] ]
  in
  let exact =
    if observer = "ordinary" then []
    else
      (* With no selected commit: no debit, and the pair available at the end,
         after any refusal's cleanup. *)
      let debit, available = match (if mixed then (current ()).selected else !sample) with Some x -> x | None -> zero, Core.available a in
      ["available", pair available; "selected_debit", pair debit]
  in
  let project () = emit out (obj ([
    "batch", str s.batch; "kind", str "public-projection"; "observer", str observer;
    "private_projection_accesses", Json.Arr (List.rev !accesses);
    "projection", obj (["later_readable_state", obj []; "public_actions", Json.Arr []] @ outcome @ exact);
    "start", str s.id ] @ reading_field)) in
  (* An unpriced boundary is no end of an execution, so it has no projection. *)
  (match result with
   | Conditional _ -> ()
   | Returned _ | Interrupted _ | Cut _ | Failure _ -> project ());
  (* What a reader of the run may conclude (FUELED-RUN.md, "Answers and
     claims"). Only a return supports a claim; an exhausted allowance is never
     a negative answer. *)
  let reader fields = emit out (obj (common @ (("kind", str "check-reader") :: fields))) in
  match s.reading, result with
  | None, _ -> ()
  | Some _, Conditional fields -> reader fields
  | Some _, Cut axis -> reader ["answer", obj ["kind", str "unknown"; "axis", str axis]]
  | Some _, Interrupted cause -> reader ["answer", obj ["kind", str "unknown"; "cause", str cause]]
  | Some _, Failure _ -> failwith "Program: an unmatched call in a B13 start"
  | Some _, Returned _ ->
    let returned = match outcome with
      | ["result", Json.Num_ref id] -> natural_of_id id
      | _ -> failwith "Program: a B13 result that is no natural" in
    let input_reference = reference_of (List.assoc (List.hd s.offered) s.admissions) in
    let input = payload_of (* probe only *)"Projection" (* end probe only *)input_reference in
    let value = "kind", str "value" in
    let answer = match s.statement with
      | Some { accept_code; _ } when ((* guard Natural b13-accepts *)returned (* compare *)=(* with *) accept_code(* end guard *)) ->
        ["kind", str "accept"]
      | Some { reject_code; _ } when ((* guard Natural b13-rejects *)returned (* compare *)=(* with *) reject_code(* end guard *)) ->
        ["kind", str "reject"]
      | Some _ | None -> [value; "value", Json.Num returned] in
    let build = List.assoc "build" s.context in
    reader [
      "answer", obj answer;
      "claim", obj ["build", build; "definition", str s.entry; "input", Json.Num_ref input; "result", Json.Num returned];
      "private_claim_accesses", Json.Arr [obj ["access", str "natural-payload"; "observer", str observer;
        "phase", str "Projection"; "reference", reference_json input_reference]];
      "statement_premise", (match s.statement with None -> Json.Null | Some statement ->
        obj ["accept", Json.Num statement.accept_code; "reject", Json.Num statement.reject_code;
             "statement", str statement.claim_text])]
  in
  try execute (); finish ~ordered:true
  with exn -> failed exn

(* The command is wrong and not the document. So this is no refusal: another exit than 2, and other words. *)
let wrong_command words = prerr_endline ("command: " ^ words); exit 1

let evaluate ~key ~observer document out =
  (* probe only *)intake_open := true;(* end probe only *)
  try
    if observer <> "ordinary" && observer <> "linked-exact" then wrong_command ("unknown observer " ^ observer ^ " at argv[2]");
    let written = decode document in
    strict_output := e3 written.profile;
    if !strict_output then begin
      try Out_channel.set_buffered out false; Out_channel.set_buffered stderr false
      with Sys_error _ -> raise Delivery
    end;
    let expected_key = (let _loom_ord5_296717_0 = (written.batch) in
                        let _loom_ord5_296717_1 = ("/" ^ written.id) in
                        (_loom_ord5_296717_0) ^ (_loom_ord5_296717_1)) in
    Option.iter (fun k ->
      let prefix = expected_key ^ "@" in
      if (not (prefix_matches prefix k) ||
           (let expected = String.length prefix in
            let count = String.length k in
            ((* guard Int purchase-family-suffix *)count (* compare *)=(* with *) expected(* end guard *)))) then
        fail "/fixture_key" "the family or edition of the fixture key is missing or inconsistent") written.fixture_key;
    let suffix = match written.reading with None -> "" | Some reading -> "/" ^ reading_name reading in
    if (((* guard Text purchase-key *)key (* compare *)<>(* with *) Option.value written.fixture_key ~default:expected_key ^ suffix(* end guard *))) then wrong_command "the key at argv[1] differs from the document's batch and start";
    let has_add = ref false in
    let s = structure ~has_add written in
    check_call_scope s;
    (* P1, then P2 and P3: neither reads the other's answer. A diagnostic of
       P3 is no ground: it says this text could not settle the offer. P4
       weighs the two. *)
    let guard_calls = prepare_guard_calls s in
    let call_plans = Hashtbl.create (List.length guard_calls) in
    List.iter (fun ((definition, occurrence) as key, plan) ->
      Hashtbl.replace call_plans key plan;
      (* B15 probe *) if Probe_switch.enabled then step "b15-plan-installed"
        ["definition", str definition; "occurrence", str occurrence] (* end probe *)) guard_calls;
    let established = grounds ~has_add:!has_add ~written s call_plans observer in
    let forms = operand_forms s in(* probe only *)
    pre_read "admission-decision-input" (let _loom_ord5_298299_0 = ("grounds", i (List.length (fst established) + snd established)) in
                                         let _loom_ord5_298299_1 = ("first_form_diagnostic", optional str forms.first) in
                                         let _loom_ord5_298299_2 = ("uncovered_diagnostic", optional str forms.uncovered) in
                                         [(_loom_ord5_298299_0); (_loom_ord5_298299_1); (_loom_ord5_298299_2)]);(* end probe only *)
    match decide established forms with
    | Enter ->
      (* No ground: only now do the limits on what may run apply. *)
      pending_limits s;
      run s guard_calls call_plans observer out
    | Unsettled diagnostic ->
      (* No ground, and no entry either. Which of this text's own limits is
         named carries no meaning; one on what may run is named first. *)
      pending_limits s;
      raise (Malformed diagnostic)
    | Withheld diagnostic -> raise (Malformed diagnostic)
    | Refused ground ->
      (* A pre-entry report: no event, no witness, no cut and no projection. *)
      let report =
        match (if s.rule_mode || Option.is_some s.builtin_pool || Option.is_some s.reading then ground.located else ground.flat) with
        | Some report -> report
        | None -> fail "/rule_mode" "the pages define no report of this pre-entry fault for this trial's record convention"
      in
      let refused = obj ((let _loom_ord5_299406_0 = ("batch", str s.batch) in
                          let _loom_ord5_299406_1 = ("start", str s.id) in
                          [(_loom_ord5_299406_0); "kind", str "pre-entry"; "observer", str observer;
                          "report", report; (_loom_ord5_299406_1)])
                         @ (match s.reading with None -> [] | Some reading -> ["reading", str (reading_name reading)])) in
      emit out refused;
      (* B15 probe *) if Probe_switch.enabled && s.guard_mode then step "b15-pre-entry" ["record", refused] (* end probe *)
    | Several count ->
      bad "the start has %d pre-entry faults; the pages fix no order among them, so no report is defined" count
  with Malformed m ->
    prerr_endline ("program: " ^ m ^ !unknown_profile);
    exit 2

let main ~key ~observer document out =
  if !busy then invalid_arg "Program: reentry";
  busy := true; strict_output := false; unknown_profile := "";
  match evaluate ~key ~observer document out with
  | () -> busy := false
  | exception exn -> busy := false; raise exn
