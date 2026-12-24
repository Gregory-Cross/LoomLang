(* On a failed send, do not enter the at_exit flush loop. *)
external failed_exit : int -> 'a = "caml_sys_exit"
let argument_error k why = invalid_arg (Printf.sprintf "argv[%d]: %s" k why)
let nat k s = match Nat.of_decimal s with Some v -> v | None -> argument_error k "natural"
let s x = Json.Str x
let n x = Json.Num x
let i x = n (Nat.of_int x)
let pair (a,b) = Json.Arr [n a; n b]
let obj x = Json.Dict x
let names xs = Json.Arr (List.map s xs)
let zero = Nat.zero, Nat.zero
let one = Nat.one, Nat.zero
let emit_json chan record =
  let buf = Buffer.create 512 in
  Json.add_to_buffer buf record; Buffer.add_char buf '\n';
  let bytes = Buffer.contents buf in
  if Program.sending_strictly () then
    (try output_string chan bytes; flush chan with Sys_error _ -> raise Program.Delivery)
  else output_string chan bytes
let emit chan fields = emit_json chan (obj fields)
let bytes k h =
  let length = String.length h in
  if ((* guard Int hex-parity *)length mod 2 (* compare *)<>(* with *) 0(* end guard *)) then
    argument_error k (Printf.sprintf "unpaired hex digit at %d" (length - 1));
  String.init (length / 2) (fun j ->
    let pair = String.sub h (2*j) 2 in
    (* After a digit, OCaml's reader also takes an underscore. This is the only
       pair of bytes that it takes and that is not two hexadecimal digits. *)
    try Char.chr (match pair.[1] with
      | '_' -> failwith "underscore" | _ -> int_of_string ("0x" ^ pair)) with Failure _ | Invalid_argument _ ->
      let byte = pair.[0] in
      let in_range low high =
        ((* guard Byte hex-range-low *)byte (* compare *)>=(* with *) low(* end guard *)) &&
        ((* guard Byte hex-range-high *)byte (* compare *)<=(* with *) high(* end guard *)) in
      let first_is_hex = in_range '0' '9' || in_range 'a' 'f' || in_range 'A' 'F' in
      argument_error k (Printf.sprintf "invalid hex digit at %d" (2*j + if first_is_hex then 1 else 0)))
(* A start on standard input: the argument is its exact number of bytes. The
   command line has room for about 16,000 bytes of a start, and this way needs a
   limit of its own: the 8,000,000 bytes that the launcher of compiled runs
   accepts for the same file. The nesting limit stands in Json_in. *)
let input_bound = 8_000_000
let standard_input k text =
  let size = match int_of_string_opt text with
    | Some size when ((* guard Text stdin-size-spelling *)string_of_int size (* compare *)=(* with *) text(* end guard *)) -> size
    | _ -> argument_error k "byte count" in
  if ((* guard Int stdin-size-low *)size (* compare *)<(* with *) 0(* end guard *)) then argument_error k "byte count";
  if ((* guard Int stdin-size-high *)size (* compare *)>(* with *) input_bound(* end guard *)) then
    (* The edition refuses such a document, so this is no wrong command: the words are those of every refusal. *)
    (prerr_endline (Printf.sprintf "program: a start of more than %d bytes" input_bound); exit 2);
  set_binary_mode_in stdin true;
  match In_channel.really_input_string stdin size with
  | None -> argument_error k "standard input ends before the stated byte count"
  | Some document ->
      match In_channel.input_char stdin with
      | None -> document
      | Some _ -> argument_error k "standard input goes on after the stated byte count"
let outcome = function
  | Ok v -> "return",Json.Num_ref (Core.id v)
  | Error why -> "stop",s why
let check_call_bindings fn =
  let grant = Nat.of_int 50, Nat.of_int 5 in
  let a = Core.account grant and b = Core.account grant in
  (let _loom_order_1666_0 = (Core.value "2") in
   let _loom_order_1666_1 = (Core.value "3") in
   let x = (_loom_order_1666_0) and y = (_loom_order_1666_1) in
  let site = "same-site" in
  let old = Core.view a site [x;y] in
  (let _loom_order_1783_0 = (Core.view a site [x;y]) in
   let _loom_order_1783_1 = (Core.view b site [x;y]) in
   let v = (_loom_order_1783_0) and foreign = (_loom_order_1783_1) in
  let call view name l r =
    fn ~definition:"control" ~descriptor:"control" ~site:name
       ~interrupt:false ~prepare:(fun _ detail -> detail) a view l r in
  let refused view name l r =
    match call view name l r with
    | exception Invalid_argument reason -> reason = "Core: mismatched event operands or account"
    | _ -> false in
  refused foreign site x y && refused old site x y &&
  refused v "other-site" x y && refused v site y x &&
  Core.available a = grant && Core.available b = grant &&
  (match call v site x y with Ok _,_,_ -> true | _ -> false)))

let () =
  set_binary_mode_out stdout true; set_binary_mode_out stderr true;
  let argc = Array.length Sys.argv in
  let route = match argc with
    | 2 when Sys.argv.(1) = "stale-control" -> `Control
    | 5 -> (match Sys.argv.(3) with
        | "admission" as selector -> `Admission selector
        | "program" as selector -> `Program (selector, bytes)
        | "program-stdin" as selector -> `Program (selector, standard_input)
        | "certificate" as selector -> `Certificate selector
        | selector -> `Positional (Some selector))
    | _ -> `Positional None in
  match route with
  | `Control -> begin
    if not (Core.stale_control () && check_call_bindings Arithmetic.add && check_call_bindings Arithmetic.sub) then failwith "stale view accepted";
    emit stdout ["control",s "stale-equally-funded";"outcome",s "rejected";"int_size",i Sys.int_size]
  end
  | `Admission selector -> (let _loom_order_3238_0 = (Sys.argv.(1)) in
                            let _loom_order_3238_1 = (Sys.argv.(2)) in
                            begin
    let key = (_loom_order_3238_0) and observer = (_loom_order_3238_1) in
    (* probe only *)Probe_switch.admission_transport (key,observer);(* end probe only *)
    Admission.main ~route:(argc,selector) ~key ~observer (bytes 4 Sys.argv.(4))
  end)
  | `Program (_selector, read) -> (let _loom_order_3503_0 = (Sys.argv.(1)) in
                           let _loom_order_3503_1 = (Sys.argv.(2)) in
                           begin
    (* A resolved program start: key, observer, "program", hex of the start
       document, or "program-stdin" and its number of bytes, which then come on
       standard input (PROGRAM-INPUT.md). Program writes its records. The probe
       image also writes to stderr, in one order, every read of a stored
       value and every step that prepares or changes what the run keeps, and
       closes the stream with its count. A tool error exits inside
       Program.main: the stream then ends at the diagnostic, unclosed. The
       stream's run key and its counter are made for the probe image alone:
       the regular image goes from its arguments to Program.main. *)
    let key = (_loom_order_3503_0) and observer = (_loom_order_3503_1) in
    let main () = Program.main ~key ~observer (read 4 Sys.argv.(4)) stdout in
    (* probe only *)let run = key ^ "/" ^ observer and seq = ref 0 in
    if Probe_switch.enabled then begin
      Probe_switch.Guard.listen (fun row ->
        incr seq; emit stderr ["run",s run;"seq",i !seq;"step",obj ["operation",s "guard";"detail",Probe_switch.Guard.fields row]]);
      Program.on_read (fun read ->
        incr seq;
        emit stderr ["run",s run;"seq",i !seq;"read",read]);
      Program.on_prepare (fun step ->
        let next = !seq+1 in
        let buf=Buffer.create 256 in
        Json.add_to_buffer buf (obj ["run",s run;"seq",i next;"step",step]);
        Buffer.add_char buf '\n';
        let bytes=Buffer.contents buf in
        fun () ->
          if !seq+1<>next then invalid_arg "producer sequence";
          seq:=next;
          try output_string stderr bytes; flush stderr with Sys_error _ -> raise Program.Delivery);
      Program.on_step (fun step ->
        incr seq;
        emit stderr ["run",s run;"seq",i !seq;"step",step]);
      incr seq;
      emit stderr (let _loom_order_4781_0 = ("seq",i !seq) in
                   let _loom_order_4781_1 = ("step",obj (let _loom_order_4818_0 = ("argc",i argc) in
                                                        let _loom_order_4818_1 = ("position",i 3) in
                                                        ["step",s "pre-entry-read";"operation",s "driver-route";
          (_loom_order_4818_0);(_loom_order_4818_1);"selector",s _selector])) in
                   ["run",s run;(_loom_order_4781_0);(_loom_order_4781_1)]);
    end;(* end probe only *)
    (try
       main ()(* probe only *);
       Probe_switch.Guard.clear ();
       if Probe_switch.enabled then
         emit stderr ["run",s run;"operation",s "end-stream";"count",i !seq](* end probe only *)
     with
     | Program.Delivery -> failed_exit 3
     | Program.Storage _ | Out_of_memory when Program.sending_strictly () -> failed_exit 4
     | _ when Program.sending_strictly () -> failed_exit 5
     | exn -> (* probe only *)Probe_switch.Guard.clear ();(* end probe only *)raise exn)
  end)
  | `Certificate _selector -> (let _loom_order_5281_0 = (Sys.argv.(1)) in
                               let _loom_order_5281_1 = (Sys.argv.(2)) in
                               begin
    (* A certificate start: key, "certificate", "certificate", hex of the start
       document. The judgment stands with the admission reader and shares no
       state with a run. The probe image writes its steps on the same stream
       as an admission. *)
    let key = (_loom_order_5281_0) and observer = (_loom_order_5281_1) in
    (* probe only *)Probe_switch.admission_transport (key,observer);(* end probe only *)
    Admission.Certificate.main (* probe only *)~route:(argc,_selector) (* end probe only *)~key ~observer (bytes 4 Sys.argv.(4)) stdout
  end)
  | `Positional _selector -> begin
    let argument k =
      let missing = ((* guard Int argument-bounds *)k (* compare *)>=(* with *) argc(* end guard *)) in
      if missing then argument_error k "missing argument";
      Sys.argv.(k) in
    let run = (let _loom_order_6092_0 = (argument 1) in
               let _loom_order_6092_1 = ("/" ^ argument 2) in
               (_loom_order_6092_0) ^ (_loom_order_6092_1)) in
    (* probe only *)let site = ref "before-entry" and seq = ref 0 in
    let diag fields =
      if Probe_switch.enabled then begin
        incr seq;
        emit stderr (["run",s run;"seq",i !seq;"site",s !site] @ fields)
      end in
    Probe_switch.Guard.listen (fun row ->
      diag ["operation",s "guard";"detail",Probe_switch.Guard.fields row]);
    diag ["operation",s "positional-read";"check",s "driver-route";"argc",i argc;
          "selector",(match _selector with Some text -> s text | None -> Json.Null)];
(* end probe only *)(* probe only *)    let node_kind = function
      | Resolved_graph.Local_parameter -> "Local" | Resolved_graph.Literal _ -> "Literal"
      | Resolved_graph.Add _ -> "Add" | Resolved_graph.Sub _ -> "Sub" in
(* end probe only *)    let arg k =
      let value = argument k in
      (* probe only *)diag ["operation",s "positional-read"; "check",s "argument";
            "position",i k; "value",s value];(* end probe only *)
      value in
    let _case = arg 1 in let observer = arg 2 in let descriptor = arg 3 in
    let scheduled = arg 4 in let offered = arg 5 in let mode = arg 6 in
    let grant_component k =
      let value = nat k (arg k) in
      (* probe only *)diag ["operation",s "decoded-use";"consumer",s "grant-component";
        "path",s (Printf.sprintf "argv[%d]" k);"value",Json.Num value];(* end probe only *)
      value in
    let grant = (let _loom_order_7528_0 = (grant_component 8) in
                 let _loom_order_7528_1 = (grant_component 9) in
                 (_loom_order_7528_0),(_loom_order_7528_1)) in
    let calibration = arg 10 in
    let plant = ((* guard Text calibration *)calibration (* compare *)=(* with *) "calibrate"(* end guard *)) in
    (* probe only *)diag ["operation",s "positional-read";"check",s "calibration";"value",s calibration;"answer",Json.Bool (if plant then true else false)];(* end probe only *)
    if plant && not Probe_switch.enabled then argument_error 10 "calibration needs probe";
    let supported = ((* guard Text ordinary-observer *)observer (* compare *)=(* with *) "ordinary"(* end guard *)) || ((* guard Text exact-observer *)observer (* compare *)=(* with *) "trial-exact"(* end guard *)) in
    (* probe only *)diag ["operation",s "positional-read";"check",s "observer";"value",s observer;"supported",Json.Bool (if supported then true else false)];(* end probe only *)
    if not supported then argument_error 2 "observer";
    let output typ fields =
      (* probe only *)if typ = "start" then diag ["operation",s "positional-read"; "check",s "start-record"; "fields",obj fields];(* end probe only *)
      emit stdout (["kind",s typ;"run",s run] @ fields) in
    (* probe only *)Core.on_probe (fun phase slot refid operation index ->
      diag (let _loom_order_8755_0 = ("slot",i slot) in
            let _loom_order_8755_1 = ("index",(if index < 0 then Json.Null else i index)) in
            ["phase",s phase;(_loom_order_8755_0);"ref",s refid;"operation",s operation;
            (_loom_order_8755_1)]));
    diag ["operation",s "pre-entry-read"; "check",s "account-grant"; "descriptor",s descriptor;
          "scheduled",s scheduled; "offered",s offered; "mode",s mode; "grant",pair grant];
(* end probe only *)    let a = Core.account grant in
    (* probe only *)diag ["operation",s "positional-read";"check",s "account-created";"remaining",pair grant;"status",s "idle"];(* end probe only *)
    let pool = Hashtbl.create 8 in
    let intern text = let found = Hashtbl.find_opt pool text in
      (* probe only *)diag ["operation",s "positional-read"; "check",s "intern";"text",s text;"found",Json.Bool (Option.is_some found)];(* end probe only *)
      match found with
      | Some v -> v | None -> let v=Core.value text in Hashtbl.add pool text v; (* probe only *)diag ["operation",s "positional-read";"check",s "intern-write";"text",s text;"ref",s ("nat:" ^ text)];(* end probe only *) v in
    let intern_arg k = let text = arg k in
      try intern text with Invalid_argument why | Failure why -> argument_error k why in
    let def = if ((* guard Text definition-graph *)mode (* compare *)=(* with *) "graph"(* end guard *)) then "top" else if ((* guard Int definition-has-operation *)argc (* compare *)>(* with *) 13(* end guard *)) && (let op = arg 13 in ((* guard Text definition-operation *)op (* compare *)=(* with *) "Sub"(* end guard *))) then "trial" else "pilot" in
    let scope = if ((* guard Text scope-definition *)def (* compare *)=(* with *) "trial"(* end guard *)) then "root" else if ((* guard Text scope-graph *)mode (* compare *)=(* with *) "graph"(* end guard *)) then arg 13 else "serial-root" in
    let selected = if ((* guard Text selection-graph *)mode (* compare *)=(* with *) "graph"(* end guard *)) then "top.body" else arg 11 in
(* probe only *)    diag ["operation",s "positional-read";"check",s "selected-context";"mode",s mode;"definition",s def;
          "scope",s scope;"selected",s selected];
    let before_entry = ref true in
(* end probe only *)    let selected_meter = ref None in
    let event event_site kind operands execute =
      (* probe only *)site := event_site;(* end probe only *)
      let prefix_before = Core.prefix a and initial = Core.settled a in
      let prior = Core.committed a and latest = Core.last a in
      let v = Core.view a event_site operands in
      (* probe only *)if prefix_before = [] then diag ["operation",s "pre-entry-read";"check",s "account-view-open";"site_id",s event_site;"operands",names (List.map Core.id operands)];(* end probe only *)
      let record result detail debit settled total hold prefix =
        let tag,visible = outcome result in
        obj ["kind",s "witness";"run",s run;"definition",s def;"site",s event_site;"visit",i 1;
          "operation",s kind;"pre",pair initial;"prior_committed",pair prior;"latest_before",pair latest;
          "prefix_before",names prefix_before;"evidence",detail;"debit",pair debit;"settled",pair settled;
          "committed",pair total;"hold_after",pair hold;"prefix_after",names prefix;
          "limit_scope",(match result with Error ("work"|"construction")->s scope|_->Json.Null);
          "requests",names [];"trail",names [];"holdings",names [];tag,visible] in
      let prepare value detail =
        let ((w,c) as debit) = Core.outstanding a in
        let old_w,old_c = prior in
        record (Ok value) detail debit (Core.available a)
          (Nat.add old_w w,Nat.add old_c c) zero (prefix_before @ [event_site]) in
      let result,detail,supplement =
        try
          (* probe only *)Core.phase "begin";(* end probe only *) (* probe only *)Core.phase "quote";(* end probe only *)
          (* probe only *)if plant then begin
            let count = List.length operands in
            let answer = count = 2 in
            if !before_entry || prefix_before = [] then diag (let _loom_order_12728_0 = ("left",i count) in
                                                             let _loom_order_12728_1 = ("right",i 2) in
                                                             ["operation",s "positional-read";"check",s "calibration-operand-count";
              "site_id",s event_site;"calibrating",Json.Bool (if plant then true else false);(_loom_order_12728_0);(_loom_order_12728_1);"answer",Json.Bool answer]);
            if answer then Core.calibration_read v 1
          end else if !before_entry || prefix_before = [] then
            diag ["operation",s "positional-read";"check",s "calibration-operand-count";
              "site_id",s event_site;"calibrating",Json.Bool (if plant then true else false);"answer",Json.Bool false];(* end probe only *)
          execute v prepare
        with exn -> Core.stop v; raise exn in
      let debit,witness = match result with
        | Ok value -> (match Core.latest_record a with
            | Some (retained,full) when value == retained -> Core.last a,full
            | _ -> failwith "incomplete committed record")
        | Error _ -> zero,record result detail zero (Core.settled a)
                           (Core.committed a) (Core.outstanding a) (Core.prefix a) in
      if event_site = selected then
        selected_meter := Some (debit, Core.settled a, supplement);
      (* probe only *)Core.phase "witness-render";(* end probe only *)
      emit_json stdout witness;
      (* probe only *)Core.phase "end";(* end probe only *) (* probe only *)site := "between-events";(* end probe only *) (* probe only *)Core.phase "between-events";(* end probe only *) result in
    let reference event_site kind binding select =
      event event_site kind [] (fun v prepare ->
        let before = Core.available a in
        let common = ["origin",binding;"requested",pair one] in
        let short = ((* guard Natural reference-first-work *)fst before (* compare *)<(* with *) Nat.one(* end guard *)) in
        (* probe only *)before_entry := false;(* end probe only *)
        if short then begin
          (* probe only *)Core.phase "work-refusal";(* end probe only *) Core.stop v;
          Error "work",obj (common @ ["phase",s "WorkCheck";"deficits",pair one;
            "holds",Json.Arr [];"released",pair zero]),[]
        end else begin
          let hold=Core.hold_work v Nat.one in (* probe only *)Core.phase "reference";(* end probe only *)
          let value=select () in Core.reserve v hold Nat.zero;
          let detail = obj (common @ ["phase",s "Commit";"selected_ref",s (Core.id value);
            "holds",Json.Arr [pair one];"released",pair zero]) in
          let answer = Ok value,detail,[] in
          (* probe only *)Core.phase "commit";(* end probe only *)
          Core.commit v hold event_site (fun () -> value, prepare value detail);
          answer
        end) in
    let binary kind event_site interrupt left right =
      (* probe only *)if !before_entry then begin
        Arithmetic.on_first_quote (fun check value -> diag ["operation",s "arithmetic-quote";"check",s check;"site_id",s event_site;"value",value]);
        diag ["operation",s "positional-read";"check",s "first-arithmetic";"site_id",s event_site;
              "operator",s kind;"intervention",Json.Bool interrupt;"operands",names [Core.id left;Core.id right]];
        before_entry := false
      end;(* end probe only *)
      let fn = match kind with "Add" -> Arithmetic.add | "Sub" -> Arithmetic.sub | _ -> invalid_arg "operation" in
      event event_site kind [left;right] (fun v prepare ->
        fn ~definition:def ~descriptor ~site:event_site ~interrupt ~prepare a v left right) in
    let project result =
      (* probe only *)site := "boundary";(* end probe only *) (* probe only *)Core.phase "projection";(* end probe only *)
      let tag,v = outcome result in
      let fields=[tag,v;"actions",names [];"later_state",names []] in
      let purchased = if observer="ordinary" then [] else
        let debit,remaining,supplement = match !selected_meter with
          | Some sample -> sample
          | None -> zero,Core.settled a,[] in
        ["event_debit",pair debit;"remaining",pair remaining] @ supplement in
      output "projection" ["selected",s selected;"fields",obj (fields @ purchased)] in
    let header fields =
      output "start" (["definition",s def;"observer",s observer;"descriptor",s descriptor;
        "scheduled",s scheduled;"offered",s offered;"export",s "b";"scope",s scope;
        "grant",pair grant;"prior_debit",pair zero;"selected",s selected;"visit",i 1;
        "prior_prefix",names [];"memo",names []] @ fields) in
    if ((* guard Text graph-mode *)mode (* compare *)=(* with *) "graph"(* end guard *)) then (let _loom_order_17250_0 = (bytes 11 (arg 11)) in
                                                             let _loom_order_17250_1 = (bytes 12 (arg 12)) in
                                                             begin
      let scheduled_bytes=(_loom_order_17250_0) and offered_bytes=(_loom_order_17250_1) in
      (let _loom_order_17345_0 = (arg 14) in
       let _loom_order_17345_1 = (arg 15) in
       let handle=(_loom_order_17345_0) and admitted_handle=(_loom_order_17345_1) in
      let bound =
        ((* guard Text handle-nonempty *)handle (* compare *)<>(* with *) ""(* end guard *)) &&
        ((* guard Text handle-equality *)handle (* compare *)=(* with *) admitted_handle(* end guard *)) in(* probe only *)
      diag ["operation",s "pre-entry-read"; "check",s "input-handle"; "handle",s handle;
            "admitted_handle",s admitted_handle; "bound",Json.Bool (if bound then true else false)];(* end probe only *)
      header ["input_handle",s handle;"input_ref",(if bound then s ("nat:"^arg 7) else Json.Null);"schedule",s "uninterrupted"];
(* probe only *)      let observe_graph admit ~descriptor ~scheduled_bytes offered_bytes =
        let observe check position value result =
          diag ["operation",s "pre-entry-read"; "check",s check; "position",i position;
                "value",s value; "result",Json.Bool result] in
        let result = admit ~observe ~descriptor ~scheduled_bytes offered_bytes in
        let status = match result with
          | Ok _ -> "admitted"
          | Error Resolved_graph.Off_schedule -> "off-schedule"
          | Error Resolved_graph.Malformed -> "malformed"
          | Error Resolved_graph.Unknown_profile -> "unknown-profile"
          | Error Resolved_graph.Missing_row -> "missing-row" in
        diag ["operation",s "pre-entry-read"; "check",s "graph-admission";
              "descriptor",s descriptor; "scheduled",s scheduled; "offered",s offered;
              "result",s status];
        result in
(* end probe only *)      match (* probe only *)observe_graph (* end probe only *)Resolved_graph.admit ~descriptor ~scheduled_bytes offered_bytes with
      | Error err -> output "pre-entry-refusal" ["reason",s (match err with
        Off_schedule -> "off-schedule graph" | Malformed -> "malformed resolved graph"
        | Unknown_profile -> "unknown descriptor" | Missing_row -> "missing descriptor row")]
      | Ok _ when not bound -> output "pre-entry-refusal" ["reason",s "unknown input handle"]
      | Ok graph when ((* guard Text graph-scope *)scope (* compare *)<>(* with *) "root"(* end guard *)) &&
          (* probe only *)(fun exists pred nodes ->
            let position = ref 0 in
            exists (fun node -> let found = pred node in
              diag ["operation",s "positional-read";"check",s "graph-node-scope";"position",i !position;
                    "kind",s (node_kind node);"is_sub",Json.Bool found];
              incr position; found) nodes) (* end probe only *)List.exists (function Resolved_graph.Sub _ -> true | _ -> false) graph.nodes ->
        output "pre-entry-refusal" ["reason",s "unsupported Sub scope"]
      | Ok graph ->
        let input = intern_arg 7 in
        let nodes=Array.of_list graph.nodes in
        let literals=Array.mapi (fun position node ->
          (* probe only *)diag ["operation",s "positional-read";"check",s "graph-literal";"position",i position;
                "kind",s (node_kind node);"literal",(match node with Resolved_graph.Literal x -> s x | _ -> Json.Null)];(* end probe only *)
          match node with Resolved_graph.Literal x -> Some (intern x) | _ -> None) nodes in
        let values=Array.make (Array.length nodes) None in
        (* probe only *)Core.phase "post-admission";(* end probe only *)
        let get k = Option.get values.(k) in
        let rec body bound k =
          let site = if k=graph.body then "top.body" else "top.body." ^ string_of_int k in
          let result = match nodes.(k) with
            | Resolved_graph.Local_parameter ->
              reference site "Local" (obj ["parameter_position",i 1;"input_handle",s handle;"bound_ref",s (Core.id bound)]) (fun ()->bound)
            | Resolved_graph.Literal _ ->
              let value = Option.get literals.(k) in
              reference site "Literal" (obj ["literal_occurrence",s site;"pooled_ref",s (Core.id value)]) (fun ()->value)
            | Resolved_graph.Add (l,r) -> (let _loom_order_21327_0 = ((get l)) in
                                           let _loom_order_21327_1 = ((get r)) in
                                           binary "Add" site false (_loom_order_21327_0) (_loom_order_21327_1))
            | Resolved_graph.Sub (l,r) -> (let _loom_order_21409_0 = ((get l)) in
                                           let _loom_order_21409_1 = ((get r)) in
                                           binary "Sub" site false (_loom_order_21409_0) (_loom_order_21409_1)) in
          match result with
          | Ok v when k<graph.body -> values.(k)<-Some v; body bound (k+1)
          | _ -> result in
        let entry = reference "top.entry" "Entry" (obj ["parameter_position",i 1;"input_handle",s handle]) (fun ()->input) in
        project (match entry with Error _ as e -> e | Ok bound -> body bound 0))
    end) else if ((* guard Text obtained-mode *)mode (* compare *)=(* with *) "obtained"(* end guard *)) then begin
      (* Ordered private preparation occurrences are supplied as start data,
         independently of the arithmetic evaluator. Admission interns them all. *)
      let rec prepare j acc =
        if ((* guard Int schedule-end *)j (* compare *)=(* with *) argc(* end guard *)) then List.rev acc else
        let label,op,l,r,intervention =
          (let _loom_order_22254_0 = (arg j) in
           let _loom_order_22254_1 = (arg (j+1)) in
           let _loom_order_22254_2 = (intern_arg (j+2)) in
           let _loom_order_22254_3 = (intern_arg (j+3)) in
           let _loom_order_22254_4 = (arg (j+4)) in
           (_loom_order_22254_0),(_loom_order_22254_1),(_loom_order_22254_2),(_loom_order_22254_3),(_loom_order_22254_4)) in
        let item = label,op,l,r,intervention in
        (* probe only *)diag ["operation",s "pre-entry-read"; "check",s "schedule-item"; "site_id",s label;
              "operator",s op; "operands",names [Core.id l;Core.id r]; "intervention",s intervention];(* end probe only *)
        prepare (j+5) (item::acc) in
      let events=prepare 12 [] in
      header (let _loom_order_22680_0 = ((if ((* guard Text header-trial *)def (* compare *)=(* with *) "trial"(* end guard *)) then ["program",s "paper-sub";"meter",s "sub-pair";"admission",s "A0";"canonical_descriptor",s "K0";"hash_descriptor",s "H0"] else [])) in
              let _loom_order_22680_1 = (["schedule",Json.Arr (List.map (fun (site,op,l,r,intervention) -> obj
        ["site",s site;"operation",s op;"operands",names [Core.id l;Core.id r];
         "intervention",s (if ((* guard Text header-intervention *)intervention (* compare *)=(* with *) "interrupt"(* end guard *)) then "StagedBeforeCommit" else intervention)]) events)]) in
              ((_loom_order_22680_0) @ (_loom_order_22680_1)));
      let seen = Hashtbl.create (List.length events) in
      let contains site label =
        let prior = Hashtbl.find_opt seen label in
        ((* guard Optional_text $site *)prior (* compare *)=(* with *) Some label(* end guard *)) in
      let unique (label,_,_,_,_) =
        if contains "schedule-unique" label then false
        else (Hashtbl.add seen label label; true) in
      if not (List.for_all unique events) then
        output "pre-entry-refusal" ["reason",s "repeated occurrence site"]
      else if not (List.for_all (fun (_,op,_,_,_) ->
        (((* guard Text operation-add *)op (* compare *)=(* with *) "Add"(* end guard *)) || ((* guard Text operation-sub *)op (* compare *)=(* with *) "Sub"(* end guard *))) &&
        Resolved_graph.operation_allowed ~descriptor op) events) then
        output "pre-entry-refusal" ["reason",s "missing descriptor row"]
      else if ((* guard Text schedule-scope-guard *)scope (* compare *)<>(* with *) "root"(* end guard *)) &&
        List.exists (fun (_,op,_,_,_) -> ((* guard Text schedule-scope *)op (* compare *)=(* with *) "Sub"(* end guard *))) events then
        output "pre-entry-refusal" ["reason",s "unsupported Sub scope"]
      else if not (contains "schedule-selection" selected) then
        output "pre-entry-refusal" ["reason",s "unknown selected occurrence"]
      else if not (List.for_all (fun (_,op,_,_,intervention) ->
        ((* guard Text ordinary-intervention *)intervention (* compare *)=(* with *) "none"(* end guard *)) ||
        (((* guard Text intervention-add *)op (* compare *)=(* with *) "Add"(* end guard *)) &&
         ((* guard Text interrupt-intervention *)intervention (* compare *)=(* with *) "interrupt"(* end guard *)))) events) then
        output "pre-entry-refusal" ["reason",s "unsupported intervention"]
      else begin
      (* probe only *)Core.phase "post-admission";(* end probe only *)
      let rec run_events = function
        | [] -> argument_error 12 "empty schedule"
        | (site,op,l,r,intervention)::rest ->
          let result = if intervention = "interrupt" then binary op site true l r else binary op site false l r in
          match result,rest with
          | Ok _,(_::_) -> run_events rest | result,_ -> result in
      project (run_events events)
      end
    end else argument_error 6 "mode"(* probe only *);
    (* The match/if above is complete before writing the loss check below. *)
    if Probe_switch.enabled then begin
      Probe_switch.Guard.clear ();
      emit stderr ["run",s run;"operation",s "end-stream";"count",i !seq]
    end(* end probe only *)
  end
