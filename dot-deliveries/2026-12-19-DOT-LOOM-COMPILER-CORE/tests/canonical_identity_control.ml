(* PROPOSED standalone host-only control. Compile against the pinned Natural/Value
   modules in authorized scratch. The language does not observe this identity. *)
module Store = Value.Make ()
let decimal text = match Natural.of_decimal text with
  | Ok n -> n
  | Error why -> failwith why

let same label a b before =
  if not (Value.equal a b && a == b && Store.interned_count () = before) then
    failwith label

let () =
  let first = Store.natural (decimal "007") in
  let before = Store.interned_count () in
  same "canonical natural" first (Store.natural (decimal "7")) before;
  let tuple = Store.tuple [|first; first|] in
  let before = Store.interned_count () in
  same "canonical repeated tuple" tuple (Store.tuple [|first; first|]) before;
  let other = Store.natural (decimal "8") in
  let other_tuple = Store.tuple [|first; other|] in
  if tuple == other_tuple || Value.equal tuple other_tuple then failwith "distinct content"
