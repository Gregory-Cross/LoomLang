(* Situated judgments on supplied premises, ADMISSION and EVIDENCE. This
   reader has no evaluator, meter, or operation for running a supplied test. *)
open Json

let error why = invalid_arg ("admission: " ^ why)
let str x = Str x
let num i = Num (Nat.of_int i)
let fields = function Dict f -> f | _ -> error "expected object"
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
let natural (* probe only *)~source(* end probe only *) x = match Nat.decode_decimal x with
  | Ok n -> (* probe only *)Probe_switch.admission_step ("decoded-use",object_ ["path",Str source;"site",Str "literal-natural";"value",Num n]);(* end probe only *) Num n
  | Error _cause ->
      (* probe only *)let reason,offset = match _cause with Nat.Empty -> "empty",0 | Nat.Leading_zero -> "leading zero",1 | Nat.Non_digit i -> "non-digit",i in
      Probe_switch.admission_step ("rejecting-operand",object_ ["sink",Str "Admission.natural";"guard",Str "decimal rejected";
        "operand",Str source;"facts",object_ ["chunk",Str x;"reason",Str reason;"byte",num offset];
        "phase",Str "admission/resolve";"first_suppressed",Str "continue digit validation or conversion";"context",Str source]);(* end probe only *)
      error "invalid natural literal"
let value (* probe only *)~source(* end probe only *) spelling =
  let left = "⟨" and right = "⟩" in
  if String.starts_with ~prefix:left spelling && String.ends_with ~suffix:right spelling then
    let body = String.sub spelling (String.length left)
      (String.length spelling - String.length left - String.length right) in
    let parts = if body = "" then [] else String.split_on_char ',' body in
    object_ ["tuple", Arr (List.map (* probe only *)( (* end probe only *)natural (* probe only *)~source)(* end probe only *) parts)]
  else natural (* probe only *)~source(* end probe only *) spelling
let write chan json =
  let buf = Buffer.create 256 in
  Json.add_to_buffer buf json;
  Buffer.add_char buf '\n';
  output_string chan (Buffer.contents buf)
exception Unavailable_argument of string

(* Structural equality of the finite JSON values used by admission. A
   failed constructor, key or scalar test stops before the next field.
   Positional list witnesses cover one spine cell at a time. *)
let equal_supplied operation left right =
  let constructor = function
    | Null -> "null" | Bool _ -> "boolean" | Str _ -> "string"
    | Num _ -> "number" | Num_ref _ -> "number-reference"
    | Arr _ -> "array" | Dict _ -> "object" in
  let empty = function [] -> true | _ :: _ -> false in
  let rec same left right =
    ((* guard Text json-constructor *)constructor left (* compare *)=(* with *) constructor right(* end guard *)) &&
    (match left,right with
     | Null,Null -> true
     | Bool a,Bool b -> ((* guard Bool $operation *)a (* compare *)=(* with *) b(* end guard *))
     | Str a,Str b | Num_ref a,Num_ref b -> ((* guard Text $operation *)a (* compare *)=(* with *) b(* end guard *))
     | Num a,Num b -> ((* guard Natural $operation *)a (* compare *)=(* with *) b(* end guard *))
     | Arr a,Arr b -> items same a b
     | Dict a,Dict b -> items field a b
     | _ -> assert false)
  and field (key,value) (expected_key,expected_value) =
    ((* guard Text json-field-key *)key (* compare *)=(* with *) expected_key(* end guard *)) &&
    same value expected_value
  and items : 'a. ('a -> 'a -> bool) -> 'a list -> 'a list -> bool =
    fun compare left right ->
      ((* guard Bool json-list-end *)empty left (* compare *)=(* with *) empty right(* end guard *)) &&
      (match left,right with
       | [],[] -> true
       | x :: xs,y :: ys -> compare x y && items compare xs ys
       | _ -> assert false)
  in same left right

type supplied = { path : string; json : Json.t }

(* probe only *)
type _ observed_sort =
  | Seen_bool : bool observed_sort
  | Seen_text : string observed_sort
  | Seen_json : Json.t observed_sort
  | Seen_optional : Json.t option observed_sort
  | Seen_presence : 'a option observed_sort
(* end probe only *)

let segment key =
  let key = if String.contains key '~' then String.concat "~0" (String.split_on_char '~' key) else key in
  if String.contains key '/' then String.concat "~1" (String.split_on_char '/' key) else key

let field_path input key = input.path ^ "/" ^ segment key
let item_path input i = input.path ^ "/" ^ string_of_int i
let field_item input key json = { path = field_path input key; json }
let item input i json = { path = item_path input i; json }
let supplied_error path why = error ((if path = "" then "document" else path) ^ ": " ^ why)
(* probe only *)
let fault sink guard operand facts phase suppressed context =
  Probe_switch.admission_step ("rejecting-operand",object_ ["sink",Str sink;"guard",Str guard;
    "operand",operand;"facts",object_ facts;"phase",Str phase;"first_suppressed",Str suppressed;
    "context",Str context])
(* end probe only *)
(* probe only *)
let use_value site path witness =
  Probe_switch.admission_step ("decoded-use",object_ ["site",Str site;"path",Str path;"value",Probe_switch.Seen.wire witness])
(* end probe only *)
let decoded (* probe only *)~site(* end probe only *) input =
  let value = input.json in
  (* probe only *)use_value site input.path (Probe_switch.Seen.of_json value);(* end probe only *)
  value
let at_error input = supplied_error input.path
let entries input = match (decoded (* probe only *)~site:"entries"(* end probe only *) input) with Dict f -> f | _ -> at_error input "expected object"
let sequence input = match (decoded (* probe only *)~site:"sequence"(* end probe only *) input) with Arr xs -> xs | _ -> at_error input "expected array"
let as_text input = match (decoded (* probe only *)~site:"text"(* end probe only *) input) with Str s -> s | _ -> at_error input "expected string"
let as_index input = match (decoded (* probe only *)~site:"index"(* end probe only *) input) with
  | Num n -> (match int_of_string_opt (Nat.to_decimal n) with
      | Some i -> i | None -> at_error input "position outside local tool range")
  | _ -> at_error input "expected position"
let as_value input = let spelling = as_text input in match value (* probe only *)~source:input.path(* end probe only *) spelling with
  | v -> v
  | exception Invalid_argument _ -> at_error input "invalid natural literal"
let parts input size =
  let xs = sequence input in
  let count = List.length xs in
  if ((* guard Int array-arity *)count (* compare *)<>(* with *) size(* end guard *)) then begin
    let boundary = min count size in
    let path = item_path input boundary in
    (* probe only *)fault "Admission.parts" "count <> size" (Str input.path)
      (let _loom_order_7046_0 = ("count",num count) in
       let _loom_order_7046_1 = ("expected",num size) in
       let _loom_order_7046_2 = ("boundary",num boundary) in
       [(_loom_order_7046_0);(_loom_order_7046_1);(_loom_order_7046_2)])
      "admission/shape" "construct situated array elements" path;(* end probe only *)
    supplied_error path "wrong array length"
  end;
  List.mapi (item input) xs
let pair_inputs at (* probe only *)left_input right_input(* end probe only *) left right =
  let right_count = List.length right in
  let left_count = List.length left in
  let match_arity = ((* guard Int paired-arity *)left_count (* compare *)=(* with *) right_count(* end guard *)) in
  if not match_arity then
    supplied_error (item_path at (min left_count right_count)) "arity mismatch";
  List.combine left right
let unexpected_tag input why = supplied_error (item_path input 0) why
let site k occurrence more = object_ (kind k :: ("occurrence", Str occurrence) :: more)
let variable id = object_ [kind "variable"; "binder", Str id]
let literal v sort = object_ [kind "literal"; "sort",sort; "value",v]
let member term sort = object_ [kind "member"; "node",term; "sort",sort]
let context base bindings = object_ ["base",base; "bindings",object_ bindings]

(* Within one context, free variables retain their resolved identity. When
   a substituted term contains a binder, compare its locals by depth and
   position, irrespective of their labels or the occurrence used to print it. *)
let same_node (* probe only *)?source(* end probe only *) left right =
  (* probe only *)
  let path_field path field = path ^ "/" ^ segment field in
  let path_item path i = path ^ "/" ^ string_of_int i in
  let trace path value = match source with
    | None -> ()
    | Some (_,read) -> match value with
        | Some value -> read path "present" (Probe_switch.Seen.of_json value)
        | None -> read path "absent" Probe_switch.Seen.absent in
  (* end probe only *)
  let compare_counts operation value expected =
    ((* guard Int $operation *)value (* compare *)=(* with *) expected(* end guard *)) in
  let right_field (* probe only *)path(* end probe only *) obj field =
    let result = find obj field in
    (* probe only *)trace (path_field path field) result;(* end probe only *)
    result in
  let rec bound_position id depth = function
    | [] -> None
    | names::outer ->
        let rec find_position pos = function
          | [] -> bound_position id (depth+1) outer
          | n::rest ->
              if equal_supplied "bound-position-match" n id then Some (depth,pos)
              else find_position (pos+1) rest
        in find_position 0 names
  in
  let rec equivalent (* probe only *)path(* end probe only *) lscope rscope a b =
    match a,b with
    | Dict left, Dict right ->
        (match (let _loom_order_9694_0 = (find a "kind") in
                let _loom_order_9694_1 = (right_field (* probe only *)path(* end probe only *) b "kind") in
                (_loom_order_9694_0), (_loom_order_9694_1)) with
         | Some (Str "abstraction"), Some (Str "abstraction") ->
             (match (let _loom_order_9861_0 = (find a "parameters") in
                     let _loom_order_9861_1 = (right_field (* probe only *)path(* end probe only *) b "parameters") in
                     let _loom_order_9861_2 = (find a "body") in
                     let _loom_order_9861_3 = (right_field (* probe only *)path(* end probe only *) b "body") in
                     (_loom_order_9861_0), (_loom_order_9861_1),
                    (_loom_order_9861_2), (_loom_order_9861_3)) with
              | Some (Arr ls), Some (Arr rs), Some lbody, Some rbody ->
                  let rec strings (* probe only *)i(* end probe only *) = function
                    | [] -> true
                    | p::ps ->
                        (* probe only *)trace (path_item (path_field path "parameters") i) (Some p);(* end probe only *)
                        (match p with Str _ -> strings (* probe only *)(i+1)(* end probe only *) ps | _ -> false) in
                  compare_counts "abstraction-expected-object-arity" (List.length left) 3 &&
                  compare_counts "abstraction-compared-object-counts" (List.length right) 3 &&
                  compare_counts "abstraction-parameter-counts" (List.length rs) (List.length ls) &&
                  strings (* probe only *)0(* end probe only *) rs &&
                  (compare_counts "bound-name-counts"
                      (List.length (List.sort_uniq compare rs)) (List.length rs)) &&
                  equivalent (* probe only *)(path_field path "body")(* end probe only *)
                    (ls::lscope) (rs::rscope) lbody rbody
              | _ -> false)
         | Some (Str "variable"), Some (Str "variable") ->
             (match (let _loom_order_11263_0 = (find a "binder") in
                     let _loom_order_11263_1 = (right_field (* probe only *)path(* end probe only *) b "binder") in
                     (_loom_order_11263_0),(_loom_order_11263_1)) with
              | Some (Str _ as l), Some (Str _ as r) ->
                  compare_counts "variable-expected-object-arity" (List.length left) 2 &&
                  compare_counts "variable-compared-object-counts" (List.length right) 2 &&
                  (match (let _loom_order_11611_0 = (bound_position l 0 lscope) in
                          let _loom_order_11611_1 = (bound_position r 0 rscope) in
                          (_loom_order_11611_0),
                         (_loom_order_11611_1)) with
                   | None,None -> equal_supplied "free-binder" l r
                   | Some (ld,lp),Some (rd,rp) -> ((* guard Int binder-depth *)ld (* compare *)=(* with *) rd(* end guard *)) && ((* guard Int binder-position *)lp (* compare *)=(* with *) rp(* end guard *))
                   | _ -> false)
              | _ -> false)
         | _ -> compare_counts "object-counts" (List.length right) (List.length left) &&
                List.for_all2 (fun (k,v) (other,w) ->
                  (* probe only *)trace (path_field path other) (Some w);(* end probe only *)
                  k = other && equivalent (* probe only *)(path_field path other)(* end probe only *) lscope rscope v w) left right)
    | Arr ls, Arr rs ->
        let rec pairwise (* probe only *)i(* end probe only *) ls rs = match ls,rs with
          | [],[] -> true
          | v::ls,w::rs ->
              (* probe only *)trace (path_item path i) (Some w);(* end probe only *)
              equivalent (* probe only *)(path_item path i)(* end probe only *) lscope rscope v w &&
              pairwise (* probe only *)(i+1)(* end probe only *) ls rs
          | _ -> false in
        compare_counts "array-counts" (List.length rs) (List.length ls) &&
        pairwise (* probe only *)0(* end probe only *) ls rs
    | _ -> equal_supplied "node-scalar" a b
  in equal_supplied "same-node" left right || equivalent (* probe only *)(match source with Some (path,_) -> path | None -> "")(* end probe only *) [] [] left right

type item =
  | Placement
  | Literal of Json.t * Json.t (* value, target *)
  | Member of Json.t * Json.t * Json.t (* checked sort, target, statement *)
type entry = { ordinal:Nat.t; visit:int list; item:item; loc:Json.t; ctx:Json.t; generated:(string * Json.t) list }
type checked = {term:Json.t; sort:Json.t option}

(* Check local grammar only, including unused declarations and unreachable
   nodes. Do not resolve names, compare premises or instrument field reads. *)
let form_check json =
  let fail path why =
    if Probe_switch.enabled then Probe_switch.admission_step
      ("form-check",object_ ["result",Str "fail";"path",Str path]);
    supplied_error path why in
  let members input = match input.json with
    | Dict fields -> fields | _ -> fail input.path "expected object" in
  let array input = match input.json with
    | Arr xs -> xs | _ -> fail input.path "expected array" in
  let string input = match input.json with
    | Str s -> s | _ -> fail input.path "expected string" in
  let field input name =
    match List.assoc_opt name (members input) with
    | Some v -> field_item input name v
    | None -> fail (field_path input name) "missing field" in
  let optional input name check =
    match List.assoc_opt name (members input) with
    | Some v -> check (field_item input name v)
    | None -> () in
  let conditional required input name check =
    if required then check (field input name) else optional input name check in
  let table check input =
    List.iter (fun (name,v) -> check (field_item input name v)) (members input) in
  let each check input =
    List.iteri (fun i v -> check (item input i v)) (array input) in
  let tuple input checks =
    let xs = array input in
    let count = List.length xs in
    let size = List.length checks in
    if count <> size then fail (item_path input (min count size)) "wrong array length";
    let slots = List.mapi (item input) xs in
    List.iter2 (fun check slot -> check slot) checks slots in
  let tag input = match array input with
    | [] -> fail (item_path input 0) "missing array tag"
    | head::_ -> string (item input 0 head) in
  let text input = ignore (string input) in
  let one_of allowed why input =
    let s = string input in
    if not (List.mem s allowed) then fail input.path why in
  let fixed input name expected =
    let value = field input name in
    one_of [expected] ("expected " ^ expected) value in
  let key input =
    if String.contains (string input) '/' then fail input.path "slash in key field" in
  let limit = Nat.of_int max_int in
  let position input = match input.json with
    | Num n -> if Nat.compare n limit > 0 then fail input.path "position outside local tool range"
    | _ -> fail input.path "expected position" in
  let natural input = match input.json with
    | Num _ -> () | _ -> fail input.path "expected natural" in
  let spelling input =
    let s = string input in
    let decimal part = match Nat.decode_decimal part with
      | Ok _ -> () | Error _ -> fail input.path "invalid natural literal" in
    if String.starts_with ~prefix:"⟨" s && String.ends_with ~suffix:"⟩" s then begin
      let first = String.length "⟨" in
      let length = String.length s in
      let last = length - String.length "⟩" in
      if last > first then
        let body = String.sub s first (last - first) in
        List.iter decimal (String.split_on_char ',' body)
    end else decimal s in
  let rec sort input = match input.json with
    | Str _ -> ()
    | _ -> (match tag input with
        | "sort" -> tuple input [ignore;text]
        | "apply" -> tuple input [ignore;text;each index]
        | _ -> fail (item_path input 0) "unsupported resolved sort")
  and index input = match tag input with
    | "arg" -> tuple input [ignore;position]
    | "lit" -> tuple input [ignore;spelling;sort]
    | "app" -> tuple input [ignore;text;each index]
    | _ -> fail (item_path input 0) "unsupported index term" in
  let local input = sort (field input "sort") in
  let parameter input =
    let expr = field input "sort" in
    match expr.json with
    | Arr (Str "profile"::_) -> tuple expr [ignore;each local;sort]
    | _ -> sort expr in
  let node input = match tag input with
    | "var" | "pvar" -> tuple input [ignore;text]
    | "lit" -> tuple input [ignore;spelling;sort]
    | "bind" -> tuple input [ignore;each text;text]
    | "app" -> tuple input [ignore;text;each text]
    | _ -> fail (item_path input 0) "unsupported occurrence" in
  let account input =
    one_of ["none";"data";"check";"finite";"finite-and-check"]
      "unknown literal account" (field input "kind");
    optional input "values" (fun xs -> ignore (array xs)) in
  let sort_entry input =
    position (field input "position");
    optional input "indices" position;
    optional input "account" account in
  let signature input =
    position (field input "position");
    optional input "parameters" (each parameter);
    optional input "result" sort in
  let test input =
    ignore (field input "test");
    optional input "contract" (one_of ["hypothetical"] "unsupported test contract") in
  let binding input =
    text (field input "binder");
    local input in
  let rule input =
    text (field input "symbol");
    each text (field input "patterns") in
  let locator record_kind input =
    let locator_kind = string (field input "kind") in
    match record_kind,locator_kind with
    | "same-run","member" -> optional input "visit" (each natural)
    | ("check-run" | "finite-comparison"),"literal" ->
        optional input "sort" (fun expr -> match expr.json with Dict _ -> () | _ -> sort expr);
        optional input "visit" (each natural)
    | _ -> () in
  let origin input =
    text (field input "made_by");
    optional input "replayed_by" (fun xs -> ignore (array xs)) in
  let ending record_kind input =
    let kind = field input "kind" in
    let end_kind = string kind in
    match record_kind,end_kind with
    | "same-run",_ | "check-run",("accepted" | "rejected")
    | "finite-comparison",("completed" | "unfinished") -> ()
    | "check-run","allowance-stop" ->
        one_of ["work";"construction"] "allowance axis" (field input "axis")
    | _ -> fail kind.path "invalid end for account" in
  let reserved = ["agreement_claim";"counted";"id";"manifest";"manifest_qualification";
                  "missing";"owned_or_replayed";"reading";"role"] in
  let record input =
    let record_kind = string (field input "kind") in
    List.iter (fun (name,_) ->
      if List.mem name reserved then fail (field_path input name) "reserved name") (members input);
    match record_kind with
    | "same-run" | "check-run" | "finite-comparison" ->
        if record_kind = "same-run" then text (field input "method");
        optional input "locator" (locator record_kind);
        optional input "origin" origin;
        optional input "end" (ending record_kind)
    | _ -> () in
  let doc = {path="";json} in
  key (field doc "start");
  one_of ["paper";"direct"] "expected paper or direct" (field doc "track");
  key (field doc "variant");
  fixed doc "family" "B16";
  key (field doc "edition");
  let common = field doc "common" in
  fixed common "mode" "admission-only";
  fixed common "build" "B0";
  fixed common "theory" "T1";
  let slice = field common "slice" in
  (match slice.json with Num n when Nat.equal n Nat.one -> () | _ -> fail slice.path "expected slice 1");
  fixed common "schedule" "admission-only-no-interruption";
  let program = field doc "program" in
  ignore (members program);
  ignore (field doc "program_id");
  text (field program "root");
  table node (field program "nodes");
  table sort_entry (field doc "sorts");
  table signature (field doc "signatures");
  table test (field doc "membership_tests");
  one_of ["supplied";"absent"] "expected supplied or absent" (field doc "tuple_mapping");
  let form = field program "form" in
  let term = match string form with
    | "term" -> true | "rule" -> false | _ -> fail form.path "subject form" in
  conditional term doc "context" (each binding);
  if term then ignore (field program "context");
  conditional (not term) program "rule" rule;
  optional program "assumption" (fun a -> ignore (field a "call"));
  optional doc "index_symbols" (table (fun def -> position (field def "arity")));
  each (fun pair -> tuple pair [text;record]) (field doc "store");
  let qualification = one_of ["supplied-premise";"unavailable"] "manifest qualification" in
  table qualification (field doc "manifest_qualifications");
  if Probe_switch.enabled then Probe_switch.admission_step
    ("form-check",object_ ["result",Str "pass"])

let evaluate ~route:_route ~key ~observer bytes =
  (* probe only *)
  let early = ref false in
  let start_probe () =
    if not !early then begin
      Probe_switch.admission_enter (key,observer);
      early := true;
      match _route with
      | None -> ()
      | Some (argc,selector) ->
          Probe_switch.admission_step ("admission-supplied-read",
            object_ ["path",Str "argv[3]";"result",Str "present";"value",Str selector;"argc",num argc])
    end in
  let site_value : type a. int -> a observed_sort -> a -> a = fun site sort value ->
    let open Probe_switch.Seen in
    let witness = match sort with
      | Seen_bool -> boolean value | Seen_text -> text value
      | Seen_json -> of_json value
      | Seen_presence -> boolean (Option.is_some value)
      | Seen_optional -> (match value with Some v -> of_json v | None -> absent) in
    Probe_switch.admission_step ("admission-source-site",object_ ["site",num site;"result",wire witness]);
    value in
  let site_arm site =
    Probe_switch.admission_step ("admission-source-arm",object_ ["site",num site]) in
  let _ = site_value, site_arm in
  start_probe ();
  let report_field table key outcome witness =
    Option.iter (fun name -> Probe_switch.admission_step ("pre-entry-read",
      object_ ["table",Str name;"field",Str key;"result",Str outcome;
               "value",Probe_switch.Seen.wire witness])) table in
  let observe path result witness =
    start_probe ();
    Probe_switch.admission_step ("admission-supplied-read",
      object_ ["path",Str path;"result",Str result;"value",Probe_switch.Seen.wire witness]) in
(* end probe only *)
  let doc = { path = ""; json = sorted (Json_in.parse (* probe only *)~observe:(fun path value -> observe path "decoded" (Probe_switch.Seen.of_json value)) (* end probe only *)bytes) } in
  let () = form_check doc.json in
  let lookup (* probe only *)?table(* end probe only *) input k =
    let path = field_path input k in
    match List.assoc_opt k (entries input) with
    | Some json ->
        (* probe only *)let witness = Probe_switch.Seen.of_json json in
        observe path "present" witness; report_field table k "present" witness;(* end probe only *)
        Some {path;json}
    | None ->
        (* probe only *)observe path "absent" Probe_switch.Seen.absent;
        report_field table k "absent" Probe_switch.Seen.absent;(* end probe only *)
        None in
  let required (* probe only *)?table(* end probe only *) input k = match lookup (* probe only *)?table(* end probe only *) input k with
    | Some value -> value | None -> supplied_error (field_path input k) "missing field" in
  let read = required and section = required and optional = lookup in
  let contents input k = (decoded (* probe only *)~site:"contents"(* end probe only *) (read input k)) in
  let name (* probe only *)?table(* end probe only *) input k = as_text (read (* probe only *)?table(* end probe only *) input k) in
  let inspect input =
    let value = input.json in
    (* probe only *)let witness = Probe_switch.Seen.of_json value in
    observe input.path "present" witness;
    use_value "inspect" input.path witness;(* end probe only *)
    value in
  let slot_text input = ignore (inspect input); as_text input in
  let slot_value input = ignore (inspect input); as_value input in
  let tag input = match sequence input with
    | head::_ -> slot_text (item input 0 head)
    | [] -> supplied_error (* probe only *)((fun _seen -> fault "Admission.tag" "empty sequence" (Str input.path) (["count",num 0;"head_exists",Bool false]) "admission/shape" "decode slot 0 as tag" _seen; _seen) ((* end probe only *)(item_path input 0)(* probe only *)))(* end probe only *) "missing array tag" in
  let is_profile input = match (decoded (* probe only *)~site:"profile"(* end probe only *) input) with
    | Arr (head::_) -> inspect (item input 0 head) = Str "profile"
    | Arr [] ->
        (* probe only *)observe (item_path input 0) "absent" Probe_switch.Seen.absent;(* end probe only *)
        false
    | _ -> false in
  let matches input operation expected = equal_supplied operation (inspect input) expected in
  let equivalent input expected =
    same_node (* probe only *)~source:(input.path,observe)(* end probe only *) expected (inspect input) in
  let elements input = List.mapi (item input) (sequence input) in
  let unique_bindings outer bindings =
    let seen = Hashtbl.create 16 in
    List.iter (fun (id,_) -> Hashtbl.add seen id id) outer;
    let fresh = List.map (fun (source,(id,sort)) ->
      if ((* guard Optional_text resolved-identity-duplicate *)Hashtbl.find_opt seen id (* compare *)=(* with *) Some id(* end guard *)) then
        at_error source "duplicate resolved identity";
      Hashtbl.add seen id id;
      id,sort) bindings in
    outer @ fresh in
  let expect_text (* probe only *)?table(* end probe only *) input k expected =
    if name (* probe only *)?table(* end probe only *) input k <> expected then supplied_error (field_path input k) ("expected " ^ expected) in
  let start = name (* probe only *)~table:"document"(* end probe only *) doc "start" in
  let track = name (* probe only *)~table:"document"(* end probe only *) doc "track" in
  let variant = name (* probe only *)~table:"document"(* end probe only *) doc "variant" in
  let paper = match track with "paper" -> true | "direct" -> false | _ -> supplied_error "/track" "expected paper or direct" in
  if observer <> "record" && observer <> "report" then supplied_error "argv[2]" "expected record or report";
  expect_text (* probe only *)~table:"document"(* end probe only *) doc "family" "B16";
  let edition = name (* probe only *)~table:"document"(* end probe only *) doc "edition" in
  if key <> String.concat "/" [edition;"B16";start;variant;track] then
    supplied_error "argv[1]" "purchase key disagrees with /edition, /start, /variant or /track";
  let common = section (* probe only *)~table:"document"(* end probe only *) doc "common" in
  let domain = name (* probe only *)~table:"context"(* end probe only *) in
  expect_text (* probe only *)~table:"context"(* end probe only *) common "mode" "admission-only";
  expect_text (* probe only *)~table:"context"(* end probe only *) common "build" "B0";
  expect_text (* probe only *)~table:"context"(* end probe only *) common "theory" "T1";
  let slice = read (* probe only *)~table:"context"(* end probe only *) common "slice" in
  if (let _loom_order_19912_0 = ((decoded (* probe only *)~site:"slice"(* end probe only *) slice)) in
      let _loom_order_19912_1 = (num 1) in
      (_loom_order_19912_0) <> (_loom_order_19912_1)) then at_error slice "expected slice 1";
  expect_text (* probe only *)~table:"context"(* end probe only *) common "schedule" "admission-only-no-interruption";
  let build = domain common "build" in let theory = (decoded (* probe only *)~site:"theory"(* end probe only *) ((read (* probe only *)~table:"context"(* end probe only *) common "theory"))) in
  let prog = section (* probe only *)~table:"document"(* end probe only *) doc "program" in
  let program_id = (decoded (* probe only *)~site:"program-id"(* end probe only *) ((read (* probe only *)~table:"document"(* end probe only *) doc "program_id"))) in
  let root = name (* probe only *)~table:"program"(* end probe only *) prog "root" in
  let nodes = section (* probe only *)~table:"program"(* end probe only *) prog "nodes" in
  let root_ref = field_item prog "root" (Str root) in
  let sorts = section (* probe only *)~table:"document"(* end probe only *) doc "sorts" in
  let signatures = section (* probe only *)~table:"document"(* end probe only *) doc "signatures" in
  let tests = section (* probe only *)~table:"document"(* end probe only *) doc "membership_tests" in
  let mapping = match name (* probe only *)~table:"document"(* end probe only *) doc "tuple_mapping" with
    | "supplied" -> true | "absent" -> false | _ -> supplied_error "/tuple_mapping" "expected supplied or absent" in
  if start = "G30" &&
     ((variant = "mapping-present" && not mapping) || (variant = "mapping-absent" && mapping))
  then supplied_error "/tuple_mapping" "G30 variant contradicts tuple_mapping";
  let position = read (* probe only *)~table:"declaration"(* end probe only *) in
  let decl def = object_ ["theory",theory;"position",(decoded (* probe only *)~site:"declaration-position"(* end probe only *) (position def "position"))] in
  let definitions input = List.map (fun (id,d) -> id,field_item input id d) (entries input) in
  let seen = Hashtbl.create 16 in
  List.iter (fun (_,d) ->
    let pos = position d "position" in
    let n = as_index pos in
    if ((* guard Optional_int declaration-position-duplicate *)Hashtbl.find_opt seen n (* compare *)=(* with *) Some n(* end guard *)) then
      at_error pos "duplicate resolved identity";
    Hashtbl.add seen n n) (let _loom_order_22222_0 = (definitions sorts) in
                           let _loom_order_22222_1 = (definitions signatures) in
                           ((_loom_order_22222_0) @ (_loom_order_22222_1)));
  let sort_id sort = List.find (fun (_,d) ->
    let declaration = get sort "declaration" in
    (* probe only *)report_field (Some "sort") "declaration" "present" (Probe_switch.Seen.of_json declaration);(* end probe only *)
    let pos = position d "position" in
    equal_supplied "sort-declaration-match" (object_ ["theory",theory;"position",(decoded (* probe only *)~site:"sort-position"(* end probe only *) pos)]) declaration)
    (definitions sorts) |> fst in
  (* On exhaustion the residual index and original request give the reached
     count without a second walk of the prefix. *)
  let rec earlier_at remaining = function
    | [] -> Error remaining
    | head :: tail -> if ((* guard Int earlier-position *)remaining (* compare *)=(* with *) 0(* end guard *)) then Ok head
        else earlier_at (remaining - 1) tail in
  let rec resolve earlier input = match inspect input with
    | Str id -> family (* probe only *)(input.path,None)(* end probe only *) id []
    | _ ->
        match tag input with
        | "sort" -> (match parts input 2 with
            | [_;id] -> family (* probe only *)(id.path,None)(* end probe only *) (slot_text id) [] | _ -> assert false)
        | "apply" -> (match parts input 3 with
            | [_;id;args] ->
                let name = slot_text id in
                let arguments = elements args in
                let indices = List.map (expression earlier) arguments in
                family (* probe only *)(id.path,Some args.path)(* end probe only *) name indices
            | _ -> assert false)
        | _ -> unexpected_tag input "unsupported resolved sort"
  and family (* probe only *)(_sort_path,_args_path)(* end probe only *) id indices =
    let d = read (* probe only *)~table:"sorts"(* end probe only *) sorts id in
    let arity = read d "indices" in
    let count = List.length indices in
    let declared = as_index arity in
    if not ((* guard Int sort-arity *)declared (* compare *)=(* with *) count(* end guard *)) then at_error (* probe only *)((fun _seen -> fault "resolve.family" "declared indices <> supplied count" (Str _seen.path) (let _loom_order_24250_0 = ("declared",num declared) in
                                                             let _loom_order_24250_1 = ("count",num count) in
                                                             ([(_loom_order_24250_0);(_loom_order_24250_1);"sort_path",Str _sort_path;"arguments",(match _args_path with None -> Null | Some p -> Str p)])) "admission/resolve" "read declaration position" _seen.path; _seen) ((* end probe only *)arity(* probe only *)))(* end probe only *) "sort arity";
    object_ ["declaration",decl d;"indices",Arr indices]
  and expression earlier input =
    ignore (inspect input);
    match tag input with
    | "arg" -> (match parts input 2 with
        | [_;n] -> (let requested = as_index n in match earlier_at requested earlier with
            | Ok slot ->
                if ((* guard Bool earlier-argument-available *)Option.is_some slot (* compare *)=(* with *) true(* end guard *)) then Option.get slot
                else raise (Unavailable_argument n.path)
            | Error _remaining ->
                let path = n.path in
                (* probe only *)fault "resolve.argument" "earlier argument lookup outside list" (Str path)
                  (let _loom_order_25238_0 = ("position",num requested) in
                   let _loom_order_25238_1 = ("earlier_count",num (requested - _remaining)) in
                   [(_loom_order_25238_0);(_loom_order_25238_1);"exists",Bool false])
                  "admission/resolve" "read earlier argument value" path;(* end probe only *)
                supplied_error path "forward parameter reference")
        | _ -> assert false)
    | "lit" -> (match parts input 3 with
        | [_;v;sort] ->
            let value = slot_value v in
            let target = resolve earlier sort in
            literal value target
        | _ -> assert false)
    | "app" -> (match parts input 3 with
        | [_;symbol;args] ->
            (* probe only *)let arg_path = args.path in(* end probe only *)
            (let _loom_order_25818_0 = (slot_text symbol) in
             let _loom_order_25818_1 = (elements args) in
             let id = (_loom_order_25818_0) and args = (_loom_order_25818_1) in
            let arity = read (section (section doc "index_symbols") id) "arity" in
            let count = List.length args in
            let declared = as_index arity in
            if not ((* guard Int index-arity *)declared (* compare *)=(* with *) count(* end guard *)) then at_error (* probe only *)((fun _seen -> fault "resolve.expression" "declared arity <> argument count" (Str _seen.path) (let _loom_order_26271_0 = ("declared",num declared) in
                                                             let _loom_order_26271_1 = ("count",num count) in
                                                             ([(_loom_order_26271_0);(_loom_order_26271_1);"arguments",Str arg_path;"symbol",Str id])) "admission/resolve" "evaluate index argument expressions" _seen.path; _seen) ((* end probe only *)arity(* probe only *)))(* end probe only *) "index arity";
            object_ [kind "index-application";"symbol",object_ ["theory",theory;"index_symbol",Str id];
              "arguments",Arr (List.map (expression earlier) args)])
        | _ -> assert false)
    | _ -> unexpected_tag input "unsupported index term"
  in
  (* An unformable earlier argument can leave a dependent target unknown.
     Keep walking other positions: they may still generate situated rows. *)
  let target earlier expr = try Some (resolve earlier expr) with Unavailable_argument _ -> None in
  let inventory = ref [] and ordinal = ref 0 and profiles = ref [] in
  let emit visit scope loc item body =
    let ctx = Probe_switch.scope_context scope in
    incr ordinal;
    let number = Nat.of_int !ordinal in
    let generated = ["context",ctx;"site",loc] @ body in
    inventory := {ordinal=number;visit;item;ctx;loc;generated} :: !inventory;
    if Probe_switch.enabled then Probe_switch.admission_step ("inventory-append",
      object_ [ "ordinal",Num number ])
  in
  let generate_member visit ctx loc term checked target =
    match checked,target with
    | Some actual, Some expected ->
        let statement = member term expected in
        emit visit ctx loc (Member(actual,expected,statement))
          ["statement",statement;"checked_sort",actual]
    | _ -> ()
  in
  let visits = ref 0 in
  let rec walk path visit scope reference =
    let id = slot_text reference in
    let ctx = Probe_switch.scope_context scope in
    incr visits;
    if !visits > 200_000 ||
       (let depth = List.length path in
        ((* guard Int occurrence-depth *)depth (* compare *)>(* with *) 128(* end guard *)))
    then at_error reference "CAPPED occurrence walk";
    if List.mem id path then at_error reference "cyclic occurrence";
    let path = id :: path in
    let node = read (* probe only *)~table:"nodes"(* end probe only *) nodes id in
    match tag node with
    | "var" -> (match parts node 2 with [_;parameter] ->
        let binder = slot_text parameter in
        let bindings = get ctx "bindings" in
        let binding = find bindings binder in
        let sort = match binding with
          | Some sort -> sort | None -> at_error (* probe only *)((fun _seen -> fault "walk.var" "binder absent from current bindings" (Str _seen.path) (["key",Str binder;"bindings",bindings;"exists",Bool false]) "admission/walk" "use resolved sort" _seen.path; _seen) ((* end probe only *)parameter(* probe only *)))(* end probe only *) "unresolved binder" in
        if Probe_switch.enabled then Probe_switch.scoped_step (scope,fun origins ->
          "binder-read",object_ ["site",Str id;"binder",Str binder;"context",ctx;"sort",sort;"origin",get origins binder]);
        Some {term=variable binder;sort=Some sort} | _ -> assert false)
    | "lit" -> (match parts node 3 with [_;value;expr] ->
        (let v = slot_value value in
        let sort = resolve [] expr in
        let term = literal v sort in
        emit visit scope (site "literal" id []) (Literal(v,sort))
          ["statement",term];
        Some {term;sort=Some sort}) | _ -> assert false)
    | "bind" ->
        ignore (parts node 3);
        emit visit scope (site "binder" id []) Placement ["placement",Str "binder-outside-permitted-place"];
        None
    | "app" -> (match parts node 3 with [_;symbol;ids] ->
        let signature = read (* probe only *)~table:"signatures"(* end probe only *) signatures (slot_text symbol) in
        let parameters = section signature "parameters" in
        let arguments = (let _loom_order_30017_0 = ((elements parameters)) in
                         let _loom_order_30017_1 = ((elements ids)) in
                         pair_inputs ids (* probe only *)parameters ids(* end probe only *) (_loom_order_30017_0) (_loom_order_30017_1)) in
        let rec children earlier terms position = function
          | [] ->
              if List.for_all Option.is_some terms then
                Some (let _loom_order_30278_0 = (object_ (let _loom_order_30292_0 = ("symbol",decl signature) in
                                    let _loom_order_30292_1 = ("arguments",Arr (List.rev_map Option.get terms)) in
                                    [kind "application";(_loom_order_30292_0);
                      (_loom_order_30292_1)])) in
                      let _loom_order_30278_1 = (target earlier (read signature "result")) in
                      {term=(_loom_order_30278_0);
                      sort=(_loom_order_30278_1)})
              else None
          | (param,child)::rest ->
              (let _loom_order_30551_0 = (slot_text child) in
               let _loom_order_30551_1 = (read param "sort") in
               let child_id = (_loom_order_30551_0) and expr = (_loom_order_30551_1) in
              let child_node = read (* probe only *)~table:"nodes"(* end probe only *) nodes child_id in
              let term = if is_profile expr then
                (match parts expr 3 with [_;parameters;result] ->
                    if tag child_node <> "bind" then unexpected_tag child_node "expected bound argument";
                    let locals,body = match parts child_node 3 with
                      | [_;locals;body] -> locals,body | _ -> assert false in
                    let body_id = slot_text body in
                    if List.mem child_id path then at_error child "cyclic binder occurrence";
                    let resolve_locals () = List.map (fun (local,par) ->
                       local,(let _loom_order_31322_0 = (child_id ^ "." ^ slot_text local) in
                              let _loom_order_31322_1 = (resolve earlier (read par "sort")) in
                              ((_loom_order_31322_0), (_loom_order_31322_1))))
                       (let _loom_order_31416_0 = ((elements locals)) in
                        let _loom_order_31416_1 = ((elements parameters)) in
                        (pair_inputs locals (* probe only *)locals parameters(* end probe only *) (_loom_order_31416_0) (_loom_order_31416_1))) in
                    (* An empty dependency holds this scope, not its siblings.
                       Do not catch errors from the body or its result. *)
                    let locals = try Some (resolve_locals ()) with Unavailable_argument _ -> None in
                    if Option.is_none locals then None else
                    let bound = Option.get locals in
                    let bindings = unique_bindings (fields (get ctx "bindings")) bound in
                    let view = context (get ctx "base") bindings in
                    let inner = if Probe_switch.enabled then Probe_switch.child_scope (view,scope,fun origins ->
                       let locals = List.mapi (fun i (_,(wire,_)) ->
                         wire,object_ [kind "profile";"site",child.json;"position",num (i+1)]) bound in
                      object_ (fields origins @ locals)) else Probe_switch.plain_scope view in
                    let profile = object_ ["multiplicity",Str "unspecified";"site",(decoded (* probe only *)~site:"profile-site"(* end probe only *) child);
                                            "subject",Str "bound-parameter-profile"] in
                    profiles := profile :: !profiles;
                    if Probe_switch.enabled then Probe_switch.scoped_step (inner,fun origins ->
                      "profile-extend",object_ ["context",view;"origins",origins;"profile",profile]);
                    (match walk (child_id::path) (0::position::visit) inner body with
                     | None -> None
                     | Some b ->
                         (let _loom_order_32750_0 = ((site "bound-body" body_id ["binder_site",(decoded (* probe only *)~site:"bound-body-site"(* end probe only *) child)])) in
                          let _loom_order_32750_1 = ((target earlier result)) in
                          generate_member (0::position::visit) inner (_loom_order_32750_0)
                           b.term b.sort (_loom_order_32750_1));
                         Some (object_ [kind "abstraction";"parameters",Arr (List.map (fun (_,(id,_)) -> Str id) bound);
                                         "body",b.term])) | _ -> assert false)
                else match walk path (position::visit) scope child with
                    | None -> None
                    | Some c ->
                        (let _loom_order_33342_0 = ((site "argument" id (let _loom_order_33402_0 = ("position",num position) in
                                                             let _loom_order_33402_1 = ("argument_site",(decoded (* probe only *)~site:"argument-site"(* end probe only *) child)) in
                                                             [(_loom_order_33402_0);(_loom_order_33402_1)]))) in
                         let _loom_order_33342_1 = ((target earlier expr)) in
                         generate_member (position::visit) scope (_loom_order_33342_0)
                          c.term c.sort (_loom_order_33342_1));
                        Some c.term
              in children (earlier @ [term]) (term::terms) (position+1) rest)
        in children [] [] 1 arguments | _ -> assert false)
    | _ -> unexpected_tag node "unsupported occurrence"
  in
  let enter scope =
    if Probe_switch.enabled then Probe_switch.scoped_step (scope,fun origins ->
      "context-enter",object_ ["context",Probe_switch.scope_context scope;"origins",origins])
  in
  let form = read prog "form" in
  (match as_text form with
   | "term" ->
       let bindings = List.map (fun b ->
         let binder = read b "binder" in
         binder,(let _loom_order_34187_0 = ("ctx." ^ as_text binder) in
                 let _loom_order_34187_1 = (resolve [] (read b "sort")) in
                 ((_loom_order_34187_0), (_loom_order_34187_1))))
           (elements (section doc "context")) in
       let base = contents prog "context" in
       let view = context base (unique_bindings [] bindings) in
       let scope = if Probe_switch.enabled then Probe_switch.initial_scope (view,fun () ->
         object_ (List.map (fun (binder,(id,_)) ->
           id,object_ [kind "context-entry";"base",base;"binder",binder.json]) bindings))
         else Probe_switch.plain_scope view in
       enter scope;
       ignore (walk [] [] scope root_ref)
   | "rule" ->
       let rule = section prog "rule" in
       let signature = read (* probe only *)~table:"signatures"(* end probe only *) signatures (name rule "symbol") in
       let pattern_input = section rule "patterns" in
       let patterns = elements pattern_input in
       let bindings, terms = List.fold_left (fun (bindings,terms) (p,par) ->
         let id = slot_text p in
         let pattern = read (* probe only *)~table:"nodes"(* end probe only *) nodes id in
         let actual = tag pattern in
          if ((* guard Text walk-pattern-tag *)actual (* compare *)<>(* with *) "pvar"(* end guard *)) then begin
            (* probe only *)fault "walk.pattern" "tag <> pvar" (Str (item_path pattern 0)) ["value",Str actual;"expected",Str "pvar"] "admission/walk" "unpack pattern" (item_path pattern 0);(* end probe only *)
            unexpected_tag pattern "pattern form"
          end;
         (match parts pattern 2 with [_;display] -> ignore (as_text display) | _ -> assert false);
         (p,(id,resolve terms (read par "sort")))::bindings, terms @ [Some (variable id)])
          ([],[]) (let parameters = section signature "parameters" in
                   pair_inputs pattern_input (* probe only *)pattern_input parameters(* end probe only *) patterns (elements parameters)) in
       let bindings = List.rev bindings in
       let context_bindings = unique_bindings [] bindings in
       let declaration = decl signature in
       let view = context (object_ ["rule_of",declaration]) context_bindings in
       let ctx = if Probe_switch.enabled then Probe_switch.initial_scope (view,fun () ->
         object_ (List.mapi (fun i (pattern,(id,_)) -> id,
           object_ [kind "pattern";"definition",declaration;"site",pattern.json;"position",num (i+1)])
           bindings)) else Probe_switch.plain_scope view in
       enter ctx;
       (match walk [] [] ctx root_ref with None -> () | Some c ->
          generate_member [] ctx (site "rule-result" root []) c.term c.sort (target terms (read signature "result")))
   | _ -> at_error form "subject form");
  let inventory = List.rev !inventory in
  let base_fields = ["batch",Str "B16";"start",Str start;"observer",Str observer;
    "variant",Str variant;"track",Str track] in
  let output k fields = write stdout (object_ (kind k :: base_fields @ fields)) in
  let private_row transition row = output "private-admission" (("transition",Str transition)::row) in
  List.iter (fun entry -> private_row "generate" (("ordinal",Num entry.ordinal)::entry.generated)) inventory;
  let store = section doc "store" in
  let records = List.map (fun entry ->
    ignore (inspect entry);
    match parts entry 2 with
    | [id;r] -> id,(slot_text id,r)
    | _ -> assert false) (elements store) in
  let records = unique_bindings [] records in
  let owned r =
    let origin = section r "origin" in
    let recorded_build = read r "build" in let made_by = read origin "made_by" in
    (let _loom_order_37695_0 = (((decoded (* probe only *)~site:"record-build"(* end probe only *) recorded_build))) in
     let _loom_order_37695_1 = (((decoded (* probe only *)~site:"origin-build"(* end probe only *) made_by))) in
     equal_supplied "record-build-match" (_loom_order_37695_0) (_loom_order_37695_1)) &&
      (((* guard Text current-build-match *)as_text made_by (* compare *)=(* with *) build(* end guard *)) ||
        List.exists (fun item -> matches item "replayed-by-match" (Str build))
          (elements (section origin "replayed_by")))
  in
  let manifest_premises = section doc "manifest_qualifications" in
  let qualified id = match optional manifest_premises id with
    | None -> false
    | Some value ->
        let spelling = as_text value in
        if ((* guard Text manifest-qualified *)spelling (* compare *)=(* with *) "supplied-premise"(* end guard *)) then true
        else if ((* guard Text manifest-unavailable *)spelling (* compare *)=(* with *) "unavailable"(* end guard *)) then false
        else at_error (* probe only *)((fun _seen -> fault "qualified" "unsupported qualification" (Str _seen.path) (["value",Str spelling]) "admission/evidence" "use qualification for evidence" _seen.path; _seen) ((* end probe only *)value(* probe only *)))(* end probe only *) "manifest qualification" in
  let record_members = ["build";"end";"kind";"locator";"method";"origin"] in
  let evidence id r role counted extra =
    let qualification = if qualified id then "supplied-premise" else "unavailable" in
    let supplied = entries r in
    let known = List.filter (fun (name,_) -> List.mem name record_members) supplied in
    object_ (known @
      ["id",Str id;"manifest",Str ("M(" ^ id ^ ")");"manifest_qualification",Str qualification;
       "role",Str role;"counted",Bool counted] @ extra)
  in
  let reason why = object_ ["reason",Str why] in
  (* The generation walk records each visit by its argument positions in
     reverse order; zero descends into a bound body. An omitted visit is
     usable only when the other scoped locator components select one visit. *)
  let visit_route e loc =
    let open Probe_switch in
    match optional loc "visit" with
    | Some path ->
        if matches path "explicit-visit-match" (Arr (List.rev_map num e.visit))
        then Selected else (if enabled then Visit else Miss)
    | None ->
        let context = optional loc "context" in
        let rec first_competitor = function
          | [] -> Selected
          | other::rest ->
              if other.loc = e.loc && other.visit <> e.visit &&
                 (match context with None -> true | Some ctx -> equivalent ctx other.ctx)
              then (if enabled then Ambiguous_visit ((Num other.ordinal)) else Miss)
              else first_competitor rest
        in first_competitor inventory
  in
  let same_receipts e checked target =
    List.filter_map (fun (id,r) ->
      let open Probe_switch in
      let route =
        if name r "kind" <> "same-run" then (if enabled then Evidence_kind else Miss)
        else if name r "method" <> "same" then (if enabled then Method else Miss)
        else let loc = section r "locator" in
          if name loc "kind" <> "member" then (if enabled then Locator_kind else Miss)
          else if not (matches (read loc "program") "program-match" program_id) then (if enabled then Program_id else Miss)
          else if not (matches (read loc "site") "site-match" e.loc) then (if enabled then Site else Miss)
          else if not (equivalent (read loc "context") e.ctx) then (if enabled then Context else Miss)
          else let visit = visit_route e loc in
          if visit <> Selected then visit
          else if not (equivalent (read loc "checked_sort") checked) then (if enabled then Checked_sort else Miss)
          else if not (equivalent (read loc "sort") target) then (if enabled then Target_sort else Miss)
          else if not (let _loom_order_41320_0 = ((read loc "statement")) in
                       let _loom_order_41320_1 = ((List.assoc "statement" e.generated)) in
                       (equivalent (_loom_order_41320_0) (_loom_order_41320_1)))
          then (if enabled then Statement else Miss)
          else Selected
      in
      if enabled then admission_candidate (id,e.ordinal,route);
      if route <> Selected then None else
        let counted = owned r && qualified id && name (section r "end") "kind" = "affirmative" in
        let row = if counted then evidence id r "membership-same" true ["reading",Str "yes"]
          else evidence id r "nonqualifying-run" false [] in
        if Probe_switch.enabled then Probe_switch.admission_step ("evidence-inspected",
          (object_ ["site",e.loc;"record",row]));
        Some row) records
  in
  let read_literal e v sort account =
    let account_kind = name account "kind" in
    let inspect (id,r) =
      let open Probe_switch in
      let check = name r "kind" = "check-run" in
      let route =
        if check && optional account "check" = None ||
           not check && (name r "kind" <> "finite-comparison" || optional account "values" = None)
        then (if enabled then Evidence_kind else Miss)
        else if check && not (let _loom_order_42451_0 = ((read r "method")) in
                              let _loom_order_42451_1 = ((contents account "check")) in
                              (matches (_loom_order_42451_0) "account-check-match" (_loom_order_42451_1)))
        then (if enabled then Method else Miss)
        else let loc = section r "locator" in
          if name loc "kind" <> "literal" then (if enabled then Locator_kind else Miss)
          else if not (matches (read loc "program") "program-match" program_id) then (if enabled then Program_id else Miss)
          else if not (let _loom_order_42856_0 = ((read loc "site")) in
                       let _loom_order_42856_1 = ((get e.loc "occurrence")) in
                       (matches (_loom_order_42856_0) "site-match" (_loom_order_42856_1))) then (if enabled then Site else Miss)
          else let source = read loc "sort" in
            let equal = match (decoded (* probe only *)~site:"locator-sort-variant"(* end probe only *) source) with
              | Dict _ -> same_node (* probe only *)~source:(source.path,observe)(* end probe only *) sort (decoded (* probe only *)~site:"locator-sort"(* end probe only *) source)
              | _ -> same_node sort (resolve [] source) in
            if not (equal) then (if enabled then Target_sort else Miss)
            else if not (Option.fold ~none:true ~some:(fun input -> equivalent input v) (optional loc "value"))
            then (if enabled then Value else Miss)
            else if not (Option.fold ~none:true ~some:(fun input -> equivalent input e.ctx) (optional loc "context"))
            then (if enabled then Context else Miss)
            else visit_route e loc
      in
      if enabled then admission_candidate (id,e.ordinal,route);
      if route <> Selected then None else
        let owned_run = owned r in let admissible = qualified id in
        let row = if check && account_kind = "finite-and-check" then
            evidence id r "checker-output-only" false ["agreement_claim",Str "owed";
              "owned_or_replayed",Bool (if owned_run then true else false)]
          else if not (admissible && owned_run) then evidence id r "nonqualifying-run" false []
          else
            let ending = section r "end" in
            let end_kind = read ending "kind" in
            let ending_spelling = as_text end_kind in
            let reading,missing = match ending_spelling with
              | "accepted" when check -> "yes",None | "rejected" when check -> "no",None
              | "allowance-stop" when check ->
                  let axis = name ending "axis" in
                  if axis <> "work" && axis <> "construction" then supplied_error (field_path ending "axis") "allowance axis";
                  "unknown",Some (object_ ["reason",Str "cutoff";"axis",Str axis])
              | "completed" when not check ->
                  (if List.exists (fun item -> matches item "finite-value-match" v)
                        (elements (section account "values")) then "yes" else "no"),None
              | "unfinished" when not check -> "unknown",Some (reason "comparison unfinished")
              | _ -> at_error (* probe only *)((fun _seen -> fault "read_literal.end" "unsupported check/end combination" (Str _seen.path) (["end_kind",Str ending_spelling;"check",Bool (if check then true else false);"account_kind",Str account_kind;"record_kind_path",Str (field_path r "kind")]) "admission/evidence" "construct literal evidence" _seen.path; _seen) ((* end probe only *)end_kind(* probe only *)))(* end probe only *) "invalid end for account" in
            evidence id r "literal-membership" true (("reading",Str reading)::
              (match missing with Some x -> ["missing",x] | None -> [])) in
        if Probe_switch.enabled then Probe_switch.admission_step ("evidence-inspected",
          (object_ ["site",e.loc;"record",row]));
        Some row
    in
    let rows = List.filter_map inspect records in
    let counted = List.filter (fun row -> get row "counted" = Bool true) rows in
    let has status = List.exists (fun row -> string row "reading" = status) counted in
    let has_yes = has "yes" in let reading,missing = match has_yes,has "no" with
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
        let account = section (read (* probe only *)~table:"sorts"(* end probe only *) sorts (sort_id sort)) "account" in
        let account_kind = read account "kind" in
        let form condition = ["mark",Str "excluded by form";"condition",Str condition;
          "disposition",Str "refused";"evidence",Arr []] in
        (let account_spelling = as_text account_kind in match account_spelling with
         | "none" -> form "no account: admits no literal"
         | "data" -> form "data sort: never a literal"
         | "check" | "finite" | "finite-and-check" ->
             (match v with
              | Dict _ when not mapping ->
                  ["mark",Str "awaiting prerequisite";"condition",Str "literal-input mapping";
                   "disposition",Str "awaiting";"evidence",Arr []]
              | _ ->
                  let reading,missing,ev = read_literal e v sort account in
                  (let _loom_order_47875_0 = (read_fields reading missing ev) in
                   let _loom_order_47875_1 = ((if reading = "yes" then ["disposition",Str "continue"]
                    else ["disposition",Str "refused";"condition",Str ("literal reads " ^ reading)])) in
                   (_loom_order_47875_0) @ (_loom_order_47875_1)))
         | _ -> at_error (* probe only *)((fun _seen -> fault "project.account" "unsupported literal account kind" (Str _seen.path) (["value",Str account_spelling]) "admission/project" "construct projected literal fields" _seen.path; _seen) ((* end probe only *)account_kind(* probe only *)))(* end probe only *) "unknown literal account")
    | Member (checked,target,statement) ->
        let equal = same_node checked target in
        let evidence = if not equal then [] else if paper then
          [object_ ["role",Str "identity-premise";"context",e.ctx;"sort",target]]
          else same_receipts e checked target in
        if List.exists (fun row -> paper || find row "counted" = Some (Bool true)) evidence
        then read_fields "yes" [] evidence @ ["disposition",Str "continue"] else
        let missing = if equal then "no qualified same receipt" else "node identity alone" in
        let at_argument = string e.loc "kind" = "argument" in
        let test = optional tests (sort_id target) in
        (* probe only *)let report_test_lookup applicable =
          Probe_switch.admission_step ("test-lookup",
            object_ ["site",e.loc;"context",e.ctx;"statement",statement;
                     "applicable",applicable]) in(* end probe only *)
        let detail = match test with
          | Some spec when at_argument ->
              let actual = name spec "contract" in
          if ((* guard Text project-contract *)actual (* compare *)<>(* with *) "hypothetical"(* end guard *)) then begin
            (* probe only *)fault "project.contract" "contract <> hypothetical" (Str (field_path spec "contract")) ["value",Str actual;"expected",Str "hypothetical"] "admission/project" "read test for selected guard" (field_path spec "contract");(* end probe only *)
            supplied_error (field_path spec "contract") "unsupported test contract"
          end;
              let selected_test = contents spec "test" in
              (* probe only *)report_test_lookup selected_test;(* end probe only *)
              let guard = object_ ["site",e.loc;"context",e.ctx;"statement",statement;
                "test",selected_test;"contract",Str "hypothetical-test-contract";
                "charge_rule",Str "actual test work on the existing meter after arguments and before the operation"] in
              ["disposition",Str "guard-selected";"test_considered",guard]
          | _ ->
              let assumed = at_argument && (match optional prog "assumption" with None -> false | Some a ->
                (let _loom_order_50596_0 = ((read a "call")) in
                 let _loom_order_50596_1 = ((get e.loc "occurrence")) in
                 matches (_loom_order_50596_0) "assumption-call-match" (_loom_order_50596_1)) &&
                (let _loom_order_50688_0 = ((read a "position")) in
                 let _loom_order_50688_1 = ((get e.loc "position")) in
                 matches (_loom_order_50688_0) "assumption-position-match" (_loom_order_50688_1))) in
              let condition = if not at_argument then "unknown result membership has no guard site"
                else if assumed then "assumption by name is refused in slice 1"
                else "unknown membership with no specified test" in
              let applicable = Option.map (fun spec -> contents spec "test") test in
              (* probe only *)report_test_lookup (Option.value applicable ~default:Null);(* end probe only *)
              ["disposition",Str "refused";"condition",Str condition;
                "applicable_test",(match applicable with None -> Str "no specified test" | Some test_value -> test_value)]
        in read_fields "unknown" [reason missing] evidence @ detail
  in
  let stop = ref None and guards = ref [] in
  let settle ({ ordinal; _ } as e) =
    let generated = ("ordinal",Num ordinal)::e.generated in
    let disposition = match !stop with
      | Some _ ->
          if Probe_switch.enabled then Probe_switch.admission_step ("unvisited", (Num ordinal));
          ["mark",Str "unvisited after stop"]
      | None ->
          let disposition = decide e in
          private_row "disposition" (generated @ disposition);
          if Probe_switch.enabled then Probe_switch.admission_step ("disposition",
            (object_ (("ordinal",(Num ordinal))::disposition)));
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
    match e.item with Placement -> None | _ -> Some (object_ (generated @ disposition))
  in
  (let _loom_order_52982_0 = (List.filter_map settle inventory) in
   let _loom_order_52982_1 = (object_ ["program",program_id;
    "root",Str root;"form",(decoded (* probe only *)~site:"readout-form"(* end probe only *) form)]) in
   let settled = (_loom_order_52982_0) and subject = (_loom_order_52982_1) in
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
  end)

let main ?route ~key ~observer bytes =
  try evaluate ~route ~key ~observer bytes with
  | Invalid_argument msg | Json_in.Malformed msg -> prerr_endline msg; exit 2
  | Unavailable_argument path -> prerr_endline ("admission: " ^ path ^ ": unresolved parameter or declaration"); exit 2

(* The syntactic-totality certificate (CERTIFICATE.md): another judgment this
   reader makes without running anything. It reads a resolved program and one
   selected definition. It has no grant, account, pool or input, the bounded
   evaluator never asks for it, and it never asks for a run.

   A definition is certified total when its body writes at most one counted
   loop and every definition it calls stands at an earlier position and is
   itself certified. The definitions are judged in increasing position, so
   each judgment reads only settled ones. The test is a sufficient condition
   on the written text: a failure says nothing about any particular run. *)
module Certificate : sig
  val main : (* probe only *)route:int * string -> (* end probe only *)key:string -> observer:string -> string -> out_channel -> unit
end = struct
  exception Malformed of string
  let fail at fmt = Printf.ksprintf (fun why -> raise (Malformed (why ^ " at " ^ (if at = "" then "<document>" else at)))) fmt

  let str x = Json.Str x
  let i n = Json.Num (Nat.of_int n)
  let obj fields = Json.Dict (List.sort (fun (a, _) (b, _) -> String.compare a b) fields)

  (* probe only *)let step operation detail = Probe_switch.admission_step (operation, obj detail)
  (* end probe only *)
  (* A child's location is a JSON Pointer from the document's root. *)
  type input = { at : string; raw : Json.t }

  let child j key raw =
    let escape = function '~' -> "~0" | '/' -> "~1" | c -> String.make 1 c in
    { at = j.at ^ "/" ^ String.concat "" (List.map escape (List.of_seq (String.to_seq key))); raw }

  let fields j = match j.raw with
    | Json.Dict members -> List.map (fun (name, raw) -> name, child j name raw) members
    | _ -> fail j.at "expected an object"

  let items j = match j.raw with
    | Json.Arr values -> List.mapi (fun n raw -> child j (string_of_int n) raw) values
    | _ -> fail j.at "expected an array"

  let text j = match j.raw with Json.Str x -> x | _ -> fail j.at "expected a string"

  (* An object with exactly these members. *)
  let record names j =
    let members = fields j in
    List.iter (fun (name, found) -> if not (List.mem name names) then fail found.at "unknown member %s" name) members;
    fun name -> match List.assoc_opt name members with
      | Some found -> found
      | None -> fail j.at "missing member %s" name

  (* What the judgment reads of a body: the sites of its counted loops and the
     definitions it calls, each in the order the body evaluates them. *)
  type body = { loops : string list; calls : int list }  (* a call by its target's position *)

  type definition = { name : string; position : int; body : body }

  let name_ok x = x <> "" && not (String.contains x '.')

  (* The sites form one tree under the root, every local names one binder in
     scope, and every call has as many arguments as its target has parameters.
     A binder is written as its parameter or its site, so the two must not
     share a spelling, and no parameter is written twice: the same names are
     refused as in a program start. [resolve] gives a written definition's
     position and parameter count. *)
  let read_body ~resolve definition j =
    let part = record ["parameters"; "root"; "sites"] j in
    let sites = fields (part "sites") in
    List.iter (fun (occurrence, form) ->
      if not (name_ok occurrence) || occurrence = "entry" then fail form.at "site name %S in %s" occurrence definition) sites;
    let parameters = List.rev (List.fold_left (fun earlier parameter ->
      let written = text parameter in
      if List.mem written earlier then fail parameter.at "repeated parameter in %s" definition;
      if not (name_ok written) || written = "entry" || List.mem_assoc written sites then
        fail parameter.at "parameter name %S in %s" written definition;
      written :: earlier) [] (items (part "parameters"))) in
    let seen = Hashtbl.create 16 in
    let loops = ref [] and calls = ref [] in
    let site occurrence = definition ^ "." ^ occurrence in
    let rec walk scope from =
      let occurrence = text from in
      let form = match List.assoc_opt occurrence sites with
        | Some form -> form | None -> fail from.at "unknown site %s" (site occurrence) in
      if Hashtbl.mem seen occurrence then fail from.at "site %s has two parents" (site occurrence);
      Hashtbl.add seen occurrence ();
      let parts = items form in
      match List.map (fun part -> part.raw) parts, parts with
      | [Json.Str "local"; _], [_; binder] ->
        let written = text binder in
        (match List.filter (String.equal written) scope with
         | [_] -> ()
         | [] -> fail binder.at "unbound local %s" written
         | _ -> fail binder.at "the local %s names two binders in scope" written)
      | [Json.Str "literal"; _], [_; reference] -> ignore (text reference)
      | [Json.Str "call"; _; _], [_; target; arguments] ->
        let callee, expected = resolve target in
        let arguments = items arguments in
        let count = List.length arguments in
        if ((* guard Int certificate-call-arity *)count (* compare *)<>(* with *) expected(* end guard *)) then
          fail form.at "argument count at %s" (site occurrence);
        List.iter (walk scope) arguments;
        calls := callee :: !calls
      | [Json.Str "prim"; Json.Str "sub"; _], [_; _; arguments] ->
        (match items arguments with
         | [left; right] -> walk scope left; walk scope right
         | _ -> fail arguments.at "subtraction takes two operands")
      | [Json.Str "let"; _; _], [_; initializer_; body] ->
        walk scope initializer_;
        walk (site occurrence :: scope) body
      | [Json.Str "for"; _; _; _], [_; bound; seed; body] ->
        loops := occurrence :: !loops;
        walk scope bound;
        walk scope seed;
        walk ((site occurrence ^ ".x") :: (site occurrence ^ ".y") :: scope) body
      | _ -> fail form.at "unknown site form"
    in
    walk (List.map site parameters) (part "root");
    List.iter (fun (occurrence, form) ->
      if not (Hashtbl.mem seen occurrence) then fail form.at "unreachable site %s" (site occurrence)) sites;
    { loops = List.rev !loops; calls = List.rev !calls }

  (* Why a definition is not certified, in clause order. *)
  type failure =
    | Loop_count
    | Not_earlier of definition
    | Not_total of definition

  let failure_json = function
    | Loop_count -> obj ["cause", str "more-than-one-written-loop"; "clause", str "loop-count"]
    | Not_earlier d -> obj ["cause", str "callee-not-earlier"; "clause", str "callee"; "definition", str d.name; "position", i d.position]
    | Not_total d -> obj ["cause", str "earlier-callee-not-total"; "clause", str "callee"; "definition", str d.name; "position", i d.position]

  (* [callees] holds each called definition once, by position. [certified]
     answers for the positions already judged. *)
  let judge d callees certified =
    let loops = List.length d.body.loops in
    let loop_failures =
      if ((* guard Int certificate-loop-count *)loops (* compare *)>(* with *) 1(* end guard *)) then [Loop_count] else [] in
    let callee_failures = List.filter_map (fun callee ->
      let position = callee.position in
      if ((* guard Int certificate-callee-position *)position (* compare *)>=(* with *) d.position(* end guard *)) then Some (Not_earlier callee)
      else if certified position then None else Some (Not_total callee)) callees in
    loop_failures @ callee_failures

  let run ~key ~observer document out =
    if observer <> "certificate" then fail "argv[2]" "unknown observer %s" observer;
    let root = { at = ""; raw = (try Json_in.parse (* probe only *)~observe:(fun path value ->
        step "certificate-input" ["path", str path; "value", (match value with
          | Json.Dict _ -> str "object" | Json.Arr _ -> str "array" | scalar -> scalar)]) (* end probe only *)document
      with Json_in.Malformed why -> raise (Malformed ("start document: " ^ why))) } in
    let part = record ["batch"; "start"; "fixture_key"; "build"; "program_id"; "program"; "selected"] root in
    let word name = text (part name) in
    (let _loom_order_62583_0 = (word "batch") in
     let _loom_order_62583_1 = (word "start") in
     let _loom_order_62583_2 = (word "fixture_key") in
     let batch = (_loom_order_62583_0) and start = (_loom_order_62583_1) and fixture_key = (_loom_order_62583_2) in
    if not (String.starts_with ~prefix:(batch ^ "/" ^ start ^ "@") fixture_key) then
      fail "/fixture_key" "the key is not an edition of the document's batch and start";
    if ((* guard Text certificate-key *)key (* compare *)<>(* with *) fixture_key(* end guard *)) then
      fail "argv[1]" "the key differs from the document's fixture key";
    let program = record ["entry"; "definitions"] (part "program") in
    let written = fields (program "definitions") in
    (* Positions are fixed here, once. Each written name is resolved to one
       where it is read, and everything after that goes by position. *)
    let resolve j =
      let name = text j in
      let rec find position = function
        | [] -> fail j.at "unknown definition %s" name
        | (found, definition) :: _ when String.equal found name ->
          (match definition.raw with
           | Json.Dict members -> (match List.assoc_opt "parameters" members with
               | Some (Json.Arr parameters) -> position, List.length parameters
               | _ -> fail definition.at "missing parameters")
           | _ -> fail definition.at "expected an object")
        | _ :: rest -> find (position + 1) rest in
      find 1 written in
    ignore (resolve (program "entry"));
    let selected, _ = resolve (part "selected") in
    let definitions = List.mapi (fun n (name, j) ->
      if not (name_ok name) then fail j.at "definition name %S" name;
      { name; position = n + 1; body = read_body ~resolve name j }) written in
    let at_position position = List.nth definitions (position - 1) in
    let selected = at_position selected in
    let resolved = List.map (fun d ->
      d, List.map at_position (List.sort_uniq Int.compare d.body.calls)) definitions in
    (let _loom_order_64431_0 = (word "build") in
     let _loom_order_64431_1 = (word "program_id") in
     let build = (_loom_order_64431_0) and program_id = (_loom_order_64431_1) in
    let certified = Array.make (List.length definitions + 1) false in
    let emit fields =
      let b = Buffer.create 512 in
      Json.add_to_buffer b (obj (["batch", str batch; "observer", str observer; "start", str start] @ fields));
      Buffer.add_char b '\n';
      output_string out (Buffer.contents b) in
    List.iter (fun (d, callees) ->
      let position = d.position in
      if ((* guard Int certificate-selected-position *)position (* compare *)<=(* with *) selected.position(* end guard *)) then begin
        let failures = judge d callees (fun earlier ->
          let total = certified.(earlier) in
          (* probe only *)step "certificate-callee" ["definition", str d.name; "callee_position", i earlier; "total", Json.Bool total];(* end probe only *)
          total) in
        let total = match failures with [] -> true | _ :: _ -> false in
        certified.(position) <- total;
        let judgment = str (if total then "total" else "not-total") in
        let called = Json.Arr (List.map (fun c -> obj ["definition", str c.name; "position", i c.position]) callees) in
        let loop_count = i (List.length d.body.loops) in
        (* probe only *)step "certificate-judged" ["definition", str d.name; "position", i position; "total", Json.Bool total];(* end probe only *)
        emit (let _loom_order_65811_0 = ("failures", Json.Arr (List.map failure_json failures)) in
              let _loom_order_65811_1 = ("position", i position) in
              ["build", str build; "callees", called; "definition", str d.name;
              (_loom_order_65811_0); "judgment", judgment;
              "kind", str "certificate-pass"; "loop_count", loop_count; "loops", Json.Arr (List.map str d.body.loops);
              "manifest_effects", Json.Arr (if total then [] else [str "possible-nontermination"]);
              (_loom_order_65811_1); "program", str program_id; "selected", str selected.name]);
        if ((* guard Int certificate-projected *)position (* compare *)=(* with *) selected.position(* end guard *)) then
          emit ["kind", str "certificate-projection";
                "projection", obj ["callees", called; "judgment", judgment; "loop_count", loop_count]]
      end) resolved))

  let main (* probe only *)~route:(argc, selector) (* end probe only *)~key ~observer document out =
    (* probe only *)Probe_switch.admission_enter (key, observer);
    step "driver-route" (let _loom_order_66775_0 = ("argc", i argc) in
                         let _loom_order_66775_1 = ("position", i 3) in
                         [(_loom_order_66775_0); (_loom_order_66775_1); "selector", str selector]);(* end probe only *)
    match run ~key ~observer document out with
    | () -> (* probe only *)Probe_switch.admission_finish ();(* end probe only *) ()
    | exception Malformed why -> prerr_endline ("certificate: " ^ why); exit 2
end
