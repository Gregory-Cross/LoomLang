(* The old writer against the new one, function by function. Built by text_test.sh, which wraps the two pairs of modules as Old and New. *)
let texts = ref 0 and bad = ref 0
let check what same = incr texts; if not same then (incr bad; if !bad < 9 then print_endline ("DIFFERENT " ^ what))
let written add v = let b = Buffer.create 9 in Buffer.add_string b "before"; match add b v with () -> Ok (Buffer.contents b) | exception e -> Error (Printexc.to_string e)
let text s = check (String.escaped s) (written Old.Json.add_to_buffer (Old.Json.Str s) = written New.Json.add_to_buffer (New.Json.Str s))
let last e = match String.rindex_opt e '.' with Some i -> String.sub e (i+1) (String.length e - i - 1) | None -> e
let names ks =
  let a = written Old.Json.add_to_buffer (Old.Json.Dict (List.map (fun k -> k, Old.Json.Null) ks))
  and b = written New.Json.add_to_buffer (New.Json.Dict (List.map (fun k -> k, New.Json.Null) ks)) in
  check (String.concat "," ks) (match a, b with Ok a, Ok b -> a = b | Error a, Error b -> last a = last b | _ -> false)
let number d =
  let a = Option.get (Old.Nat.of_decimal d) and b = Option.get (New.Nat.of_decimal d) in
  check d (Old.Nat.to_decimal a = d && New.Nat.to_decimal b = d)
let () =
  text "";
  for a = 0 to 255 do text (String.make 1 (Char.chr a)); for b = 0 to 255 do text (Printf.sprintf "%c%c" (Char.chr a) (Char.chr b)) done done;
  let some = [|"\""; "\\"; "\000"; "\031"; " "; "a"; "\127"; "\128"; "\195\169"; "\255"; "/"|] in
  let rec all n s = if n = 0 then text s else Array.iter (fun x -> all (n-1) (s ^ x)) some in
  for n = 3 to 5 do all n "" done;
  Random.init 5;
  for _ = 1 to 20000 do text (String.init (Random.int 300) (fun _ -> if Random.int 9 = 0 then some.(Random.int 5).[0] else Char.chr (Random.int 256))) done;
  let ks = ["a"; "b"; "A"; ""; "a\000"; "\195\169"] in
  let rec lists n l = names l; if n > 0 then List.iter (fun k -> lists (n-1) (k :: l)) ks in lists 5 [];
  for n = 0 to 2_000_000 do if n < 100_000 || n mod 97 = 0 then number (string_of_int n) done;
  for p = 20 to 61 do for d = -3000 to 3000 do number (string_of_int ((1 lsl p) + d)) done done;
  for d = 0 to 3000 do number (string_of_int (max_int - d)) done;
  for low = 0 to 60 do for high = 0 to 60 do number (string_of_int (((1 lsl low) lor (1 lsl high)) land max_int)) done done;
  for z = 1 to 60 do List.iter (fun s -> number (s ^ String.make z '0'); number (s ^ String.make z '0' ^ "7"); number (s ^ String.make z '9')) ["1"; "9"; "4611686018427387904"; "1152921504606846976"; "1152921504606846975"] done;
  Printf.printf "%s: %d texts, lists of names and numbers, %d differ\n" (if !bad = 0 then "PASS" else "FAILED") !texts !bad;
  exit (min 1 !bad)
