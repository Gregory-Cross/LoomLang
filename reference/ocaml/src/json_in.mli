(* json_in.mli - a strict reader for start documents (PROGRAM-INPUT.md).

   It accepts a subset of JSON (RFC 8259): objects, arrays, strings, naturals
   and [null]. A natural is a canonical decimal numeral: no sign, fraction,
   exponent or leading zero. A string holds no escape sequence and no byte
   below 0x20, and its bytes must encode Unicode scalars in strict UTF-8. [true] and [false] are not accepted. An object keeps its
   members in the written order and may not repeat a name. The reader provisionally permits 64 open
   containers. A further opener faults even when the container would be empty. *)

exception Malformed of string

type error = { reason : string; offset : int; path : string }
val scan : (* probe only *)observe:(string -> Json.t -> unit) -> (* end probe only *)string -> (Json.t, error) result

val parse : (* probe only *)observe:(string -> Json.t -> unit) -> (* end probe only *)string -> Json.t
(** The value the whole text spells. Raises [Malformed] at the first impossible byte or EOF, with the pending or completed child pointer. *)
