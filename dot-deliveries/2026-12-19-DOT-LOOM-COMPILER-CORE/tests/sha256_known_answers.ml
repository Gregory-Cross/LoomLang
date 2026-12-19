(* PROPOSED functional known-answer test. RFC 6234 §8.5.
   Compile only with the pinned implementation and authorized toolchain. *)
let cases = [
  "abc", "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad";
  "abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq",
  "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1";
]

let () =
  List.iter (fun (input, expected) ->
    if Sha256.hex input <> expected then failwith "SHA-256 known answer differs") cases
