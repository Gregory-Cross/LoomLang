(* json_in.mli - a strict reader for start documents (PROGRAM-INPUT.md).

   It accepts a subset of JSON (RFC 8259): objects, arrays, strings and
   naturals. A natural is a canonical decimal numeral: no sign, fraction,
   exponent or leading zero. A string holds no escape sequence and no byte
   below 0x20. [true], [false] and [null] are not accepted. An object keeps its
   members in the written order and may not repeat a name. Nesting deeper than
   64 is refused. *)

exception Malformed of string

val parse : string -> Json.t
(** The value the whole text spells. Raises [Malformed] with the byte offset
    otherwise. *)
