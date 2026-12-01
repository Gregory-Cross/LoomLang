(* program.mli - the reference evaluator for resolved programs under a paired
   grant: top entry, local and literal reads, ordered arguments, ordinary call,
   let, and tuple and case formation.

   A start document (PROGRAM-INPUT.md) fixes one start: the program, the pool,
   the admission map, the offered handles, the grant, the declarations and the
   selected event. [main] writes the start's records, one JSON object per line
   with members in name order: either one pre-entry report, or the private
   record of every reached event followed by one public projection. *)

val main : key:string -> observer:string -> string -> out_channel -> unit
(** [main ~key ~observer text out] evaluates the start that [text] spells under
    the observer [ordinary] or [linked-exact]. [key] must be the document's
    batch and start joined by '/'. A single defined pre-entry refusal yields
    one record. A malformed document, an unresolved offer, or an offer with
    multiple established pre-entry faults gives a tool diagnostic on stderr
    and exit code 2, with no record. *)
