let enabled = true

(* The standalone driver handles one purchase per process. The diagnostic
   state lives only in the probe image and belongs to its current purchase. *)
type stream = { run : string; mutable seq : int }
let current = ref None

let admission_start (key,observer) =
  if Option.is_some !current then invalid_arg "an admission probe is already active";
  current := Some {run=key ^ "/" ^ observer; seq=0}

let write fields =
  let buf = Buffer.create 256 in
  Json.add_to_buffer buf (Json.Dict fields);
  Buffer.add_char buf '\n';
  output_string stderr (Buffer.contents buf)

let admission_step (operation,detail) =
  let stream = Option.get !current in
  stream.seq <- stream.seq + 1;
  write ["run",Json.Str stream.run; "seq",Json.Num (Nat.of_int stream.seq);
    "step",Json.Dict ["detail",detail;"operation",Json.Str operation]]

let admission_finish () =
  let stream = Option.get !current in
  write ["count",Json.Num (Nat.of_int stream.seq);"operation",Json.Str "end-stream";"run",Json.Str stream.run];
  current := None

type candidate = Selected | Miss | Evidence_kind | Method | Locator_kind | Program_id | Site | Context | Visit | Checked_sort | Target_sort | Statement | Value | Ambiguous_visit of Json.t
let admission_candidate (id,generated,reverse_visit,stage) =
  let name = match stage with
    | Selected -> "accepted"
    | Miss -> "rejected"
    | Evidence_kind -> "evidence-kind"
    | Method -> "method"
    | Locator_kind -> "locator-kind"
    | Program_id -> "program"
    | Site -> "site"
    | Context -> "context"
    | Visit | Ambiguous_visit _ -> "visit"
    | Checked_sort -> "checked-sort"
    | Target_sort -> "sort"
    | Statement -> "statement"
    | Value -> "value"
  in
  let witness = match stage with
    | Ambiguous_visit ordinal -> ["competing_ordinal",ordinal]
    | _ -> [] in
  admission_step ("candidate-lookup",Json.Dict (witness @ [
    "id",Json.Str id;
    "inquiry",Json.Dict (List.sort (fun (a,_) (b,_) -> String.compare a b) generated);
    "stage",Json.Str name;
    "visit",Json.Arr (List.rev_map (fun i -> Json.Num (Nat.of_int i)) reverse_visit)]))

type scope = {view:Json.t; origins:Json.t}
let scope_context scope = scope.view
let initial_scope (view,make_origins) = {view; origins=make_origins ()}
let child_scope (view,parent,extend_origins) = {view; origins=extend_origins parent.origins}
let scoped_step (scope,describe) = admission_step (describe scope.origins)
let plain_scope view = {view;origins=Json.Dict []}
