let () = let n = int_of_string Sys.argv.(1) and i = ref 0 and k = ref 0 in
  while !k < n do let s = Printf.sprintf "c%08x" !i in incr i; if Hashtbl.hash s land 32767 = 0 then (incr k; print_endline s) done
