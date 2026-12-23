(* Harness uses the unchanged representation directly, never leaks it into evaluator. *)
open Methods
let parse_limbs s =
  if s = "" then [||] else Array.of_list (List.map int_of_string (String.split_on_char ',' s))
let make n =
  if n = 0 then [||] else
  let l = (n + 29) / 30 in
  Array.init l (fun i -> if i = l - 1 then (1 lsl (n - 30*i)) - 1 else mask)
let render = function
  | "original" -> to_decimal
  | "inplace" -> to_decimal_inplace
  | "horner" -> to_decimal_horner
  | _ -> invalid_arg "method"
let work_price a b m =
  let inputs = add (of_int a) (of_int b) in
  let double n = add n n in
  let p = bits (double (add inputs (of_int 2))) in
  let r = add (of_int m) one in
  add (add inputs r) (add (double (double p)) (double r))
let sink = ref 0
let measure f count =
  Gc.full_major ();
  let t = Unix.gettimeofday () in
  for _i = 1 to count do sink := !sink lxor f () done;
  Printf.printf "%.9f\n%!" ((Unix.gettimeofday () -. t) /. float_of_int count)
let () =
  match Array.to_list Sys.argv with
  | [_; "bench"; arm; n; loops] ->
    let n = int_of_string n and loops = int_of_string loops in
    let a = make n in
    let f =
      if arm = "read" then
        let s = to_decimal_inplace a in (fun () -> match decode_decimal s with Ok x -> Array.length x | Error _ -> failwith "read")
      else if arm = "compare" then
        let b = Array.copy a in (fun () -> compare a b)
      else if arm = "price" then
        (fun () -> Array.length (work_price n n n))
      else
        let write = render arm in (fun () -> String.length (write a)) in
    measure f loops
  | [_; "text"; arm] ->
    let write = render arm in
    (try while true do
        let x = parse_limbs (read_line ()) in
        print_endline (write x)
      done with End_of_file -> ())
  | [_; "roundtrip"; arm] ->
    let write = render arm in
    (try while true do
        let s = read_line () in
        let r = match decode_decimal s with
          | Ok x -> "ok:" ^ write x
          | Error Empty -> "empty"
          | Error Leading_zero -> "leading_zero"
          | Error (Non_digit i) -> "non_digit:" ^ string_of_int i in
        print_endline r
      done with End_of_file -> ())
  | _ -> invalid_arg "arguments"
