(* json_in.ml - a strict reader for start documents. See json_in.mli. *)

exception Malformed of string

let depth_bound = 64

let parse text =
  let n = String.length text in
  let pos = ref 0 in
  let fail what = raise (Malformed (Printf.sprintf "%s at byte %d" what !pos)) in
  let peek () = if !pos < n then text.[!pos] else '\000' in
  let skip () =
    while !pos < n && (match text.[!pos] with ' ' | '\t' | '\n' | '\r' -> true | _ -> false) do
      incr pos
    done
  in
  let expect c =
    if !pos < n && text.[!pos] = c then incr pos else fail (Printf.sprintf "expected '%c'" c)
  in
  let string () =
    expect '"';
    let start = !pos in
    while !pos < n && text.[!pos] <> '"' do
      if text.[!pos] = '\\' then fail "escape sequences are not accepted";
      if Char.code text.[!pos] < 0x20 then fail "control byte in a string";
      incr pos
    done;
    if !pos >= n then fail "unterminated string";
    let s = String.sub text start (!pos - start) in
    incr pos;
    s
  in
  let rec value depth =
    if depth > depth_bound then fail "nesting bound reached";
    skip ();
    match peek () with
    | '{' ->
      incr pos;
      skip ();
      if peek () = '}' then (incr pos; Json.Dict [])
      else
        let rec members acc =
          skip ();
          let name = string () in
          if List.mem_assoc name acc then fail ("repeated member " ^ name);
          skip ();
          expect ':';
          let v = value (depth + 1) in
          skip ();
          let acc = (name, v) :: acc in
          match peek () with
          | ',' -> incr pos; members acc
          | '}' -> incr pos; Json.Dict (List.rev acc)
          | _ -> fail "expected ',' or '}'"
        in
        members []
    | '[' ->
      incr pos;
      skip ();
      if peek () = ']' then (incr pos; Json.Arr [])
      else
        let rec elements acc =
          let v = value (depth + 1) in
          skip ();
          let acc = v :: acc in
          match peek () with
          | ',' -> incr pos; elements acc
          | ']' -> incr pos; Json.Arr (List.rev acc)
          | _ -> fail "expected ',' or ']'"
        in
        elements []
    | '"' -> Json.Str (string ())
    | '0' .. '9' ->
      let start = !pos in
      while !pos < n && text.[!pos] >= '0' && text.[!pos] <= '9' do incr pos done;
      (match Nat.of_decimal (String.sub text start (!pos - start)) with
       | Some x -> Json.Num x
       | None -> fail "noncanonical natural")
    | 'n' ->
      if !pos + 4 <= n && String.sub text !pos 4 = "null" then (pos := !pos + 4; Json.Null)
      else fail "unexpected byte"
    | _ -> fail "unexpected byte"
  in
  let v = value 0 in
  skip ();
  if !pos <> n then fail "trailing bytes";
  v
