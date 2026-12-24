"""The row shl.zero in the reference evaluator. usage: zero_ml.py TREE"""
import sys
from pathlib import Path
p = Path(sys.argv[1])/"reference/ocaml/src/program.ml"; t = p.read_bytes().decode()
for a, b in [
 ("Interval of bound * bound | Point_interval of Nat.t * bound * bound", "Interval of bound * bound"),
 ("  let is_zero = function Number n -> Nat.equal n Nat.zero | Power _ -> false\n", ""),
 ("""    | Point_interval (point, low, high) ->
      let point = Nat.sub_trunc point available and low = short available low and high = short available high in
      if Nat.equal point Nat.zero && is_zero low then Interval (low, high) else Point_interval (point, low, high)
""", ""),
 ("    | Interval _ | Point_interval _ -> None\n", "    | Interval _ -> None\n"),
 ("| Interval (low, _) -> low | Point_interval (point, _, _) -> Number point\n", "| Interval (low, _) -> low\n"),
 ("| Interval (_, high) | Point_interval (_, _, high) -> high\n", "| Interval (_, high) -> high\n"),
 ("""    | Point_interval (point, low, high) ->
      obj ["kind",str "point-interval"; "point",Json.Num point; "lower",bound_json low; "upper",bound_json high]
""", ""),
 ("widths = if a >= 2 then Widths.Interval (low, high) else Widths.Point_interval (Nat.one, low, high) }", "widths = Widths.Interval (low, high) }"),
 ("price = price r r (plus [n (b + 1); r])", "price = price r r (plus [n b; r])"),
 ("""        widths = if a >= 2 || b = 1 then interval low r
                 else Widths.Point_interval (Nat.one, Widths.Number low, Widths.Number r) }
""", "        widths = interval low r }\n"),
 ("""      if a = 1 && read "zero-test" 1 0 = 0 then Nat.one, (fun _ _ -> true)
      else Nat.add (Nat.of_int a) shift, (fun read keep ->
""", "      Nat.add (Nat.of_int a) shift, (fun read keep ->\n"),
 ("    | Shl when Nat.compare (n b)", "    (* A left operand 0 has the row shl.zero, in B8. *)\n    | Shl when Nat.compare (n b)"),
 ("  type route = Wrong_kind | Zero_divisor | Short | Funded | Order\n", "  type route = Wrong_kind | Zero_divisor | Short | Funded | Order | Zero_shift\n"),
 ("""      | Mul | Bitwise _ -> invalid_arg "Program: a row of E4 priced as B8"
""", """      | Bitwise Shl -> (* E4, asked only for a left operand 0: one digit is written, whatever the amount *)
        let p = Nat.bits (Nat.of_int 6) in
        make Zero_shift (Some 1) 1 (scale 4 p) Nat.one ["a",i a;"b",i b;"p",Json.Num p]
      | Mul | Bitwise _ -> invalid_arg "Program: a row of E4 priced as B8"
"""),
 ("      | B8.Funded, _ when e4 s.profile -> \"divmod.funded\"\n", "      | B8.Funded, _ when e4 s.profile -> \"divmod.funded\"\n      | B8.Zero_shift, _ -> \"shl.zero\"\n"),
 ("| Funded, Some _ -> \"divmod.funded\"\n      | _ -> name route in", "| Funded, Some _ -> \"divmod.funded\"\n      | Zero_shift, _ -> \"shl.zero\"\n      | _ -> name route in"),
 ("| Order -> \"natural-compare\"\n", "| Order -> \"natural-compare\" | Zero_shift -> \"shifted-zero\"\n"),
 ("      | B8.Order ->\n        let ordinal", """      | B8.Zero_shift ->
        (* A formed zero, like any number that a run computes. *)
        let zero = Core.of_b8_bits [|false|] in
        let key = Core.id zero and r = fresh () in
        insert (staged_numbers numbers) key r zero;
        Values.add (staged_values ()) (* probe only *)~phase:"Stage" (* end probe only *)r
          {header=Natural_node;slots=[];contribution=Some 1;empty=false;payload=Some zero};
        stage_action (Make (r,[||],2));
        r,[shown_reads ();"binary_digits",str "0";"natural",Json.Num_ref key;"reference",reference_json r;"width",i 1],
          unread_position @ ["result_source",result_source "constructed-shift" r]
      | B8.Order ->
        let ordinal"""),
 ("""        ~price_field:field ~op:None ()
    | _ ->
    let header position reference =
""", """        ~price_field:field ~op:None ()
    | Some (field,l,r) when row = `Bits Shl && B8.is_zero (digits naturals left) ->
      finish_binary env occurrence operation visit left right source naturals (Option.get constants)
        l r ~price_field:field ~op:(Some (Bitwise Shl)) ()
    | _ ->
    let header position reference =
""")]:
    assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
p.write_bytes(t.encode())
q = Path(sys.argv[1])/"reference/ocaml/run.py"; s = q.read_bytes().decode(); assert s.count(" 'program.ml': 287,") == 1; q.write_bytes(s.replace(" 'program.ml': 287,", " 'program.ml': 288,").encode())   # one more probe region
