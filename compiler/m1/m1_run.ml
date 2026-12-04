(* The private launcher input contract. It does not interpret a program or simulate a child.
   Preparation reads the retained literal bindings; dynamic input values stay in the offer. *)
open M1_data

let hexadecimal s =
  let digits="0123456789abcdef" in
  if String.length s > Sys.max_string_length / 2 then raise (Capped "hex argv extent");
  String.init (2 * String.length s) (fun i ->
    let byte=Char.code s.[i/2] in digits.[if i mod 2=0 then byte lsr 4 else byte land 15])

let rooted dir name info =
  exact ["path";"bytes";"sha256"] info;
  if str (field "path" info) <> name then invalid ("incorrect build artifact name " ^ name);
  let size=index (field "bytes" info) and expected=str (field "sha256" info) in
  let changed () = invalid ("changed build artifact " ^ name) in
  try In_channel.with_open_bin (Filename.concat dir name) (fun ch ->
    if In_channel.length ch <> Int64.of_int size then changed ();
    let data=really_input_string ch size in
    if In_channel.input_char ch <> None || digest data <> expected then changed ();
    data)
  with Sys_error _ | End_of_file -> invalid ("unreadable build artifact " ^ name)

let prepare receipt_file document observer =
  if not (List.mem observer ["ordinary";"linked-exact"]) then invalid "unknown observer";
  let dir=Filename.dirname receipt_file and receipt_bytes=read_bytes receipt_file in
  let receipt=parse receipt_bytes in
  if str (field "format" receipt)<>"M1-piece-1-receipt-1" ||
     str (field "status" receipt)<>"READY-FOR-PIECE-2" ||
     str (field "mode" receipt)<>"production" ||
     str (field "expectation_sha256" receipt)<>M1_packet.expectation_pin then
    invalid "a complete production piece-1 receipt is required";
  let e=M1_packet.load_expect (str (field "expectation_file" receipt)) in
  let case=str (field "case" receipt) in
  let selected=M1_packet.named_case e case in
  let completed=strings ["Read";"Mean";"Manifest.bound";"Represent.closure";"Represent.bound"] in
  let interface_bytes=rooted dir "interface.json" (field "interface" receipt) in
  let interface=parse interface_bytes in
  let matches document key expected = equal (field key document) expected in
  if not (matches receipt "edition" (Str "M1-R1") &&
          matches receipt "checks" completed && matches receipt "previous_success" (Str "Represent.bound") &&
          matches interface "format" (Str "M1-piece-2-input-1") && matches interface "edition" (Str "M1-R1") &&
          matches interface "case" (Str case) && matches interface "expected_case" selected &&
          matches interface "completed_checks" completed && matches interface "expected_index" (binding e.index_bytes) &&
          matches interface "expectation_sha256" (Str M1_packet.expectation_pin) &&
          matches interface "expected_bound" (field "standard_bound" e.expect) &&
          matches interface "expected_representation" (field "representation" e.expect) &&
          matches interface "expected_manifests" (field case (field "positive_manifests" e.expect))) then
    invalid "incorrect piece-1 interface, completed checks or independent bindings";
  let artifacts=field "artifacts" interface in
  exact M1_packet.product_names artifacts;
  let products=List.map (fun name -> name,rooted dir name (field name artifacts)) M1_packet.product_names in
  let independent name reference =
    let actual=List.assoc name products in
    M1_packet.compare_input ~stage:"Run.prepare" name (M1_packet.contents e.root reference) actual;
    actual in
  let graph_bytes=independent "subject.json" (field "subject" selected) in
  let fixed_bound=independent "bound.json" (field "standard_bound" e.expect) in
  let manifests=field case (field "positive_manifests" e.expect) in
  List.iter (fun (name,reference) ->
    let local=field name artifacts in
    if not (List.for_all (fun key -> matches local key (field key reference)) ["bytes";"sha256"]) then
      invalid ("independent binding differs for " ^ name))
    ["labels.json",field "labels" selected; "rendering.txt",field "rendering" selected;
     "read.json",field "post_read" selected; "representation.json",field "representation" e.expect;
     "Mm.json",field "Mm" manifests; "Ma.json",field "Ma" manifests];
  if not (matches interface "bound" (binding fixed_bound)) then invalid "different bound in piece-1 interface";
  let subject=digest graph_bytes and graph=parse graph_bytes in
  if str (field "subject" interface)<>subject || str (field "subject" receipt)<>subject then
    invalid "receipt subject disagrees with its bound program";
  let d=parse document in
  let members=fields d in
  List.iter (fun key -> if List.mem_assoc key members then invalid ("reserved offer member " ^ key))
    ["format";"subject";"observer"];
  if not (equal (field "program" d) (field "program" graph)) then invalid "offer program differs from the built subject";
  if not (equal (field "profile" (field "descriptors" (field "context" d))) (field "profile" graph)) then
    invalid "offer descriptor profile differs from the built subject";
  let pool=fields (field "pool" d) in
  List.iter (fun (name,value) -> match List.assoc_opt name pool with
    | Some actual when equal value actual -> ()
    | _ -> invalid ("literal pool binding differs for " ^ name))
    (fields (field "literals" graph));
  let bytes=wire (Obj (List.filter (fun (k,_) -> k<>"program") members @
                  ["format",Str "M1-offer-1";"subject",Str subject;"observer",Str observer])) ^ "\n" in
  let reference_argv=Arr [Str (str (field "batch" d) ^ "/" ^ str (field "start" d));Str observer;
                          Str "program";Str (hexadecimal document)] in
  let report=Obj ["format",Str "M1-run-inputs-1";"status",Str "PREPARED";"subject",Str subject;
    "observer",Str observer;"document",binding document;"stdin",binding bytes;
    "reference_argv_after_executable",reference_argv;"build_receipt",binding receipt_bytes;
    "interface",binding interface_bytes;"child_started",Bool false] in
  bytes,report

let main () =
  let args=M1_packet.cli ["--build";"--offer";"--observer";"--prepare"] in
  let get k=M1_packet.argument k args in
  let path=get "--build" and offer=get "--offer" and observer=get "--observer" in
  let document=read_bytes offer in
  let stdin_bytes,report=guard "Run.prepare" (fun () -> prepare path document observer) in
  match List.assoc_opt "--prepare" args with
  | Some folder ->
      Sys.mkdir folder 0o700;
      write_new (Filename.concat folder "document.json") document;
      write_new (Filename.concat folder "stdin.json") stdin_bytes;
      write_new (Filename.concat folder "transport.json") (canonical report);
      print_endline (canonical report);0
  | None ->
      raise (Refusal ("Load","piece-1 receipt has no linked image or verified child",
        Obj ["invariant",Str "verified-child-required";"prepared",report;"child_started",Bool false]))

let () = exit (M1_packet.report_exception main)
