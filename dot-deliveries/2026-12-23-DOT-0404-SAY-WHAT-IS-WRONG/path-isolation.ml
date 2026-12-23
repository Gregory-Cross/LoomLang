(* Pure name-path functions: ordinary legal names, catch discrepancy, no system mutation. *)
let test name =
  let escape ch = match ch with '~' -> "~0" | '/' -> "~1" | _ -> String.make 1 ch in
  let list = try Some (List.of_seq (String.to_seq name)) with Stack_overflow -> None in
  let mapped = match list with None -> None | Some chars ->
    (try Some (List.map escape chars) with Stack_overflow -> None) in
  let old = match mapped with None -> None | Some xs ->
    (try Some (String.concat "" xs) with Stack_overflow -> None) in
  let b = Buffer.create (String.length name) in
  String.iter (function '~' -> Buffer.add_string b "~0" | '/' -> Buffer.add_string b "~1" | c -> Buffer.add_char b c) name;
  let replacement=Buffer.contents b in
  Printf.printf "n=%d list=%b map=%b concat=%b replacement=%d old_equal=%b\n"
    (String.length name) (Option.is_some list) (Option.is_some mapped) (Option.is_some old)
    (String.length replacement) (match old with Some x -> x=replacement | None -> false)
let () =
  List.iter test ["a~/é";String.make 261376 'd'; String.make 262144 'd']
