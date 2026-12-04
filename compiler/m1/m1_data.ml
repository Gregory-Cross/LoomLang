(* Exact private M1 JSON. Object order is retained for the offer transport.
   A natural is a decimal digit string, including when it exceeds a machine word. *)
type t = Null | Bool of bool | Num of string | Str of string
       | Arr of t list | Obj of (string * t) list

exception Invalid of string
exception Refusal of string * string * t
exception Capped of string

let invalid message = raise (Invalid message)
let fields = function Obj xs -> xs | _ -> invalid "expected an object"
let arr = function Arr xs -> xs | _ -> invalid "expected an array"
let str = function Str x -> x | _ -> invalid "expected a string"
let number = function Num x -> x | _ -> invalid "expected an exact natural"
let nat n = if n < 0 then invalid "negative natural" else Num (string_of_int n)
let index x = match int_of_string_opt (number x) with
  | Some i when i >= 0 -> i | _ -> invalid "index outside the finite table"
let field key x =
  match List.assoc_opt key (fields x) with
  | Some v -> v | None -> invalid ("missing field " ^ key)
let exact keys x =
  let actual = List.map fst (fields x) |> List.sort String.compare in
  if actual <> List.sort String.compare keys then
    invalid ("expected fields " ^ String.concat ", " keys)

let parse input =
  let len = String.length input and at = ref 0 in
  let fail message = invalid (Printf.sprintf "%s at byte %d" message !at) in
  if not (String.is_valid_utf_8 input) then fail "invalid UTF-8";
  let peek () = if !at < len then input.[!at] else '\000' in
  let take () = if !at >= len then fail "unexpected end";
    let c = input.[!at] in incr at; c in
  let expect c = if take () <> c then fail (Printf.sprintf "expected %C" c) in
  let skip () = while !at < len && List.mem (peek ()) [' '; '\t'; '\n'; '\r'] do incr at done in
  let hex4 () =
    let result = ref 0 in
    for _i = 1 to 4 do
      let d = match take () with
        | '0'..'9' as c -> Char.code c - 48 | 'a'..'f' as c -> Char.code c - 87
        | 'A'..'F' as c -> Char.code c - 55 | _ -> fail "invalid Unicode escape" in
      result := !result * 16 + d
    done; !result in
  let quoted () =
    expect '"'; let b = Buffer.create 32 in
    let rec loop () = match take () with
      | '"' -> Buffer.contents b
      | '\\' ->
          (match take () with
          | ('"'|'\\'|'/') as c -> Buffer.add_char b c
          | 'b' -> Buffer.add_char b '\b' | 'f' -> Buffer.add_char b '\012'
          | 'n' -> Buffer.add_char b '\n' | 'r' -> Buffer.add_char b '\r'
          | 't' -> Buffer.add_char b '\t'
          | 'u' ->
              let hi = hex4 () in
              let code =
                if hi >= 0xd800 && hi <= 0xdbff then begin
                  expect '\\'; expect 'u'; let lo = hex4 () in
                  if lo < 0xdc00 || lo > 0xdfff then fail "invalid UTF-16 pair";
                  0x10000 + ((hi - 0xd800) lsl 10) + lo - 0xdc00
                end else if hi >= 0xdc00 && hi <= 0xdfff then fail "unpaired surrogate"
                else hi in
              Buffer.add_utf_8_uchar b (Uchar.of_int code)
          | _ -> fail "invalid escape");
          loop ()
      | c when Char.code c < 32 -> fail "unescaped control character"
      | c -> Buffer.add_char b c; loop () in
    loop () in
  let literal word value = String.iter expect word; value in
  let rec value () = skip (); match peek () with
    | 'n' -> literal "null" Null | 't' -> literal "true" (Bool true)
    | 'f' -> literal "false" (Bool false) | '"' -> Str (quoted ())
    | '0'..'9' ->
        let start = !at in
        while !at < len && (match peek () with '0'..'9' -> true | _ -> false) do incr at done;
        if !at - start > 1 && input.[start] = '0' then fail "leading zero";
        Num (String.sub input start (!at - start))
    | '[' ->
        incr at; skip ();
        if peek () = ']' then (incr at; Arr []) else
        let rec elements rev =
          let item = value () in skip ();
          match take () with
          | ']' -> Arr (List.rev (item::rev))
          | ',' -> elements (item::rev) | _ -> fail "expected comma or closing bracket" in
        elements []
    | '{' ->
        incr at; skip ();
        if peek () = '}' then (incr at; Obj []) else
        let names = Hashtbl.create 8 in
        let rec members rev =
          skip (); let name = quoted () in
          if Hashtbl.mem names name then fail ("duplicate member " ^ name);
          Hashtbl.add names name (); skip (); expect ':';
          let item = value () in skip ();
          match take () with
          | '}' -> Obj (List.rev ((name,item)::rev))
          | ',' -> members ((name,item)::rev) | _ -> fail "expected comma or closing brace" in
        members []
    | _ -> fail "expected a JSON value in the M1 natural-number grammar" in
  let result = value () in skip ();
  if !at <> len then fail "trailing input"; result

let encode ~sorted value =
  let b = Buffer.create 256 in
  let add = Buffer.add_string b and ch = Buffer.add_char b in
  let quote s =
    ch '"'; String.iter (function
      | '"' -> add "\\\"" | '\\' -> add "\\\\" | '\n' -> add "\\n" | '\r' -> add "\\r"
      | '\t' -> add "\\t" | '\b' -> add "\\b" | '\012' -> add "\\f"
      | c when Char.code c < 32 -> add (Printf.sprintf "\\u%04x" (Char.code c)) | c -> ch c) s;
    ch '"' in
  let list fn xs = List.iteri (fun i x -> if i > 0 then ch ','; fn x) xs in
  let rec emit = function
    | Null -> add "null" | Bool b -> add (string_of_bool b)
    | Num digits -> add digits | Str s -> quote s
    | Arr xs -> ch '['; list emit xs; ch ']'
    | Obj xs ->
        let pairs = if sorted then List.sort (fun (a,_) (b,_) -> String.compare a b) xs else xs in
        ch '{'; list (fun (k,v) -> quote k; ch ':'; emit v) pairs; ch '}' in
  emit value; Buffer.contents b

let canonical = encode ~sorted:true
let wire = encode ~sorted:false
let equal a b = String.equal (canonical a) (canonical b)
let strings values = Arr (List.map (fun s -> Str s) values)
let array f xs = Arr (Array.to_list (Array.map f xs))
let guard stage f =
  try f () with Invalid msg -> raise (Refusal (stage,msg,Obj []))
let read_bytes path =
  In_channel.with_open_bin path (fun ic ->
    let extent = In_channel.length ic in
    if extent > Int64.of_int Sys.max_string_length then raise (Capped "host string extent");
    really_input_string ic (Int64.to_int extent))
let write_new path bytes =
  let ch = open_out_gen [Open_wronly; Open_creat; Open_excl; Open_binary] 0o600 path in
  Fun.protect ~finally:(fun () -> close_out ch) (fun () -> output_string ch bytes)
let digest = Sha256.hex
let binding bytes = Obj ["sha256",Str (digest bytes); "bytes",nat (String.length bytes)]
