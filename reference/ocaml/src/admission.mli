(** Admission-only judgments from the bound B16 start document. *)
val main : ?route:(int * string) -> key:string -> observer:string -> string -> unit

module Certificate : sig
  val main : (* probe only *)route:int * string -> (* end probe only *)key:string -> observer:string -> string -> out_channel -> unit
  (** [Certificate.main ~key ~observer text out] judges the certificate start
      that [text] spells (PROGRAM-INPUT.md, "Certificate starts"). The observer
      is [certificate] and [key] is the document's fixture key. It writes one
      private line for each definition from position 1 up to the selected one,
      then one projection. A document that is not a start gives a diagnostic on
      stderr and exit code 2, with no record. *)
end
