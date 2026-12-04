(* Test entry point. Linked separately from m1_check; its input is a gate fixture. *)
open M1_data
open M1_form

let run abi row =
  let get key=field key row in
  let gate=str (get "gate") in
  let check () =
    let f=parse_form (canonical (get "form")) in
    match gate with
    | "G1" ->
      if get "mode"=Str "no-output" then begin
        let steps=f.defs.(f.entry).steps in steps.(1)<-{steps.(1) with out=None}
      end;
      ignore (M1_correspondence.g1 f (get "graph") (get "labels") (get "constants"))
    | "G2" ->
      ignore (M1_correspondence.g2 f (get "graph") (get "labels") (get "mean") (get "mm")
        (get "ma") (get "bound") (get "representation") (get "visited") abi)
    | "W1" ->
      let why=str (get "mode") in
      let where_=if why="missing call site" then place ~block:0 ~instruction:3 ()
        else place ~block:0 ~site:0 ~instruction:3 ~argument:1 () in
      ignore (concrete_site "W1" where_ why f.origins.(0))
    | _ -> invalid "unexpected probe gate" in
  try at gate (place ()) check; Obj ["result",Str "PASS"] with
  | Fault e -> Obj (fault_fields e)

let () =
  let abi=read_bytes Sys.argv.(2) in
  List.iter (fun row ->
    print_endline (canonical (Obj ["test",field "test" row;"outcome",run abi row])))
    (arr (parse (read_bytes Sys.argv.(1))))
