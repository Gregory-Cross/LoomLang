(* Read is the only stage with a table keyed by source names. Mean consumes
   integer references. Labels are indexed data for records and diagnostics. *)
open M1_data

type operation = Local of int * int | Literal of int | Call of int * int array
type definition = { arity : int; root : int; sites : operation array }
type graph = { subject : string; entry : int; defs : definition array }
type symbols = { name : string; parameters : string array; site_names : string array }
type labels = { names : symbols array; constant_names : string array }
type read = {
  graph : graph; labels : labels; constants : (string * t) array; profile : string;
  rendering : string; label_map : t
}

let label where s =
  let x = str s in
  if x = "" || String.exists (fun c -> Char.code c < 32 || c = '\127') x then
    invalid ("invalid source label at " ^ where);
  x

let table pairs =
  let result = Hashtbl.create (List.length pairs) in
  List.iter (fun (k,v) ->
    if Hashtbl.mem result k then invalid ("ambiguous source identity " ^ k);
    Hashtbl.add result k v) pairs;
  result

let indexes xs = table (List.mapi (fun i k -> k,i) xs)
let sorted_fields x = List.sort (fun (a,_) (b,_) -> String.compare a b) (fields x)
let qualified d s = d ^ "." ^ s
let form = function Local _ -> "local" | Literal _ -> "literal" | Call _ -> "call"
let in_range table i = i >= 0 && i < Array.length table

let refuse stage site invariant reason extra =
  raise (Refusal (stage,reason,Obj (["invariant",Str invariant; "site",Str site] @ extra)))

let lookup ~form map key kind at =
  match Hashtbl.find_opt map key with
  | Some i -> i
  | None -> refuse "Read" at ("unresolved-" ^ kind) ("unknown " ^ kind ^ " " ^ key ^ " at " ^ at)
              ["name",Str key;"form",Str form]

let site_label l d s =
  if not (in_range l.names d && in_range l.names.(d).site_names s) then
    invalid "index outside retained label table";
  qualified l.names.(d).name l.names.(d).site_names.(s)

let wire_op = function
  | Local (d,p) -> Arr [Str "local";nat d;nat p]
  | Literal k -> Arr [Str "literal";nat k]
  | Call (d,ss) -> Arr [Str "call";nat d;array nat ss]

let wire_graph g =
  let definition id d = Obj ["arity",nat d.arity;"id",nat id;"root_site",nat d.root;
                             "sites",array wire_op d.sites] in
  Obj ["format",Str "M1-resolved-1";"subject",Str g.subject;"entry",nat g.entry;
       "definitions",Arr (Array.to_list (Array.mapi definition g.defs))]

let decode_resolved expected v =
  exact ["format";"subject";"entry";"definitions"] v;
  if str (field "format" v) <> "M1-resolved-1" || str (field "subject" v) <> expected then
    invalid "unexpected resolved edition or subject";
  let decode_op x = match arr x with
    | [Str "local";d;p] -> Local (index d,index p)
    | [Str "literal";k] -> Literal (index k)
    | [Str "call";d;ss] -> Call (index d,Array.of_list (List.map index (arr ss)))
    | _ -> invalid "malformed resolved operation" in
  let definition id x =
    exact ["arity";"id";"root_site";"sites"] x;
    if index (field "id" x) <> id then invalid "resolved definition id differs from its array position";
    {arity=index (field "arity" x);root=index (field "root_site" x);
     sites=Array.of_list (List.map decode_op (arr (field "sites" x)))} in
  {subject=expected;entry=index (field "entry" v);
   defs=Array.of_list (List.mapi definition (arr (field "definitions" v)))}

(* The M1 fragment is shallow. Checking the exact allowed edges simultaneously
   proves reachability, acyclicity, call arity, and that each site is one occurrence. *)
let check_graph stage profile l constants g =
  if not (in_range g.defs g.entry) || Array.length g.defs <> Array.length l.names then
    invalid "entry or definition table outside its retained index";
  let operations = ref [] and reached = ref [] in
  let use d s op =
    operations := op :: !operations; reached := Arr [nat d; nat s] :: !reached in
  let lose d s invariant message xs =
    let where = if in_range l.names.(d).site_names s then site_label l d s else l.names.(d).name in
    refuse stage where invariant message (["definition",nat d;"site_index",nat s] @ xs) in
  Array.iteri (fun d def ->
    if def.arity <> Array.length l.names.(d).parameters ||
       Array.length def.sites <> Array.length l.names.(d).site_names ||
       not (in_range def.sites def.root) then
      refuse stage l.names.(d).name "definition-table" "bad arity, root or site inventory" ["definition",nat d]
  ) g.defs;
  let simple d s =
    let def = g.defs.(d) in
    if not (in_range def.sites s) then lose d s "unknown-site-index" "operand site outside its definition" [];
    match def.sites.(s) with
    | Local (owner,slot) ->
        if owner <> d || slot < 0 || slot >= def.arity then
          lose d s "formal-slot" "formal slot is outside its owning definition"
            ["owner",nat owner;"slot",nat slot;"available",Arr (List.init def.arity nat)];
        use d s "local"
    | Literal k ->
        if not (in_range constants k) then lose d s "constant-index" "literal index outside closure" ["constant",nat k];
        use d s "literal"
    | Call _ -> lose d s "unsupported-form" "nested or recursive call is outside M1" ["form",Str "call"]
  in
  let root = g.defs.(g.entry) in
  let at = site_label l g.entry root.root in
  if root.arity <> 1 then refuse stage at "entry-arity" "the entry must have one parameter" ["form",Str (form root.sites.(root.root))];
  (match root.sites.(root.root) with
   | Local _ | Literal _ ->
       if Array.length g.defs <> 1 || Array.length root.sites <> 1 then
         refuse stage at "unreached-source" "unreached definition or site outside the unary body" ["form",Str (form root.sites.(root.root))];
       simple g.entry root.root
   | Call (callee,args) ->
       if profile <> "b3-pair" then refuse stage at "unsupported-form" "call has no selected profile row" ["form",Str "call"];
       if not (in_range g.defs callee) || g.entry = callee then
         refuse stage at "callee" "dangling or recursive callee" ["form",Str "call";"callee",nat callee];
       let target = g.defs.(callee) in
       if Array.length args <> 2 || target.arity <> 2 then refuse stage at "call-arity" "expected two ordered arguments and two formals" ["form",Str "call"];
       if args.(0) = args.(1) || Array.exists ((=) root.root) args then
         refuse stage at "occurrence-tree" "repeated or cyclic occurrence edge" ["form",Str "call"];
       if Array.length root.sites <> 3 || Array.length g.defs <> 2 || Array.length target.sites <> 1 then
         refuse stage at "unreached-source" "written definitions or occurrences outside the reached tree" ["form",Str "call"];
       Array.iter (simple g.entry) args;
       use g.entry root.root "call"; simple callee target.root);
  List.sort_uniq String.compare !operations,List.rev !reached

let make_labels g l =
  let origins = ref [Arr [nat 0;nat g.entry;Null;Str "entry";Str (qualified l.names.(g.entry).name "entry")]] in
  let next = ref 1 in
  let definitions = Array.mapi (fun d sym ->
    Array.iteri (fun s site ->
      origins := Arr [nat !next;nat d;nat s;Str site;Str (site_label l d s)] :: !origins; incr next
    ) sym.site_names;
    Obj ["id",nat d;"label",Str sym.name;"parameters",array (fun s -> Str s) sym.parameters;
         "sites",array (fun s -> Str s) sym.site_names;
         "entry_site",(if g.entry = d then Str (qualified sym.name "entry") else Null)]
  ) l.names in
  Obj ["format",Str "M1-labels-1";"subject",Str g.subject;"definitions",Arr (Array.to_list definitions);
       "constants",array (fun s -> Str s) l.constant_names;"origins",Arr (List.rev !origins)]

let render g l constants profile =
  let b = Buffer.create 256 in
  let add fmt = Printf.bprintf b fmt in
  add "M1 inspected source graph\nprofile %s\nentry %s\n" profile l.names.(g.entry).name;
  Array.iter (fun (name,value) -> add "constant %s = %s\n" name (number value)) constants;
  Array.iteri (fun d def ->
    let sym = l.names.(d) in
    add "definition %s(%s) = site %s\n" sym.name (String.concat ", " (Array.to_list sym.parameters)) (site_label l d def.root);
    Array.iteri (fun s node ->
      add "  %s = " (site_label l d s);
      match node with
      | Local (owner,slot) -> add "read binder %s\n" l.names.(owner).parameters.(slot)
      | Literal k -> add "read literal %s\n" l.constant_names.(k)
      | Call (callee,args) -> add "call %s(%s)\n" l.names.(callee).name
                                (String.concat ", " (Array.to_list (Array.map (site_label l d) args)))
    ) def.sites
  ) g.defs; Buffer.contents b

let resolve bytes =
  let v = parse bytes in
  exact ["version";"profile";"program";"literals"] v;
  if bytes <> canonical v then invalid "subject bytes are not canonical M1-subject-1";
  if str (field "version" v) <> "M1-subject-1" then invalid "unknown subject edition";
  let subject = digest bytes and profile = str (field "profile" v) in
  if not (List.mem profile ["b2-pair";"b3-pair"]) then invalid "profile outside M1";
  let src = field "program" v in exact ["entry";"definitions"] src;
  let written = sorted_fields (field "definitions" src) in
  let domain = indexes (List.map fst written) in
  let entry = lookup ~form:"program" domain (label "entry" (field "entry" src)) "definition" "program.entry" in
  let constants = Array.of_list (sorted_fields (field "literals" v)) in
  Array.iter (fun (k,x) -> ignore (label "constant" (Str k)); ignore (number x)) constants;
  let cmap = indexes (List.map fst (Array.to_list constants)) in
  let used = Array.make (Array.length constants) false in
  let definitions = Array.of_list (List.mapi (fun d (name,data) ->
    ignore (label "definition" (Str name)); exact ["parameters";"root";"sites"] data;
    let parameters = Array.of_list (List.map (fun p -> qualified name (label "parameter" p)) (arr (field "parameters" data))) in
    if Array.length parameters <> List.length (List.sort_uniq String.compare (Array.to_list parameters)) then
      refuse "Read" name "ambiguous-binder" "duplicate formal in one definition" ["form",Str "definition"];
    let slots = indexes (Array.to_list parameters) in
    let sites = sorted_fields (field "sites" data) in
    let site_names = Array.of_list (List.map (fun (s,_) -> label "site" (Str s)) sites) in
    let site_ids = indexes (Array.to_list site_names) in
    if d = entry && Hashtbl.mem site_ids "entry" then
      refuse "Read" (qualified name "entry") "ambiguous-site" "source site collides with the root entry" ["form",Str "entry"];
    let root = lookup ~form:"definition" site_ids (label "root" (field "root" data)) "site" name in
    let nodes = List.map (fun (s,row) ->
      let at = qualified name s in
      match arr row with
      | [Str "local";Str p] -> Local (d,lookup ~form:"local" slots p "binder" at)
      | [Str "literal";Str k] -> let i = lookup ~form:"literal" cmap k "literal" at in used.(i) <- true; Literal i
      | [Str "call";Str target;Arr args] ->
          let callee = lookup ~form:"call" domain target "definition" at in
          Call (callee,Array.of_list (List.map (fun a -> lookup ~form:"call" site_ids (str a) "site" at) args))
      | Str tag :: _ -> refuse "Read" at "unsupported-form" ("unsupported or malformed " ^ tag) ["form",Str tag]
      | _ -> refuse "Read" at "unsupported-form" "operation needs a tag and operands" ["form",row]
    ) sites in
    {arity=Array.length parameters;root;sites=Array.of_list nodes},{name;parameters;site_names}
  ) written) in
  Array.iteri (fun i seen -> if not seen then
    refuse "Read" "program.literals" "extra-literal" "literal closure contains an unreferenced key" ["name",Str (fst constants.(i))]) used;
  let g = {subject;entry;defs=Array.map fst definitions} in
  let l = {names=Array.map snd definitions;constant_names=Array.map fst constants} in
  ignore (check_graph "Read" profile l constants g);
  let label_map = make_labels g l in
  let all_origins = List.map (fun row -> str (List.nth (arr row) 4)) (arr (field "origins" label_map)) in
  if List.length all_origins <> List.length (List.sort_uniq String.compare all_origins) then invalid "ambiguous qualified source occurrences";
  {graph=g;labels=l;constants;profile;rendering=render g l constants profile;label_map}

let mean r resolved =
  let graph = decode_resolved r.graph.subject resolved in
  let operations,reached = check_graph "Mean" r.profile r.labels r.constants graph in
  let receipt = Obj ["format",Str "M1-mean-1";"subject",Str graph.subject;"reached_sites",Arr reached;
    "entry",nat graph.entry;
    "definition_scopes",Arr (Array.to_list (Array.mapi (fun d def -> Obj
      ["definition",nat d;"formal_slots",Arr (List.init def.arity nat);"result_site",nat def.root]) graph.defs));
    "operations",strings operations;"parameter_carrier",Str "natural";"result_carrier",Str "natural";
    "admission",Str "natural-handle";"root_requests",Arr [];"use_once_made",Arr [];
    "use_once_consumed",Arr [];"store_questions",Arr []] in
  operations,receipt
