let () =
 let arm=Sys.argv.(1) and w=int_of_string Sys.argv.(2) and count=int_of_string Sys.argv.(3) in
 let decimal=read_line () in
 let bits=Array.make w true in
 let expected="nat:" ^ decimal in
 Gc.full_major ();
 let start=Unix.gettimeofday () in
 let last=ref None in
 for _=1 to count do last:=Some (if arm="read" then Core.value decimal else Core.of_b8_bits bits) done;
 let elapsed=(Unix.gettimeofday () -. start) /. float_of_int count in
 let v=Option.get !last in
 if Core.width v<>w || Core.id v<>expected then failwith "mismatched Core.id or width";
 Printf.printf "%.9f\n" elapsed
