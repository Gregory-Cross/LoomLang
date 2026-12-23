let () =
  let mode=Sys.argv.(1) and n=int_of_string Sys.argv.(2) in
  let decimal=read_line () in
  let bits=Array.make n true in
  Gc.full_major ();
  let t=Unix.gettimeofday () in
  let value=if mode="read" then Core.value decimal else Core.of_b8_bits bits in
  let elapsed=Unix.gettimeofday () -. t in
  if Core.width value <> n || Core.id value <> ("nat:" ^ decimal) then failwith "independent expected text or width differs";
  Printf.printf "%.9f\n" elapsed
