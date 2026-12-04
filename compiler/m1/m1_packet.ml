open M1_data

(* These edition pins bind the outside, independently selected expectation registry.
   The case name selects identities only. No generated graph or manifest is read here. *)
let expectation_pin = "69f7660d9883b4920924196e0d140b961bcb7364db5dc4e9cf2095f5df2d281d"

let product_names =
  ["subject.json"; "rendering.txt"; "labels.json"; "read.json"; "constants.json";
   "Mean.json"; "Mm.json"; "Ma.json"; "bound.json"; "representation.json"]

type edition = { path : string; root : string; expect : t; cases : t; index_bytes : string }

let absolute p = if Filename.is_relative p then Filename.concat (Sys.getcwd ()) p else p
let verified path wanted =
  let b = read_bytes path in
  if digest b <> wanted then invalid ("edition digest mismatch for " ^ path);
  b

let packet_file root ref_ =
  let relative = str (field "path" ref_) in
  let parts = String.split_on_char '/' relative in
  (match parts with "piece-0" :: (_ :: _) -> () | _ -> invalid "unexpected packet-relative pathname");
  if List.exists (fun p -> p="" || p="." || p=".." || String.contains p '\\' || String.contains p ':') parts then
    invalid "invalid packet member path";
  List.fold_left Filename.concat root parts

let contents root ref_ =
  let path = packet_file root ref_ in
  let bytes = verified path (str (field "sha256" ref_)) in
  if String.length bytes <> index (field "bytes" ref_) then invalid ("packet byte count differs: " ^ path);
  bytes

let load_expect path =
  let path = absolute path in
  let bytes = verified path expectation_pin in
  let expect = parse bytes in
  if str (field "format" expect) <> "M1-expect-1" then invalid "unknown expectation edition";
  let root = Filename.dirname (Filename.dirname path) in
  let index_bytes = contents root (field "subject_index" expect) in
  {path;root;expect;cases=parse index_bytes;index_bytes}

let named_case e name =
  match List.assoc_opt name (fields e.cases) with
  | Some v -> v | None -> invalid ("case absent from the independently selected expectation index: " ^ name)

let compare_input ?(stage="Read") role expected submitted =
  if submitted <> expected then begin
    let message = if digest expected = digest submitted then "hash collision with unequal bytes" else "input differs from expected bytes" in
    raise (Refusal (stage,role ^ " " ^ message,
      Obj ["invariant",Str ("expected-" ^ role);"expected",binding expected;"submitted",binding submitted]))
  end

let artifact name bytes = Obj ["path",Str name;"bytes",nat (String.length bytes);"sha256",Str (digest bytes)]

let cli keys =
  let rec read i acc =
    if i=Array.length Sys.argv then acc else
    let k=Sys.argv.(i) in
    if not (List.mem k keys) || List.mem_assoc k acc || i+1 >= Array.length Sys.argv then
      invalid ("unknown, duplicate or valueless option " ^ k);
    let value=Sys.argv.(i+1) in
    if String.starts_with ~prefix:"--" value then invalid ("missing value for " ^ k);
    read (i+2) ((k,value)::acc) in
  read 1 []

let argument k args = match List.assoc_opt k args with Some s -> s | None -> invalid ("missing " ^ k)

let report_exception f =
  try f () with
  | Invalid msg -> prerr_endline ("Invalid invocation: " ^ msg); 2
  | Refusal (stage,msg,details) ->
      print_endline (canonical (Obj ["status",Str "REFUSED";"stage",Str stage;"reason",Str msg;"detail",details])); 1
  | Capped reason -> prerr_endline ("CAPPED " ^ reason); 3
  | Out_of_memory | Stack_overflow -> prerr_endline "CAPPED host memory or recursion"; 3
  | Sys_error msg -> prerr_endline ("I/O error: " ^ msg); 2
