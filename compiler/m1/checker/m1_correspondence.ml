open M1_data
open M1_form

(* After W, a form occurrence identifies at most one instruction. Missing
   declarations retain only the source coordinates the comparison can establish. *)
let occurrence_place f block site =
  let step=Option.bind (get f.defs block) (fun b ->
    Array.find_index (fun ins -> let o=f.origins.(ins.origin) in o.owner=block && o.site=site) b.steps) in
  match step with
  | Some i -> instruction_place f.origins block i (Some f.defs.(block).steps.(i).origin)
  | None -> place ~block ?site ()

let row_difference expected actual =
  let rec first xs ys=match xs,ys with
    | a::ax,b::bx when equal a b -> first ax bx
    | a::_,b::_ -> Some a,Some b | a::_,[] -> Some a,None
    | [],b::_ -> None,Some b | [],[] -> None,None in
  first expected actual

let either a b=match a with Some _ -> a | None -> b

(* A graph walk consumes the candidate instruction stream. No form is generated. *)
let g1 f graph labels constants =
  let top=place () in
  same "G1" top "resolved graph subject" (field "subject" graph) f.subject;
  same "G1" (place ~block:(index (field "entry" graph)) ()) "entry definition" (field "entry" graph) (nat f.entry);
  if not (equal constants f.constants) then begin
    let rec different i xs ys=match xs,ys with
      | a::ax,b::bx when equal a b -> different (i+1) ax bx | _ -> i in
    let index=different 0 (arr constants) (arr f.constants) in
    let use=Array.find_map (fun b -> Option.map (fun i ->
      instruction_place f.origins b.id i (Some b.steps.(i).origin))
      (Array.find_index (fun s -> s.op=Literal index) b.steps)) f.defs in
    fail "G1" (Option.value ~default:top use) "literal closure" constants f.constants
  end;
  let defs=Array.of_list (arr (field "definitions" graph)) in
  let names=Array.of_list (arr (field "definitions" labels)) in
  let occurrence d site =
    let n=names.(d) in str (field "label" n) ^ "." ^
      str (List.nth (arr (field "sites" n)) site) in
  same "G1" (place ~block:(min (Array.length defs) (Array.length f.defs)) ()) "reached definition count" (nat (Array.length defs)) (nat (Array.length f.defs));
  let visited=Array.make (Array.length defs) false and events=ref [] in
  let rec visit ?from d =
    if visited.(d) then begin
      let where_=match from with None -> place ~block:d ()
        | Some loc -> Obj (("target_block",nat d) :: fields loc) in
      fail "G1" where_ "independent graph exceeds the M1 call tree" Null Null
    end;
    visited.(d)<-true;
    let loc=place ~block:d () in
    at "G1" loc (fun () ->
    let expected=defs.(d) and b=f.defs.(d) in
    same "G1" loc "resolved definition id" (field "id" expected) (nat b.id);
    same "G1" loc "source arity" (field "arity" expected) (nat b.arity);
    let sites=Array.of_list (arr (field "sites" expected)) in
    let seen=Array.make (Array.length sites) false and cursor=ref (if d=f.entry then 1 else 0) in
    let rec take ?caller s =
      let position () =
        let loc=place ~block:d ~site:s ~instruction:!cursor ?argument:(Option.map snd caller) () in
        match caller with None -> loc | Some (call,_) ->
          Obj (("caller_site",Str (occurrence d call)) :: fields loc) in
      let start=position () in
      at "G1" start (fun () ->
      if seen.(s) then fail "G1" (position ()) "independent source repeats a site" Null Null;
      seen.(s)<-true;
      let source=arr sites.(s) in
      let source_op=match source with op::_ -> op | [] -> invalid "empty resolved source operation" in
      let target_and_args=match source with
        | [Str "call";target;Arr [a;b]] ->
          let left=take ~caller:(s,1) (index a) in
          let right=take ~caller:(s,2) (index b) in Some (index target,[left;right])
        | _ -> None in
      let loc=position () in
      if !cursor>=Array.length b.steps then fail "G1" loc "missing source step" (nat s) Null;
      let step=b.steps.(!cursor) in incr cursor;
      let origin=f.origins.(step.origin) in
      let label site tag=Arr [Str (occurrence d site);tag] in
      let actual=match origin.site with Some site when site<Array.length sites -> label site (Str origin.tag)
        | Some site -> Arr [nat site;Str origin.tag] | None -> Null in
      same "G1" loc "source occurrence and operation" (label s source_op) actual;
      let path=match caller with None -> Arr [] | Some (call,j) -> Arr [indices [d;call;j;s]] in
      same "G1" loc "source argument path" path origin.path;
      events:=indices [d;s] :: !events;
      at "G1" loc (fun () -> match source,step.op,target_and_args with
       | [Str "local";owner;slot], Local i, None ->
         same "G1" loc "scoped binder" (Arr [owner;slot]) (indices [d;i])
       | [Str "literal";k], Literal i,None -> same "G1" loc "literal index" k (nat i)
       | _,Call (actual_target,args),Some (target,required_args) ->
         let mismatch=if target<>actual_target then None else
           let rec find j xs ys=match xs,ys with
             | a::ax,b::bx when a=b -> find (j+1) ax bx | [],[] -> None | _ -> Some j in
           find 1 required_args args in
         let where_=match mismatch with Some j -> Obj (("argument",nat j)::fields loc) | None -> loc in
         same "G1" where_ "call target and argument producers" (Arr [nat target;indices required_args])
           (Arr [nat actual_target;indices args]); visit ~from:loc target
       | _ -> fail "G1" loc "source instruction" (Arr source) (Str (name step.op)));
      match step.out with Some t -> t | None -> fail "G1" loc "source expression has no result" Null Null) in
    let root_site=index (field "root_site" expected) in
    let root=take root_site in
    same "G1" (exit_place (place ~block:d ~site:root_site ())) "source result" (nat root) (nat b.result);
    if !cursor<Array.length b.steps then
      fail "G1" (instruction_place f.origins d !cursor (Some b.steps.(!cursor).origin))
        "block instruction coverage" (nat !cursor) (nat (Array.length b.steps));
    Array.iteri (fun s reached -> if not reached then
      fail "G1" (place ~block:d ~site:s ()) "unreached source site" Null Null) seen)
  in
  visit (index (field "entry" graph));
  Array.iteri (fun d reached -> if not reached then
    fail "G1" (place ~block:d ()) "unreached source definition" Null Null) visited;
  Arr (List.rev !events)

(* Read only the first column of the published ABI table. The caller independently
   verifies the complete document bytes for this edition before passing them here. *)
let runtime_names bytes =
  let rec table = function
    | header :: _separator :: rows when String.starts_with ~prefix:"| Entry |" header ->
      let rec entries = function
        | row :: tail when String.starts_with ~prefix:"| `" row ->
          let cell=List.nth (String.split_on_char '|' row) 1 in
          let names=List.map (fun part ->
            let p=String.trim part in
            if not (String.starts_with ~prefix:"`m1_" p && String.ends_with ~suffix:"`" p)
            then invalid "unrecognized runtime entry row";
            String.sub p 1 (String.length p-2)) (String.split_on_char ',' cell) in
          names @ entries tail
        | _ -> [] in entries rows
    | _::rest -> table rest | [] -> invalid "runtime entry table missing" in
  let names=table (String.split_on_char '\n' bytes) in
  if names=[] || List.length names <> List.length (List.sort_uniq String.compare names)
  then invalid "empty or duplicate runtime entry declaration";
  strings names

let g2 f graph labels mean mm ma bound representation visited abi =
  let loc=place () and check=same "G2" (place ()) in
  List.iter (fun doc -> check "subject of structural declaration" f.subject (field "subject" doc)) [labels;mean;mm;ma];
  List.iter (fun doc -> List.iter (fun key -> check key (Arr []) (field key doc))
    ["root_requests";"use_once_made";"use_once_consumed"]) [mean;mm;ma;bound;representation];
  check "store questions" (Arr []) (field "store_questions" mean);
  check "retained guards" (Bool true) (field "retain_all_meaning_guards" representation);
  let visits=field "reached_sites" mean in
  let compare_rows reason expected actual locate =
    match actual with
    | Arr xs ->
      let exp,obs=row_difference (arr expected) xs in
      if exp<>None || obs<>None then fail "G2" (locate exp obs) reason expected actual
    | _ -> fail "G2" loc reason expected actual in
  compare_rows "source visit sequence" visited visits (fun exp obs ->
    match either exp obs with Some (Arr (d::s::_)) ->
      (match int_opt d,int_opt s with Some d,Some s -> occurrence_place f d (Some s)
       | block,site -> place ?block ?site ())
    | Some (Arr [d]) -> place ?block:(int_opt d) ()
    | _ -> loc);
  let entry_loc=place ~block:f.entry () in
  at "G2" entry_loc (fun () -> same "G2" entry_loc "mean entry" (nat f.entry) (field "entry" mean));
  List.iter (fun (k,s) -> check k (Str s) (field k mean))
    ["format","M1-mean-1";"admission","natural-handle";"parameter_carrier","natural";"result_carrier","natural"];
  let src_defs=arr (field "definitions" graph) in
  let scopes=List.map (fun d -> Obj ["definition",field "id" d;"result_site",field "root_site" d;
    "formal_slots",indices (List.init (index (field "arity" d)) Fun.id)]) src_defs in
  compare_rows "definition scopes" (Arr scopes) (field "definition_scopes" mean) (fun exp obs ->
    let key k = function Some (Obj pairs) -> List.assoc_opt k pairs | _ -> None in
    let block=Option.bind (either (key "definition" exp) (key "definition" obs)) int_opt in
    let result=key "result_site" exp in
    let site=Option.bind (either result (key "result_site" obs)) int_opt in
    match block,site with
    | Some d,Some s when result<>key "result_site" obs -> occurrence_place f d (Some s)
    | _ -> place ?block ());
  let ops=Array.to_list f.origins |> List.filter_map (fun o -> if o.site=None then None else Some o.tag)
    |> List.sort_uniq String.compare in
  let declared_ops=field "operations" mean in
  compare_rows "reached operations" (strings ops) declared_ops (fun exp obs ->
    let values=arr declared_ops and expected=arr (strings ops) in
    let tag=match List.find_opt (fun op -> not (List.mem op values)) expected with
      | Some _ as missing -> missing | None ->
        either (List.find_opt (fun op -> not (List.mem op expected)) values) (either exp obs) in
    match tag with Some (Str tag) ->
      (match Array.find_opt (fun o -> o.tag=tag) f.origins with
       | Some o -> occurrence_place f o.owner o.site | None -> loc)
    | _ -> loc);
  let label_rows=Array.of_list (arr (field "origins" labels)) in
  let count=Array.length label_rows and wanted=Array.length f.origins in
  if count<>wanted then begin
    let where_=if count<wanted then let o=f.origins.(count) in occurrence_place f o.owner o.site
      else match label_rows.(wanted) with
        | Arr (_::d::s::_) ->
          (match int_opt d,int_opt s with
           | Some b,Some site -> occurrence_place f b (Some site)
           | Some b,None when s=Null -> occurrence_place f b None
           | block,site -> place ?block ?site ())
        | Arr (_::d::_) -> place ?block:(int_opt d) ()
        | _ -> loc in
    fail "G2" where_ "observer label count" (nat wanted) (nat count)
  end;
  Array.iteri (fun i o -> match label_rows.(i) with
    | Arr [id;d;s;Str _;Str _] -> same "G2" (occurrence_place f o.owner o.site)
       "occurrence-to-observer index" (Arr [nat i;nat o.owner;Option.fold ~none:Null ~some:nat o.site]) (Arr [id;d;s])
    | _ -> fail "G2" (occurrence_place f o.owner o.site) "label-map origin row" Null Null) f.origins;
  let values key doc=arr (field key doc) in
  let category=function "entry" -> Some "top-entry" | "local" -> Some "local-read"
    | "literal" -> Some "literal-read" | "call" -> Some "ordinary-call" | _ -> None in
  let event name=strings ["event:" ^ name;"i";"does";"run"] in
  let member_place member =
    match Array.find_opt (fun o -> Option.fold ~none:false
      ~some:(fun name -> equal (event name) member) (category o.tag)) f.origins with
    | Some o -> occurrence_place f o.owner o.site | None -> loc in
  let required ?where_ members allows reason=List.iter (fun member ->
    if not (List.mem member allows) then
      let at=match where_ with Some where_ -> where_ | None -> member_place member in
      fail "G2" at reason member Null) members in
  let meaning=values "entries" mm and artefact=values "entries" ma in
  required meaning (values "meaning_allow" bound) "meaning guard permission";
  required meaning artefact "retained meaning guard";
  required (values "required_extras" representation) artefact "representation closure";
  required (List.filter (fun a -> not (List.mem a meaning)) artefact)
    (values "artefact_extra_allow" bound) "artefact permission";
  let categories=values "permitted_runtime_entries" representation in
  required (List.map (fun s -> Str s) ["natural-io";"observe";"release"]) categories
    "required runtime support category";
  let guard_rows=Array.mapi (fun i o ->
    let where_=occurrence_place f o.owner o.site in
    let category=match category o.tag with Some c -> c
      | None -> fail "G2" where_ "unknown paid source operation" Null Null in
    let atom=event category in
    required ~where_ [atom] meaning "source event missing from meaning guards";
    required ~where_ [Str category] categories "source event missing from permitted runtime categories";
    Obj ["origin",nat i;"runtime_category",Str category;"meaning_guard",atom]) f.origins in
  let guards=[strings ["grant:W-and-C-present";"iii";"trusted";"each-evaluation"];
              strings ["admit:natural-handle";"iii";"trusted";"each-evaluation"];
              strings ["work-allowance-stop";"i";"does";"run"]] in
  required guards meaning "admission, allowance or stop guard missing";
  Obj ["guarded_origins",Arr (Array.to_list guard_rows);"meaning_guards",Arr meaning;"artefact_entries",Arr artefact;
       "runtime_categories",field "permitted_runtime_entries" representation;
       "allowed_runtime_entries",runtime_names abi;"observer_origins",Arr (Array.to_list label_rows);
       "observer_definitions",field "definitions" labels;"root_requests",Arr [];
       "use_once_made",Arr [];"use_once_consumed",Arr []]
