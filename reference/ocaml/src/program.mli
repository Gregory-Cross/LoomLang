(* program.mli - the reference evaluator for resolved programs under a paired
   grant: top entry, local and literal reads, ordered arguments, ordinary call,
   let, tuple and case formation, case analysis, and definitions by rules with
   first complete match and paid unmatched failure; and, under a B13 reading,
   truncated subtraction and the counted loop.

   A start document (PROGRAM-INPUT.md) fixes one start: the program, the pool,
   the admission map, the offered handles, the grant, the declarations and the
   selected event. [main] writes the start's records, one JSON object per line
   with members in name order: either one pre-entry report, or the private
   record of every reached event and of every structural step, followed by one
   public projection. A start with a reading then has one reader's line, and
   under reading A a reached turn ends the records with a conditional boundary
   and that line, with no projection. Where no conditional answer is defined, or
   the search for one is CAPPED, both lines say so and the reader's answer is null. *)

val main : key:string -> observer:string -> string -> out_channel -> unit
(** [main ~key ~observer text out] evaluates the start that [text] spells under
    the observer [ordinary] or [linked-exact]. [key] must be the document's
    fixture key when it has one, followed by '/' and the reading when it has
    one, and otherwise its batch and start joined by '/'. A single defined pre-entry refusal yields
    one record. A malformed document, an unresolved offer, or an offer with
    multiple established pre-entry faults gives a tool diagnostic on stderr
    and exit code 2, with no record. *)

(* probe only *)val on_read : (Json.t -> unit) -> unit
(** [on_read f] makes every later read of a stored value - its header, a slot,
    its argument contribution or a natural's payload - call [f] with the read's
    phase, kind and reference, in the order the evaluator reads. It changes no
    record. The probe image installs it; the regular image never does. *)

val on_step : (Json.t -> unit) -> unit
(** [on_step f] makes every later step that prepares or changes what a run
    keeps call [f], in order: the preparation of an analysis's branch map
    (with its entries), a lookup in the content index (with its key and its
    answer, once it has the answer), a write to it (with its key and
    reference, before it inserts) and the creation of a stored value (with
    its header and slots, before it inserts), each of the last three with the
    phase it happens in. It changes no record. The probe image installs it;
    the regular image never does. The lines are a diagnostic of this text,
    not an encoding of values.

    Install it before [main]. With no hook nothing is prepared for these
    lines: no member is made at a step, no text is formatted for a line on
    the way to one, and the decoder does not keep the table that gives a
    token's tag back, which serves the lines' keys alone.

    A tool error ends the process at its diagnostic. A probe image has by
    then written the lines of the steps already taken, so its stderr holds
    those lines, then the diagnostic as its last line, and no closing count;
    the regular image's stderr holds the diagnostic alone. *)(* end probe only *)

exception Delivery
exception Storage of string
val sending_strictly : unit -> bool

(* probe only *)val on_prepare : (Json.t -> unit -> unit) -> unit(* end probe only *)
