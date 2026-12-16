let enabled = true

(* The standalone driver handles one purchase per process. The diagnostic
   state lives only in the probe image and belongs to its current purchase. *)
(* A guard owns its comparison and both operand encodings. The sink receives
   only a completed observation. No comparator or supplied result is accepted. *)
module Guard : sig
  type _ sort = Int : int sort | Byte : char sort | Text : string sort
              | Octets : string sort | Bool : bool sort | Natural : Nat.t sort
              | Optional_text : string option sort | Optional_int : int option sort | Optional_bool : bool option sort
  type relation = Eq | Ne | Lt | Le | Gt | Ge
  type observation
  val fields : observation -> Json.t
  val listen : (observation -> unit) -> unit
  val clear : unit -> unit
  val test : string -> 'a sort -> relation -> 'a -> 'a -> bool
end = struct
  type _ sort = Int : int sort | Byte : char sort | Text : string sort
              | Octets : string sort | Bool : bool sort | Natural : Nat.t sort
              | Optional_text : string option sort | Optional_int : int option sort | Optional_bool : bool option sort
  type relation = Eq | Ne | Lt | Le | Gt | Ge
  type observation = Json.t
  let fields observation = observation
  let sink = ref None
  let listen write = sink := Some write
  let clear () = sink := None
  let integer n =
    if n < 0 then Json.Str (string_of_int n) else Json.Num (Nat.of_int n)
  (* A compared octet string can contain arbitrary non-UTF-8 bytes. This wire
     encoding consumes only the immutable scalar handed to the comparator. *)
  let hex s =
    let alphabet = "0123456789abcdef" in
    String.init (String.length s * 2) (fun i ->
      let byte = Char.code s.[i / 2] in
      alphabet.[if i mod 2 = 0 then byte lsr 4 else byte land 15])
  let encode : type a. a sort -> a -> Json.t = fun sort value ->
    match sort with
    | Int -> integer value
    | Byte -> integer (Char.code value)
    | Bool -> Json.Bool value
    | Text -> Json.Str value
    | Octets -> Json.Dict ["hex", Json.Str (hex value)]
    | Natural -> Json.Num value
    | Optional_bool -> (match value with None -> Json.Null | Some b -> Json.Bool b)
    | Optional_int -> (match value with None -> Json.Null | Some n -> integer n)
    | Optional_text -> (match value with None -> Json.Null | Some s -> Json.Str s)
  let test : type a. string -> a sort -> relation -> a -> a -> bool =
    fun site sort relation left right ->
      let symbol, answer = match sort,relation with
        | Natural,(Lt | Le | Gt | Ge) ->
            let order = Nat.compare left right in
            (match relation with
             | Lt -> "<", order < 0 | Le -> "<=", order <= 0
             | Gt -> ">", order > 0 | Ge -> ">=", order >= 0
             | Eq | Ne -> assert false)
        | _,relation -> match relation with
        | Eq -> "=", left = right | Ne -> "<>", left <> right
        | Lt -> "<", left < right | Le -> "<=", left <= right
        | Gt -> ">", left > right | Ge -> ">=", left >= right in
      Option.iter (fun write -> write (Json.Dict (let _loom_order_3080_0 = ("left", encode sort left) in
                                                  let _loom_order_3080_1 = ("right", encode sort right) in
                                                  [
        "check", Json.Str site; "relation", Json.Str symbol;
        (_loom_order_3080_0); (_loom_order_3080_1);
        "result", Json.Bool answer]))) !sink;
      answer
end

(* A read witness contains a scalar or a constructor name. Containers
   cannot reach a consumer through this interface. *)
module Seen : sig
  type t
  val of_json : Json.t -> t
  val text : string -> t
  val boolean : bool -> t
  val integer : int -> t
  val natural : Nat.t -> t
  val absent : t
  val wire : t -> Json.t
end = struct
  type t = Empty | Logical of bool | Text of string | Natural of Nat.t
         | Number_reference of string | Array | Object
  let of_json = function
    | Json.Null -> Empty | Json.Bool b -> Logical b | Json.Str s -> Text s
    | Json.Num n -> Natural n | Json.Num_ref s -> Number_reference s
    | Json.Arr _ -> Array | Json.Dict _ -> Object
  let integer n = Text (string_of_int n)
  let natural n = Natural n
  let absent = Empty
  let text s = Text s
  let boolean b = Logical b
  let wire = function
    | Empty -> Json.Null | Logical b -> Json.Bool b | Text s -> Json.Str s
    | Natural n -> Json.Num n | Number_reference s -> Json.Num_ref s
    | Array -> Json.Dict ["kind",Json.Str "array"]
    | Object -> Json.Dict ["kind",Json.Str "object"]
end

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

let admission_listen () =
  Guard.listen (fun row -> admission_step ("guard", Guard.fields row))

let reserved = ref None

let admission_transport ((key,observer) as route) =
  admission_start route;
  admission_listen ();
  reserved := Some (key,observer)

let admission_enter route =
  match !reserved with
  | Some active when active = route -> reserved := None
  | Some _ -> invalid_arg "admission stream belongs to another purchase"
  | None -> admission_start route; admission_listen ()

let admission_finish () =
  let stream = Option.get !current in
  write ["count",Json.Num (Nat.of_int stream.seq);"operation",Json.Str "end-stream";"run",Json.Str stream.run];
  Guard.clear ();
  current := None

type candidate = Selected | Miss | Evidence_kind | Method | Locator_kind | Program_id | Site | Context | Visit | Checked_sort | Target_sort | Statement | Value | Ambiguous_visit of Json.t
let admission_candidate (id,ordinal,stage) =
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
    "ordinal",Json.Num ordinal;
    "stage",Json.Str name]))

type scope = {view:Json.t; origins:Json.t}
let scope_context scope = scope.view
let initial_scope (view,make_origins) = {view; origins=make_origins ()}
let child_scope (view,parent,extend_origins) = {view; origins=extend_origins parent.origins}
let scoped_step (scope,describe) = admission_step (describe scope.origins)
let plain_scope view = {view;origins=Json.Dict []}
