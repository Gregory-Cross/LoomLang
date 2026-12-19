(* Resolved unary graphs. The caller binds scheduled_bytes to the digest in
   the selected start before calling admit. offered_bytes is the exact
   immutable string to be decoded and later evaluated. *)
type node =
  | Local_parameter
  | Literal of string
  | Add of int * int | Sub of int * int

type t = { nodes : node list; body : int }

type refusal = Off_schedule | Malformed | Unknown_profile | Missing_row

(* These keys bind the exact add-descriptor.json and sub-descriptor.json
   bytes. The lists name their row keys in witness vocabulary. *)
let rows descriptor = match descriptor with
  | _ when ((* guard Text descriptor-key *)descriptor (* compare *)=(* with *) "c329f863a3612d9bc09869ec47726c4fbe20101f70f190af75eb635b209a5608"(* end guard *)) ->
      Some ["Entry"; "Local"; "Literal"; "Add"]
  | _ when ((* guard Text descriptor-key *)descriptor (* compare *)=(* with *) "ca2932e7f3c4b6ad6a17e9455b6a72bc7522de1cd964f7cc5b8ac04dd94ce7e6"(* end guard *)) ->
      Some ["Entry"; "Local"; "Literal"; "Add"; "Sub"]
  | _ -> None

let permitted site operation = List.exists (fun candidate ->
  ((* guard Text $site *)operation (* compare *)=(* with *) candidate(* end guard *)))

let operation_allowed ~descriptor operation =
  match rows descriptor with
  | None -> false
  | Some allowed -> (if permitted "descriptor-permits" operation allowed then true else false)

let node_row = function
  | Local_parameter -> "Local"
  | Literal _ -> "Literal"
  | Add _ -> "Add"
  | Sub _ -> "Sub"

exception Invalid_graph

let decode (* probe only *)~observe (* end probe only *)bytes =
  let pos = ref 0 in
  let length = String.length bytes in
  let consume token =
    let n = String.length token in
    let remaining = length - !pos in
    let matches = ((* guard Int token-length *)n (* compare *)<=(* with *) remaining(* end guard *)) &&
      ((* guard Octets token *)String.sub bytes !pos n (* compare *)=(* with *) token(* end guard *)) in
    if not matches then raise Invalid_graph;
    pos := !pos + n
  in
  let peek () =
    if ((* guard Int peek-bound *)!pos (* compare *)>=(* with *) length(* end guard *)) then begin
      (* probe only *)observe "peek" !pos "" false;(* end probe only *)
      raise Invalid_graph
    end;
    let byte = bytes.[!pos] in
    (* probe only *)let value =
      match byte with
      | '\000' .. '\127' -> String.make 1 byte
      | _ -> Printf.sprintf "0x%02X" (Char.code byte)
    in
    observe "peek" !pos value true;(* end probe only *)byte
  in
  let natural () =
    let first = !pos in
    let digit () =
      let byte = bytes.[!pos] in
      ((* guard Byte digit-min *)byte (* compare *)>=(* with *) '0'(* end guard *)) &&
      ((* guard Byte digit-max *)byte (* compare *)<=(* with *) '9'(* end guard *)) in
    while ((* guard Int digit-bound *)!pos (* compare *)<(* with *) length(* end guard *)) && digit () do
      incr pos
    done;
    let count = !pos - first in
    let valid = ((* guard Int digits-present *)count (* compare *)>(* with *) 0(* end guard *)) &&
      (((* guard Int single-digit *)count (* compare *)=(* with *) 1(* end guard *)) ||
       ((* guard Byte graph-leading-digit *)bytes.[first] (* compare *)<>(* with *) '0'(* end guard *))) in
    if not valid then raise Invalid_graph;
    String.sub bytes first count
  in
  let index () =
    match int_of_string_opt (natural ()) with
    | Some n when ((* guard Int graph-index-sign *)n (* compare *)>=(* with *) 0(* end guard *)) -> n
    | _ -> raise Invalid_graph
  in
  let node (* probe only *)i(* end probe only *) () =
    (* probe only *)let observed row value =
      observe "resolved-node" i row true; value in(* end probe only *)
    consume "[\"";
    let tag = peek () in
    if ((* guard Byte node-l-prefix *)tag (* compare *)=(* with *) 'l'(* end guard *)) then begin
      consume "l";
      let suffix = peek () in
      if ((* guard Byte node-local *)suffix (* compare *)=(* with *) 'o'(* end guard *)) then begin
        consume "ocal\",1]";
        (* probe only *)observed "Local" (* end probe only *)Local_parameter
      end else if ((* guard Byte node-literal *)suffix (* compare *)=(* with *) 'i'(* end guard *)) then begin
        consume "iteral\",\"";
        let digits = natural () in
        consume "\"]";
        (* probe only *)observed "Literal" (* end probe only *)(Literal digits)
      end else raise Invalid_graph
    end else if ((* guard Byte node-add *)tag (* compare *)=(* with *) 'a'(* end guard *)) || ((* guard Byte node-sub *)tag (* compare *)=(* with *) 's'(* end guard *)) then begin
      consume (if ((* guard Byte graph-operation-token *)tag (* compare *)=(* with *) 'a'(* end guard *)) then "add\"," else "sub\",");
      let left = index () in
      consume ",";
      let right = index () in
      consume "]";
      if ((* guard Byte graph-operation-node *)tag (* compare *)=(* with *) 'a'(* end guard *)) then
        (* probe only *)observed "Add" (* end probe only *)(Add (left, right))
      else (* probe only *)observed "Sub" (* end probe only *)(Sub (left, right))
    end else raise Invalid_graph
  in
  consume "[\"unary-natural\",[";
  let rec nodes i stack rev =
    let item = node (* probe only *)i(* end probe only *) () in
    (* The stack holds exactly the completed subtrees in left-to-right order,
       latest first. Consuming the last two validates both operand bindings.
       A repeated, orphaned or forward reference cannot become a body. *)
    let pending = match item, stack with
      | (Add (l, r) | Sub (l, r)), right :: left :: rest
        when ((* guard Int edge-left *)l (* compare *)=(* with *) left(* end guard *)) &&
             ((* guard Int edge-right *)r (* compare *)=(* with *) right(* end guard *)) -> i :: rest
      | (Add _ | Sub _), _ -> raise Invalid_graph
      | (Literal _ | Local_parameter), _ -> i :: stack
    in
    let acc = item :: rev in
    let separator = peek () in
    if ((* guard Byte node-comma *)separator (* compare *)=(* with *) ','(* end guard *)) then begin
      consume ","; nodes (i + 1) pending acc
    end else if ((* guard Byte node-close *)separator (* compare *)=(* with *) ']'(* end guard *)) then begin
        consume "],";
        let body = index () in
        consume "]\n";
        let complete = ((* guard Int document-end *)!pos (* compare *)=(* with *) length(* end guard *)) &&
          ((* guard Int body-index *)body (* compare *)=(* with *) i(* end guard *)) &&
          (match pending with [only] -> ((* guard Int body-stack *)only (* compare *)=(* with *) i(* end guard *)) | _ -> false) in
        if not complete then raise Invalid_graph;
        {nodes = List.rev acc; body}
    end else raise Invalid_graph
  in
  nodes 0 [] []

let admit (* probe only *)~observe (* end probe only *)~descriptor ~scheduled_bytes offered_bytes =
  let scheduled = ((* guard Octets scheduled-bytes *)scheduled_bytes (* compare *)=(* with *) offered_bytes(* end guard *)) in
  if not scheduled then Error Off_schedule
  else match rows descriptor with
    | None -> (* probe only *)observe "descriptor-profile" 0 descriptor false;(* end probe only *) Error Unknown_profile
    | Some allowed ->
        try
          (* probe only *)observe "descriptor-profile" 0 descriptor true;(* end probe only *)
          let graph = decode (* probe only *)~observe (* end probe only *)offered_bytes in
          let entry = permitted "descriptor-entry" "Entry" allowed in
          (* probe only *)observe "descriptor-entry" 0 "Entry" (if entry then true else false);
          let position = ref 0 in(* end probe only *)
          if entry && List.for_all (fun node ->
            let row = node_row node in
            let permitted = permitted "descriptor-node" row allowed in
            (* probe only *)observe "descriptor-node" !position row (if permitted then true else false); incr position;(* end probe only *)
            permitted) graph.nodes
          then Ok graph else Error Missing_row
        with Invalid_graph -> Error Malformed
