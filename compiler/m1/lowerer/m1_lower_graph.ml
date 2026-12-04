(* Translate only resolved graph indices. Display names are retained for the
   observer and printer in a separate bound artifact. *)
open M1_data

let entry_row graph =
  Arr [nat graph.M1_graph.entry; Null; Str "entry"; Arr []]

let require condition reason = if not condition then invalid reason

let checked_constants subject constants =
  require (str (field "format" constants) = "M1-constants-1" &&
           str (field "subject" constants) = subject) "different constant-table subject or edition";
  let rows = arr (field "constants" constants) in
  List.iter (function
    | Arr [Str _; value] -> ignore (number value)
    | _ -> invalid "invalid resolved constant row") rows;
  rows

(* Verify that the ordinal used by the form addresses precisely the same source
   occurrence in the exported label table, including a nonzero entry definition. *)
let origin_bases (graph : M1_graph.graph) labels =
  require (str (field "format" labels) = "M1-labels-1" &&
           str (field "subject" labels) = graph.subject) "different label-table subject or edition";
  let rows = Array.of_list (arr (field "origins" labels)) in
  let check ordinal def site =
    require (ordinal < Array.length rows) "missing exported origin";
    match arr rows.(ordinal) with
    | [id; owner; position; Str _; Str _]
      when index id = ordinal && index owner = def && equal position site -> ()
    | _ -> invalid "exported origin disagrees with its definition or site" in
  check 0 graph.entry Null;
  let next = ref 1 in
  let bases = Array.mapi (fun def (block : M1_graph.definition) ->
    let base = !next in
    Array.iteri (fun site _ -> check !next def (nat site); incr next) block.sites;
    base) graph.defs in
  require (!next = Array.length rows) "unexpected exported origin";
  bases

let lower ~(graph : M1_graph.graph) ~labels ~constants =
  let constants = checked_constants graph.subject constants in
  let constant_count = List.length constants in
  let bases = origin_bases graph labels in
  let origins = ref [entry_row graph] in
  let lower_definition def (block : M1_graph.definition) =
    let instructions = ref [] and next_temp = ref 0 in
    let sites = Array.make (Array.length block.sites) None in
    let instruction value = instructions := value :: !instructions in
    let occurrence site op path =
      require (M1_graph.in_range sites site) "resolved site out of range";
      require (sites.(site) = None) "duplicate occurrence in resolved tree";
      sites.(site) <- Some (Arr [nat def; nat site; Str op; Arr path]);
      nat (bases.(def) + site) in
    let obtained op origin operands =
      let temp = nat !next_temp in
      incr next_temp;
      instruction (Arr (Str op :: temp :: origin :: operands));
      temp in
    let read site path =
      require (M1_graph.in_range block.sites site) "resolved operand out of range";
      match block.sites.(site) with
      | Local (owner, slot) ->
          require (def = owner && slot >= 0 && slot < block.arity) "local outside formal scope";
          obtained "local" (occurrence site "local" path) [nat slot]
      | Literal k ->
          require (k >= 0 && k < constant_count) "literal outside resolved closure";
          obtained "literal" (occurrence site "literal" path) [nat k]
      | Call _ -> invalid "nested call outside resolved M1 fragment" in
    require (M1_graph.in_range block.sites block.root) "missing resolved root site";
    if def = graph.entry then instruction (Arr [Str "enter"; nat 0]);
    let result = match block.sites.(block.root) with
      | Local _ | Literal _ -> read block.root []
      | Call (target, children) ->
          require (def = graph.entry && M1_graph.in_range graph.defs target &&
                   target <> def && graph.defs.(target).arity = 2 &&
                   Array.length children = 2) "invalid resolved ordinary binary call";
          let argument pos =
            let child = children.(pos - 1) in
            read child [Arr [nat def; nat block.root; nat pos; nat child]] in
          (* OCaml need not evaluate function arguments left to right. Bind each
             read explicitly so the temporary order is the written child order. *)
          let first = argument 1 in
          let second = argument 2 in
          obtained "call" (occurrence block.root "call" []) [nat target; Arr [first; second]] in
    Array.iter (function
      | Some row -> origins := row :: !origins
      | None -> invalid "unreached site in resolved block") sites;
    Arr [nat def; nat block.arity; Arr (List.rev !instructions); Arr [Str "return"; result]] in
  require (M1_graph.in_range graph.defs graph.entry && graph.defs.(graph.entry).arity = 1)
    "entry outside unary definition scope";
  let definitions = Array.mapi lower_definition graph.defs in
  Obj ["format", Str "M1-form-1"; "subject", Str graph.subject; "entry", nat graph.entry;
       "constants", Arr constants; "origins", Arr (List.rev !origins);
       "defs", Arr (Array.to_list definitions)]
