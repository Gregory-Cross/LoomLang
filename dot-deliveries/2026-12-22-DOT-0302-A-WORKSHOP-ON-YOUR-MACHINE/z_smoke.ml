let () =
  let huge = Z.pow (Z.of_int 2) 128 in
  let result = Z.add huge (Z.of_int 17) in
  let text = Z.to_string result in
  if text <> "340282366920938463463374607431768211473" then failwith "unexpected exact value";
  if Z.version <> "1.13" then failwith "unexpected Zarith version";
  print_endline Z.version;
  print_endline text
