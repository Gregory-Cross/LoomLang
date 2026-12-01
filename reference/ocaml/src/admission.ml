(* Situated judgments on supplied premises, ADMISSION and EVIDENCE. This
   reader has no evaluator, meter, or operation for running a supplied test. *)
open Json

let error why = invalid_arg ("admission: " ^ why)
let str x = Str x
let num i = Num (Nat.of_int i)
let fields = function Dict f -> f | _ -> error "expected object"
let array = function Arr xs -> xs | _ -> error "expected array"
let text = function Str s -> s | _ -> error "expected string"
let object_ f = Dict (List.sort (fun (a,_) (b,_) -> String.compare a b) f)
let rec sorted = function
  | Dict f -> object_ (List.map (fun (k,v) -> k, sorted v) f)
  | Arr xs -> Arr (List.map sorted xs)
  | v -> v
let find o k = List.assoc_opt k (fields o)
let get o k = match find o k with Some v -> v | None -> error ("missing " ^ k)
let string o k = text (get o k)
let kind k = "kind", Str k
let index = function
  | Num n -> (match int_of_string_opt (Nat.to_decimal n) with
      | Some i -> i | None -> error "position outside local tool range")
  | _ -> error "expected position"
let natural x = match Nat.of_decimal x with Some n -> Num n | None -> error "invalid natural literal"
let value spelling =
  let left = "⟨" and right = "⟩" in
  if String.starts_with ~prefix:left spelling && String.ends_with ~suffix:right spelling then
    let body = String.sub spelling (String.length left)
      (String.length spelling - String.length left - String.length right) in
    let parts = if body = "" then [] else String.split_on_char ',' body in
    object_ ["tuple", Arr (List.map natural parts)]
  else natural spelling
let write chan json =
  let buf = Buffer.create 256 in
  Json.add_to_buffer buf json;
  Buffer.add_char buf '\n';
  output_string chan (Buffer.contents buf)
let keyed keys vs = if List.length keys <> List.length vs then error "arity mismatch" else List.combine keys vs
let require_unique keys =
  if List.length (List.sort_uniq compare keys) <> List.length keys then error "duplicate resolved identity"
let site k occurrence more = object_ (kind k :: ("occurrence", Str occurrence) :: more)
let variable id = object_ [kind "variable"; "binder", Str id]
let literal v sort = object_ [kind "literal"; "sort",sort; "value",v]
let member term sort = object_ [kind "member"; "node",term; "sort",sort]
let context base bindings = object_ ["base",base; "bindings",object_ bindings]

(* Within one context, free variables retain their resolved identity. When
   a substituted term contains a binder, compare its locals by depth and
   position, irrespective of their labels or the occurrence used to print it. *)
let same_node left right =
  let rec bound_position id depth = function
    | [] -> None
    | names::outer ->
        let rec find_position pos = function
          | [] -> bound_position id (depth+1) outer
          | n::rest -> if n = id then Some (depth,pos) else find_position (pos+1) rest
        in find_position 0 names
  in
  let rec equivalent lscope rscope a b =
    match a,b with
    | Dict left, Dict right ->
        (match find a "kind", find b "kind" with
         | Some (Str "abstraction"), Some (Str "abstraction") ->
             (match find a "parameters", find b "parameters", find a "body", find b "body" with
              | Some (Arr ls), Some (Arr rs), Some lbody, Some rbody ->
                  List.length left = 3 && List.length right = 3 && List.length ls = List.length rs &&
                  List.for_all (function Str _ -> true | _ -> false) rs &&
                  List.length (List.sort_uniq compare rs) = List.length rs &&
                  equivalent (ls::lscope) (rs::rscope) lbody rbody
              | _ -> false)
         | Some (Str "variable"), Some (Str "variable") ->
             (match find a "binder",find b "binder" with
              | Some (Str _ as l), Some (Str _ as r) ->
                  List.length left = 2 && List.length right = 2 &&
                  (match bound_position l 0 lscope, bound_position r 0 rscope with
                   | None,None -> l = r | Some i,Some j -> i = j | _ -> false)
              | _ -> false)
         | _ -> List.length left = List.length right &&
                List.for_all2 (fun (k,v) (other,w) -> k = other && equivalent lscope rscope v w) left right)
    | Arr ls, Arr rs -> List.length ls = List.length rs && List.for_all2 (equivalent lscope rscope) ls rs
    | _ -> a = b
  in left = right || equivalent [] [] left right

type item =
  | Placement
  | Literal of Json.t * Json.t (* value, target *)
  | Member of Json.t * Json.t (* checked sort, target *)
type entry = { visit:int list; item:item; loc:Json.t; ctx:Json.t; generated:(string * Json.t) list }
type checked = {term:Json.t; sort:Json.t option}
let evaluate ~key ~observer bytes =
  let doc = sorted (Json_in.parse bytes) in
  let start = string doc "start" and track = string doc "track" and variant = string doc "variant" in
  let paper = match track with "paper" -> true | "direct" -> false | _ -> error "track" in
  if observer <> "record" && observer <> "report" then error "observer";
  if string doc "family" <> "B16" || key <> String.concat "/" [string doc "edition";"B16";start;variant;track]
  then error "purchase key";
  let common = get doc "common" in
  if string common "mode" <> "admission-only" || string common "build" <> "B0" ||
     string common "theory" <> "T1" || get common "slice" <> num 1 ||
     string common "schedule" <> "admission-only-no-interruption" then error "admission domain";
  let build = string common "build" and theory = get common "theory" in
  let prog = get doc "program" and program_id = get doc "program_id" in
  let root = string prog "root" and nodes = get prog "nodes" in
  let sorts = get doc "sorts" and signatures = get doc "signatures" in
  let tests = get doc "membership_tests"  in
  let mapping = match string doc "tuple_mapping" with "supplied" -> true | "absent" -> false | _ -> error "tuple mapping" in
  if start = "G30" &&
     ((variant = "mapping-present" && not mapping) || (variant = "mapping-absent" && mapping))
  then error "G30 variant contradicts tuple_mapping";
  let decl def = object_ ["theory",theory;"position",get def "position"] in
  require_unique (List.map (fun (_,d) -> index (get d "position")) (fields sorts @ fields signatures));
  let sort_id sort = List.find (fun (_,d) -> decl d = get sort "declaration") (fields sorts) |> fst in
  if Probe_switch.enabled then Probe_switch.admission_start (key,observer);
  let rec resolve earlier = function
    | Str id | Arr [Str "sort"; Str id] -> family id []
    | Arr [Str "apply"; Str id; Arr args] -> family id (List.map (expression earlier) args)
    | _ -> error "unsupported resolved sort"
  and family id indices =
    let d = get sorts id in
    if index (get d "indices") <> List.length indices then error "sort arity";
    object_ ["declaration",decl d;"indices",Arr indices]
  and expression earlier = function
    | Arr [Str "arg"; n] -> (match List.nth_opt earlier (index n) with
        | Some (Some t) -> t | Some None -> raise Not_found | None -> error "forward parameter reference")
    | Arr [Str "lit"; Str v; sort] -> literal (value v) (resolve earlier sort)
    | Arr [Str "app"; Str id; Arr args] ->
        if index (get (get (get doc "index_symbols") id) "arity") <> List.length args then error "index arity";
        object_ [kind "index-application";"symbol",object_ ["theory",theory;"index_symbol",Str id];
          "arguments",Arr (List.map (expression earlier) args)]
    | _ -> error "unsupported index term"
  in
  (* An unformable earlier argument can leave a dependent target unknown.
     Keep walking other positions: they may still generate situated rows. *)
  let target earlier expr = try Some (resolve earlier expr) with Not_found -> None in
  let inventory = ref [] and ordinal = ref 0 and profiles = ref [] in
  let emit visit scope loc item body =
    let ctx = Probe_switch.scope_context scope in
    incr ordinal;
    let generated = ["ordinal",num !ordinal;"context",ctx;"site",loc] @ body in
    inventory := {visit;item;ctx;loc;generated} :: !inventory;
    if Probe_switch.enabled then Probe_switch.admission_step ("inventory-append",
      object_ (("visit",Arr (List.rev_map num visit)) :: generated))
  in
  let generate_member visit ctx loc term checked target =
    match checked,target with
    | Some actual, Some expected ->
        emit visit ctx loc (Member(actual,expected))
          ["statement",member term expected;"checked_sort",actual]
    | _ -> ()
  in
  let visits = ref 0 in
  let rec walk path visit scope id =
    let ctx = Probe_switch.scope_context scope in
    incr visits;
    if !visits > 200_000 || List.length path > 128 then error "CAPPED occurrence walk";
    if List.mem id path then error "cyclic occurrence";
    let path = id :: path in
    match get nodes id with
    | Arr [Str "var"; Str binder] ->
        let sort = get (get ctx "bindings") binder in
        if Probe_switch.enabled then Probe_switch.scoped_step (scope,fun origins ->
          "binder-read",object_ ["site",Str id;"binder",Str binder;"context",ctx;"sort",sort;"origin",get origins binder]);
        Some {term=variable binder;sort=Some sort}
    | Arr [Str "lit"; Str v; expr] ->
        let sort = resolve [] expr and v = value v in
        let term = literal v sort in
        emit visit scope (site "literal" id []) (Literal(v,sort))
          ["statement",term];
        Some {term;sort=Some sort}
    | Arr [Str "bind";_;_] ->
        emit visit scope (site "binder" id []) Placement ["placement",Str "binder-outside-permitted-place"];
        None
    | Arr [Str "app"; Str f; Arr ids] ->
        let signature = get signatures f in
        let arguments = keyed (array (get signature "parameters")) ids in
        let rec children earlier terms position = function
          | [] ->
              if List.for_all Option.is_some terms then
                Some {term=object_ [kind "application";"symbol",decl signature;
                      "arguments",Arr (List.rev_map Option.get terms)];
                      sort=target earlier (get signature "result")}
              else None
          | (param,child)::rest ->
              let child_id = text child and expr = get param "sort" in
              let term = match expr,get nodes child_id with
                | Arr [Str "profile"; Arr parameters; result], Arr [Str "bind"; Arr locals; Str body] ->
                    if List.mem child_id path then error "cyclic binder occurrence";
                    let bound = List.map (fun (name,par) ->
                      child_id ^ "." ^ text name, resolve earlier (get par "sort")) (keyed locals parameters) in
                    let bindings = fields (get ctx "bindings") @ bound in
                    require_unique (List.map fst bindings);
                    let view = context (get ctx "base") bindings in
                    let inner = if Probe_switch.enabled then Probe_switch.child_scope (view,scope,fun origins ->
                      let locals = List.mapi (fun i (wire,_) ->
                        wire,object_ [kind "profile";"site",child;"position",num (i+1)]) bound in
                      object_ (fields origins @ locals)) else Probe_switch.plain_scope view in
                    let profile = object_ ["multiplicity",Str "unspecified";"site",child;
                                            "subject",Str "bound-parameter-profile"] in
                    profiles := profile :: !profiles;
                    if Probe_switch.enabled then Probe_switch.scoped_step (inner,fun origins ->
                      "profile-extend",object_ ["context",view;"origins",origins;"profile",profile]);
                    (match walk (child_id::path) (0::position::visit) inner body with
                     | None -> None
                     | Some b ->
                         generate_member (0::position::visit) inner (site "bound-body" body ["binder_site",child])
                           b.term b.sort (target earlier result);
                         Some (object_ [kind "abstraction";"parameters",Arr (List.map (fun (id,_) -> Str id) bound);
                                        "body",b.term]))
                | Arr (Str "profile"::_), _ -> error "expected bound argument"
                | _ -> match walk path (position::visit) scope child_id with
                    | None -> None
                    | Some c ->
                        generate_member (position::visit) scope (site "argument" id ["position",num position;"argument_site",child])
                          c.term c.sort (target earlier expr);
                        Some c.term
              in children (earlier @ [term]) (term::terms) (position+1) rest
        in children [] [] 1 arguments
    | _ -> error "unsupported occurrence"
  in
  let enter scope =
    if Probe_switch.enabled then Probe_switch.scoped_step (scope,fun origins ->
      "context-enter",object_ ["context",Probe_switch.scope_context scope;"origins",origins])
  in
  (match string prog "form" with
   | "term" ->
       let bindings = List.map (fun b -> "ctx." ^ string b "binder", resolve [] (get b "sort"))
           (array (get doc "context")) in
       require_unique (List.map fst bindings);
       let base = get prog "context" in
       let view = context base bindings in
       let scope = if Probe_switch.enabled then Probe_switch.initial_scope (view,fun () ->
         object_ (List.map (fun b -> let id = get b "binder" in
           "ctx." ^ text id,object_ [kind "context-entry";"base",base;"binder",id])
           (array (get doc "context")))) else Probe_switch.plain_scope view in
       enter scope;
       ignore (walk [] [] scope root)
   | "rule" ->
       let rule = get prog "rule" in
       let signature = get signatures (string rule "symbol") in
       let bindings, terms = List.fold_left (fun (bindings,terms) (p,par) ->
         let id = text p in
         (match get nodes id with Arr [Str "pvar"; Str _] -> () | _ -> error "pattern form");
         (id,resolve terms (get par "sort"))::bindings, terms @ [Some (variable id)])
         ([],[]) (keyed (array (get rule "patterns")) (array (get signature "parameters"))) in
       require_unique (List.map fst bindings);
       let view = context (object_ ["rule_of",decl signature]) bindings in
       let ctx = if Probe_switch.enabled then Probe_switch.initial_scope (view,fun () ->
         object_ (List.mapi (fun i pattern -> text pattern,
           object_ [kind "pattern";"definition",decl signature;"site",pattern;"position",num (i+1)])
           (array (get rule "patterns")))) else Probe_switch.plain_scope view in
       enter ctx;
       (match walk [] [] ctx root with None -> () | Some c ->
          generate_member [] ctx (site "rule-result" root []) c.term c.sort (target terms (get signature "result")))
   | _ -> error "subject form");
  let inventory = List.rev !inventory in
  let base_fields = ["batch",Str "B16";"start",Str start;"observer",Str observer;
    "variant",Str variant;"track",Str track] in
  let output k fields = write stdout (object_ (kind k :: base_fields @ fields)) in
  let private_row transition row = output "private-admission" (("transition",Str transition)::row) in
  List.iter (fun entry -> private_row "generate" entry.generated) inventory;
  let records = List.map (function Arr [Str id;r] -> id,r | _ -> error "store entry")
      (array (get doc "store")) in
  require_unique (List.map fst records);
  let owned r =
    let origin = get r "origin" in
    get r "build" = get origin "made_by" &&
      (string origin "made_by" = build || List.mem (Str build) (array (get origin "replayed_by")))
  in
  let manifest_premises = get doc "manifest_qualifications" in
  let qualified id = match find manifest_premises id with
    | Some (Str "supplied-premise") -> true
    | None | Some (Str "unavailable") -> false | _ -> error "manifest qualification" in
  let evidence id r role counted extra =
    let qualification = if qualified id then "supplied-premise" else "unavailable" in
    object_ (fields r @
      ["id",Str id;"manifest",Str ("M(" ^ id ^ ")");"manifest_qualification",Str qualification;
       "role",Str role;"counted",Bool counted] @ extra)
  in
  let reason why = object_ ["reason",Str why] in
  (* The generation walk records each visit by its argument positions in
     reverse order; zero descends into a bound body. An omitted visit is
     usable only when the other scoped locator components select one visit. *)
  let visit_route e loc =
    let open Probe_switch in
    match find loc "visit" with
    | Some path ->
        if path = Arr (List.rev_map num e.visit) then Selected else (if enabled then Visit else Miss)
    | None ->
        let context = find loc "context" in
        let rec first_competitor = function
          | [] -> Selected
          | other::rest ->
              if other.loc = e.loc && other.visit <> e.visit &&
                 (match context with None -> true | Some ctx -> same_node other.ctx ctx)
              then (if enabled then Ambiguous_visit (List.assoc "ordinal" other.generated) else Miss)
              else first_competitor rest
        in first_competitor inventory
  in
  let same_receipts e checked target =
    List.filter_map (fun (id,r) ->
      let open Probe_switch in
      let route =
        if string r "kind" <> "same-run" then (if enabled then Evidence_kind else Miss)
        else if string r "method" <> "same" then (if enabled then Method else Miss)
        else let loc = get r "locator" in
          if string loc "kind" <> "member" then (if enabled then Locator_kind else Miss)
          else if get loc "program" <> program_id then (if enabled then Program_id else Miss)
          else if get loc "site" <> e.loc then (if enabled then Site else Miss)
          else if not (same_node e.ctx (get loc "context")) then (if enabled then Context else Miss)
          else let visit = visit_route e loc in
          if visit <> Selected then visit
          else if not (same_node checked (get loc "checked_sort")) then (if enabled then Checked_sort else Miss)
          else if not (same_node target (get loc "sort")) then (if enabled then Target_sort else Miss)
          else if not (same_node (List.assoc "statement" e.generated) (get loc "statement"))
          then (if enabled then Statement else Miss)
          else Selected
      in
      if enabled then admission_candidate (id,e.generated,e.visit,route);
      if route <> Selected then None else
        let counted = owned r && qualified id && string (get r "end") "kind" = "affirmative" in
        let row = if counted then evidence id r "membership-same" true ["reading",Str "yes"]
          else evidence id r "nonqualifying-run" false [] in
        if Probe_switch.enabled then Probe_switch.admission_step ("evidence-inspected",
          (object_ ["site",e.loc;"record",row]));
        Some row) records
  in
  let read_literal e v sort account =
    let account_kind = string account "kind" in
    let inspect (id,r) =
      let open Probe_switch in
      let check = string r "kind" = "check-run" in
      let route =
        if check && find account "check" = None ||
           not check && (string r "kind" <> "finite-comparison" || find account "values" = None)
        then (if enabled then Evidence_kind else Miss)
        else if check && find account "check" <> Some (get r "method") then (if enabled then Method else Miss)
        else let loc = get r "locator" in
          if string loc "kind" <> "literal" then (if enabled then Locator_kind else Miss)
          else if get loc "program" <> program_id then (if enabled then Program_id else Miss)
          else if get loc "site" <> get e.loc "occurrence" then (if enabled then Site else Miss)
          else let located_sort = match get loc "sort" with
            | Dict _ as resolved -> resolved | expr -> resolve [] expr in
            if not (same_node sort located_sort) then (if enabled then Target_sort else Miss)
            else if not (Option.fold ~none:true ~some:(same_node v) (find loc "value"))
            then (if enabled then Value else Miss)
            else if not (Option.fold ~none:true ~some:(same_node e.ctx) (find loc "context"))
            then (if enabled then Context else Miss)
            else visit_route e loc
      in
      if enabled then admission_candidate (id,e.generated,e.visit,route);
      if route <> Selected then None else
        let owned_run = owned r and admissible = qualified id in
        let row = if check && account_kind = "finite-and-check" then
            evidence id r "checker-output-only" false ["agreement_claim",Str "owed";
              "owned_or_replayed",Bool owned_run]
          else if not (admissible && owned_run) then evidence id r "nonqualifying-run" false []
          else
            let ending = get r "end" in
            let reading,missing = match check,string ending "kind" with
              | true,"accepted" -> "yes",None | true,"rejected" -> "no",None
              | true,"allowance-stop" ->
                  let axis = string ending "axis" in
                  if axis <> "work" && axis <> "construction" then error "allowance axis";
                  "unknown",Some (object_ ["reason",Str "cutoff";"axis",Str axis])
              | false,"completed" ->
                  (if List.mem v (array (get account "values")) then "yes" else "no"),None
              | false,"unfinished" -> "unknown",Some (reason "comparison unfinished")
              | _ -> error "invalid end for account" in
            evidence id r "literal-membership" true (("reading",Str reading)::
              (match missing with Some x -> ["missing",x] | None -> [])) in
        if Probe_switch.enabled then Probe_switch.admission_step ("evidence-inspected",
          (object_ ["site",e.loc;"record",row]));
        Some row
    in
    let rows = List.filter_map inspect records in
    let counted = List.filter (fun row -> get row "counted" = Bool true) rows in
    let has status = List.exists (fun row -> string row "reading" = status) counted in
    let reading,missing = match has "yes",has "no" with
      | true,true -> "conflict",[] | true,false -> "yes",[] | false,true -> "no",[]
      | false,false -> "unknown",(if counted = [] then [reason "no counted run"]
                                  else List.filter_map (fun row -> find row "missing") counted) in
    reading,missing,rows
  in
  let read_fields reading missing evidence =
    ["reading",Str reading;"evidence",Arr evidence] @
    (if missing = [] then [] else ["missing",Arr missing]) in
  let decide e = match e.item with
    | Placement -> ["condition",Str "binder-outside-permitted-place";"disposition",Str "refused";"evidence",Arr []]
    | Literal (v,sort) ->
        let account = get (get sorts (sort_id sort)) "account" in
        let form condition = ["mark",Str "excluded by form";"condition",Str condition;
          "disposition",Str "refused";"evidence",Arr []] in
        (match string account "kind" with
         | "none" -> form "no account: admits no literal"
         | "data" -> form "data sort: never a literal"
         | "check" | "finite" | "finite-and-check" ->
             (match v with
              | Dict _ when not mapping ->
                  ["mark",Str "awaiting prerequisite";"condition",Str "literal-input mapping";
                   "disposition",Str "awaiting";"evidence",Arr []]
              | _ ->
                  let reading,missing,ev = read_literal e v sort account in
                  read_fields reading missing ev @ (if reading = "yes" then ["disposition",Str "continue"]
                    else ["disposition",Str "refused";"condition",Str ("literal reads " ^ reading)]))
         | _ -> error "unknown literal account")
    | Member (checked,target) ->
        let equal = same_node checked target in
        let evidence = if not equal then [] else if paper then
          [object_ ["role",Str "identity-premise";"context",e.ctx;"sort",target]]
          else same_receipts e checked target in
        if List.exists (fun row -> paper || find row "counted" = Some (Bool true)) evidence
        then read_fields "yes" [] evidence @ ["disposition",Str "continue"] else
        let missing = if equal then "no qualified same receipt" else "node identity alone" in
        let at_argument = string e.loc "kind" = "argument" in
        let test = find tests (sort_id target) in
        if Probe_switch.enabled then Probe_switch.admission_step ("test-lookup",
          (object_ ["site",e.loc;"context",e.ctx;"statement",List.assoc "statement" e.generated;
                    "applicable",(match test with None -> Null | Some t -> get t "test")]));
        let detail = match at_argument,test with
          | true,Some spec ->
              if string spec "contract" <> "hypothetical" then error "unsupported test contract";
              let guard = object_ ["site",e.loc;"context",e.ctx;"statement",List.assoc "statement" e.generated;
                "test",get spec "test";"contract",Str "hypothetical-test-contract";
                "charge_rule",Str "actual test work on the existing meter after arguments and before the operation"] in
              ["disposition",Str "guard-selected";"test_considered",guard]
          | _ ->
              let assumed = at_argument && (match find prog "assumption" with None -> false | Some a ->
                get a "call" = get e.loc "occurrence" && get a "position" = get e.loc "position") in
              let condition = if not at_argument then "unknown result membership has no guard site"
                else if assumed then "assumption by name is refused in slice 1"
                else "unknown membership with no specified test" in
              ["disposition",Str "refused";"condition",Str condition;
               "applicable_test",(match test with None -> Str "no specified test" | Some t -> get t "test")]
        in read_fields "unknown" [reason missing] evidence @ detail
  in
  let stop = ref None and guards = ref [] in
  let settle e =
    let disposition = match !stop with
      | Some _ ->
          if Probe_switch.enabled then Probe_switch.admission_step ("unvisited", (List.assoc "ordinal" e.generated));
          ["mark",Str "unvisited after stop"]
      | None ->
          let disposition = decide e in
          private_row "disposition" (e.generated @ disposition);
          if Probe_switch.enabled then Probe_switch.admission_step ("disposition",
            (object_ (("ordinal",List.assoc "ordinal" e.generated)::disposition)));
          (match List.assoc "disposition" disposition with
           | Str "refused" | Str "awaiting" as d ->
               let first = object_ (("site",e.loc)::List.filter
                 (fun (k,_) -> List.mem k ["condition";"reading";"missing"]) disposition) in
               stop := Some ((if d = Str "awaiting" then "no-decision" else "refused"),first);
               if Probe_switch.enabled then Probe_switch.admission_step ("first-stop", first)
           | Str "guard-selected" ->
               let guard = List.assoc "test_considered" disposition in
               guards := guard :: !guards;
               if Probe_switch.enabled then Probe_switch.admission_step ("guard-selected", guard)
           | Str "continue" -> () | _ -> error "disposition");
          disposition
    in
    match e.item with Placement -> None | _ -> Some (object_ (e.generated @ disposition))
  in
  let settled = List.filter_map settle inventory and subject = object_ ["program",program_id;
    "root",Str root;"form",get prog "form"] in
  let guards = List.rev !guards in
  let decision,status,more = match !stop,guards with
    | Some (d,first),_ -> d,"considered-not-put-in",["first_stop",first]
    | None,[] -> "admitted","",[]
    | None,_ -> "conditional","selected-pending-contract",
        ["pending",Str "hypothetical-test-contract";"selected_guards",Arr guards] in
  let report = object_ (["decision",Str decision;"subject",subject;"phase",Str "admission";
    "guards_put_in",Arr []] @ more) in
  let projection = if observer = "report" then report else object_ [
    "report",report;"generation_inventory",Arr settled;"projected_profiles",Arr (List.rev !profiles);
    "tests_considered",Arr (List.map (fun guard -> object_ (("status",Str status)::fields guard)) guards)] in
  output "admission-projection" ["projection",projection];
  if Probe_switch.enabled then begin
    Probe_switch.admission_step ("project",Str decision);
    Probe_switch.admission_finish ()
  end

let main ~key ~observer bytes =
  try evaluate ~key ~observer bytes with
  | Invalid_argument msg | Json_in.Malformed msg -> prerr_endline msg; exit 2
  | Not_found -> prerr_endline "admission: unresolved parameter or declaration"; exit 2
