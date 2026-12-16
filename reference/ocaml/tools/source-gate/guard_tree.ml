(* OCaml 5.5.2. Only annotations from this invocation's completed compile enter here. *)
open Typedtree
module Uid = Shape.Uid
module Table = Uid.Tbl
module Names = Set.Make(String)

exception State_limit of string * int

let state_limit = ref 0
let states = ref 0
let tick () =
  incr states;
  if !states >= !state_limit then raise (State_limit ("typed_traversal", !states))
let start l = l.Location.loc_start.Lexing.pos_cnum
let finish l = l.Location.loc_end.Lexing.pos_cnum

type role = Ignore | Apply | Pipe | Guard | Boolean1 | Boolean2 | Ordinary
type target = Known of role | Binding of Uid.t | Lambda of string * int * int | Read of Uid.t | Opaque
type site = string * int
type proof = Branch | Callee | Argument of proof | Through of target * proof | Unproven of string | Readers of binder list
           | Pattern of bool * binder list
           | Returns of binder list | Called of proof | Invoked of proof
           | Completes of proof * proof
and binder = { uid: Uid.t; file: string; at: int; mutable live: bool;
               mutable exported: bool; mutable sinks: int list; mutable reads: (site * proof) list }
type consumer = Live | Drop of string * int | Bound of binder list
let binders = Table.create 257
let aliases = Table.create 127
let guards = Table.create 3
(* Compiler identities distinguish the staged Guard from same-named local modules. *)
type origin = Guard_module | Guard_carrier | Probe_unit | Unresolved_package
let module_origins = Table.create 31
let packed_origins = Table.create 31
let guard_members = Table.create 31
let guard_names = ref Names.empty
let stored_capabilities = Table.create 31
let guard_unit = Path.Pident (Ident.create_persistent "Probe_switch")
let guard_path = Path.Pdot (guard_unit,"Guard")
let indirect = Hashtbl.create 127
let providers = Hashtbl.create 31
let provider file loc = Hashtbl.replace providers (file,start loc,finish loc) ()
let calls = ref []
let references = ref []
let shapes = Hashtbl.create 13
let shape name = Hashtbl.find_opt shapes name

(* Reduction is per compilation unit: OCaml's memoized local identifiers
   are unique only within one unit. Persistent shapes come from this stage. *)
let resolver annotations =
  let module R = Shape_reduce.Make(struct
    let fuel = 100
    let read_unit_shape ~unit_name = shape unit_name
  end) in
  let rec result = function
    | Shape_reduce.Resolved uid -> Some uid
    | Resolved_alias (_,r) -> result r
    | _ -> None in
  let unique = function
    | Some (Uid.Local_opaque_item _ | Uid.Internal) -> None
    | uid -> uid in
  let reduce s = unique (result (R.reduce_for_uid Env.empty s)) in
  let locations = Hashtbl.create 257 in
  List.iter (fun (loc,r) ->
    tick ();
    let uid = match r with Shape_reduce.Unresolved s -> reduce s | _ -> result r in
    let key = start loc.Location.loc, finish loc.loc in
    let observed = match r,unique uid with
      | Shape_reduce.Resolved_local_use _,_ | Approximated _,_ -> Opaque
      | _,Some u -> Binding u
      | _ -> Opaque in
    let merged = match Hashtbl.find_opt locations key,observed with
      | None,v -> v
      | Some (Binding a),Binding b when Uid.equal a b -> observed
      | _ -> Opaque in
    Hashtbl.replace locations key merged
  ) annotations.Cmt_format.cmt_ident_occurrences;
  let target loc desc =
    match desc.Types.val_kind with
    | Types.Val_prim p when p.prim_name = "%boolnot" -> Known Boolean1
    | Types.Val_prim p when p.prim_name = "%sequand" || p.prim_name = "%sequor" -> Known Boolean2
    | Types.Val_prim p when p.prim_name = "%ignore" -> Known Ignore
    | Types.Val_prim p when p.prim_name = "%apply" -> Known Apply
    | Types.Val_prim p when p.prim_name = "%revapply" -> Known Pipe
    | _ ->
        let fallback = match desc.val_uid with
          | Uid.Local_opaque_item _ | Uid.Internal -> Opaque
          | uid -> Binding uid in
        Option.value (Hashtbl.find_opt locations (start loc, finish loc)) ~default:fallback in
  let occurrence loc = match Hashtbl.find_opt locations (start loc, finish loc) with
    | Some (Binding uid) -> Some uid | _ -> None in
  reduce,target,occurrence

let rec identifier e = match e.exp_desc with
  | Texp_ident (path,loc,desc) -> Some (path,loc.loc,desc)
  | Texp_struct_item ({str_desc=Tstr_open _;_},body) -> identifier body
  | _ -> None

let rec names p = match p.pat_desc with
  | Tpat_any -> Some []
  | Tpat_var (_,loc,uid) -> Some [uid,start loc.loc]
  | Tpat_alias (inner,_,loc,uid,_) ->
      Option.map (fun rest -> (uid,start loc.loc)::rest) (names inner)
  | _ -> None

let classify target e =
  match identifier e with
  | None -> Known Ordinary
  | Some (_,loc,desc) ->
      let rec follow seen = function
        | Binding uid when Table.length guards = 1 && Table.mem guards uid -> Known Guard
        | Binding uid when Uid.Set.mem uid seen -> Opaque
        | Binding uid -> (match Table.find_opt aliases uid with
            | None -> Known Ordinary
            | Some next -> tick (); follow (Uid.Set.add uid seen) next)
        | t -> t in
      follow Uid.Set.empty (target loc desc)

let plain_args args =
  let rec loop acc = function
    | [] -> Some (List.rev acc)
    | (Asttypes.Nolabel, Arg x)::rest -> loop (x::acc) rest
    | _ -> None in
  loop [] args

let spine target expression =
  let rec walk e args operators =
    tick ();
    match e.exp_desc with
    | Texp_apply (fn,supplied) -> (match plain_args supplied with
        | Some [a;b] when classify target fn = Known Apply -> walk a (b::args) (fn::operators)
        | Some [a;b] when classify target fn = Known Pipe -> walk b (a::args) (fn::operators)
        | Some xs -> walk fn (xs @ args) operators
        | None -> e,args,operators)
    | _ -> e,args,operators in
  walk expression [] []

let super = Tast_iterator.default_iterator
let register file uid at =
  if not (Table.mem binders uid) then
    Table.add binders uid {uid;file;at;live=false;exported=false;sinks=[];reads=[]}

(* Bind consumers to compiler declaration IDs, including calls made by their
   bodies. A fingerprint is taken from the corresponding exact staged range
   only after every implementation and interface has been loaded. *)
let definitions = Table.create 257
(* The typed declaration behind each binder, and each unit's resolver, for
   the observer's sink check. *)
let declarations = Table.create 257
let unit_targets = Hashtbl.create 23
let lambda_definitions = Hashtbl.create 127
let staged_units = Hashtbl.create 23
(* A value comes from an unstaged library only when its path starts at a
   compilation unit that is not staged. The type check's load path holds only
   the staged units and the pinned toolchain's library, so such a unit is the
   library's own. The compiler identity of a value reached through a local
   module, an unpacked package, an opened local module or a functor parameter
   is the identity in its signature, which does not say which implementation
   supplies the value; such a reference never counts as library code. *)
let rec library_path = function
  | Path.Pident id -> Ident.persistent id && not (Hashtbl.mem staged_units (Ident.name id))
  | Path.Pdot (p,_) -> library_path p
  | _ -> false
let consumer_target target e =
  let fn,_,_ = spine target e in
  match identifier fn with
  | Some (_,loc,desc) -> (match desc.Types.val_kind with
      | Types.Val_prim _ -> Known Ordinary
      | _ -> (match target loc desc,desc.val_uid with
          | Opaque,(Uid.Item {comp_unit;_} as uid)
            when not (Hashtbl.mem staged_units comp_unit) -> Binding uid
          | answer,_ -> answer))
  | None -> (match fn.exp_desc with
      | Texp_function _ -> Lambda (fn.exp_loc.loc_start.pos_fname,start fn.exp_loc,finish fn.exp_loc)
      | _ -> Opaque)

let returns_argument e = match e.exp_desc with
  | Texp_function ([{fp_kind=Tparam_pat {pat_desc=Tpat_var (id,_,_);_};_}],Tfunction_body body) ->
      let rec result body = match body.exp_desc with
        | Texp_ident (Path.Pident read,_,_) when Ident.same id read -> true
        | Texp_sequence (before,after) ->
            let used = ref false in
            let it = {super with expr=(fun self v ->
              tick (); (match v.exp_desc with
               | Texp_ident (Path.Pident read,_,_) when Ident.same id read -> used := true | _ -> ());
              super.expr self v)} in
            it.expr it before; not !used && result after
        | _ -> false in result body
  | _ -> false

(* The admission read-site observer. Staging wraps a read in
   [site_value ID PRINTER (e)]. The rule names the observer by compiler
   identity and requires these exact staged declaration texts: its value is
   its third argument, and its other use of that argument is a witness that
   the pinned helper [object_] places in a Probe_switch stream step, which
   returns unit. Every declaration the observer reaches, in any staged unit,
   is pinned too (sink_pins below), so no reached code can keep or reuse the
   witness; a library value counts only through a library path. Any other
   text, or a reference that resolves elsewhere, leaves the call an ordinary
   application. *)
let observer_pin = {pin|let site_value : type a. int -> a observed_sort -> a -> a = fun site sort value ->
    let open Probe_switch.Seen in
    let witness = match sort with
      | Seen_bool -> boolean value | Seen_text -> text value
      | Seen_json -> of_json value
      | Seen_presence -> boolean (Option.is_some value)
      | Seen_optional -> (match value with Some v -> of_json v | None -> absent) in
    Probe_switch.admission_step ("admission-source-site",object_ ["site",num site;"result",wire witness]);
    value|pin}
let helper_pins = [
  {pin|let num i = Num (Nat.of_int i)|pin};
  {pin|let object_ f = Dict (List.sort (fun (a,_) (b,_) -> String.compare a b) f)|pin}]
let observers = Table.create 3
let staged_text = Hashtbl.create 23
let text_of file loc =
  let raw = match Hashtbl.find_opt staged_text file with
    | Some raw -> raw
    | None ->
        let raw = In_channel.with_open_bin file In_channel.input_all in
        Hashtbl.replace staged_text file raw; raw in
  let a = start loc and b = finish loc in
  if loc.Location.loc_ghost || a < 0 || b < a || b > String.length raw then None
  else Some (String.sub raw a (b-a))
(* The observer's sink. Every staged declaration that the observer reaches
   by reference, directly or through another reached declaration, must be a
   helper above or have one of these exact staged texts, recorded as the
   BLAKE2b-256 of its bytes (OCaml's Digest.BLAKE256). Identity is by
   compiler UID and exact text; the names in the comments are for readers. *)
let sink_pins = [
  (* probe_switch.ml of_json *) "e0b66851bdfa217c6a5c36f7d24abb2b5ccfa65a4b6cbd18bfa20edf875a1abc";
  (* probe_switch.ml absent *) "065e381f88f8de2bf4099ae9721fedf85374c0dfa14c9c2f35774da9ef82e35e";
  (* probe_switch.ml text *) "204d08b268fb502443bfb631db06acbead80aeca3973a44de858c9e6ae3936bd";
  (* probe_switch.ml boolean *) "b79ba83fbbed7ab7037d2eb48f49294907b6eb784587ce319770ff3e8babee42";
  (* probe_switch.ml wire *) "fc86948ce4e9649414e4feb67942d24876b9e60333b4139f127505d58fe3b658";
  (* probe_switch.ml current *) "c7f7c66e5af51d516e119eed34eeef65f5296c68aff79152f203deb6da7ddbc0";
  (* probe_switch.ml write *) "b547c68c6aab7cb2f0824e77cdd898481f7c9990d79b79b48cf1c89f4449fd0e";
  (* probe_switch.ml admission_step *) "fae1b6829e8e8d11473158e4e7f6668236807d3e40135b66b60922cf032d9094";
  (* json.ml add_string *) "3b42537c38eb9e8b264b58a27884d06546ecdc642a57fb3a337bd2826adceb41";
  (* json.ml check_names *) "525aacce8114fd8c4999425f43ebc4d14607fa09dcd72a62055e57c619abd56c";
  (* json.ml add_to_buffer *) "c49b2d9a95c6f601d672c0ae3b2035b064b28404f0b8b27181fcef81819371fb";
  (* nat.ml base_bits *) "83e2738217d37527e42fd2d08c8f1c7a340e53b0a715443d8f67f221e929c90a";
  (* nat.ml base *) "716755a6911b980e99ef9536086eb7f0a3032f1c52e4b06bf251ea8c95532be0";
  (* nat.ml mask *) "f103d8d9954d5379c6128ae2880023cbd394f7c6113cde4c27e48df43d28ab8f";
  (* nat.ml zero *) "84cca6963486092ef7c9323b406ea5bcf514bdda970482cbde2212ebe0ab64f2";
  (* nat.ml normalize *) "c3387d713e23155bd0025005a0a66690ea8dd0cad962aa0b807d922332fd100e";
  (* nat.ml of_int *) "c0adcecc86379ae36cef467d04cb74e0cadb0fa9095728e0e9d897ad051d77d3";
  (* nat.ml pow10 *) "03cc1a0b61028ae2a657f9f73a7275d871f2dd029c5b57ff4902fcbd63f483bd";
  (* nat.ml mul_add_small *) "b9351c5ffe08e60db68425da0caf00c4c811a42d357e10a9b6b9166182e60a86";
  (* nat.ml is_digit *) "f37fa316f838f62adbaa5a6c1259719c3ac5b3880b5930c4271f6725f32dec8a";
  (* nat.ml decode_decimal *) "b528e2560700018bfccd90e6d086245110548fc92b820fe4690c201285bf3471";
  (* nat.ml of_decimal *) "70484d04d3f66e07f24fdb3d80d4a31e64d37cf4afc6ff451c24e84256bc7cde";
  (* nat.ml divmod_small *) "3d2c6884b4632d0c3a69424969dacfeacf535d0a87d947f349f7b5e375072ab2";
  (* nat.ml to_decimal *) "a305a5ec56ced17a01ffa61e7a39a9a45b14b64d0c71b56b26366a903c18e159"]
let pinned text = List.mem text helper_pins ||
  List.mem (Digest.BLAKE256.to_hex (Digest.BLAKE256.string text)) sink_pins
(* Called after every unit's declarations are collected, since the sink
   spans units. A reference that resolves to no reached declaration must
   name an unstaged library value through a library path. *)
let observer_binding file vb =
  let visited = Hashtbl.create 31 and closed = ref true in
  let rec walk file target vb =
    let key = (file,start vb.vb_loc,finish vb.vb_loc) in
    if not (Hashtbl.mem visited key) then begin
      Hashtbl.replace visited key ();
      let local = ref Uid.Set.empty and loops = ref [] in
      let pat : type k. Tast_iterator.iterator -> k general_pattern -> unit = fun self p ->
        tick ();
        (match p.pat_desc with
         | Tpat_var (_,_,uid) | Tpat_alias (_,_,_,uid,_) -> local := Uid.Set.add uid !local
         | _ -> ());
        super.pat self p in
      (* A [for] index is bound by an identifier, not a pattern. *)
      let loop self e =
        (match e.exp_desc with Texp_for (id,_,_,_,_,_) -> loops := id :: !loops | _ -> ());
        super.expr self e in
      let binders = {super with pat; expr=loop} in
      binders.expr binders vb.vb_expr;
      let references = {super with expr=(fun self e ->
        tick ();
        (match e.exp_desc with
         | Texp_ident (Path.Pident id,_,_) when List.exists (Ident.same id) !loops -> ()
         | Texp_ident (path,loc,desc) -> (match target loc.loc desc with
             | Known _ -> ()
             | Binding uid when Uid.Set.mem uid !local -> ()
             | Binding uid -> (match Table.find_opt declarations uid,uid with
                 | Some (unit,d),_ ->
                     (match text_of unit d.vb_loc,Hashtbl.find_opt unit_targets unit with
                      | Some text,Some t when pinned text -> walk unit t d
                      | _ -> closed := false)
                 | None,(Uid.Item {comp_unit;_})
                   when not (Hashtbl.mem staged_units comp_unit) && library_path path -> ()
                 | None,Uid.Predef _ -> ()
                 | None,_ -> closed := false)
             | _ -> (match desc.Types.val_uid with
                 | Uid.Item {comp_unit;_}
                   when not (Hashtbl.mem staged_units comp_unit) && library_path path -> ()
                 | _ -> closed := false))
         | _ -> ());
        super.expr self e)} in
      references.expr references vb.vb_expr
    end in
  file = "admission.ml" && text_of file vb.vb_loc = Some observer_pin &&
  (match Hashtbl.find_opt unit_targets file with
   | Some target -> walk file target vb; !closed
   | None -> false)
let observer_candidates = ref []

(* Pinned standard-library predicate consumers, OCaml 5.5.2 sources. [Carry]:
   the predicate's answer is an operand of [&&] or [||] whose value is the
   call's value (List.exists, for_all, for_all2). [Decide]: the answer is an
   [if] condition inside the library (List.find, find_opt, filter, find_all;
   String.exists and for_all through Bytes). *)
type library = Carry | Decide
let predicates = Table.create 11
let predicate_aliases = Table.create 31
let library_table = [
  "List","exists",Carry; "List","for_all",Carry; "List","for_all2",Carry;
  "List","find",Decide; "List","find_opt",Decide; "List","filter",Decide; "List","find_all",Decide;
  "String","exists",Decide; "String","for_all",Decide]
(* [Option.fold ~none ~some], OCaml 5.5.2 option.ml: [function Some v -> some v
   | None -> none]. The value of [none] and the result of [some] are each the
   call's value. *)
let folds = Table.create 3
let fold_table = ["Option","fold"]
(* Parameter binders of a let-bound function literal with unlabelled
   parameters, keyed by the function's binder. A case-list body adds one
   unnamed final parameter. *)
let function_params = Table.create 127

let collect_definitions file target str =
  Hashtbl.replace unit_targets file target;
  let current = ref None in
  let add t = Option.iter (fun edges -> edges := t :: !edges) !current in
  let it = {super with
    value_binding=(fun self vb ->
      let outer = !current and edges = ref [] in
      let bound = pat_bound_idents_full vb.vb_pat in
      List.iter (fun (_,_,_,uid) ->
        Table.replace definitions uid (file,vb.vb_loc,edges);
        Table.replace declarations uid (file,vb)) bound;
      current := Some edges;
      (match identifier vb.vb_expr with Some _ -> add (consumer_target target vb.vb_expr) | _ -> ());
      super.value_binding self vb; current := outer;
      (* A local right-hand side executes even for a wildcard binder. Its
         callees and captured references belong to the enclosing evaluation. *)
      (match outer with None -> () | Some parent -> parent := List.rev_append !edges !parent));
    expr=(fun self e ->
      match e.exp_desc with
      | Texp_function _ ->
          let outer = !current and edges = ref [] in
          let key = (file,start e.exp_loc,finish e.exp_loc) in
          Hashtbl.replace lambda_definitions key edges;
          add (Lambda (file,start e.exp_loc,finish e.exp_loc));
          current := Some edges; super.expr self e; current := outer;
          if returns_argument e then edges := []
      | Texp_apply (fn,_) -> add (consumer_target target fn); super.expr self e
      | Texp_ident (_,loc,d) ->
          (match target loc.loc d with Binding uid -> add (Read uid) | _ -> ());
          let callable = try
            let env = Envaux.env_of_only_summary e.exp_env in
            match Types.get_desc (Ctype.expand_head env e.exp_type) with
            | Tarrow _ -> true | _ -> false
          with Env.Error _ | Not_found -> true in
          if callable then add (consumer_target target e);
          super.expr self e
      | _ -> super.expr self e)} in
  it.structure it str

let prepare file target str =
  let module_depth = ref 0 in
  let it = {super with
    module_expr = (fun self m ->
      incr module_depth;
      Fun.protect ~finally:(fun () -> decr module_depth) (fun () -> super.module_expr self m));
    structure_item = (fun self item ->
      super.structure_item self item;
      (* A nested structure can escape as a packed module or functor result.
         Its fields need a closed reader inventory before certifying a use. *)
      match item.str_desc with
      | Tstr_value (_,defs) when !module_depth > 0 ->
          List.iter (fun vb -> Option.iter (List.iter (fun (uid,_) ->
            (Table.find binders uid).exported <- true)) (names vb.vb_pat)) defs
      | _ -> ());
    value_description = (fun self d ->
    (match d.val_val.val_kind with
     | Types.Val_prim p when List.mem p.prim_name ["%ignore"; "%apply"; "%revapply"; "%boolnot"; "%sequand"; "%sequor"] ->
         Table.replace aliases d.val_val.val_uid (target d.val_name.loc d.val_val)
     | _ -> ());
    super.value_description self d);
    value_binding = (fun self vb ->
    tick ();
    Option.iter (List.iter (fun (uid,at) ->
      Table.replace binders uid {uid;file;at;live=false;exported=false;sinks=[];reads=[]};
      Option.iter (fun (_,loc,desc) -> Table.replace aliases uid (target loc desc))
        (identifier vb.vb_expr))) (names vb.vb_pat);
    (match names vb.vb_pat with
     | Some [uid,_] when file = "admission.ml" && text_of file vb.vb_loc = Some observer_pin ->
         observer_candidates := (file,vb,uid) :: !observer_candidates
     | _ -> ());
    (match names vb.vb_pat,vb.vb_expr.exp_desc with
     | Some [uid,_],Texp_function (params,body) when List.for_all (fun fp ->
         fp.fp_arg_label = Asttypes.Nolabel && (match fp.fp_kind with Tparam_pat _ -> true | _ -> false)) params ->
         let named = List.map (fun fp -> match fp.fp_kind with
           | Tparam_pat p -> (match names p with
               | Some [puid,at] -> register file puid at; Table.find_opt binders puid
               | _ -> None)
           | _ -> None) params in
         Table.replace function_params uid
           (named @ (match body with Tfunction_cases _ -> [None] | Tfunction_body _ -> []))
     | _ -> ());
    (match names vb.vb_pat,identifier vb.vb_expr with
     | Some bs,Some (path,_,desc) when library_path path && Table.mem predicates desc.Types.val_uid ->
         List.iter (fun (uid,_) -> Table.replace predicate_aliases uid desc.Types.val_uid) bs
     | _ -> ());
    super.value_binding self vb)} in
  it.structure it str

(* Typing can erase the outer delimiters of an ascribed sequence operand.
   Use the compiler parser only to recover its punctuation. Name resolution
   and the decision that this is a discarded operand both use the typed tree. *)
let sequence_sites file =
  let tree = In_channel.with_open_bin file (fun ch ->
    let lexbuf = Lexing.from_channel ch in Location.init lexbuf file; Parse.implementation lexbuf) in
  let points = ref [] and base = Ast_iterator.default_iterator in
  let it = {base with expr = (fun self e ->
    (match e.Parsetree.pexp_desc with
     | Pexp_sequence (left,_) -> tick (); points := finish left.pexp_loc :: !points
     | _ -> ());
    base.expr self e)} in
  it.structure it tree;
  Array.of_list (List.sort_uniq Int.compare !points)

let separator points left right =
  let a = finish left.exp_loc and b = start right.exp_loc in
  let rec first lo hi =
    if lo >= hi then lo else
      let mid = lo + (hi-lo)/2 in
      if points.(mid) < a then first (mid+1) hi else first lo mid in
  let n = Array.length points in
  let i = first 0 n in
  if i = n || points.(i) > b || (i+1 < n && points.(i+1) <= b) then
    failwith "unresolved source location of typed sequence separator";
  points.(i)

(* A boolean constructor pattern discriminates exactly one of the two
   values. An unconditional wildcard or [true | false] accepts both. *)
let rec booleans p = match p.pat_desc with
  | Tpat_any | Tpat_var _ -> 3
  | Tpat_alias (inner,_,_,_,_) -> booleans inner
  | Tpat_or (a,b,_) -> booleans a lor booleans b
  | Tpat_construct (_,c,[],_) when Uid.equal c.cstr_uid (Uid.of_predef_id Predef.ident_true) -> 1
  | Tpat_construct (_,c,[],_) when Uid.equal c.cstr_uid (Uid.of_predef_id Predef.ident_false) -> 2
  | _ -> 0

let rec tests_boolean = function
  | [] -> false
  | c :: rest -> (match fst (split_pattern c.c_lhs) with
      | None -> tests_boolean rest
      | Some p -> let mask = booleans p in mask = 1 || mask = 2)

(* A match binder denotes the whole scrutinee only at these positions.
   Or-pattern alternatives share their arm's compiler binding identities. *)
let rec carried p = match p.pat_desc with
  | Tpat_var (_,loc,uid) -> [uid,start loc.loc]
  | Tpat_alias (inner,_,loc,uid,_) -> (uid,start loc.loc)::carried inner
  | Tpat_or (left,right,_) -> carried left @ carried right
  | _ -> []

let canonical path = if Path.same path guard_unit then Some Probe_unit
  else if Path.same path guard_path then Some Guard_module else None

let rec capability_uid seen uid =
  if Table.mem guard_members uid || Table.mem guards uid || Table.mem stored_capabilities uid then true
  else if Uid.Set.mem uid seen then false
  else match Table.find_opt aliases uid with
    | Some (Binding next) -> tick (); capability_uid (Uid.Set.add uid seen) next
    | _ -> false

let guard_values env =
  match Mtype.scrape env (Env.find_module guard_path env).md_type with
  | Types.Mty_signature items -> List.filter_map (function
      | Types.Sig_value (id,_,Exported) ->
          let qualified = Path.Pdot (guard_path,Ident.name id) in
          Some (Env.find_value qualified env).Types.val_type
      | _ -> None) items
  | _ -> raise Not_found

let compatible_value env public typ =
  match Types.get_desc (Ctype.expand_head env typ) with
  | Tarrow _ -> List.exists (fun guard -> tick (); Ctype.is_moregeneral env guard typ) public
  | _ -> false

let origin_tracking file target occurrence implementation =
  let modules = ref Ident.empty and values = ref Ident.empty in
  let local id table = try Some (Ident.find_same id table) with Not_found -> None in
  let own_guard = ref None in
  if file = "probe_switch.ml" then Option.iter (fun str -> List.iter (fun item -> match item.str_desc with
    | Tstr_module b when Table.find_opt module_origins b.mb_uid = Some Guard_module ->
        own_guard := b.mb_id;
        Option.iter (fun id -> modules := Ident.add id Guard_module !modules) b.mb_id
    | _ -> ()) str.str_items) implementation;
  let direct_module path = Path.same path guard_path || match path,!own_guard with
    | Path.Pident id,Some guard -> Ident.same id guard
    | _ -> false in
  let direct_path = function
    | Path.Pdot (parent,"test") -> direct_module parent
    | _ -> false in
  let rec path_origin path = match canonical path with
    | Some _ as found -> found
    | None -> match path with
      | Path.Pident id -> local id !modules
      | Path.Pdot (parent,"Guard") when path_origin parent = Some Probe_unit -> Some Guard_module
      | _ -> None in
  let rec mentions path = match path_origin path with
    | Some (Guard_module | Guard_carrier | Unresolved_package) -> true
    | _ -> match path with
      | Path.Papply (f,a) -> mentions f || mentions a || path_origin a = Some Probe_unit
      | Path.Pdot (p,_) | Path.Pextra_ty (p,_) -> mentions p
      | Path.Pident _ -> false in
  let rec uncertain path = match path_origin path with
    | Some (Guard_carrier | Unresolved_package) -> true
    | _ -> match path with
      | Path.Papply (f,a) -> uncertain f || uncertain a
      | Path.Pdot (p,_) | Path.Pextra_ty (p,_) -> uncertain p
      | Path.Pident _ -> false in
  let resolved loc fallback = match occurrence loc with
    | Some uid when Table.mem module_origins uid -> Table.find_opt module_origins uid
    | _ -> fallback in
  (* Do not treat an opaque functor result or formal parameter exposing the
     guard surface as a proved ordinary implementation. Concrete local modules
     are still distinguished by their compiler identities. *)
  let possible_surface env signature =
    let scope = Envaux.env_of_only_summary env in
    try
      let public = (Env.find_module guard_path scope).md_type in
      let rec contains env seen mty =
        tick ();
        (* Inclusion is the compiler's full module coercion check, including
           value signatures, type equations, private declarations and variance. *)
        try ignore (Includemod.modtypes ~loc:Location.none env ~mark:false public mty); true
        with Includemod.Error _ ->
          match Mtype.scrape env mty with
          | Types.Mty_signature items ->
              let inner = Env.add_signature items env in
              List.exists (fun item ->
                tick ();
                (* A signature may combine an independently supplied field
                   with a compatible slice of Guard. Let the compiler check
                   each projection in its own signature environment. *)
                try ignore (Includemod.modtypes ~loc:Location.none inner ~mark:false
                              public (Types.Mty_signature [item])); true
                with Includemod.Error _ ->
                  match item with
                  | Types.Sig_value (_,d,Exported) ->
                      (match Types.get_desc (Ctype.expand_head inner d.val_type) with
                       | Tarrow _ | Tvar _ | Tunivar _ -> true
                       | _ -> false)
                  | Types.Sig_module (_,_,d,_,Exported) ->
                      not (Uid.Set.mem d.md_uid seen) &&
                      contains inner (Uid.Set.add d.md_uid seen) d.md_type
                  | _ -> false) items
          | Mty_alias path ->
              let p = Env.normalize_module_path None env path in
              let d = Env.find_module p env in
              not (Uid.Set.mem d.md_uid seen) &&
              contains env (Uid.Set.add d.md_uid seen) d.md_type
          | Mty_functor (_,result) -> contains env seen result
          | Mty_ident _ -> true in
      contains scope Uid.Set.empty signature
    with Env.Error _ | Not_found -> true in
  let formal = function
    | Named (Some id,_,t) when possible_surface t.mty_env t.mty_type ->
        modules := Ident.add id Unresolved_package !modules
    | _ -> () in
  let rec module_origin m = match m.mod_desc with
    | Tmod_ident (p,l) -> resolved l.loc (path_origin p)
    | Tmod_constraint (inner,_,_,_) -> module_origin inner
    | Tmod_structure st when List.exists (fun item -> match item.str_desc with
        | Tstr_value (_,bindings) -> List.exists (fun b ->
            match identifier b.vb_expr with
            | Some (p,l,d) ->
                (mentions p && not (uncertain p)) ||
                capability_uid Uid.Set.empty d.val_uid ||
                (match target l d with Binding u -> capability_uid Uid.Set.empty u | _ -> false)
            | None -> false) bindings
        | Tstr_module b -> module_origin b.mb_expr = Some Guard_module ||
                          module_origin b.mb_expr = Some Guard_carrier
        | Tstr_include i -> module_origin i.incl_mod = Some Guard_module ||
                           module_origin i.incl_mod = Some Guard_carrier
        | _ -> false) st.str_items -> Some Guard_carrier
    | Tmod_apply _ | Tmod_apply_unit _ when possible_surface m.mod_env m.mod_type ->
        Some Unresolved_package
    | Tmod_unpack (e,_) -> (match value_origin e with
        | Some _ as origin -> origin
        | None when possible_surface m.mod_env m.mod_type -> Some Unresolved_package
        | None -> None)
    | _ -> None
  and value_origin e = match e.exp_desc with
    | Texp_pack m -> module_origin m
    | Texp_function (_,Tfunction_body body) -> value_origin body
    | Texp_apply (fn,_) -> value_origin fn
    | Texp_let (_,_,body) | Texp_struct_item (_,body) -> value_origin body
    | Texp_ifthenelse (_,a,Some b) ->
        (match value_origin a,value_origin b with
         | None,None -> None | Some x,Some y when x=y -> Some x
         | _ -> Some Unresolved_package)
    | Texp_ident (path,l,d) -> (match target l.loc d with
        | Binding uid when Table.mem packed_origins uid -> Table.find_opt packed_origins uid
        | _ -> (match path with Path.Pident id -> local id !values | _ -> None))
    | _ -> None in
  let it = {super with
    module_expr=(fun self m ->
      (match m.mod_desc with Tmod_functor (arg,_) -> formal arg | _ -> ());
      super.module_expr self m);
    module_type=(fun self m ->
      (match m.mty_desc with Tmty_functor (arg,_) -> formal arg | _ -> ());
      super.module_type self m);
    module_binding=(fun self b ->
      tick ();
      if Table.find_opt module_origins b.mb_uid = Some Guard_module then provider file b.mb_loc;
      Option.iter (fun o ->
        provider file b.mb_loc;
        Option.iter (fun id -> modules := Ident.add id o !modules) b.mb_id;
        Table.replace module_origins b.mb_uid o) (module_origin b.mb_expr);
      super.module_binding self b);
    value_binding=(fun self v ->
      tick (); Option.iter (fun o -> provider file v.vb_loc; List.iter (fun (id,_,_,uid) ->
        values := Ident.add id o !values; Table.replace packed_origins uid o)
        (pat_bound_idents_full v.vb_pat)) (value_origin v.vb_expr);
      super.value_binding self v)} in
  Option.iter (it.structure it) implementation;
  mentions,uncertain,module_origin,direct_path,direct_module,resolved,path_origin

let scan file target occurrence info =
  let annots = info.Cmt_format.cmt_annots in
  let implementation = match annots with Cmt_format.Implementation s -> Some s | _ -> None in
  let mentions,uncertain,module_origin,direct_path,direct_module,resolved,path_origin =
    origin_tracking file target occurrence implementation in
  let module Offsets = Map.Make(Int) in
  let allowed = ref Offsets.empty in
  let allow loc = allowed := Offsets.add (start loc) (finish loc) !allowed in
  (* CMT also records the prefixes of a qualified name. A prefix of an
     allowed callee or literal lies inside its exact source interval. *)
  let permitted loc =
    match Offsets.find_last_opt (fun k -> k <= start loc) !allowed with
    | Some (_,upper) -> finish loc <= upper
    | None -> false in
  (* Only syntax that introduces the enclosing probe's names is exempt.
     Preserve an occurrence in a package or functor argument. *)
  let enclosing path loc = resolved loc (path_origin path) = Some Probe_unit in
  let rec allow_enclosing = function
    | {mod_desc=Tmod_ident (p,l);_} when enclosing p l.loc ->
        allow l.loc
    | {mod_desc=Tmod_constraint (m,_,_,_);_} -> tick (); allow_enclosing m
    | _ -> () in
  let mark loc reason =
    if not loc.Location.loc_ghost then
      match Hashtbl.find_opt indirect (file,start loc) with
      | Some "unresolved-guard-identity" -> ()
      | Some _ when reason = "guard-typed-reference" -> ()
      | _ -> Hashtbl.replace indirect (file,start loc) reason in
  let member loc desc =
    capability_uid Uid.Set.empty desc.Types.val_uid ||
    match target loc desc with
    | Binding uid -> capability_uid Uid.Set.empty uid | _ -> false in
  let possible env typ =
    let env = Envaux.env_of_only_summary env in
    try compatible_value env (guard_values env) typ
    with Env.Error _ | Not_found -> true in
  let callable e =
    let env = Envaux.env_of_only_summary e.exp_env in
    try match Types.get_desc (Ctype.expand_head env e.exp_type) with
      | Tarrow _ | Tvar _ | Tunivar _ -> true | _ -> false
    with Env.Error _ | Not_found -> true in
  (* A library predicate consumer is named by compiler identity through a
     library path, or through an immutable name bound once to it and
     resolved by the compiler to that binder; the identity in a signature
     alone names no implementation. *)
  let library_role path loc desc =
    let alias uid = Option.bind (Table.find_opt predicate_aliases uid) (Table.find_opt predicates) in
    match (if library_path path then Table.find_opt predicates desc.Types.val_uid else None) with
    | Some role -> Some role
    | None -> (match target loc desc with Binding uid -> alias uid | _ -> None) in
  (* Count declared argument slots. An omitted argument remains a partial
     application. Inspect the declaration before instantiation, since an
     applied polymorphic helper can itself return a function. *)
  let rec applied_member count e =
    match e.exp_desc with
    | Texp_apply (fn,args) when List.for_all (function _,Arg _ -> true | _,Omitted _ -> false) args ->
        tick ();
        applied_member (count + List.length args) fn
    | Texp_ident (Path.Pdot (parent,name),l,d)
      when count > 0 && name <> "test" &&
           (direct_module parent ||
            (match parent with Path.Pdot (outer,"Guard") -> path_origin outer = Some Probe_unit | _ -> false)) ->
        let env = Envaux.env_of_only_summary e.exp_env in
        let arrow typ = Types.get_desc (Ctype.expand_head env typ) in
        let rec saturated remaining typ =
          tick ();
          match arrow typ with
          | Tarrow (_,_,result,_) -> remaining > 0 && saturated (remaining-1) result
          | _ -> true in
        (try match arrow d.val_type with
         | Tarrow (_,_,result,_) when saturated (count-1) result -> allow l.loc
         | _ -> ()
         with Env.Error _ | Not_found -> ())
    | _ -> () in
  (* A record label summarizes every instance, including updates. Propagate
     direct copies before scanning uses, since a write may follow a read in
     source order. UIDs keep same-spelled labels and values separate. *)
  let record_transports st =
    let transfers = Table.create 31 and pending = Queue.create () in
    let activate uid =
      if not (Table.mem stored_capabilities uid) then begin
        Table.replace stored_capabilities uid ();
        Queue.add uid pending
      end in
    let link source destination =
      if capability_uid Uid.Set.empty source then activate destination
      else
        let users = Option.value (Table.find_opt transfers source) ~default:[] in
        Table.replace transfers source (destination::users) in
    let rec supply uid e =
      tick ();
      match e.exp_desc with
      | Texp_ident (p,l,d) ->
          if member l.loc d || (mentions p && (not (uncertain p) || possible e.exp_env e.exp_type))
          then activate uid
          else begin
            link d.val_uid uid;
            match target l.loc d with Binding u when not (Uid.equal u d.val_uid) -> link u uid | _ -> ()
          end
      | Texp_field (_,_,d) -> link d.lbl_uid uid
      | Texp_pack m when module_origin m <> None -> activate uid
      | Texp_apply (fn,_) when callable e -> supply uid fn
      | Texp_let (_,_,body) | Texp_struct_item (_,body) | Texp_sequence (_,body) -> supply uid body
      | Texp_ifthenelse (_,a,b) -> supply uid a; Option.iter (supply uid) b
      | Texp_match (_,cases,_,_) -> List.iter (fun case -> supply uid case.c_rhs) cases
      | _ -> () in
    let it = {super with
      value_binding=(fun self vb ->
        Option.iter (List.iter (fun (uid,_) -> supply uid vb.vb_expr)) (names vb.vb_pat);
        super.value_binding self vb);
      expr=(fun self e ->
        (match e.exp_desc with
         | Texp_record {fields;_} -> Array.iter (function
             | d,Overridden (_,value) -> supply d.Data_types.lbl_uid value
             | _ -> ()) fields
         | Texp_setfield (_,_,d,value) -> supply d.lbl_uid value
         | _ -> ());
        super.expr self e)} in
    it.structure it st;
    while not (Queue.is_empty pending) do
      tick ();
      let source = Queue.take pending in
      List.iter activate (Option.value (Table.find_opt transfers source) ~default:[])
    done in
  Option.iter record_transports implementation;
  let ordinary_values = Hashtbl.create 7 in

  let points = lazy (sequence_sites file) in
  let other = Unproven "other-expression" in
  let read loc desc legacy proof = match target loc desc with
    | Binding uid -> Option.iter (fun b ->
        b.reads <- ((file,start loc),proof) :: b.reads;
        match legacy with
        | Drop (_,at) when b.file = file -> b.sinks <- at :: b.sinks
        | _ -> b.live <- true) (Table.find_opt binders uid)
    | _ -> () in
  let rec expr legacy proof e =
    tick ();
    match e.exp_desc with
    | Texp_ident (path,loc,desc) ->
        let ambiguous = uncertain path && not (member loc.loc desc) in
        (* Opaque signatures may seal the guard's sort and relation. Nominal
           comparison with the public signature cannot disprove a callable
           projection here, even when an applicative path has a unique UID. *)
        let compatible = not ambiguous || callable e in
        if not compatible then Hashtbl.replace ordinary_values (start loc.loc) (finish loc.loc);
        if not (permitted loc.loc) && (match proof with Callee -> false | _ -> true) &&
           (mentions path || member loc.loc desc || classify target e = Known Guard) && compatible then
          mark loc.loc (if ambiguous then "possible-guard-value-reference" else "guard-value-reference");
        if (direct_path path ||
            (mentions path && (match path with Path.Pdot (_,"test") -> true | _ -> false)))
           && compatible && classify target e <> Known Guard && not (member loc.loc desc) then
          mark loc.loc "unresolved-guard-identity";
        (match path,loc.txt with
         | Path.Pdot (Path.Pdot (Path.Pident id,_),_),
           Longident.Ldot ({txt=Ldot ({txt=Lident "Probe_switch";_},{txt="Guard";_});_},{txt="test";_})
           when not (Ident.persistent id) && not (mentions path) &&
             classify target e <> Known Guard && not (member loc.loc desc) ->
             (match occurrence loc.loc with
              | Some uid when not (Table.mem guard_members uid) ->
                  Printf.printf "S\t%s\t%d\n" file (start loc.loc)
              | _ -> ())
         | _ -> ());
        read loc.loc desc legacy proof;
        (match proof with
         | Callee -> ()
         | _ when classify target e = Known Guard ->
             references := (file,start loc.loc,proof) :: !references
         | _ -> ())
    | Texp_construct (l,c,args) ->
        (match Types.get_desc c.cstr_res with
         | Tconstr (path,_,_) when mentions path ->
             mark l.loc "guard-constructor-reference"
         | _ -> ());
        List.iter (expr Live other) args
    | Texp_field (record,_,d) | Texp_atomic_loc (record,_,d) ->
        if Table.mem stored_capabilities d.lbl_uid then
          mark e.exp_loc "guard-record-field-reference";
        expr Live other record
    | Texp_struct_item (item,body) ->
        let it = iterator () in it.structure_item it item; expr legacy proof body
    | Texp_sequence (left,right) ->
        expr (Drop ("sequence-statement",separator (Lazy.force points) left right))
             (Unproven "sequence-statement") left;
        expr legacy proof right
    | Texp_let (_,defs,body) -> List.iter binding defs; expr legacy proof body
    (* By OCaml's evaluation rule the value of a conditional or of a match
       is the value of the selected arm, so each arm's value has the
       surrounding consumer. Effect handlers keep the ordinary context. *)
    | Texp_ifthenelse (condition,yes,no) ->
        expr Live Branch condition; expr legacy proof yes; Option.iter (expr legacy proof) no
    | Texp_while (condition,body) -> expr Live Branch condition; expr Live other body
    | Texp_match (scrutinee,cases,effects,_) ->
        (* A column holds, per case, the value pattern applied to one value,
           whether the case has a [when] condition, and whether every other
           component of a tuple scrutinee is matched there by a pattern that
           cannot fail. *)
        let select column =
          let carried_by_arm = List.concat_map (fun (p,_,_) -> match p with
            | None -> []
            | Some p -> List.map (fun (uid,at) ->
                register file uid at; Table.find binders uid) (carried p)) column in
          let single_binding = match column with
            | [Some p,false,_] -> (match names p with Some (_::_) -> true | _ -> false)
            | _ -> false in
          let tests p = let mask = booleans p in mask = 1 || mask = 2 in
          let rec first_tests = function
            | [] -> false
            | (None,_,_) :: rest -> first_tests rest
            | (Some p,_,_) :: _ -> tests p in
          (* The selected case examines the value on every path when each
             case up to the first one that tests the value with no other
             refutable component tests it too. That case is always tried
             when reached, and a case selected before it tested the value. *)
          let rec covered = function
            | [] -> true
            | (None,_,_) :: rest -> covered rest
            | (Some p,_,free) :: rest -> tests p && (free || covered rest) in
          let examined = first_tests column && covered column in
          match examined || single_binding,carried_by_arm with
          | true,[] -> Branch
          | false,[] when first_tests column -> Unproven "tuple-column-with-refutable-sibling"
          | false,[] -> Unproven "match-without-boolean-test"
          | discriminates,bs -> Pattern (discriminates,bs) in
        let whole = List.map (fun c -> fst (split_pattern c.c_lhs),c.c_guard <> None) cases in
        (* A syntactic tuple matched only by unlabelled tuple patterns of its
           width, or by wildcards, is matched component by component. A case
           that tests a component may fail on another component first, so
           a later case can be selected with the component unexamined
           ([covered] above). *)
        let rec irrefutable p = match p.pat_desc with
          | Tpat_any | Tpat_var _ -> true
          | Tpat_alias (q,_,_,_,_) -> irrefutable q
          | _ -> false in
        let columns = match scrutinee.exp_desc with
          | Texp_tuple components when List.for_all (fun (l,_) -> l = None) components ->
              let width = List.length components in
              let row (p,guarded) = match p with
                | None -> Some (List.init width (fun _ -> None,guarded))
                | Some ({pat_desc=Tpat_tuple parts;_}) when List.length parts = width &&
                    List.for_all (fun (l,_) -> l = None) parts ->
                    Some (List.map (fun (_,q) -> Some q,guarded) parts)
                | Some ({pat_desc=Tpat_any;_} as q) -> Some (List.init width (fun _ -> Some q,guarded))
                | Some _ -> None in
              let rows = List.map row whole in
              if List.for_all Option.is_some rows then
                let rows = List.map Option.get rows in
                Some (List.mapi (fun i (_,e) ->
                  e,List.map (fun r ->
                    let free = List.for_all Fun.id (List.mapi (fun j (p,_) ->
                      j = i || (match p with Some q -> irrefutable q | None -> true)) r) in
                    let p,guarded = List.nth r i in p,guarded,free) rows) components)
              else None
          | _ -> None in
        (match columns with
         | Some parts -> List.iter (fun (e,column) -> expr Live (select column) e) parts
         | None -> expr Live (select (List.map (fun (p,g) -> p,g,true) whole)) scrutinee);
        List.iter (case_with legacy proof) cases; List.iter case effects
    (* A function literal bound to names: its body's value is the value of
       each full call through those names. *)
    | Texp_function (params,body) when (match proof with Readers (_::_) -> true | _ -> false) ->
        let bs = match proof with Readers bs -> bs | _ -> [] in
        let it = iterator () in
        List.iter (fun fp -> match fp.fp_kind with
          | Tparam_pat p -> it.pat it p
          | Tparam_optional_default (p,default) -> it.pat it p; expr Live other default) params;
        (match body with
         | Tfunction_body b -> expr Live (Returns bs) b
         | Tfunction_cases {cases;_} -> List.iter (case_with Live (Returns bs)) cases)
    | Texp_apply (callee,arguments) ->
        let fn,args,operators = spine target e in
        if operators = [] then applied_member (List.length args) fn;
        let visit_callees fn_proof = List.iter (expr Live other) operators; expr Live fn_proof fn in
        (match identifier fn, classify target fn, args with
         | Some (_,loc,_), Known Guard, [_;_;_;_;_] ->
             let direct = match fn.exp_desc with
               | Texp_ident (path,_,_) -> direct_path path && operators = []
               | _ -> false in
             if direct then allow loc else mark loc "indirect-guard-application";
             calls := (file,start loc,legacy,proof) :: !calls;
             visit_callees Callee;
             List.iteri (fun i arg ->
               (* The literal sort and relation are part of the direct operation. *)
               match arg.exp_desc with
               | Texp_construct (l,_,[]) when direct && (i = 1 || i = 2) -> allow l.loc
               | _ -> expr Live (Unproven "function-argument") arg) args
         | Some (_,loc,_), Known Guard, _ ->
             mark loc "partial-guard-application";
             references := (file,start loc,Unproven "partial-guard-application") :: !references;
             visit_callees Callee; List.iter (expr Live (Unproven "function-argument")) args
         | Some (_,loc,_), Known Ignore, [arg] ->
             visit_callees other; expr (Drop ("ignore-argument",start loc)) (Through (consumer_target target fn,Unproven "ignore-argument")) arg
         | _, Known Boolean2, [a;b] ->
             let proof = Through (consumer_target target fn,proof) in
             visit_callees other; expr Live proof a; expr Live proof b
         | _, Known Boolean1, [a] -> visit_callees other; expr Live (Through (consumer_target target fn,proof)) a
         (* By OCaml's evaluation rule, applying a function literal with n
            unlabelled parameters to n arguments evaluates the arguments,
            binds them and yields the body's value, as nested [let]s do. *)
         | None, _, _ when (match fn.exp_desc with
             | Texp_function (params,Tfunction_body _) ->
                 List.length params = List.length args &&
                 List.for_all (fun fp -> fp.fp_arg_label = Asttypes.Nolabel &&
                   (match fp.fp_kind with Tparam_pat _ -> true | _ -> false)) params
             | _ -> false) ->
             (match fn.exp_desc with
              | Texp_function (params,Tfunction_body body) ->
                  List.iter (expr Live other) operators;
                  let it = iterator () in
                  List.iter2 (fun fp arg -> match fp.fp_kind with
                    | Tparam_pat p ->
                        it.pat it p;
                        let inner_legacy,inner_proof = match names p with
                          | Some [] -> Drop ("wildcard-binding",start p.pat_loc),Unproven "wildcard-binding"
                          | Some bs ->
                              let bs = List.map (fun (uid,at) -> register file uid at; Table.find binders uid) bs in
                              (match identifier arg with
                               | Some (path,_,desc) when library_path path && Table.mem predicates desc.Types.val_uid ->
                                   List.iter (fun b -> Table.replace predicate_aliases b.uid desc.Types.val_uid) bs
                               | _ -> ());
                              Bound bs,Readers bs
                          | None -> Live,Unproven "other-binding-pattern" in
                        expr inner_legacy inner_proof arg
                    | _ -> assert false) params args;
                  expr legacy proof body
              | _ -> assert false)
         (* A full call of the pinned admission read-site observer yields its
            third argument. *)
         | Some (_,loc,desc), _, [site; sort; value] when
             (match target loc desc with Binding uid -> Table.mem observers uid | _ -> false) ->
             visit_callees other;
             expr Live other site; expr Live other sort;
             expr legacy (Through (consumer_target target fn,proof)) value
         (* A full call of the pinned [Option.fold] with both labelled
            arguments: the [some] result is the call's value whenever [some]
            runs. The [none] argument is evaluated before the choice and is
            discarded when the option holds a value, so an answer there
            stays open. The fold is named through a library path. *)
         | None, _, _ when not (callable e) &&
             (match identifier callee with
              | Some (path,_,desc) -> library_path path && Table.mem folds desc.Types.val_uid
              | None -> false) &&
             List.for_all (function _,Arg _ -> true | _,Omitted _ -> false) arguments ->
             expr Live other callee;
             List.iter (function
               | Asttypes.Labelled "none", Arg a -> expr Live (Unproven "eager-fold-default") a
               | Asttypes.Labelled "some", Arg ({exp_desc = Texp_function ([fp],Tfunction_body b);_})
                 when fp.fp_arg_label = Asttypes.Nolabel ->
                   let it = iterator () in
                   (match fp.fp_kind with
                    | Tparam_pat p -> it.pat it p
                    | Tparam_optional_default (p,default) -> it.pat it p; expr Live other default);
                   expr legacy proof b
               | Asttypes.Labelled "some", Arg a -> expr Live (Invoked proof) a
               | _, Arg a -> expr Live (Through (consumer_target target callee,Argument proof)) a
               | _, Omitted _ -> ()) arguments
         (* A full call of a pinned library predicate consumer: the
            predicate's answer is decided inside the library or carried to
            the call's value. *)
         | Some (path,loc,desc), _, predicate :: rest when operators = [] &&
             library_role path loc desc <> None ->
             let answer = match library_role path loc desc with
               | Some Decide -> Branch
               | _ -> Through (Known Boolean2,proof) in
             visit_callees other;
             (match predicate.exp_desc with
              | Texp_function (params,body) when List.for_all (fun fp -> fp.fp_arg_label = Asttypes.Nolabel) params ->
                  let it = iterator () in
                  List.iter (fun fp -> match fp.fp_kind with
                    | Tparam_pat p -> it.pat it p
                    | Tparam_optional_default (p,default) -> it.pat it p; expr Live other default) params;
                  (match body with
                   | Tfunction_body b -> expr Live answer b
                   | Tfunction_cases {cases;_} -> List.iter (case_with Live answer) cases)
              | _ -> expr Live (Invoked answer) predicate);
             List.iter (expr Live (Through (consumer_target target fn,Argument proof))) rest
         (* A full call through a local name: the read records the call's
            consumer, and an argument reaches the matching parameter of a
            let-bound function literal as a binding does. *)
         | Some (_,loc,desc), _, _ when operators = [] && not (callable e) &&
             (match target loc desc with Binding uid -> Table.mem binders uid | _ -> false) ->
             let uid = match target loc desc with Binding uid -> uid | _ -> assert false in
             expr Live (Called proof) fn;
             let through = Through (consumer_target target fn,Argument proof) in
             (match Table.find_opt function_params uid with
              | Some ps when List.length ps = List.length args ->
                  List.iter2 (fun p arg -> match p with
                    | Some b -> expr (Bound [b]) (Through (consumer_target target fn,Readers [b])) arg
                    | None -> expr Live through arg) ps args
              | _ -> List.iter (expr Live through) args)
         (* A partial application of a let-bound function literal is that
            function with its first parameters bound: its value has the
            surrounding context. The body, and so each parameter's reads,
            runs only when that value is fully called, so an argument
            reaches its parameter only when the value's consumer shows a
            full call (Completes in [assessment]). *)
         | Some (_,loc,desc), _, _ :: _ when operators = [] && callable e &&
             (match target loc desc with
              | Binding uid -> (match Table.find_opt function_params uid with
                  | Some ps -> List.length args < List.length ps | None -> false)
              | _ -> false) ->
             let uid = match target loc desc with Binding uid -> uid | _ -> assert false in
             expr Live proof fn;
             let ps = Table.find function_params uid in
             List.iteri (fun i arg -> match List.nth ps i with
               | Some b -> expr (Bound [b]) (Through (consumer_target target fn,Completes (proof,Readers [b]))) arg
               | None -> expr Live (Through (consumer_target target fn,Argument proof)) arg) args
         | _ ->
             (* A full call with labelled or omitted arguments through a local
                name still records the call's consumer at the read. *)
             let callee_proof = match identifier callee with
               | Some (_,cloc,cdesc) when not (callable e) &&
                   (match target cloc cdesc with Binding uid -> Table.mem binders uid | _ -> false) -> Called proof
               | _ -> other in
             expr Live callee_proof callee;
             List.iter (function _,Arg arg -> expr Live (Through (consumer_target target fn,Argument proof)) arg
                               | _,Omitted _ -> ()) arguments)
    | _ -> super.expr (iterator ()) e
  and binding vb =
    let legacy,proof = match names vb.vb_pat with
      | Some [] -> Drop ("wildcard-binding",start vb.vb_pat.pat_loc),Unproven "wildcard-binding"
      | Some bs ->
          let binders = List.map (fun (uid,_) -> Table.find binders uid) bs in
          Bound binders,Readers binders
      | None -> Live,Unproven "other-binding-pattern" in
    expr legacy proof vb.vb_expr
  and case_with : type k. consumer -> proof -> k case -> unit = fun legacy proof c ->
    let it = iterator () in it.pat it c.c_lhs;
    Option.iter (expr Live Branch) c.c_guard;
    expr legacy proof c.c_rhs
  and case : type k. k case -> unit = fun c -> case_with Live other c
  and iterator () : Tast_iterator.iterator =
    let note_path path loc =
      match resolved loc (path_origin path) with
      | Some Probe_unit -> allow loc
      | Some _ -> mark loc "guard-module-reference"
      | None when mentions path -> mark loc "guard-module-reference"
      | None -> () in
    {super with module_type=(fun self t ->
                  (match t.mty_desc with
                   | Tmty_alias (p,l) -> note_path p l.loc
                   | Tmty_typeof m -> allow_enclosing m
                   | _ -> ());
                  super.module_type self t);
                open_description=(fun self d ->
                  let p,l = d.open_expr in note_path p l.loc; super.open_description self d);
                open_declaration=(fun self d -> allow_enclosing d.open_expr; super.open_declaration self d);
                module_binding=(fun self b -> allow_enclosing b.mb_expr; super.module_binding self b);
                structure_item=(fun self s ->
                  (match s.str_desc with Tstr_include i -> allow_enclosing i.incl_mod | _ -> ());
                  super.structure_item self s);
                module_expr=(fun self m ->
                  (match m.mod_desc with
                   | Tmod_ident (p,l) when not (permitted l.loc) && (module_origin m <> None || mentions p) ->
                       mark l.loc "guard-module-reference"
                   | _ -> ());
                  super.module_expr self m);
                expr=(fun _ e -> expr Live other e);
                case=(fun _ c -> case c);
                value_binding=(fun _ vb -> binding vb)} in
  let walk (it : Tast_iterator.iterator) = match annots with
  | Implementation s -> it.structure it s
  | Interface s -> it.signature it s
  | _ -> failwith "incomplete typing annotation" in
  walk (iterator ());
  (* Consumer analysis may skip children after classifying a call. Inventory
     is a separate, unconditional default traversal of both .cmt and .cmti.
     Collect scope intervals for the compiler's complete occurrence index.
     The explicit path fields below also cover syntax with no Shape occurrence. *)
  let scopes = ref [] and counts = Array.make 8 0 in
  let count i = counts.(i) <- counts.(i)+1;
    if counts.(i) >= !state_limit then raise (State_limit ("typed_inventory", counts.(i))) in
  let region loc env =
    if not loc.Location.loc_ghost then scopes := (start loc,finish loc,env) :: !scopes in
  let path p l =
    if not (permitted l) &&
       (mentions p || resolved l (canonical p) <> None)
    then mark l "guard-typed-reference" in
  let lexical_path p l = if enclosing p l then allow l else path p l in
  let constructor loc desc =
    match Types.get_desc desc.Data_types.cstr_res with
    | Tconstr (p,_,_) -> path p loc | _ -> () in
  let pat : type k. Tast_iterator.iterator -> k general_pattern -> unit = fun self p ->
    count 1; region p.pat_loc p.pat_env;
    List.iter (fun (extra,_,_) -> match extra with
      | Tpat_open (q,l,_) -> lexical_path q l.loc
      | Tpat_type (q,l) -> path q l.loc
      | _ -> ()) p.pat_extra;
    (match p.pat_desc with Tpat_construct (l,c,_,_) -> constructor l.loc c | _ -> ());
    super.pat self p in
  let all = {super with pat;
    expr=(fun self x -> count 0; region x.exp_loc x.exp_env; super.expr self x);
    typ=(fun self x -> count 2; region x.ctyp_loc x.ctyp_env;
      (match x.ctyp_desc with
       | Ttyp_open (p,l,_) -> lexical_path p l.loc
       | Ttyp_constr (p,l,_) | Ttyp_class (p,l,_) -> path p l.loc
       | _ -> ()); super.typ self x);
    package_type=(fun self x -> path x.tpt_path x.tpt_txt.loc; super.package_type self x);
    module_expr=(fun self x -> count 3; region x.mod_loc x.mod_env;
      (match x.mod_desc with Tmod_ident (p,l) -> path p l.loc | _ -> ());
      super.module_expr self x);
    module_type=(fun self x -> count 4; region x.mty_loc x.mty_env;
      (match x.mty_desc with Tmty_ident (p,l) | Tmty_alias (p,l) -> path p l.loc | _ -> ());
      super.module_type self x);
    module_substitution=(fun self x -> lexical_path x.ms_manifest x.ms_txt.loc; super.module_substitution self x);
    with_constraint=(fun self x -> (match x with Twith_module (p,l) | Twith_modsubst (p,l) ->
      lexical_path p l.loc | _ -> ()); super.with_constraint self x);
    structure_item=(fun self x -> region x.str_loc x.str_env; super.structure_item self x);
    signature_item=(fun self x -> count 5; region x.sig_loc x.sig_env; super.signature_item self x)} in
  walk all;
  let payload_ranges = ref [] in
  let syntax = Ast_iterator.default_iterator in
  let payload self data =
    let lower = ref max_int and upper = ref (-1) in
    let positions = {syntax with location=(fun _ loc ->
      if not loc.Location.loc_ghost then begin
        lower := min !lower (start loc); upper := max !upper (finish loc)
      end)} in
    syntax.payload positions data;
    if !lower < !upper then begin
      payload_ranges := (!lower,!upper) :: !payload_ranges;
      Printf.printf "M\t%s\t%d\t%d\n" file !lower !upper
    end;
    syntax.payload self data in
  let parsed = {syntax with payload} in
  let channel = open_in_bin file in
  Fun.protect ~finally:(fun () -> close_in channel) (fun () ->
    let lex = Lexing.from_channel channel in Location.init lex file;
    if Filename.check_suffix file ".mli" then parsed.signature parsed (Parse.interface lex)
    else parsed.structure parsed (Parse.implementation lex));

  let ordered = List.sort (fun (a,b,_) (c,d,_) ->
      let n = compare a c in if n=0 then compare d b else n) !scopes in
  let pending = ref ordered and stack = ref [] in
  let rec advance at = match !pending with
    | (a,_,_ as s)::rest when a<=at ->
        pending := rest; stack := s :: !stack; advance at
    | _ -> () in
  let rec environment at = match !stack with
    | (_,b,_)::rest when b<=at -> stack:=rest; environment at
    | (_,_,env)::_ -> Some env | [] -> None in
  let prefixes lid =
    let rec collect acc = function
      | Longident.Ldot (p,_) -> collect (p.txt::acc) p.txt
      | Lapply (f,a) -> collect (collect (a.txt::f.txt::acc) f.txt) a.txt
      | Lident _ -> acc in collect [] lid in
  let rec spells_public = function
    | Longident.Ldot ({txt=Lident "Probe_switch";_},{txt="Guard";_}) -> true
    | Ldot (p,_) -> spells_public p.txt
    | Lapply (f,a) -> spells_public f.txt || spells_public a.txt
    | Lident _ -> false in
  let source_order (a,_) (b,_) = compare (start a.Location.loc) (start b.Location.loc) in
  List.iter (fun (l,_) ->
    tick (); let loc=l.Location.loc in let at=start loc in count 6; if occurrence loc = None then begin
      count 7;
      if not loc.loc_ghost && at >= 0 && finish loc > at then
        Printf.printf "Q\t%s\t%d\t%d\n" file at (finish loc)
    end; advance at;
    let ordinary = match Hashtbl.find_opt ordinary_values at with
      | Some upper -> finish loc <= upper | None -> false in
    if not loc.loc_ghost && not (permitted loc) && not ordinary then begin
      let by_uid = match occurrence loc with
        | Some u -> (file <> "probe_switch.ml" && capability_uid Uid.Set.empty u) || Table.mem guards u ||
                    Table.find_opt module_origins u = Some Guard_module
        | _ -> false in
      (* A prefix may denote a local module recovered from an unpack, a
         persistent unit, or an alias. Resolve it in its own typed environment. *)
      let scope = lazy (Option.map Envaux.env_of_only_summary (environment at)) in
      let unknown = ref false in
      let prefix lid =
        try match Lazy.force scope with
          | None -> if spells_public lid then unknown := true; false
          | Some env ->
              let p = Env.lookup_module_path ~use:false ~loc ~load:false lid env in
              let normalized = Env.normalize_module_path None env p in
              let origin q =
                let decl = Env.find_module q env in
                match Table.find_opt module_origins decl.md_uid with
                | Some _ as found -> found | None -> path_origin q in
              let origins = [origin p; origin normalized] in
              if List.mem (Some Unresolved_package) origins then unknown := true;
              mentions p || mentions normalized || List.mem (Some Guard_module) origins
        with Env.Error _ | Not_found ->
          if spells_public lid then unknown := true; false in
      let related = List.exists prefix (prefixes l.txt) in
      if !unknown || ((by_uid || related) && occurrence loc = None) then mark loc "unresolved-guard-identity"
      else if by_uid || related then mark loc "guard-typed-reference"
    end) (List.sort source_order info.cmt_ident_occurrences);
  (* Metadata does not acquire typed occurrences. Use the enclosing typed
     environment to identify guard scope and rule out incompatible namesakes. *)
  if !payload_ranges <> [] then begin
    let raw = In_channel.with_open_bin file In_channel.input_all in
    let marked = Hashtbl.create 7 in pending := ordered; stack := [];
    let guard_module env path =
      match path_origin path with
      | Some (Guard_module | Guard_carrier | Unresolved_package) -> true
      | _ ->
          let normalized = Env.normalize_module_path None env path in
          if mentions normalized then true
          else let decl = Env.find_module path env in
            match Table.find_opt module_origins decl.md_uid with
            | Some (Guard_module | Guard_carrier | Unresolved_package) -> true
            | _ -> false in
    let safely check = try check () with Env.Error _ | Not_found -> false in
    let rec guard_scope env summary =
      tick ();
      let rest = guard_scope env in
      match summary with
      | Env.Env_open (previous,p) ->
          safely (fun () -> guard_module env p) || rest previous
      | Env_module (previous,id,_,_) ->
          safely (fun () -> guard_module env (Path.Pident id)) || rest previous
      | Env_value (previous,_,_) | Env_type (previous,_,_) | Env_extension (previous,_,_)
      | Env_modtype (previous,_,_) | Env_class (previous,_,_) | Env_cltype (previous,_,_)
      | Env_not_aliasable (previous,_) | Env_constraints (previous,_) | Env_copy_types previous
      | Env_persistent (previous,_) | Env_value_unbound (previous,_,_)
      | Env_module_unbound (previous,_,_) -> rest previous
      | Env_empty -> false in
    let metadata_module env lid =
      try
        let p = Env.lookup_module_path ~use:false ~loc:Location.none ~load:false lid env in
        guard_module env p
      with Env.Error _ | Not_found -> spells_public lid || lid = Longident.Lident "Guard" in
    let metadata_member env lid =
      let loc = Location.none in
      try
        let p,d = Env.lookup_value ~use:false ~loc lid env in
        if capability_uid Uid.Set.empty d.val_uid || (mentions p && not (uncertain p)) then Some true
        else if not (possible env d.val_type) then Some false
        else None
      with Env.Error _ | Not_found ->
        try
          let p,d = Env.lookup_type ~use:false ~loc lid env in
          Some (mentions p || Table.mem guard_members d.type_uid)
        with Env.Error _ | Not_found ->
          try
            let d = Env.lookup_constructor ~use:false ~loc Env.Positive lid env in
            Some (Table.mem guard_members d.cstr_uid)
          with Env.Error _ | Not_found -> None in
    let cached = ref None in
    let context at =
      advance at;
      Option.map (fun summary ->
        match !cached with
        | Some (previous,env,active) when previous == summary -> env,active
        | _ ->
            let env = Envaux.env_of_only_summary summary in
            let active = lazy (guard_scope env (Env.summary summary)) in
            cached := Some (summary,env,active);
            env,active) (environment at) in
    let spans = List.sort_uniq compare !payload_ranges in
    let scanned_to = ref 0 in
    List.iter (fun (first,last) -> if last > !scanned_to then begin
      let first = max first !scanned_to in scanned_to := last;
      let lex = Lexing.from_string (String.sub raw first (last-first)) in
      let explicit = ref false in
      let rec tokens components begin_at dotted =
        tick ();
        match Lexer.token lex with
        | Parser.EOF -> ()
        | UIDENT name | LIDENT name ->
            let at = first+Lexing.lexeme_start lex in
            let parts,root = if dotted then name::components,begin_at else [name],at in
            (match Longident.unflatten (List.rev parts) with
             | None -> ()
             | Some lid ->
                 let named = Names.mem name !guard_names in
                 let found = match context at with
                   | Some (env,active) ->
                       let module_name =
                         name.[0] = Char.uppercase_ascii name.[0] && metadata_module env lid in
                       if module_name then explicit := true;
                       module_name || (named && (Lazy.force active || match metadata_member env lid with
                         | Some answer -> answer
                         | None -> !explicit))
                   | None ->
                       if spells_public lid || lid = Longident.Lident "Guard" then explicit := true;
                       spells_public lid || lid = Longident.Lident "Guard" || named && !explicit in
                 if found then Hashtbl.replace marked root ());
            tokens parts root false
        | DOT when components <> [] && not dotted -> tokens components begin_at true
        | _ -> tokens [] 0 false in
      Lexer.init ();tokens [] 0 false
    end) spans;
    Hashtbl.iter (fun offset () -> Printf.printf "Y\t%s\t%d\n" file offset) marked
  end;
  Printf.printf "A\t%s\t0" file;
  Array.iter (Printf.printf "\t%d") counts; print_newline ()

(* A binding transports the same boolean to its reads. A proof must end
   in a branch on every path and must have at least one read. *)
let assessment proof =
  let evidence = ref [] and done_ids = ref Uid.Set.empty in
  let open_functions = ref Uid.Set.empty and done_functions = ref Uid.Set.empty in
  let reason = ref None in
  let fail why = if !reason = None then reason := Some why in
  let rec inspect active = function
    | Branch | Callee -> ()
    | Argument _ -> fail "function-argument"
    | Through (_,p) | Called p | Invoked p -> inspect active p
    (* A partial call's value must reach only full calls through names it
       is bound to; a callback that a library may never call, a discard or
       any other use leaves the bound parameters unread. *)
    | Completes (value,p) ->
        (match value with
         | Readers (_::_ as ks) ->
             if not (List.exists (fun k -> k.reads <> []) ks) then fail "partial-call-without-full-call";
             List.iter (fun k ->
               tick (); evidence := (k.file,k.at) :: !evidence;
               if k.exported then fail "exported-binding";
               List.iter (fun (site,use) -> evidence := site :: !evidence;
                 match use with Called _ -> () | _ -> fail "partial-call-without-full-call") k.reads) ks
         | _ -> fail "partial-call-without-full-call");
        inspect active p
    | Returns bs ->
        if not (List.exists (fun b -> b.reads <> []) bs) then fail "unread-binding";
        List.iter (function_result active) bs
    | Unproven why -> fail why
    | Pattern (discriminates,bs) ->
        if not discriminates then fail "match-without-boolean-test";
        List.iter (fun b -> inspect active (Readers [b])) bs
    | Readers bs ->
        if not (List.exists (fun b -> b.reads <> []) bs) then fail "unread-binding";
        List.iter (fun b ->
          tick (); evidence := (b.file,b.at) :: !evidence;
          if b.exported then fail "exported-binding";
          if Uid.Set.mem b.uid active then fail "cyclic-binding"
          else if not (Uid.Set.mem b.uid !done_ids) then begin
            let active = Uid.Set.add b.uid active in
            List.iter (fun (site,use) -> tick (); evidence := site :: !evidence; inspect active use) b.reads;
            done_ids := Uid.Set.add b.uid !done_ids
          end) bs
  (* A function's result reaches the consumers of the full calls through its
     names, including names it is passed to. A call that returns into a
     function already under inspection adds no new consumer, so the greatest
     fixed point accepts it: every finished evaluation returns to an outside
     call, and that call is inspected. *)
  and function_result active b =
    tick (); evidence := (b.file,b.at) :: !evidence;
    if b.exported then fail "exported-binding"
    else if not (Uid.Set.mem b.uid !open_functions || Uid.Set.mem b.uid !done_functions) then begin
      open_functions := Uid.Set.add b.uid !open_functions;
      List.iter (fun (site,use) -> tick (); evidence := site :: !evidence;
        match use with
        | Called p | Invoked p -> inspect active p
        | Readers qs | Through (_,Readers qs) ->
            (* A forwarded name needs a read of its own, as the first does. *)
            if not (List.exists (fun q -> q.reads <> []) qs) then fail "unread-binding";
            List.iter (function_result active) qs
        | other -> inspect active other) b.reads;
      open_functions := Uid.Set.remove b.uid !open_functions;
      done_functions := Uid.Set.add b.uid !done_functions
    end in
  inspect Uid.Set.empty proof;
  match !reason,proof with
  | None,_ -> None
  | Some why,(Readers _ | Pattern _ | Returns _) ->
      let category = match why with
        | "unread-binding" | "exported-binding" | "cyclic-binding" -> why
        | _ -> "binding-with-unproven-read" in
      Some (category,List.sort_uniq compare !evidence)
  | Some why,_ -> Some (why,[])

let emit_assessment tag file at proof = match assessment proof with
  | None -> ()
  | Some (reason,sites) ->
      let why = if tag = "E" && reason <> "partial-guard-application"
                then "escaping-guard-function" else reason in
      Printf.printf "%s\t%s\t%d\t%s" tag file at why;
      List.iter (fun (unit,pos) -> Printf.printf "\t%s:%d" unit pos) sites;
      print_newline ()

(* Per call, stop at 256 nested hops or 4096 distinct graph states.
   The bound and an opaque target both produce an explicit open dependency. *)
let emit_dependencies file at proof =
  let lambdas = Hashtbl.create 7 in
  let seen = ref Uid.Set.empty and readers = ref Uid.Set.empty in
  let unresolved = ref false and capped = ref false in
  let depth = ref 0 and entered = ref 0 in
  let advance f =
    if !depth >= 256 || !entered >= 4096 then capped := true else begin
      incr entered; incr depth; Fun.protect ~finally:(fun () -> decr depth) f
    end in
  let rec visit = function
    | Known _ -> ()
    | Read uid -> if Table.mem definitions uid then visit (Binding uid)
    | Opaque -> unresolved := true
    | Lambda (unit,a,b) ->
        if not (Hashtbl.mem lambdas (unit,a,b)) then advance (fun () ->
          Hashtbl.add lambdas (unit,a,b) ();
          Printf.printf "D\t%s\t%d\t%s\t%d\t%d\n" file at unit a b;
          match Hashtbl.find_opt lambda_definitions (unit,a,b) with
          | Some edges -> List.iter visit !edges | None -> unresolved := true)
    | Binding uid when Uid.Set.mem uid !seen -> ()
    | Binding uid -> advance (fun () ->
        seen := Uid.Set.add uid !seen;
        match Table.find_opt definitions uid with
        | Some (unit,loc,edges) ->
            Printf.printf "D\t%s\t%d\t%s\t%d\t%d\n" file at unit (start loc) (finish loc);
            List.iter visit !edges
        | None -> (match uid with
            | Uid.Item {comp_unit;_} when not (Hashtbl.mem staged_units comp_unit) -> ()
            | Uid.Predef _ -> () | _ -> unresolved := true)) in
  let rec follow = function
    | Argument next | Called next | Invoked next -> follow next
    | Completes (value,next) -> follow value; follow next
    | Through (target,next) -> visit target; follow next
    | Readers bs | Pattern (_,bs) | Returns bs -> List.iter (fun b ->
        if not (Uid.Set.mem b.uid !readers) then advance (fun () ->
          readers := Uid.Set.add b.uid !readers;
          List.iter (fun (_,p) -> follow p) b.reads)) bs
    | _ -> () in
  follow proof;
  if !unresolved || !capped then Printf.printf "Z\t%s\t%d\t%s\n" file at
    (if !capped then "bound" else "unresolved")

let output (file,at,use,proof) =
  Printf.printf "C\t%s\t%d\n" file at;
  emit_dependencies file at proof;
  emit_assessment "U" file at proof;
  let emit reason primary rest =
    Printf.printf "F\t%s\t%d\t%s\t%d" file at reason primary;
    List.iter (Printf.printf "\t%d") rest; print_newline () in
  match use with
  | Drop (reason,site) -> emit reason site []
  | Bound (first::_ as bs) when not (List.exists (fun b -> b.live) bs) ->
      (match List.sort_uniq Int.compare (List.concat_map (fun b -> b.sinks) bs) with
       | [] -> emit "unread-binding" first.at []
       | site::_ as sites -> emit "only-discarded-reads" site sites)
  | _ -> ()

let main () =
  if Sys.ocaml_version <> "5.5.2" then failwith ("unsupported compiler " ^ Sys.ocaml_version);
  set_binary_mode_out stdout true;
  let files = match List.tl (Array.to_list Sys.argv) with
    | limit :: files ->
        (match int_of_string_opt limit with
         | Some limit when limit > 0 -> state_limit := limit; files
         | _ -> failwith "invalid state limit")
    | [] -> failwith "missing state limit" in
  let count = List.length files in
  if count < 1 || count > 18 then failwith "invalid compilation unit count";
  Compmisc.init_path ~dir:"." ();
  let initial = Compmisc.initial_env () in
  List.iter (fun (m,v,role) ->
    let lid = Longident.Ldot ({txt=Longident.Lident m; loc=Location.none},{txt=v; loc=Location.none}) in
    match Env.lookup_value ~use:false ~loc:Location.none lid initial with
    | _,d -> Table.replace predicates d.Types.val_uid role
    | exception (Env.Error _ | Not_found) -> failwith "pinned library predicate not found") library_table;
  List.iter (fun (m,v) ->
    let lid = Longident.Ldot ({txt=Longident.Lident m; loc=Location.none},{txt=v; loc=Location.none}) in
    match Env.lookup_value ~use:false ~loc:Location.none lid initial with
    | _,d -> Table.replace folds d.Types.val_uid ()
    | exception (Env.Error _ | Not_found) -> failwith "pinned library fold not found") fold_table;
  let units = List.map (fun file ->
    let intf = Filename.check_suffix file ".mli" in
    let stem = Filename.remove_extension file in
    let info = Cmt_format.read_cmt (stem ^ if intf then ".cmti" else ".cmt") in
    if info.cmt_sourcefile <> Some file then failwith "annotation filename mismatch";
    let name = String.capitalize_ascii stem in
    Option.iter (Hashtbl.replace shapes name) info.cmt_impl_shape;
    file,name,info) files in
  List.iter (fun (_,name,_) -> Hashtbl.replace staged_units name ()) units;
  (* An unreferenced literal in an unimported entry unit cannot supply a
     callback or change any consumer. The bridge additionally checks that its
     binder name occurs just once and compares every other staged byte. *)
  List.iter (fun (file,name,info) ->
    let inbound = List.exists (fun (_,other,cmt) -> other <> name &&
      List.exists (fun (unit,_) -> unit=name) cmt.Cmt_format.cmt_imports) units in
    match info.Cmt_format.cmt_annots with
    | Implementation st when not inbound ->
        List.iter (fun item -> match item.str_desc with
          | Tstr_value (_,bs) -> List.iter (fun b ->
              match b.vb_pat.pat_desc, b.vb_expr.exp_desc with
              | Tpat_var (_,l,_), Texp_constant (Const_int _) when
                  b.vb_expr.exp_attributes=[] && b.vb_pat.pat_attributes=[] &&
                  b.vb_expr.exp_extra=[] ->
                  Printf.printf "L\t%s\t%d\t%d\t%s\n" file (start b.vb_expr.exp_loc)
                    (finish b.vb_expr.exp_loc) l.txt
              | _ -> ()) bs
          | _ -> ()) st.str_items
    | _ -> ()) units;
  let prepared = List.map (fun (file,name,info) ->
    let reduce,target,occurrence = resolver info in
    (match info.cmt_annots with
     | Implementation str -> Hashtbl.replace staged_units name (); collect_definitions file target str; prepare file target str
     | Interface _ -> ()
     | _ -> failwith "incomplete typing annotation");
    file,name,info,reduce,target,occurrence) units in
  List.iter (fun (file,vb,uid) ->
    if observer_binding file vb then Table.replace observers uid ()) !observer_candidates;
  let public_uid legacy uid = Option.iter (fun b -> b.exported <- true; if legacy then b.live <- true) (Table.find_opt binders uid) in
  List.iter (fun (file,name,info,reduce,_,_) ->
    (match shape name with
     | Some s when name = "Probe_switch" ->
         let gm = Shape.proj s ("Guard",Module) in
         Option.iter (fun uid -> Table.replace module_origins uid Guard_module) (reduce gm);
         let g = Shape.proj gm ("test",Value) in
         Option.iter (fun uid -> Table.replace guards uid ()) (reduce g)
     | _ -> ());
    (* Only names exported by the compiler's effective signature can have an
       outside reader. Project them through the actual implementation shape. *)
    let unit_env = lazy (Envaux.env_of_only_summary (match info.Cmt_format.cmt_annots with
      | Implementation st -> st.str_final_env | Interface sg -> sg.sig_final_env
      | _ -> failwith "incomplete typing annotation")) in
    let rec exported legacy seen s parent sg =
      (* Alias paths can be rooted at local or nested declaration identities. *)
      let scope = lazy (Env.add_signature sg (Lazy.force parent)) in
      List.iter (fun item ->
      tick ();
      match item with
      | Types.Sig_value (id,d,Exported) ->
          (match reduce s with
           | Some uid when Table.find_opt module_origins uid = Some Guard_module ->
               guard_names := Names.add (Ident.name id) !guard_names;
               Table.replace guard_members d.val_uid ();
               Option.iter (fun u -> Table.replace guard_members u ()) (reduce (Shape.proj s (Shape.Item.value id)))
           | _ -> ());
          public_uid legacy d.val_uid; Option.iter (public_uid legacy) (reduce (Shape.proj s (Shape.Item.value id)))
      | Types.Sig_type (id,d,_,Exported) when
          Option.bind (reduce s) (Table.find_opt module_origins) = Some Guard_module ->
          guard_names := Names.add (Ident.name id) !guard_names;
          Table.replace guard_members d.type_uid ();
          (match d.type_kind with
           | Types.Type_variant (constructors,_) ->
               List.iter (fun c ->
                 guard_names := Names.add (Ident.name c.Types.cd_id) !guard_names;
                 Table.replace guard_members c.cd_uid ()) constructors
           | Type_record (fields,_) ->
               List.iter (fun f ->
                 guard_names := Names.add (Ident.name f.Types.ld_id) !guard_names;
                 Table.replace guard_members f.ld_uid ()) fields
           | _ -> ())
      | Types.Sig_module (id,_,d,_,Exported) when not (Uid.Set.mem d.md_uid seen) ->
          let rec signature seen_paths mty = match Mtype.scrape (Lazy.force scope) mty with
            | Types.Mty_signature sg -> Some sg
            | Mty_alias p when not (Path.Set.mem p seen_paths) ->
                signature (Path.Set.add p seen_paths) (Env.find_module p (Lazy.force scope)).md_type
            | _ -> None in
          Option.iter (exported legacy (Uid.Set.add d.md_uid seen) (Shape.proj s (Shape.Item.module_ id)) scope)
                      (signature Path.Set.empty d.md_type)
      | _ -> ()) sg in
    match info.Cmt_format.cmt_annots,shape name with
    | Interface sg, Some s -> exported true Uid.Set.empty s unit_env sg.sig_type
    | Implementation st, Some s when not (List.mem (file ^ "i") files) ->
        exported (count < 18) Uid.Set.empty s unit_env st.str_type
    | _ -> ()) prepared;
  List.iter (fun (file,_,info,_,target,occurrence) ->
    scan file target occurrence info) prepared;
  Hashtbl.to_seq_keys providers |> List.of_seq |> List.sort compare
    |> List.iter (fun (f,a,b) -> Printf.printf "P\t%s\t%d\t%d\n" f a b);
  Hashtbl.to_seq indirect |> List.of_seq |> List.sort compare
    |> List.iter (fun ((file,at),why) -> Printf.printf "I\t%s\t%d\t%s\n" file at why);
  List.iter output (List.rev !calls);
  List.iter (fun (file,at,proof) -> emit_assessment "E" file at proof) (List.rev !references);
  Printf.printf "END\t%d\t%d\n" count !states

let () = try main () with
  | State_limit (counter, count) -> Printf.eprintf "CAPPED\t%s\t%d\n" counter count; exit 2
  | Stack_overflow -> prerr_endline "CAPPED typed-tree stack"; exit 2
  | exn -> Location.report_exception Format.err_formatter exn; exit 2
