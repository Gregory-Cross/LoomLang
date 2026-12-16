(* OCaml 5.5 compiler-libs. Evaluate from the directory of the staged .cmt files.
   Bit union: raise 1, output 2, write 4, diagnostic 8, mutable read 16,
   unresolved 32, discharged library call 64, named diagnostic route 128. See DESIGN.md for limits. *)
open Typedtree
open Asttypes
let base = Tast_iterator.default_iterator
module U = Hashtbl.Make(struct type t=Shape.Uid.t let equal=Shape.Uid.equal let hash=Hashtbl.hash end)
let left l = l.Location.loc_start.Lexing.pos_cnum
let right l = l.Location.loc_end.Lexing.pos_cnum
module E = Hashtbl.Make(struct type t=expression let equal=(==) let hash e=left e.exp_loc end)
let out = open_out_bin Sys.argv.(1)
let roots = List.init (Array.length Sys.argv-2) (fun n ->
  let stem=Sys.argv.(n+2) in
  match (Cmt_format.read_cmt (stem^".cmt")).cmt_annots with
  | Cmt_format.Implementation s -> String.capitalize_ascii stem,s
  | _ -> failwith stem)
let probe =
 match Sys.argv.(2) with
 | "controls" -> true
 | _ -> In_channel.with_open_bin "probe_switch.ml" (fun ic ->
    match In_channel.input_line ic with
    | Some "let enabled = true" -> true
    | Some "let enabled = false" -> false
    | _ -> failwith "unrecognized profile")
(* A displayed path is never a declaration witness. Re-resolve the persistent
   path in an environment containing only the staged interfaces and stdlib.
   A local root cannot acquire the discount, even through a local alias. *)
let () = Compmisc.init_path ()
let initial=Compmisc.initial_env ()
let certified p (d:Types.value_description) =
  Ident.persistent (Path.head p) &&
  (try Shape.Uid.equal (Env.find_value p initial).val_uid d.val_uid
   with Not_found | Env.Error _ -> false)
let unseen=55 lor (if probe then 8 else 0)
let defs=U.create 4096 and exports=Hashtbl.create 4096
let tuples=E.create 128
let count=ref 0
let ()=List.iter (fun (name,s) ->
  let it={base with
   expr=(fun i e -> incr count; if !count>250000 then failwith "CAPPED expressions";
     (match e.exp_desc with Texp_match(x,_,_,_) -> E.replace tuples x () | _ -> ());
     base.expr i e);
   value_binding=(fun i b ->
     (match b.vb_pat.pat_desc with Tpat_var(_,_,uid) -> U.replace defs uid b.vb_expr | _ -> ());
     base.value_binding i b)} in
  it.structure it s;
  let rec items p s=List.iter (fun k -> match k.str_desc with
   | Tstr_value(_,bs) -> List.iter (fun b -> match b.vb_pat.pat_desc with
      | Tpat_var(id,_,_) -> Hashtbl.replace exports (p^"."^Ident.name id) b.vb_expr
      | _ -> ()) bs
   | Tstr_module {mb_id=Some id;mb_expr;_} -> nested (p^"."^Ident.name id) mb_expr
   | _ -> ()) s.str_items
  and nested p m=match m.mod_desc with
   | Tmod_structure s -> items p s | Tmod_constraint(x,_,_,_) -> nested p x | _ -> () in
  items name s) roots
let arguments args=List.filter_map (function _,Arg x -> Some x | _ -> None) args
let primitive (d:Types.value_description)=match d.val_kind with Types.Val_prim v->v.prim_name | _->""
let lookup path (d:Types.value_description)=
  match U.find_opt defs d.val_uid with Some e->Some e | None ->
  match d.val_uid with
  | Shape.Uid.Item {comp_unit;_} when certified path d && Ident.name (Path.head path)=comp_unit ->
     Hashtbl.find_opt exports (Path.name path)
  | _ -> None
let diagnostic f=probe && List.exists (fun n ->
 match Hashtbl.find_opt exports n with Some e -> e==f | None -> false)
 ["Program.step";"Core.observe";"Core.phase";"Probe_switch.Guard.test";"Probe_switch.write";"Probe_switch.admission_step"]
let external_calls=Hashtbl.create 256
let lib_effect name prim cb xs =
  match prim with
  | "%raise"|"%raise_notrace"|"%reraise"|"%divint"|"%modint"|"%string_safe_get" -> 1
  | "%array_safe_get"|"%bytes_safe_get" -> 17
  | "%array_safe_set"|"%bytes_safe_set" -> 5
  | "%setfield0"|"%incr"|"%decr" -> 4
  | "%field0" when name="Stdlib.!" -> 16
  | "%boolnot"|"%sequand"|"%sequor"|"%addint"|"%subint"|"%mulint"|"%negint"|"%succint"|"%predint"
  | "%andint"|"%orint"|"%xorint"|"%lslint"|"%lsrint"|"%asrint"|"%eq"|"%noteq"|"%field0"|"%field1"
  | "%identity"|"%ignore"|"%makemutable"|"%string_length"|"%bytes_length"|"%array_length"|"%int_of_char"
  | "%equal"|"%notequal"|"%lessthan"|"%greaterthan"|"%lessequal"|"%greaterequal"|"%compare"
  | "caml_string_equal"|"caml_string_notequal"|"caml_string_compare"|"caml_int_compare" -> 0
  | _ -> match name with
  | "Stdlib.Hashtbl.find" -> 17
  | "Stdlib.Hashtbl.mem"|"Stdlib.Hashtbl.find_opt"|"Stdlib.Hashtbl.length"|"Stdlib.Array.unsafe_get" -> 16
  | "Stdlib.Hashtbl.add"|"Stdlib.Hashtbl.remove"|"Stdlib.Hashtbl.replace" -> 4
  | "Stdlib.Array.sub" -> 17
  | "Stdlib.Array.of_list"|"Stdlib.String.make"|"Stdlib.List.combine"|"Stdlib.Bytes.of_string" -> 1
  | "Stdlib.List.map2"|"Stdlib.List.for_all2"|"Stdlib.List.find" ->
     (match xs with f::_ -> 1 lor cb f | _ -> unseen)
  | "Stdlib.Array.init"|"Stdlib.String.init" -> (match xs with _::f::_ -> 1 lor cb f | _ -> unseen)
  | "Stdlib.invalid_arg"|"Stdlib.failwith"|"Stdlib.exit"|"Stdlib.List.hd"|"Stdlib.List.tl"
  | "Stdlib.List.nth"|"Stdlib.List.assoc"|"Stdlib.String.sub"|"Stdlib.Option.get"
  | "Stdlib.Char.chr"|"Stdlib.int_of_string"|"Stdlib.Array.make"|"Stdlib.Bytes.create" -> 1
  | "Stdlib.output_string"|"Stdlib.print_endline"|"Stdlib.prerr_endline"|"Stdlib.flush"
  | "Stdlib.output_char"|"Stdlib.Printf.eprintf"|"Stdlib.Printf.fprintf" -> 3
  | "Stdlib.Buffer.add_char"|"Stdlib.Buffer.add_string"|"Stdlib.Buffer.add_bytes" -> 5
  | "Stdlib.Buffer.contents"|"Stdlib.Buffer.length" -> 16
  | "Stdlib.Buffer.create"|"Stdlib.Hashtbl.create"|"Stdlib.Fun.id"|"Stdlib.Sys.opaque_identity"
  | "Stdlib.List.mem_assoc"|"Stdlib.List.remove_assoc"|"Stdlib.Result.to_option"|"Stdlib.String.index_opt"|"Stdlib.String.to_seq"
  | "Stdlib.@"|"Stdlib.^"|"Stdlib.min"|"Stdlib.max"|"Stdlib.abs"|"Stdlib.fst"|"Stdlib.snd"
  | "Stdlib.List.length"|"Stdlib.List.rev"|"Stdlib.List.append"|"Stdlib.List.rev_append"
  | "Stdlib.List.assoc_opt"|"Stdlib.List.mem"|"Stdlib.List.concat"|"Stdlib.List.split"
  | "Stdlib.String.concat"|"Stdlib.String.split_on_char"|"Stdlib.String.contains"
  | "Stdlib.String.starts_with"|"Stdlib.String.ends_with"|"Stdlib.String.equal"|"Stdlib.String.compare"
  | "Stdlib.Int.compare"|"Stdlib.Bool.equal"|"Stdlib.string_of_int"|"Stdlib.string_of_bool"
  | "Stdlib.Option.is_some"|"Stdlib.Option.is_none"|"Stdlib.Option.value"|"Stdlib.int_of_string_opt" -> 64
  | "Stdlib.List.find_index"|"Stdlib.List.find_map"|"Stdlib.List.sort_uniq"
  | "Stdlib.List.map"|"Stdlib.List.mapi"|"Stdlib.List.rev_map"|"Stdlib.List.filter"|"Stdlib.List.filter_map"
  | "Stdlib.List.find_opt"|"Stdlib.List.exists"|"Stdlib.List.for_all"|"Stdlib.List.sort"|"Stdlib.List.iter"
  | "Stdlib.List.iteri"|"Stdlib.List.fold_left"|"Stdlib.List.fold_right"|"Stdlib.List.concat_map"
  | "Stdlib.Option.map"|"Stdlib.Option.iter"|"Stdlib.String.iter"|"Stdlib.String.for_all" ->
     (match xs with f::_ -> 64 lor cb f | _ -> unseen)
  | _ -> unseen
let masks=E.create 2048 and memo=E.create 65536
let rec invoke depth supplied f xs =
 if depth>48 then failwith "CAPPED alias depth";
 let follow=invoke (depth+1) supplied in
 match f.exp_desc with
 | Texp_ident(p,_,d) ->
    let n=if certified p d then Path.name p else "<local>." ^ Path.name p in
    let extra=if probe && List.mem n ["Probe_switch.Guard.test";"Probe_switch.write";"Probe_switch.admission_step";"Program.step"] then 137 else 0 in
    extra lor (match n with
     | "Nat.of_int" -> (match xs with {exp_desc=Texp_constant(Const_int k);_}::_ when k>=0 -> 0 | _ -> 1)
     | "Nat.add"|"Nat.sub_trunc"|"Nat.min"|"Nat.max"|"Nat.compare"|"Nat.equal"|"Nat.bits"
     | "Nat.sum_bits"|"Nat.diff_bits"|"Nat.decode_decimal"|"Nat.of_decimal"|"Nat.to_decimal" -> 0
     | _ -> match lookup p d with
       | Some v -> follow v xs
       | None ->
         let prim=if certified p d then primitive d else "" in
         let m=lib_effect n prim (fun x -> invoke (depth+1) (-1) x []) xs in
         Hashtbl.replace external_calls (n,prim,m) (); m)
 | Texp_function(ps,b) ->
    let k=List.length ps+(match b with Tfunction_cases _->1 | _->0) in
    if supplied>=0 && supplied<k then 0 else
    if supplied>k then unseen else Option.value ~default:0 (E.find_opt masks f)
 | Texp_apply(g,args) ->
    let vs=arguments args in invoke (depth+1) (if supplied<0 then -1 else supplied+List.length vs) g (vs@xs)
 | _ -> unseen
let children eval_child node =
 let bits=ref 0 in
 let i={base with expr=(fun _ x -> bits := (!bits lor (eval_child x)))} in
 base.expr i node; !bits;;
let rec effects e=match E.find_opt memo e with Some m->m | None->
 let m=match e.exp_desc with
 | Texp_function _ | Texp_lazy _ -> 0
 | _ ->
   (match e.exp_desc with
   | Texp_apply(f,args) -> let xs=arguments args in
     let stream=match f.exp_desc,xs with
       | Texp_ident(p,_,_),{exp_desc=Texp_ident(q,_,desc);_}::_ when probe && certified q desc &&
         List.mem (Path.name p) ["Stdlib.output_string";"emit";"emit_json"] &&
         Path.name q="Stdlib.stderr" -> 137
       | _ -> 0 in
     stream lor invoke 0 (List.length xs) f xs
   | Texp_match(_,_,_,Partial)|Texp_assert _|Texp_unreachable -> 1
   | Texp_setfield _ -> 4
   | Texp_field(_,_,d) when d.lbl_mut=Mutable -> 16
   | Texp_send _|Texp_new _|Texp_instvar _|Texp_setinstvar _|Texp_override _|Texp_object _|Texp_letop _ -> unseen
   | _ -> 0) lor children effects e in
 E.add memo e m;m
let walk f =let i={base with expr=(fun i e -> f e;base.expr i e)} in List.iter(fun (_,s)->i.structure i s) roots
let lambdas=ref []
let ()=walk (fun e -> match e.exp_desc with Texp_function _ -> lambdas:=e::!lambdas | _->())
let rec fix pass =
 if pass>256 then failwith "CAPPED effect rounds";
 E.clear memo;let changed=ref false in
 List.iter (fun e ->
   let m=(if diagnostic e then 137 else 0) lor children effects e lor (match e.exp_desc with Texp_function(_,Tfunction_cases {partial=Partial;_})->1|_->0) in
   if m<>Option.value ~default:0 (E.find_opt masks e) then (E.replace masks e m;changed:=true)) !lambdas;
 if !changed then fix (pass+1) else Printf.fprintf out "M\t%d\t%d\t%d\n" !count (List.length !lambdas) pass
let ()=fix 1;E.clear memo
let mark loc kind xs=if List.length xs>=2 then begin
 let x=loc.Location.loc_start in
 Printf.fprintf out "P\t%s\t%d\t%d\t%d\t%d\t%s\t%b" x.pos_fname (left loc) (right loc) x.pos_lnum (1+x.pos_cnum-x.pos_bol) kind loc.loc_ghost;
 List.sort (fun a b->Int.compare (left a.exp_loc) (left b.exp_loc)) xs |>
 List.iter (fun e->Printf.fprintf out "\t%d,%d,%d,%b" (left e.exp_loc) (right e.exp_loc) (effects e) e.exp_loc.loc_ghost);
 output_char out '\n'
end
let ()=walk (fun e ->
 let add=mark e.exp_loc in match e.exp_desc with
 | Texp_apply({exp_desc=Texp_ident(p,_,v);_},_) when certified p v && List.mem (primitive v) ["%sequand";"%sequor"] -> ()
 | Texp_apply(f,args) -> add "apply" (f::arguments args)
 | Texp_tuple xs -> add (if E.mem tuples e then "match-tuple" else "tuple") (List.map snd xs)
 | Texp_construct(_,d,xs) -> add (if d.cstr_name="::" then "cons" else "constructor") xs
 | Texp_record {fields;extended_expression;_} ->
    add "record" (Option.to_list extended_expression @ List.filter_map (function _,Overridden(_,x)->Some x|_->None) (Array.to_list fields))
 | Texp_array(_,xs) -> add "array" xs
 | Texp_setfield(x,_,_,y) -> add "setfield" [x;y]
 | Texp_let(r,bs,_) -> add (if r=Recursive then "recursive" else "let-and") (List.map (fun b->b.vb_expr) bs)
 | Texp_for(_,_,a,b,_,_) -> add "for" [a;b]
 | _ -> ())
let ()=let i={base with structure_item=(fun i s ->
 (match s.str_desc with Tstr_value(_,bs)->mark s.str_loc "structure" (List.map (fun b->b.vb_expr) bs)|_->());
 base.structure_item i s)} in List.iter(fun (_,s)->i.structure i s) roots;
 Hashtbl.to_seq_keys external_calls |> List.of_seq |> List.sort compare |>
 List.iter(fun (n,p,m)->Printf.fprintf out "X\t%s\t%s\t%d\n" n p m);close_out out
