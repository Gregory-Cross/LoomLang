let main () =
  let args=M1_packet.cli ["--expect";"--case";"--subject";"--render";"--labels";"--bound";"--out"] in
  let get key=M1_packet.argument key args in
  let expect_path=get "--expect" and case=get "--case" and out=get "--out" in
  let source=get "--subject" and rendering=get "--render" and labels=get "--labels" and bound=get "--bound" in
  let paths=["--subject",source;"--render",rendering;"--labels",labels;"--bound",bound] in
  M1_entry.run ~out ~case ~expect_path ~mode:"production" (fun edition ->
    M1_entry.ordinary_inputs edition case (fun k -> M1_data.read_bytes (List.assoc k paths)),M1_entry.production)

let () = exit (M1_packet.report_exception main)
