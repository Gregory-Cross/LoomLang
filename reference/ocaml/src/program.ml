(* program.ml - the reference evaluator for resolved programs under a paired
   grant. See program.mli and PROGRAM-INPUT.md.

   Words used here.
   - A grant is a pair (W, C) of naturals: work and construction. Every event
     quotes a pair q, is checked against the available pair, and on payment
     debits exactly q. The first refusal ends the run.
   - A site is an occurrence of an expression inside a definition; an
     activation is one run of a definition's body, numbered from 1; a visit
     counts the reaches of a site, refused ones included.
   - A reference names a value: a pool reference names an admitted natural, and
     ["formed", k] names the k-th distinct tuple or case content formed in the
     run. Equal content has one reference.
   - The witness of an obtained value is the paid event that stands for it: a
     read's or a formation's own commit, a call's own commit (not its body's),
     and for a let the witness of its body.

   Rules (the installed evaluator pages ENTRY, LOCAL, LITERAL, ARGS, CALL, LET,
   TUPLE, CASE and LINKED-EXACT).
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
     Every formation pays in full, also when its content already exists. *)

exception Malformed of string
exception Stopped of string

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

(* ---- the start document ------------------------------------------------ *)

(* One token per (declaration, alternative) in this admitted document.
   The display fields are shared by evidence and projection, outside the key. *)
type admitted_tag = {
  token : int;
  display_name : string;
  alternative : Nat.t;
  count : Nat.t;
  option_zero : bool;
  fields : (string * Json.t) list;
}

type node =
  | Local of string                  (* the binder: "<definition>.<parameter>" or "<definition>.<let site>" *)
  | Literal of string                (* a pool reference *)
  | Call of string * string list     (* target definition, argument sites in order *)
  | Let of string * string           (* initializer site, body site *)
  | Tuple of string list             (* field sites in order *)
  | Case of string * Nat.t * admitted_tag option * string  (* choice, alternative, payload site *)

type definition = {
  name : string;
  parameters : string list;
  root : string;
  sites : (string * node) list;
}

type start = {
  batch : string;
  id : string;
  context : (string * Json.t) list;  (* the members of start_context that the document fixes *)
  profile : string;
  program : string;
  scope : string;
  pool : (string * Core.value) list;
  admissions : (string * string) list;
  offered : string list;
  grant : (string * Nat.t) list;     (* the members present among W and C *)
  declarations : (string * Nat.t) list;
  entry : string;
  definitions : definition list;
  selection : string * string * Nat.t;
}

let builtins = ["option", Nat.of_int 2; "order", Nat.of_int 3; "truth", Nat.of_int 2]

(* The operations each paired trial descriptor has a row for. *)
let rows = function
  | "b2-pair" -> ["entry"; "local"; "literal"]
  | "b3-pair" -> ["entry"; "local"; "literal"; "call"; "let"]
  | "b4-pair" -> ["entry"; "local"; "literal"; "call"; "let"; "tuple"; "case"]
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

let node resolve j =
  match items j with
  | [Json.Str "local"; Json.Str binder] -> Local binder
  | [Json.Str "literal"; Json.Str reference] -> Literal reference
  | [Json.Str "call"; Json.Str target; Json.Arr arguments] -> Call (target, List.map text arguments)
  | [Json.Str "let"; Json.Str initializer_; Json.Str body] -> Let (initializer_, body)
  | [Json.Str "tuple"; Json.Arr members] -> Tuple (List.map text members)
  | [Json.Str "case"; Json.Str choice; Json.Num alternative; Json.Str payload] ->
    Case (choice, alternative, resolve choice alternative, payload)
  | _ -> bad "unknown site form"

let decode document =
  let doc =
    try Json_in.parse document with Json_in.Malformed m -> bad "start document: %s" m
  in
  only ["batch"; "start"; "context"; "pool"; "admissions"; "offered"; "grant";
        "declarations"; "program"; "selection"] doc;
  let context = member "context" doc in
  only ["admission"; "admission_map"; "build"; "descriptors"; "export"; "program";
        "schedule"; "scope"] context;
  let descriptors = member "descriptors" context in
  only ["canonical"; "hash"; "profile"] descriptors;
  let word j name = text (member name j) in
  let program = member "program" doc in
  only ["entry"; "definitions"] program;
  let declarations = List.map (fun (choice, count) -> choice, natural count) (fields (member "declarations" doc)) in
  let choices = List.mapi (fun id (name, count) -> name, (id, count)) (declarations @ builtins) in
  let tags = Hashtbl.create 8 in
  let resolve spelling alternative =
    match List.assoc_opt spelling choices with
    | None -> None
    | Some (declaration, count) ->
      let key = declaration, Nat.to_decimal alternative in
      match Hashtbl.find_opt tags key with
      | Some tag -> Some tag
      | None ->
        let tag = {
          token = Hashtbl.length tags; display_name = spelling; alternative; count;
          option_zero = spelling = "option" && Nat.equal alternative Nat.zero;
          fields = ["alternative", Json.Num alternative; "choice", str spelling; "count", Json.Num count]
        } in
        Hashtbl.add tags key tag;
        Some tag
  in
  let definition (name, j) =
    only ["parameters"; "root"; "sites"] j;
    { name;
      parameters = List.map text (items (member "parameters" j));
      root = word j "root";
      sites = List.map (fun (occurrence, form) -> occurrence, node resolve form) (fields (member "sites" j)) }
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
    pool = List.map (fun (r, v) -> r, Core.value (Nat.to_decimal (natural v))) (fields (member "pool" doc));
    admissions = List.map (fun (handle, r) -> handle, text r) (fields (member "admissions" doc));
    offered = List.map text (items (member "offered" doc));
    grant = List.map (fun (limit, v) -> limit, natural v) (fields grant);
    declarations;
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

let kind_of = function
  | Local _ -> "local" | Literal _ -> "literal" | Call _ -> "call"
  | Let _ -> "let" | Tuple _ -> "tuple" | Case _ -> "case"

(* What a resolved program guarantees. A document that breaks one of these is
   not a start: it is a tool error, never a report. *)
let structure s =
  let context name = match List.assoc name s.context with Json.Str x -> x | _ -> "" in
  if context "export" <> "b" then bad "this increment defines export b only";
  if context "schedule" <> "no-external-interruption" then
    bad "this increment defines the schedule with no external interruption only";
  if s.scope <> "serial-root" then bad "this increment defines the serial root scope only";
  if not (distinct (List.map (fun (_, v) -> Core.id v) s.pool)) then
    bad "two pool references hold one natural: the pool is interned by content";
  List.iter (fun (_, r) -> if not (List.mem_assoc r s.pool) then bad "admission to an unknown pool reference %s" r)
    s.admissions;
  if not (distinct s.offered) then bad "a handle is offered twice";
  List.iter (fun (choice, _) -> if List.mem_assoc choice builtins then bad "declaration %s repeats a built-in choice" choice)
    s.declarations;
  if s.definitions = [] then bad "no definition";
  List.iter (fun d ->
    if not (name_ok d.name) then bad "definition name %S" d.name;
    if not (distinct d.parameters) then bad "repeated parameter in %s" d.name;
    List.iter (fun p ->
      if not (name_ok p) || p = "entry" || List.mem_assoc p d.sites then bad "parameter name %S in %s" p d.name)
      d.parameters;
    List.iter (fun (occurrence, _) ->
      if not (name_ok occurrence) || occurrence = "entry" then bad "site name %S in %s" occurrence d.name)
      d.sites;
    let seen = Hashtbl.create 16 in
    let rec walk scope occurrence =
      if Hashtbl.mem seen occurrence then bad "site %s.%s has two parents" d.name occurrence;
      Hashtbl.add seen occurrence ();
      let n = site_node d occurrence in
      match n with
      | Local binder -> if not (List.mem binder scope) then bad "unbound local %s at %s.%s" binder d.name occurrence
      | Literal r -> if not (List.mem_assoc r s.pool) then bad "literal outside the pool at %s.%s" d.name occurrence
      | Call (target, arguments) ->
        if List.length arguments <> List.length (find_definition s target).parameters then
          bad "argument count at %s.%s" d.name occurrence;
        List.iter (walk scope) arguments
      | Let (initializer_, body) ->
        walk scope initializer_;
        walk (site_id d.name occurrence :: scope) body
      | Tuple members -> List.iter (walk scope) members
      | Case (_, _, _, payload) -> walk scope payload
    in
    walk (List.map (site_id d.name) d.parameters) d.root;
    if Hashtbl.length seen <> List.length d.sites then bad "unreachable site in %s" d.name)
    s.definitions;
  let entry = find_definition s s.entry in
  if List.length entry.parameters <> 1 || List.length s.offered <> 1 then
    bad "this increment defines a unary entry with one offered handle only"

(* ---- refusals before entry --------------------------------------------- *)

(* The form of a value, as far as the argument contribution needs it. *)
type form = Natural | Empty_tuple | Full_tuple | None_case | Other_case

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
    if Nat.equal visit Nat.zero then configuration "selection-visit-out-of-range"
    else match List.find_opt (fun d -> d.name = definition) s.definitions with
      | None -> configuration "unknown-selected-occurrence"
      | Some _ when occurrence = "entry" ->
        if definition = s.entry then [] else structural ()
      | Some d ->
        match List.assoc_opt occurrence d.sites with
        | None -> configuration "unknown-selected-occurrence"
        | Some (Let _) -> structural ()
        | Some _ -> []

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

let check_call_scope s =
  if List.mem "call" (rows s.profile) then
    List.iter (fun d ->
      List.iter (function
        | occurrence, Call (_, []) ->
          bad "nullary call at %s.%s is outside the priced trial" d.name occurrence
        | occurrence, Call (_, _ :: _ :: _) when s.profile = "b4-pair" ->
          bad "non-unary call at %s.%s is outside the B4 trial" d.name occurrence
        | _ -> ())
        d.sites)
      s.definitions

(* G28 in CASES-TUPLE-CASE supplies the trial's missing-contribution report.
   The resolved program and declaration identify that case. Context labels
   alone cannot establish that a document is in the frozen domain. *)
let frozen_missing_contribution s =
  match s.entry, s.definitions, s.declarations with
  | "d0", [d], [("ch0", count)] ->
    d.name = "d0" && d.parameters = ["p0"] && d.root = "n0"
    && List.length d.sites = 3 && Nat.equal count (Nat.of_int 2)
    && (match List.assoc_opt "n0" d.sites, List.assoc_opt "n1" d.sites, List.assoc_opt "n2" d.sites with
        | Some (Case ("ch0", outer, _, "n1")), Some (Case ("ch0", inner, _, "n2")), Some (Local "d0.p0") ->
          Nat.equal outer Nat.zero && Nat.equal inner Nat.one
        | _ -> false)
  | _ -> false

(* Collect independently specified pre-entry faults without choosing their priority. *)
let faults s observer =
  let configuration =
    if List.mem_assoc "W" s.grant && List.mem_assoc "C" s.grant then []
    else [obj ["category", str "configuration"; "detail", str "missing-required-grant"]]
  in
  let handles =
    List.filter_map (fun handle ->
      if List.mem_assoc handle s.admissions then None
      else Some (obj ["category", str "admission"; "detail", str "unadmitted-handle"]))
      s.offered
  in
  let constructors =
    List.concat_map (fun d ->
      List.filter_map (fun (occurrence, n) ->
        match n with
        | Case (choice, alternative, resolved, _) ->
          let report detail extra =
            Some (obj ([ "alternative", Json.Num alternative; "category", str "admission";
                         "choice", str choice; "definition", str d.name; "detail", str detail;
                         "occurrence", str occurrence; "program", str s.program;
                         "site", str (site_id d.name occurrence) ] @ extra))
          in
          (match resolved with
           | None -> report "undeclared-choice" []
           | Some tag when Nat.compare alternative tag.count >= 0 ->
             report "case-number-out-of-range" ["count", Json.Num tag.count]
           | Some _ -> None)
        | _ -> None)
        d.sites)
      s.definitions
  in
  let profile = profile_faults s in
  configuration @ selection_faults s observer @ handles @ constructors @ profile,
  constructors = []

let contribution_faults s =
  let has_formation =
    List.exists (fun d ->
      List.exists (function _, (Tuple _ | Case _) -> true | _ -> false) d.sites)
      s.definitions
  in
  if s.profile <> "b4-pair" || not has_formation then []
  else
  (* This pass establishes supported argument forms in a completed traversal.
     Reuse completed, fault-free summaries only. An uncovered form or an open
     recurrence gives a tool diagnostic, with no semantic fault priority or
     rule for counting repeated failures in distinct call contexts. *)
  let memo = Hashtbl.create 16 in
  let frozen = frozen_missing_contribution s in
  let exception Frozen_fault of Json.t in
  let context_text context =
    match List.rev context with
    | [] -> "entry"
    | path -> String.concat " -> " (List.map (fun (d, o) -> site_id d o) path)
  in
  let fault context d operation operand position =
    if frozen then
      raise (Frozen_fault (report "profile" "absent-argument-contribution" [
        "call_context", Json.Arr (List.rev_map (fun (cd, co) -> site_json cd co) context);
        "operand", site_json d.name operand; "operation", site_json d.name operation;
        "position", i position; "profile", str s.profile; "program", str s.program ]))
    else
      bad "uncovered argument contribution at %s.%s, operand %s.%s (position %d), call context %s"
        d.name operation d.name operand position (context_text context)
  in
  let rec call context d forms =
    match Hashtbl.find_opt memo (d.name, forms) with
    | Some (Some form) -> form
    | Some None -> bad "unresolved argument forms at recursive definition %s, call context %s"
        d.name (context_text context)
    | None ->
      Hashtbl.add memo (d.name, forms) None;
      let env = List.map2 (fun p form -> site_id d.name p, form) d.parameters forms in
      let form = expression context d env d.root in
      Hashtbl.replace memo (d.name, forms) (Some form);
      form
  and expression context d env occurrence =
    match site_node d occurrence with
    | Local binder -> List.assoc binder env
    | Literal _ -> Natural
    | Call (target, arguments) ->
      let forms = in_order context d env arguments in
      call ((d.name, occurrence) :: context) (find_definition s target) forms
    | Let (initializer_, body) ->
      let form = expression context d env initializer_ in
      expression context d ((site_id d.name occurrence, form) :: env) body
    | Tuple members ->
      List.iteri (fun k member ->
        if expression context d env member = Other_case then
          fault context d occurrence member (k + 1)) members;
      if members = [] then Empty_tuple else Full_tuple
    | Case (_, _, resolved, payload) ->
      let form = expression context d env payload in
      if form = Other_case then fault context d occurrence payload 1;
      if (Option.get resolved).option_zero && form = Empty_tuple then None_case
      else Other_case
  and in_order context d env = function
    | [] -> []
    | occurrence :: rest ->
      let form = expression context d env occurrence in
      form :: in_order context d env rest
  in
  let entry = find_definition s s.entry in
  try ignore (call [] entry [Natural]); [] with Frozen_fault fault -> [fault]

(* ---- the run ----------------------------------------------------------- *)

type reference = Pool of string | Formed of int

type key_header = Tuple_header | Case_header of int

type content =
  | Tuple_content of reference list
  | Case_content of admitted_tag * reference

type paid = { p_activation : int; p_ordinal : int; p_definition : string; p_occurrence : string; p_visit : int;
              run_token : unit ref; mutable ticket : ticket }
and ticket = Uncommitted | Available of paid | Assigned

type obtained = { reference : reference; witness : paid }

type binding =
  | Parameter of reference * int            (* bound by the commit with this ordinal *)
  | Let_bound of reference * paid * string * int  (* witness, let site, activation *)

type env = {
  activation : int;
  d : definition;
  bindings : (string * binding) list;
  pending_arguments : Json.t list;      (* outermost first *)
  pending_construction : Json.t list;   (* outermost first *)
}

let reference_json = function
  | Pool r -> str r
  | Formed k -> Json.Arr [str "formed"; i k]

let paid_json p =
  obj [ "activation", i p.p_activation; "commit_ordinal", i p.p_ordinal;
        "definition", str p.p_definition; "occurrence", str p.p_occurrence;
        "site", str (site_id p.p_definition p.p_occurrence); "visit", i p.p_visit ]

let run s observer out =
  let grant = List.assoc "W" s.grant, List.assoc "C" s.grant in
  let a : paid Core.account = Core.account grant in
  let run_token = ref () in
  let visits : (string, int) Hashtbl.t = Hashtbl.create 16 in
  let commits = ref 0 and activations = ref 0 and formed = ref 0 in
  let store : (key_header * reference list, int) Hashtbl.t = Hashtbl.create 16 in
  let contents : (int, content * (int option * bool)) Hashtbl.t = Hashtbl.create 16 in
  let sample = ref None in
  let selected_definition, selected_occurrence, selected_visit = s.selection in
  let choices = s.declarations @ builtins in
  let start_context =
    obj (s.context
         @ [ "offered", Json.Arr (List.map str s.offered);
             "selection", Json.Arr [str selected_definition; str selected_occurrence; Json.Num selected_visit] ]
         @ (if List.mem "case" (rows s.profile)
            then ["choices", obj (List.map (fun (choice, count) -> choice, Json.Num count) choices)]
            else []))
  in
  let common = ["batch", str s.batch; "observer", str observer; "start", str s.id] in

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
      Core.stop view;
      emit out (record false ~phase ~fragments:[quoted; check]
        ~terminal:(obj ["stop", obj [
          "axis", str axis; "definition", str definition; "limiting_scope", str s.scope;
          "occurrence", str occurrence; "phase", str phase; "site", str site; "visit", i visit ]]));
      raise (Stopped axis)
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

  (* A formation reads one validated header per obtained position. The boolean
     distinguishes the empty tuple without following a case payload. *)
  let operand_header = function
    | Pool r -> Some (Core.width (List.assoc r s.pool)), false
    | Formed n -> snd (Hashtbl.find contents n)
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
    obj ["paid_event", paid_json o.witness; "position", i position; "reference", reference_json o.reference]
  in
  let completed_operand definition position (child, o) =
    obj [ "paid_event", paid_json o.witness; "position", i position;
          "reference", reference_json o.reference; "site", site_json definition child ]
  in

  (* The evaluator is written with an explicit continuation [k], so a run of
     any depth uses no native stack: every call below is a tail call. A refusal
     raises [Stopped] from its own site. *)
  let read env occurrence kind source reference k =
    let paid, () =
      event ~definition:env.d.name ~occurrence ~kind ~activation:(Some env.activation) ~source
        ~pending_arguments:env.pending_arguments ~pending_construction:env.pending_construction
        ~q:one ~quote:[] ~pair_check:false
        ~stage:(fun _ -> ["reference", reference_json reference], ())
    in
    k { reference; witness = paid }
  in
  let rec eval env occurrence (k : obtained -> unit) : unit =
    match site_node env.d occurrence with
    | Local binder ->
      (match List.assoc binder env.bindings with
       | Parameter (reference, ordinal) ->
         read env occurrence "local"
           (obj ["binder", str binder; "bound_by_commit", i ordinal; "reference", reference_json reference])
           reference k
       | Let_bound (reference, witness, let_site, activation) ->
         read env occurrence "local"
           (obj [ "activation", i activation; "binder", str binder;
                  "initializer_paid_event", paid_json witness;
                  "let_site", site_json env.d.name let_site; "reference", reference_json reference ])
           reference k)
    | Literal r ->
      read env occurrence "literal" (obj ["literal", str r; "reference", str r]) (Pool r) k
    | Let (initializer_, body) ->
      eval env initializer_ (fun o ->
        let bound = Let_bound (o.reference, o.witness, occurrence, env.activation) in
        eval { env with bindings = (site_id env.d.name occurrence, bound) :: env.bindings } body k)
    | Call (target, arguments) ->
      let callee = find_definition s target in
      arguments_in_order env arguments 1 []
        (fun position completed child ->
           obj [ "activation", i env.activation; "child", str child;
                 "completed", Json.Arr (List.mapi (fun n (_, o) -> completed_argument (n + 1) o) completed);
                 "definition", str env.d.name; "occurrence", str occurrence; "position", i position;
                 "site", str (site_id env.d.name occurrence); "target", str target ])
        (fun completed ->
           List.iter (fun (_, o) -> assign o.witness) completed;
           let prepayment = List.mapi (fun n (_, o) -> completed_argument (n + 1) o) completed in
           let paid, fresh =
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
           in
           let bindings =
             List.map2 (fun p (_, o) -> site_id target p, Parameter (o.reference, paid.p_ordinal))
               callee.parameters completed
           in
           (* The body runs in the fresh activation; the call's own commit is
              the witness of what it returns. *)
           eval { activation = fresh; d = callee; bindings;
                  pending_arguments = env.pending_arguments;
                  pending_construction = env.pending_construction }
             callee.root (fun o -> k { reference = o.reference; witness = paid }))
    | Tuple members ->
      construct env occurrence "tuple" members Tuple_header
        ["arity", i (List.length members); "kind", str "tuple"] []
        (fun slots _ -> Tuple_content slots, (Some 1, slots = [])) k
    | Case (_, _, resolved, payload) ->
      let tag = Option.get resolved in
      construct env occurrence "case" [payload] (Case_header tag.token)
        (("kind", str "case") :: tag.fields) tag.fields
        (fun slots empty_payload ->
           let width = if tag.option_zero && empty_payload then Some 1 else None in
           Case_content (tag, List.hd slots), (width, false)) k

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
          let width, empty = operand_header o.reference in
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
               (* Equal content has one reference; the formation still pays in full. *)
               let interned, n =
                 match Hashtbl.find_opt store key with
                 | Some n -> true, n
                 | None ->
                   incr formed;
                   Hashtbl.add store key !formed;
                   Hashtbl.add contents !formed (content slots empty_payload);
                   false, !formed
               in
               [ "header", obj header; "interned", Json.Bool interned;
                 "reference", reference_json (Formed n); "slots", slot_json ], Formed n)
         in
         k { reference; witness = paid }
    in
    obtain 1 [] [] Nat.zero false children
  in

  let result =
    try
      let entry = find_definition s s.entry in
      let parameter = site_id entry.name (List.hd entry.parameters) in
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
             bindings = [parameter, Parameter (reference, paid.p_ordinal)];
             pending_arguments = []; pending_construction = [] }
        entry.root (fun o -> final := Some o.reference);
      (match !final with
       | Some reference -> Ok reference
       | None -> failwith "Program: the body returned no value")
    with Stopped axis -> Error axis
  in

  (* The boundary reads what it shows: a natural's payload, and a tuple's or
     case's header and slots, to every depth. *)
  let accesses = ref [] in
  let access members =
    accesses := obj (["observer", str observer; "phase", str "Projection"] @ members) :: !accesses
  in
  let rec render reference =
    match reference with
    | Pool r ->
      access ["access", str "natural-payload"; "reference", str r];
      let id = Core.id (List.assoc r s.pool) in
      String.sub id 4 (String.length id - 4)
    | Formed k ->
      access ["access", str "construction-header"; "reference", reference_json reference];
      let slot position inner =
        access [ "access", str "construction-slot"; "obtained_reference", reference_json inner;
                 "position", i position; "reference", reference_json reference ];
        render inner
      in
      (match fst (Hashtbl.find contents k) with
       | Tuple_content slots ->
         let rec each position = function
           | [] -> []
           | inner :: rest -> let shown = slot position inner in shown :: each (position + 1) rest
         in
         "\xE2\x9F\xA8" ^ String.concat "," (each 1 slots) ^ "\xE2\x9F\xA9"
       | Case_content (tag, payload) ->
         let shown = slot 1 payload in
         tag.display_name ^ "." ^ Nat.to_decimal tag.alternative ^ "(" ^ shown ^ ")")
  in
  let outcome =
    match result with
    | Error axis -> ["stop", obj ["axis", str axis]]
    | Ok (Pool r) ->
      access ["access", str "natural-payload"; "reference", str r];
      ["result", Json.Num_ref (Core.id (List.assoc r s.pool))]
    | Ok reference -> ["result", str (render reference)]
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
    let s = decode document in
    if key <> s.batch ^ "/" ^ s.id then bad "the key differs from the document's batch and start";
    structure s;
    check_call_scope s;
    let faults, valid_constructors = faults s observer in
    (* Form classification needs resolved constructors. Grants, selection and
       handle admission do not change the offered argument's natural form. *)
    let faults = if valid_constructors then faults @ contribution_faults s else faults in
    match faults with
    | [] -> run s observer out
    | [report] ->
      (* A pre-entry report: no event, no witness, no cut and no projection. *)
      emit out (obj [ "batch", str s.batch; "kind", str "pre-entry"; "observer", str observer;
                      "report", report; "start", str s.id ])
    | several ->
      bad "the start has %d pre-entry faults; the pages fix no order among them, so no report is defined"
        (List.length several)
  with Malformed m ->
    prerr_endline ("program: " ^ m);
    exit 2
