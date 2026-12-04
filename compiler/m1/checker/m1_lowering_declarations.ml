(* Bind the producer's actual evidence to the validated private M1 form. *)
open M1_data
open M1_form

let global = place ()
let loc field_name at = Obj (("field",Str field_name)::fields at)
let compare_at = same "G2"
let refuse = fail "G2"

let use f accept =
  Array.find_map (fun b ->
    Option.map (fun i -> instruction_place f.origins b.id i (Some b.steps.(i).origin))
      (Array.find_index (fun ins -> accept ins.op) b.steps)) f.defs

(* The private ABI includes support entries that can run on admission, faults,
   cleanup, or projection. The form-dependent entries follow the actual opcodes. *)
let demand_for f = function
  | "m1_enter" -> use f (function Enter -> true | _ -> false)
  | "m1_local" -> use f (function Local _ -> true | _ -> false)
  | "m1_literal" -> use f (function Literal _ -> true | _ -> false)
  | "m1_call" | "m1_arguments" -> use f (function Call _ -> true | _ -> false)
  | "m1_return_value" ->
    let b=f.defs.(f.entry) in
    Some (exit_place (place ~block:b.id ?site:f.origins.(b.steps.(Array.length b.steps-1).origin).site ()))
  | "m1_open" | "m1_admit" | "m1_leave" | "m1_release" | "m1_project"
  | "m1_diagnostic" | "m1_close" -> Some global
  | _ -> invalid "unknown entry in the independently bound M1 ABI"

(* The sealed header has one prototype per declaration, possibly continued on
   the next line. Capture its exact bytes through the semicolon. The full header
   digest also covers typedefs, macros, comments and every byte outside a row. *)
let prototypes name lines =
  let starts line =
    String.length line>0 && (match line.[0] with 'A'..'Z'|'a'..'z'|'_' -> true | _ -> false) &&
    match String.index_opt line '(' with None -> false | Some i ->
      let k=i-String.length name in
      k>0 && (line.[k-1]=' ' || line.[k-1]='*') && String.sub line k (i-k)=name in
  let finish acc rev line last =
    String.concat "\n" (List.rev (String.sub line 0 (last+1)::rev))::acc in
  let rec walk acc pending = function
    | [] -> List.rev acc
    | line::rest ->
      let current=if starts line then Some [] else pending in
      match current with
      | None -> walk acc None rest
      | Some rev ->
        match String.index_opt line ';' with
        | None -> walk acc (Some (line::rev)) rest
        | Some last -> walk (finish acc rev line last) None rest in
  walk [] None lines

let check_entries f scope header decl =
  let table=M1_runtime_binding.signatures in
  let allowed=List.map (fun (n,_,_) -> n) table in
  compare_at (loc "runtime_interface" global) "runtime prototype table"
    (field "allowed_runtime_entries" scope) (strings allowed);
  let key="runtime_entries" in
  let required=List.filter_map (fun n -> Option.map (fun where -> n,where) (demand_for f n)) allowed in
  let rows=at "G2" (loc key global) (fun () -> arr (field key decl)) in
  let names=List.filter_map (function Str n -> Some n | _ -> None) rows in
  let missing=List.filter (fun (n,_) -> not (List.mem n names)) required in
  let row_place ?index ?symbol ?missing_symbol site =
    let opt k conv=function None -> [] | Some v -> [k,conv v] in
    Obj (["field",Str key] @ opt "entry" nat index @ opt "symbol" (fun s -> Str s) symbol @
         opt "missing_symbol" (fun s -> Str s) missing_symbol @ fields site) in
  let lines=String.split_on_char '\n' header and seen=ref [] in
  let checked=List.mapi (fun i item ->
    let name=at "G2" (row_place ~index:i global) (fun () -> str item) in
    let site=List.assoc_opt name required in
    let here=row_place ~index:i ~symbol:name (Option.value ~default:global site) in
    let _,signature,pin=match List.find_opt (fun (n,_,_) -> n=name) table with
      | Some row -> row
      | None ->
        let where=match missing with [(n,s)] when List.length rows=List.length required ->
          row_place ~index:i ~symbol:name ~missing_symbol:n s | _ -> here in
        refuse where "unknown declared runtime entry" (strings allowed) item in
    if List.mem name !seen then refuse here "duplicate declared runtime entry" Null item;
    seen:=name::!seen;
    if site=None then refuse here "runtime entry outside form requirements" Null item;
    let observed=prototypes name lines in
    let actual=match observed with [s] -> Str s | many -> strings many in
    compare_at here "runtime entry signature" (Str signature) actual;
    let bytes=str actual in
    compare_at here "runtime entry signature digest" (Str pin) (Str (digest bytes));
    Obj (["name",item;"signature",actual] @ fields (binding bytes))) rows in
  (match missing with [] -> () | (n,site)::_ ->
    refuse (row_place ~symbol:n site) "missing required runtime entry" (Str n) Null);
  compare_at (loc "runtime_header" global) "private runtime header edition"
    (Str M1_runtime_binding.header_digest) (Str (digest header));
  Arr checked

let checked_record role expected received =
  let at_key key=loc (role ^ "." ^ key) global in
  List.iter (fun (k,v) ->
    compare_at (at_key k) (role ^ " " ^ k) v
      (at "G2" (at_key k) (fun () -> field k received))) expected;
  at "G2" (loc role global) (fun () -> exact (List.map fst expected) received)

let first_row xs ys =
  let rec walk i a b=match a,b with
    | x::xt,y::yt when equal x y -> walk (i+1) xt yt
    | [],[] -> None | _ -> Some i in
  walk 0 xs ys

let array_field doc key = match doc with Obj pairs ->
  (match List.assoc_opt key pairs with Some (Arr xs) -> Some xs | _ -> None)
  | _ -> None

let label_place f expected actual =
  let rows doc key=Option.value ~default:[] (array_field doc key) in
  let diff a b key=match array_field a key,array_field b key with
    | Some xs,Some ys -> first_row xs ys | _ -> None in
  let occurrence=M1_correspondence.occurrence_place f in
  let surplus table i=match List.nth_opt table i with
    | Some (Arr (_::d::s::_)) ->
      (match int_opt d,int_opt s with Some d,Some s -> occurrence d (Some s)
       | Some d,None when s=Null -> occurrence d None | block,site -> place ?block ?site ())
    | _ -> global in
  match diff expected actual "origins" with
  | Some i -> (match get f.origins i with Some o -> occurrence o.owner o.site
    | None -> surplus (rows actual "origins") i)
  | None ->
    match diff expected actual "definitions" with
    | Some i ->
      (match List.nth_opt (rows expected "definitions") i,List.nth_opt (rows actual "definitions") i with
       | Some e,Some a when (match a with Obj _ -> true | _ -> false) ->
         (match diff e a "sites" with Some s -> occurrence i (Some s) | None ->
          match diff e a "parameters" with Some k -> Obj (("formal",nat k)::fields (place ~block:i ()))
          | None when List.assoc_opt "entry_site" (fields a)<>Some (field "entry_site" e) && i=f.entry ->
            occurrence i None | None -> place ~block:i ())
       | _ -> place ~block:i ())
    | None ->
      (match diff expected actual "constants" with Some k ->
        Option.value ~default:global (use f (function Literal i -> i=k | _ -> false))
       | None -> global)

let manifest_place f scope key expected actual =
  let xs=arr expected in
  let ys=match actual with Arr ys -> ys | _ -> [] in
  let change=match List.find_opt (fun x -> not (List.mem x ys)) xs with
    | Some _ as v -> v | None ->
      (match List.find_opt (fun y -> not (List.mem y xs)) ys with Some _ as v -> v
       | None -> Option.bind (first_row xs ys) (fun i -> List.nth_opt xs i)) in
  match change with None -> global | Some changed ->
    let guard=List.find_opt (fun row -> equal (field key row) changed) (arr (field "guarded_origins" scope)) in
    match guard with None -> global | Some row ->
      let o=f.origins.(index (field "origin" row)) in M1_correspondence.occurrence_place f o.owner o.site

let validate ~f ~scope ~case ~selection ~profile ~labels ~artifacts ~stages
    ~form_bytes ~prior_bytes ~interface_bytes ~index_bytes ~abi ~header ~lowering_bytes ~decl_bytes =
  let read_doc name bytes=at "G2" (loc name global) (fun () -> parse bytes) in
  let lower=read_doc "lowering_receipt" lowering_bytes in
  let piece1=read_doc "piece_1_index" index_bytes in
  let artifact=M1_packet.artifact in
  let path n="interfaces/" ^ case ^ "/" ^ n in
  let pri=artifact (path "receipt.json") prior_bytes and iface=artifact (path "interface.json") interface_bytes in
  let form=artifact "form.json" form_bytes in
  let index_row=at "G2" (loc "piece_1_index" global) (fun () ->
    compare_at (loc "piece_1_index" global) "piece 1 index edition" (Str "M1-piece-2-interface-index-1") (field "format" piece1);
    field case (field "cases" piece1)) in
  let rel_paths=fields artifacts |> List.sort (fun (a,_) (b,_) -> String.compare a b)
    |> List.map (fun (name,row) -> Obj (("path",Str (path name))::List.remove_assoc "path" (fields row))) in
  checked_record "piece_1_index.case" ["receipt",pri;"interface",iface;"subject",f.subject;"artifacts",Arr rel_paths] index_row;
  checked_record "lowering_receipt" [
    "format",Str "M1-lowering-receipt-1"; "edition",Str "M1-R1"; "status",Str "READY-FOR-W-G";
    "case",Str case; "subject",f.subject; "expected_case",selection; "form",form;
    "declarations",artifact "declarations.json" decl_bytes; "piece_1_index",binding index_bytes;
    "piece_1_receipt",pri; "piece_1_interface",iface; "piece_1_artifacts",artifacts;
    "previous_checks",stages; "checker",Obj (List.map (fun k -> k,Str "NOT_RUN") ["W";"G1";"G2"]);
    "c_emitted",Bool false] lower;
  let decl=read_doc "lowering_declarations" decl_bytes in
  let declared=check_entries f scope header decl in
  let fixed=["format",Str "M1-lowering-declarations-1";"subject",f.subject;"expected_case",selection;
    "profile",profile;"form",form;"piece_1_artifacts",artifacts;
    "runtime_header",artifact "compiler/m1/runtime/m1_runtime.h" header;
    "runtime_interface",artifact "compiler/m1/runtime/INTERFACE.md" abi] in
  let correlated=["occurrence_labels",labels;
    "meaning_guards_and_entries",field "meaning_guards" scope;
    "artefact_guards_and_entries",field "artefact_entries" scope;
    "permitted_runtime_entries",field "runtime_categories" scope] in
  List.iter (fun (k,v) ->
    let where=loc k global in compare_at where ("lowering " ^ k) v (at "G2" where (fun () -> field k decl))) fixed;
  List.iter (fun (k,v) ->
    let actual=at "G2" (loc k global) (fun () -> field k decl) in
    if not (equal v actual) then begin
      let site=match k with "occurrence_labels" -> label_place f v actual
        | "permitted_runtime_entries" -> manifest_place f scope "runtime_category" v actual
        | _ -> manifest_place f scope "meaning_guard" v actual in
      refuse (loc k site) ("lowering " ^ k) v actual
    end) correlated;
  let inv="inventories" in
  let previous=at "G2" (loc inv global) (fun () -> field inv decl) in
  checked_record inv (List.map (fun k -> k,field k scope) ["root_requests";"use_once_made";"use_once_consumed"]) previous;
  at "G2" (loc "lowering_declarations" global) (fun () ->
    exact ("runtime_entries"::inv::List.map fst (fixed@correlated)) decl);
  Obj (("declared_runtime_entries",declared)::fields scope)
