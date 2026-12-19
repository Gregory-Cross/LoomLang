type pair = Nat.t * Nat.t
type value

val value : string -> value
val of_bits : bool array -> value
val of_b8_bits : bool array -> value
val id : value -> string
val width : value -> int

(* 'r is the record an account keeps for each committed event; the ledger
   stores it and never inspects it. *)
type 'r account
type 'r view
type 'r hold

val account : pair -> 'r account
val available : 'r account -> pair
val settled : 'r account -> pair
val outstanding : 'r account -> pair
val committed : 'r account -> pair
val last : 'r account -> pair
val prefix : 'r account -> string list
val latest_record : 'r account -> 'r option
val records : 'r account -> 'r list
val view : 'r account -> string -> value list -> 'r view
val require_event : 'r account -> 'r view -> string -> value -> value -> unit
val hold_work : 'r view -> Nat.t -> 'r hold
val reserve : 'r view -> 'r hold -> Nat.t -> unit
val release : 'r view -> 'r hold -> unit
val stop : 'r view -> unit
val commit : 'r view -> 'r hold -> string -> (unit -> 'r) -> unit
val bit : 'r view -> 'r hold -> int -> int -> bool

(* probe only *)val calibration_read : 'r view -> int -> unit
val phase : string -> unit
val on_probe : (string -> int -> string -> string -> int -> unit) -> unit
(* end probe only *)val stale_control : unit -> bool

(* Only the current ledger retains a publication. Views and holds are
   capabilities for one attempt, checked by identity before installation. *)
type payload = ..
type publication = Empty | Published of payload
val publication : 'r account -> publication
val abort : 'r account -> unit
val publish : 'r view -> 'r hold -> string -> publication -> payload -> 'r -> unit
val require_live : 'r view -> 'r hold -> unit
(* Zero, work only, or full. Inspect without constructing a pair. *)
val reservation_kind : 'r account -> int

(* Saved full reservation on failed E3 preparation, otherwise current kind.
   This diagnostic grants no authority to spend or cancel credit. *)
val failure_reservation : 'r account -> int
(* In the serial probe driver, account changes during reporting raise
   Invalid_argument. The restriction ends on return or exception. *)
val strict_account : pair -> 'r account
