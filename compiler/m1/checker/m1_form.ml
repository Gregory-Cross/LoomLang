(* Private M1 W gate. Only the six-field form enters this module. *)
open M1_data

type fault = { gate : string; invariant : string; where_ : t; expected : t; actual : t }
exception Fault of fault

let fail gate where_ invariant expected actual =
  raise (Fault {gate; invariant; where_; expected; actual})

let fault_fields e =
  let w=String.starts_with ~prefix:"W" e.gate in
  ["first_failed",Str e.gate;"where",e.where_;"invariant",Str e.invariant;"expected",e.expected;"actual",e.actual;
       "G1",Str (if w then "NOT REACHED" else if e.gate="G1" then "FAIL" else "PASS");
       "G2",Str (if e.gate="G2" then "FAIL" else "NOT REACHED")]

let same gate loc invariant expected actual =
  if not (equal expected actual) then fail gate loc invariant expected actual

let place ?block ?instruction ?site ?argument () =
  let coordinate key = function None -> [] | Some v -> [key,nat v] in
  Obj (coordinate "block" block @ coordinate "instruction" instruction @
       coordinate "site" site @ coordinate "argument" argument)

let at gate loc f = try f () with Invalid text -> fail gate loc text Null Null
let exit_place loc = Obj (("exit",Str "return") :: fields loc)
let int_opt x = try Some (index x) with Invalid _ -> None
let get a i = if i >= 0 && i < Array.length a then Some a.(i) else None
let indices xs = Arr (List.map nat xs)
type origin = { owner : int; site : int option; tag : string; path : t }
type op = Enter | Local of int | Literal of int | Call of int * int list
type instr = { origin : int; op : op; out : int option }
type block = { id : int; arity : int; steps : instr array; result : int }
type form = { subject : t; entry : int; constants : t; origins : origin array; defs : block array }
let name = function Enter -> "entry" | Local _ -> "local" | Literal _ -> "literal" | Call _ -> "call"

(* A path can already identify a child position before its final member decodes. *)
let path_argument owner = function
  | Arr [Arr (d :: call :: j :: _)] when owner <> None && int_opt d = owner && int_opt call <> None ->
    (match int_opt j with Some (1 | 2 as k) -> Some k | _ -> None)
  | _ -> None

let origin_place ?instruction o =
  place ~block:o.owner ?instruction ?site:o.site ?argument:(path_argument (Some o.owner) o.path) ()

let instruction_place origins block instruction ?argument origin_id =
  match Option.bind origin_id (get origins) with
  | None -> place ~block ~instruction ?argument ()
  | Some o when o.owner=block ->
    let arg=match argument with Some _ -> argument | None -> path_argument (Some block) o.path in
    place ~block ~instruction ?site:o.site ?argument:arg ()
  | Some o ->
    let loc=place ~block ~instruction ?argument () in
    let opt name=Option.fold ~none:[] ~some:(fun n -> [name,nat n]) in
    Obj (["origin_block",nat o.owner] @ opt "origin_site" o.site @
         opt "origin_argument" (path_argument (Some o.owner) o.path) @ fields loc)

let concrete_site gate loc reason o = match o.site with
  | Some s -> s | None -> fail gate loc reason Null Null

let parse_origin row =
  let xs=match row with Arr xs -> xs | _ -> [] in
  let number_at k=Option.bind (List.nth_opt xs k) int_opt in
  let owner=number_at 0 and site=number_at 1 in
  let path=Option.value ~default:Null (List.nth_opt xs 3) in
  let loc=place ?block:owner ?site ?argument:(path_argument owner path) () in
  at "W1" loc (fun () -> match row with
    | Arr [d;s;Str tag;path] ->
      let owner=index d and site=if s=Null then None else Some (index s) in
      (match path with Arr [] -> () | Arr [Arr [a;b;c;d]] -> List.iter (fun n -> ignore (index n)) [a;b;c;d]
       | _ -> invalid "argument path shape");
      {owner;site;tag;path}
    | _ -> invalid "origin row shape")

let parse_step origins block instruction row =
  let id=match row with
    | Arr (Str "enter" :: o :: _) | Arr (Str ("local"|"literal"|"call") :: _ :: o :: _) -> int_opt o
    | _ -> None in
  let loc ?argument ()=instruction_place origins block instruction ?argument id in
  at "W1" (loc ()) (fun () -> match row with
    | Arr [Str "enter";o] -> {origin=index o;op=Enter;out=None}
    | Arr [Str "local";t;o;s] -> {origin=index o;op=Local (index s);out=Some (index t)}
    | Arr [Str "literal";t;o;k] -> {origin=index o;op=Literal (index k);out=Some (index t)}
    | Arr [Str "call";t;o;d;Arr args] ->
      let arg j x=at "W1" (loc ~argument:j ()) (fun () -> index x) in
      let operands=match args with
        | [a;b] -> let first=arg 1 a in [first;arg 2 b]
        | _ -> fail "W1" (loc ~argument:(min 3 (1+List.length args)) ())
               "unknown instruction or wrong instruction length" Null Null in
      {origin=index o;op=Call (index d,operands);out=Some (index t)}
    | _ -> invalid "unknown instruction or wrong instruction length")

let parse_block origins ordinal row =
  let loc=place ~block:ordinal () in
  at "W1" loc (fun () -> match row with
    | Arr [d;a;Arr steps;exit] ->
      let result=at "W1" (exit_place loc) (fun () -> match exit with
        | Arr [Str "return";t] -> index t | _ -> invalid "block and return shape") in
      {id=index d;arity=index a;result;steps=Array.of_list (List.mapi (parse_step origins ordinal) steps)}
    | _ -> invalid "block and return shape")

let parse_form raw =
  let j=parse raw in
  if canonical j <> raw then invalid "form encoding must be compact sorted-key UTF-8";
  exact ["format";"subject";"entry";"constants";"origins";"defs"] j;
  if field "format" j <> Str "M1-form-1" then invalid "form edition";
  let subject=field "subject" j in
  let h=str subject in
  if String.length h <> 64 || not (String.for_all (function '0'..'9'|'a'..'f' -> true | _ -> false) h)
  then invalid "subject digest shape";
  let constants=field "constants" j in
  let keys=List.map (function Arr [Str k;n] -> ignore (number n); k | _ -> invalid "constant row") (arr constants) in
  if keys <> List.sort_uniq String.compare keys then invalid "constant key order or uniqueness";
  let origins=Array.of_list (List.map parse_origin (arr (field "origins" j))) in
  {subject;entry=index (field "entry" j);constants;origins;
   defs=Array.of_list (List.mapi (parse_block origins) (arr (field "defs" j)))}

let check_w raw =
  let top=place () in
  let f=at "W1" top (fun () -> parse_form raw) in
  let require gate loc condition reason = if not condition then fail gate loc reason Null Null in
  let count=Array.length f.defs in
  require "W1" (place ~block:f.entry ()) (f.entry<count) "entry or reached block count outside M1";
  require "W1" (place ~block:2 ()) (count<=2) "entry or reached block count outside M1";
  let used=Array.make (Array.length f.origins) false in
  let next_site=Array.make count 0 and last_owner=ref (-1) in
  Array.iteri (fun i o ->
    let loc=origin_place o in
    require "W1" loc (o.owner<count) "origin definition out of range";
    if i=0 then require "W1" loc (o.owner=f.entry && o.site=None && o.tag="entry" && o.path=Arr []) "root origin declaration"
    else begin
      require "W1" loc (o.owner >= !last_owner && o.site=Some next_site.(o.owner)) "origin site order or duplicate";
      last_owner:=o.owner;next_site.(o.owner)<-next_site.(o.owner)+1
    end) f.origins;
  let reached=Array.make count false in reached.(f.entry)<-true;
  Array.iteri (fun d b ->
    let root=d=f.entry and block_loc=place ~block:d () in
    require "W1" block_loc (b.id=d) "definition index/order";
    if root then same "W1" block_loc "unary entry arity" (nat 1) (nat b.arity);
    let temps=Hashtbl.create 4 and consumed=Hashtbl.create 2 in
    Array.iteri (fun i step ->
      let base=instruction_place f.origins d i (Some step.origin) in
      if step.op=Enter && (not root || i<>0) then fail "W2" base "root-only initial enter" Null Null;
      if root && i=0 && step.op<>Enter then fail "W2" base "missing initial root enter" Null Null;
      require "W1" base (step.origin<Array.length f.origins) "origin index out of range";
      let origin=f.origins.(step.origin) in
      let loc=base in
      same "W1" loc "origin operation" (Str (name step.op)) (Str origin.tag);
      require "W1" loc (origin.owner=d && not used.(step.origin)) "origin outside scope or reused";
      used.(step.origin)<-true;
      (match step.op with
       | Enter -> require "W2" loc (step.origin=0 && origin.site=None) "synthetic root enter"
       | Local s -> require "W1" loc (s<b.arity) "formal index outside scope"
       | Literal k -> require "W1" loc (k<List.length (arr f.constants)) "constant index out of range"
       | Call (target,args) ->
         require "W1" loc (root && target<count && target<>d) "cyclic or out-of-fragment call";
         reached.(target)<-true;
         same "W1" loc "callee arity" (nat (List.length args)) (nat f.defs.(target).arity);
         let call_site=concrete_site "W1" loc "missing call site" origin in
         List.iteri (fun k t ->
           let arg=place ~block:d ~instruction:i ~site:call_site ~argument:(k+1) () in
           let producer=match Hashtbl.find_opt temps t with Some (_,p) -> p
             | None -> fail "W1" arg "undefined temporary" (Str "earlier definition") (nat t) in
           require "W2" arg (not (Hashtbl.mem consumed t)) "argument temporary already consumed";
           Hashtbl.add consumed t ();
           let child=concrete_site "W1" arg "argument has no site" producer in
           let tuple=indices [d;call_site;k+1;child] in
           let actual=match producer.path with Arr [v] -> v | other -> other in
           same "W2" arg "producer argument position" tuple actual) args;
         List.iteri (fun k t -> require "W2"
           (place ~block:d ~instruction:i ~site:call_site ~argument:(k+1) ())
           (t=k) "arguments must be obtained in positional order") args);
      match step.out with None -> () | Some t ->
        same "W1" loc "fresh sequential temporary" (nat (Hashtbl.length temps)) (nat t);
        Hashtbl.add temps t (i,origin)) b.steps;
    let read=function Local _|Literal _ -> true | _ -> false in
    let shape_at i op =
      if root then match i,op with 0,Enter | 3,Call _ -> true | (1|2),v -> read v | _ -> false
      else i=0 && read op in
    Array.iteri (fun i step ->
      require "W1" (instruction_place f.origins d i (Some step.origin)) (shape_at i step.op)
        "block shape outside bounded M1 fragment") b.steps;
    let n=Array.length b.steps in
    require "W1" (place ~block:d ~instruction:n ()) (if root then n=2 || n=4 else n=1)
      "block shape outside bounded M1 fragment";
    let last=b.steps.(Array.length b.steps-1) in
    let ret=exit_place (place ~block:d ?site:f.origins.(last.origin).site ()) in
    require "W1" ret (Hashtbl.mem temps b.result) "return of undefined temporary";
    require "W2" ret (b.result=Hashtbl.length temps-1 && not (Hashtbl.mem consumed b.result)) "return must transfer the live result";
    Hashtbl.iter (fun t (i,o) -> if not (Hashtbl.mem consumed t) then
      same "W2" (origin_place ~instruction:i o) "result outside argument path" (Arr []) o.path) temps
  ) f.defs;
  Array.iteri (fun d reached -> require "W1" (place ~block:d ()) reached "unreachable definition") reached;
  Array.iteri (fun i used -> require "W1" (origin_place f.origins.(i)) used "unmatched origin") used;
  f
