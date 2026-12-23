(* The changed writer against the old one: every byte alone and in the middle, drawn strings, repeated names, numbers around the ends of
   one, two and three limbs. Old_json and Old_nat are the texts of the commit, New_json and New_nat those of the patch. *)
let () = Random.init 75
let runs = ref 0 and bad = ref 0
let same what a b = incr runs; if a <> b then (incr bad; if !bad < 4 then Printf.printf "DIFFERS %s\n" what)
let old_text v = let b = Buffer.create 9 in match Old_json.add_to_buffer b v with () -> Buffer.contents b | exception Old_json.Duplicate_name k -> "twice " ^ k
let new_text v = let b = Buffer.create 9 in match New_json.add_to_buffer b v with () -> Buffer.contents b | exception New_json.Duplicate_name k -> "twice " ^ k
let both s = same "a string" (old_text (Old_json.Str s)) (new_text (New_json.Str s))
let () =
  both "";
  for c = 0 to 255 do let c = String.make 1 (Char.chr c) in List.iter both [c; c ^ c; "a" ^ c; c ^ "b"; "ab" ^ c ^ c ^ "cd"] done;
  for _ = 1 to 20000 do
    both (String.init (Random.int 40) (fun _ -> if Random.int 4 = 0 then Char.chr (Random.int 256) else if Random.int 5 = 0 then '"' else 'x'))
  done;
  for _ = 1 to 20000 do
    let names = List.init (Random.int 7) (fun _ -> String.make (1 + Random.int 2) (Char.chr (97 + Random.int 6))) in
    same "names" (old_text (Old_json.Dict (List.map (fun k -> k, Old_json.Null) names))) (new_text (New_json.Dict (List.map (fun k -> k, New_json.Null) names)));
    let part = New_json.Dict (List.map (fun k -> k, New_json.Null) names) in
    same "written" (new_text part) (try new_text (New_json.written part) with New_json.Duplicate_name k -> "twice " ^ k)
  done;
  let number d = same "a number" (Old_nat.to_decimal (Option.get (Old_nat.of_decimal d))) (New_nat.to_decimal (Option.get (New_nat.of_decimal d))); same "itself" d (New_nat.to_decimal (Option.get (New_nat.of_decimal d))) in
  for i = 0 to 5000 do number (string_of_int i); List.iter (fun p -> number (string_of_int ((1 lsl p) - 2500 + i))) [30; 60; 61] done;
  for _ = 1 to 20000 do
    let n = 1 + Random.int 45 in
    number (String.init n (fun i -> Char.chr (48 + if i = 0 then 1 + Random.int 9 else if Random.int 3 = 0 then 0 else Random.int 10)))
  done;
  Printf.printf "%d comparisons, %d differ\n" !runs !bad; exit (if !bad = 0 then 0 else 1)
