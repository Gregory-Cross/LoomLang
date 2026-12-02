(* The account's committed record: the staged natural with its witness. *)
type record = Core.value * Json.t

(* probe only *)val on_first_quote : (string -> Json.t -> unit) -> unit

(* end probe only *)val add :
  definition:string -> descriptor:string -> site:string -> interrupt:bool ->
  prepare:(Core.value -> Json.t -> Json.t) ->
  record Core.account -> record Core.view -> Core.value -> Core.value ->
  (Core.value, string) result * Json.t * (string * Json.t) list

val sub :
  definition:string -> descriptor:string -> site:string -> interrupt:bool ->
  prepare:(Core.value -> Json.t -> Json.t) ->
  record Core.account -> record Core.view -> Core.value -> Core.value ->
  (Core.value, string) result * Json.t * (string * Json.t) list
