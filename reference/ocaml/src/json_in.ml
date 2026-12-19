(* json_in.ml - a strict reader for start documents. See json_in.mli. *)

exception Malformed of string

let depth_bound = 64

type path_part = Member of string | Element of int

let pointer = function
  | [] -> ""
  | path ->
    let segment = function
      | Member name ->
        let escaped = Buffer.create (String.length name) in
        String.iter (function
          | '~' -> Buffer.add_string escaped "~0"
          | '/' -> Buffer.add_string escaped "~1"
          | c -> Buffer.add_char escaped c) name;
        Buffer.contents escaped
      | Element index -> string_of_int index
    in
    "/" ^ String.concat "/" (List.rev_map segment path)

type error = { reason : string; offset : int; path : string }
exception Scan_error of error

let scan (* probe only *)~observe(* end probe only *) text =
  let n = String.length text in
  let pos = ref 0 in
  let fail_at path offset reason = raise (Scan_error { reason; offset; path = pointer path }) in
  let fail path reason = fail_at path !pos reason in
  let peek () = if !pos < n then text.[!pos] else '\000' in
  let skip () =
    while !pos < n && (match text.[!pos] with ' ' | '\t' | '\n' | '\r' -> true | _ -> false) do
      incr pos
    done
  in
  let expect path c =
    if !pos < n && text.[!pos] = c then incr pos else fail path (Printf.sprintf "expected '%c'" c)
  in
  (* Validate one scalar in place. The cursor stops on the first byte that
     rules out a scalar, including a restricted second byte, or at EOF. *)
  let utf8 path lead =
    let continuation low high =
      if !pos = n then fail path "invalid UTF-8";
      let byte = Char.code text.[!pos] in
      if byte < low || byte > high then fail path "invalid UTF-8";
      incr pos
    in
    let rest () = continuation 0x80 0xbf in
    if lead < 0xc2 || lead > 0xf4 then fail path "invalid UTF-8";
    incr pos;
    if lead <= 0xdf then rest ()
    else if lead <= 0xef then begin
      continuation (if lead = 0xe0 then 0xa0 else 0x80)
                   (if lead = 0xed then 0x9f else 0xbf);
      rest ()
    end else begin
      continuation (if lead = 0xf0 then 0x90 else 0x80)
                   (if lead = 0xf4 then 0x8f else 0xbf);
      rest (); rest ()
    end
  in
  let string path =
    expect path '"';
    let start = !pos in
    while !pos < n && text.[!pos] <> '"' do
      if text.[!pos] = '\\' then fail path "escape sequences are not accepted";
      let byte = Char.code text.[!pos] in
      if byte < 0x20 then fail path "control byte in a string";
      if byte < 0x80 then incr pos else utf8 path byte
    done;
    if !pos >= n then fail path "unterminated string";
    let s = String.sub text start (!pos - start) in
    incr pos;
    s
  in
  let open_container path depth =
    if depth >= depth_bound then fail path "nesting bound reached (reader tool limit)";
    incr pos
  in
  let rec value path depth =
    skip ();
    (* probe only *)let decoded =(* end probe only *)
    match peek () with
    | '{' ->
      open_container path depth;
      skip ();
      if peek () = '}' then (incr pos; Json.Dict [])
      else
        (* The profile may be the last field. Preserve the first duplicate
           offset and the written order without rescanning earlier keys. *)
        let seen = Hashtbl.create 16 in
        let rec members acc =
          skip ();
          (* A member name can extend the path only after the whole name is read. *)
          let name = string path in
          let member_path = Member name :: path in
          if Hashtbl.mem seen name then fail_at member_path (!pos - 1) ("repeated member " ^ name);
          Hashtbl.add seen name ();
          skip ();
          expect member_path ':';
          let v = value member_path (depth + 1) in
          skip ();
          let acc = (name, v) :: acc in
          match peek () with
          | ',' -> incr pos; members acc
          | '}' -> incr pos; Json.Dict (List.rev acc)
          | _ -> fail member_path "expected ',' or '}'"
        in
        members []
    | '[' ->
      open_container path depth;
      skip ();
      if peek () = ']' then (incr pos; Json.Arr [])
      else
        let rec elements index acc =
          let element_path = Element index :: path in
          let v = value element_path (depth + 1) in
          skip ();
          let acc = v :: acc in
          match peek () with
          | ',' -> incr pos; elements (index + 1) acc
          | ']' -> incr pos; Json.Arr (List.rev acc)
          | _ -> fail element_path "expected ',' or ']'"
        in
        elements 0 []
    | '"' -> Json.Str (string path)
    | '0' .. '9' ->
      let start = !pos in
      incr pos;
      if text.[start] = '0' && !pos < n && text.[!pos] >= '0' && text.[!pos] <= '9' then
        fail path "noncanonical natural";
      while !pos < n && text.[!pos] >= '0' && text.[!pos] <= '9' do incr pos done;
      (match Nat.of_decimal (String.sub text start (!pos - start)) with
       | Some x -> Json.Num x
       | None -> fail path "noncanonical natural")
    | 'n' ->
      String.iter (fun c ->
        if !pos = n || text.[!pos] <> c then fail path "expected null";
        incr pos) "null";
      Json.Null
    | _ -> fail path "unexpected byte"
    (* probe only *)in
    let () = observe (pointer path) decoded in
    decoded(* end probe only *)
  in
  try
    let v = value [] 0 in
    skip ();
    if !pos <> n then fail [] "trailing bytes";
    Ok v
  with Scan_error e -> Error e

let parse (* probe only *)~observe(* end probe only *) text =
  match scan (* probe only *)~observe(* end probe only *) text with
  | Ok value -> value
  | Error e ->
      let location = if e.path = "" then "<document>" else e.path in
      raise (Malformed (Printf.sprintf "%s at byte %d (%s)" e.reason e.offset location))
