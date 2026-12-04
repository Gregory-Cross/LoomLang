open M1_data

type inputs = {
  source : string; expected_source : string;
  rendering : string; expected_rendering : string;
  labels : string; expected_labels : string;
  bound : string; expected_bound : string; representation : string;
  subject_authority : t
}
type stages = { after_read : t -> t; at_manifest : t -> t; at_representation : t -> t }
let unchanged x=x
let production = {after_read=unchanged; at_manifest=unchanged; at_representation=unchanged}

let ordinary_inputs e case prompt =
  let find = M1_packet.contents e.M1_packet.root in
  let selected = M1_packet.named_case e case in
  let bytes key = find (field key selected) in
  {source=prompt "--subject";expected_source=bytes "subject";
   rendering=prompt "--render";expected_rendering=bytes "rendering";
   labels=prompt "--labels";expected_labels=bytes "labels";
   bound=prompt "--bound";expected_bound=find (field "standard_bound" e.expect);
   representation=find (field "representation" e.expect);
   subject_authority=field "subject" selected}

let run ~out ~case ~expect_path ~mode select =
  (* A fresh directory is owned by this invocation. Only a completed success
     receipt publishes the component. A later stage never consumes a partial write. *)
  Sys.mkdir out 0o700;
  let stages = ref [] and observed = ref [] and previous = ref Null in
  let stage name body = let result = guard name body in
    previous := Str name; stages := Str name :: !stages; result in
  let remember key v = observed := (key,v):: !observed in
  let binding_value x = Obj ["binding",binding (canonical x);"value",x] in
  let base () = ["format",Str "M1-piece-1-receipt-1";"edition",Str "M1-R1";"case",Str case;
    "mode",Str mode;"expectation_file",Str (M1_packet.absolute expect_path);
    "expectation_sha256",Str M1_packet.expectation_pin;"checks",Arr (List.rev !stages);
    "previous_success",!previous;"observed",Obj (List.rev !observed);"c_emitted",Bool false] in
  let publish code more =
    let receipt=Obj (base () @ more) in
    write_new (Filename.concat out "receipt.json") (canonical receipt);
    print_endline (canonical (Obj ["status",field "status" receipt;"receipt",Str (Filename.concat out "receipt.json")]));
    code in
  try
    let edition,input,hooks,read =
      stage "Read" (fun () ->
        let e=M1_packet.load_expect expect_path in
        let input,hooks=select e in
        remember "subject_authority" input.subject_authority;
        remember "submitted_subject" (binding input.source);
        remember "bound" (binding input.bound);
        M1_packet.compare_input "subject" input.expected_source input.source;
        M1_packet.compare_input "rendering" input.expected_rendering input.rendering;
        M1_packet.compare_input "labels" input.expected_labels input.labels;
        M1_packet.compare_input "bound" input.expected_bound input.bound;
        let read=M1_graph.resolve input.source in
        if read.M1_graph.rendering <> input.rendering then
          invalid "inspected rendering does not correspond to the resolved occurrences";
        if canonical read.label_map <> input.labels then invalid "integer-to-source labels differ from resolved occurrences";
        e,input,hooks,read) in
    let resolved=guard "Mean" (fun () -> hooks.after_read (M1_graph.wire_graph read.graph)) in
    remember "post_read" (binding (canonical resolved));
    let operations,mean=stage "Mean" (fun () -> M1_graph.mean read resolved) in
    let bound=guard "Manifest.bound" (fun () -> parse input.bound) in
    let computed=guard "Manifest.bound" (fun () ->
      M1_manifest.meaning ~subject:read.graph.subject ~profile:read.profile ~operations) in
    let meaning=guard "Manifest.bound" (fun () -> hooks.at_manifest computed) in
    remember "Mm" (binding_value meaning); remember "meaning_bound" (binding input.bound);
    stage "Manifest.bound" (fun () -> M1_manifest.check_meaning ~computed ~candidate:meaning ~bound);
    let representation=guard "Represent.closure" (fun () -> parse input.representation) in
    let ma=guard "Represent.closure" (fun () -> hooks.at_representation (M1_manifest.artefact ~meaning ~representation)) in
    remember "Ma" (binding_value ma); remember "artefact_bound" (binding input.bound);
    stage "Represent.closure" (fun () -> M1_manifest.check_closure ~meaning ~representation ~candidate:ma);
    stage "Represent.bound" (fun () -> M1_manifest.check_extra_fit ~meaning ~candidate:ma ~bound);
    let constants=Obj ["format",Str "M1-constants-1";"subject",Str read.graph.subject;
      "constants",array (fun (label,v) -> Arr [Str label;v]) read.constants] in
    let products=["subject.json",input.source; "rendering.txt",input.rendering; "labels.json",input.labels;
      "read.json",canonical resolved; "constants.json",canonical constants; "Mean.json",canonical mean;
      "Mm.json",canonical meaning; "Ma.json",canonical ma; "bound.json",input.bound;
      "representation.json",input.representation] in
    let artifacts=Obj (List.map (fun (name,bytes) -> name,M1_packet.artifact name bytes) products) in
    exact M1_packet.product_names artifacts;
    List.iter (fun (name,bytes) -> write_new (Filename.concat out name) bytes) products;
    let interface=Obj ["format",Str "M1-piece-2-input-1";"edition",Str "M1-R1";"subject",Str read.graph.subject;
      "case",Str case;"profile",Str read.profile;"artifacts",artifacts;"expected_case",M1_packet.named_case edition case;
      "expected_index",binding edition.index_bytes;"expectation_sha256",Str M1_packet.expectation_pin;
      "expected_bound",field "standard_bound" edition.expect;
      "expected_representation",field "representation" edition.expect;
      "expected_manifests",field case (field "positive_manifests" edition.expect);
      "bound",binding input.bound;"completed_checks",Arr (List.rev !stages)] in
    let handoff=canonical interface in
    write_new (Filename.concat out "interface.json") handoff;
    publish 0 ["status",Str "READY-FOR-PIECE-2";"subject",Str read.graph.subject;
               "interface",M1_packet.artifact "interface.json" handoff]
  with Refusal (stage,msg,detail) ->
    publish 1 ["status",Str "REFUSED";"stage",Str stage;"reason",Str msg;"detail",detail]
