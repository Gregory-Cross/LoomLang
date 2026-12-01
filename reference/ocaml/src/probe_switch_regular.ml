let enabled = false

(* OCaml's built-in ignore primitive exports no runtime closure. Every call
   including the construction of its argument is under [if enabled]. *)
external admission_start : string * string -> unit = "%ignore"
external admission_step : string * Json.t -> unit = "%ignore"
external admission_finish : unit -> unit = "%ignore"

type candidate = Selected | Miss | Evidence_kind | Method | Locator_kind | Program_id | Site | Context | Visit | Checked_sort | Target_sort | Statement | Value | Ambiguous_visit of Json.t
external admission_candidate : string * (string * Json.t) list * int list * candidate -> unit = "%ignore"

(* A regular scope is the semantic context itself. Field projection discards
   the probe builder and its captured values before native code generation. *)
type scope = Json.t
external scope_context : scope -> Json.t = "%identity"
external initial_scope : Json.t * (unit -> Json.t) -> scope = "%field0"
external child_scope : Json.t * scope * (Json.t -> Json.t) -> scope = "%field0"
external scoped_step : scope * (Json.t -> string * Json.t) -> unit = "%ignore"
external plain_scope : Json.t -> scope = "%identity"
