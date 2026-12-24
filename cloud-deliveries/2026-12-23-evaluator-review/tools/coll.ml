(* prints N names, each in bucket 0 of a table of 8192 (the size that 16,000 entries give), so every name is in one bucket *)
let () = let n = int_of_string Sys.argv.(1) and i = ref 0 and k = ref 0 in
  while !k < n do let s = Printf.sprintf "c%08x" !i in incr i; if Hashtbl.hash s land 32767 = 0 then (incr k; print_endline s) done
