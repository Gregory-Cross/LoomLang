let () =
  if Sys.int_size <> 63 then failwith "Core requires 63-bit OCaml ints"

type pair = Nat.t * Nat.t
type value = { reference : string; header_width : int; payload : bool array }

let id v = v.reference
let width v = v.header_width

(* Admission and construction work on private, unprotected input. Once installed
   the payload has no write route and its header and identity stand separately. *)
let empty_bits = [||]

let make_value digits bits =
  { reference = "nat:" ^ digits;
    header_width = max 1 (Array.length bits);
    payload = bits }

let value digits =
  let n = String.length digits in
  if ((* guard Int empty-spelling *)n (* compare *)=(* with *) 0(* end guard *)) ||
     (((* guard Int multiple-digits *)n (* compare *)>(* with *) 1(* end guard *)) &&
      ((* guard Byte literal-leading-digit *)digits.[0] (* compare *)=(* with *) '0'(* end guard *)))
     || not (String.for_all (fun d -> ((* guard Byte literal-digit-min *)d (* compare *)>=(* with *) '0'(* end guard *)) &&
          ((* guard Byte literal-digit-max *)d (* compare *)<=(* with *) '9'(* end guard *))) digits)
  then invalid_arg "Core.value: expected canonical decimal";
  if ((* guard Text literal-zero *)digits (* compare *)=(* with *) "0"(* end guard *)) then make_value digits empty_bits
  else
    let quotient = Bytes.of_string digits in
    let first = ref 0 and bits_reversed = ref [] in
    while ((* guard Int quotient-end *)!first (* compare *)<(* with *) n(* end guard *)) do
      let remainder = ref 0 in
      for i = !first to n - 1 do
        let d = 10 * !remainder + Char.code (Bytes.get quotient i) - 48 in
        Bytes.set quotient i (Char.chr (48 + d / 2));
        remainder := d mod 2
      done;
      bits_reversed := (let _loom_order_1743_0 = ((if ((* guard Int quotient-bit *)!remainder (* compare *)=(* with *) 1(* end guard *)) then true else false)) in
                        let _loom_order_1743_1 = (!bits_reversed) in
                        (_loom_order_1743_0) :: (_loom_order_1743_1));
      if ((* guard Byte quotient-zero *)Bytes.get quotient !first (* compare *)=(* with *) '0'(* end guard *)) then incr first
    done;
    make_value digits (Array.of_list (List.rev !bits_reversed))

let of_bits_with_zero zero_bits input =
  let count = ref (Array.length input) in
  while !count > 0 && not input.(!count - 1) do decr count done;
  if !count = 0 then make_value "0" zero_bits
  else
    let bits = Array.sub input 0 !count in
    let n = ref Nat.zero in
    for i = !count - 1 downto 0 do
      let doubled = Nat.add !n !n in
      n := if bits.(i) then Nat.add doubled Nat.one else doubled
    done;
    make_value (Nat.to_decimal !n) bits

(* The B8 digit protocol exposes digit zero even for zero. Earlier arithmetic
   keeps empty backing for a computed zero. Both have the same natural value. *)
let of_bits = of_bits_with_zero empty_bits
let of_b8_bits = of_bits_with_zero [|false|]

(* 'r is the record an account keeps for each committed event. The arithmetic
   driver keeps a value with its witness; the program evaluator keeps the event
   record. The ledger never inspects it. *)
type 'r settled = {
  remaining : pair;
  total : pair;
  latest : pair;
  reversed_entries : (string * 'r) list;
}

type payload = ..
type publication = Empty | Published of payload
type 'r account = { grant : pair; mutable current : 'r state;
                    strict_stop : bool; mutable failed_preparation : bool }
and 'r state = { publication : publication; ledger : 'r settled; mutable status : 'r status }
and 'r status = Idle | Open of 'r view | Held of 'r hold | Preparing of 'r hold | Terminal
and 'r view = { run : 'r account; event : string; operands : value list }
and 'r hold = { owner : 'r view; work : Nat.t; mutable construction : Nat.t option }

let zero_pair = Nat.zero, Nat.zero
let create_account strict_stop grant =
  { grant; strict_stop; failed_preparation=false; current = { publication = Empty; ledger = { remaining = grant; total = zero_pair;
                                  latest = zero_pair; reversed_entries = [] };
                       status = Idle } }

let account grant = create_account false grant
let strict_account grant = create_account true grant

let settled a = a.current.ledger.remaining
let committed a = a.current.ledger.total
let last a = a.current.ledger.latest
let prefix a = List.rev_map fst a.current.ledger.reversed_entries
let records a = List.rev_map snd a.current.ledger.reversed_entries
let latest_record a =
  match a.current.ledger.reversed_entries with
  | [] -> None
  | (_, record) :: _ -> Some record

let outstanding a =
  match a.current.status with
  | Idle | Open _ | Terminal -> zero_pair
  | Held h | Preparing h -> h.work, Option.value h.construction ~default:Nat.zero

let available a =
  let w, c = settled a in
  let held_w, held_c = outstanding a in
  Nat.sub_trunc w held_w, Nat.sub_trunc c held_c

(* A serial probe may inspect balances, but cannot change an account.
   Guard the dispatch itself, including calibration and phase reports. *)
(* probe only *)let reporting = ref false
let writable () =
  if !reporting then invalid_arg "Core: mutation during observation"
(* end probe only *)
let view run event operands =
  (* probe only *)writable ();(* end probe only *)
  (match run.current.status with
   | Held h | Preparing h -> invalid_arg ("Core.view: outstanding credit for " ^ h.owner.event)
   | Terminal -> invalid_arg "Core.view: terminal account"
   | Idle | Open _ -> ());
  let v = { run; event; operands } in
  run.current.status <- Open v;
  v

(* The arithmetic invoice, reservations and accessor must refer to the same
   dispatch, even when another account has an identical balance and site. *)
let require_event account view site left right =
  match account.current.status, view.operands with
  | Open active, [first; second] when active == view && view.run == account
      && view.event = site && first == left && second == right -> ()
  | _ -> invalid_arg "Core: mismatched event operands or account"

let hold_work v work =
  (* probe only *)writable ();(* end probe only *)
  (match v.run.current.status with
   | Open active when active == v -> ()
   | _ -> invalid_arg "Core.hold_work: inactive view");
  if ((* guard Natural hold-work *)work (* compare *)>(* with *) fst (available v.run)(* end guard *)) then
    invalid_arg "Core.hold_work: insufficient credit";
  let h = { owner = v; work; construction = None } in
  v.run.current.status <- Held h;
  h

let require_live v h =
  match v.run.current.status with
  | Held active when active == h && h.owner == v -> ()
  | _ -> invalid_arg "Core: inactive or foreign capability"

let reserve v h construction =
  (* probe only *)writable ();(* end probe only *)
  require_live v h;
  (match h.construction with
   | Some _ -> invalid_arg "Core.reserve: already reserved"
   | None -> ());
  if Nat.compare construction (snd (available v.run)) > 0 then
    invalid_arg "Core.reserve: insufficient credit";
  h.construction <- Some construction

let release v h =
  (* probe only *)writable ();(* end probe only *)
  require_live v h;
  v.run.current.status <- Idle

let stop v =
  (* probe only *)writable ();(* end probe only *)
  let state = v.run.current in
  match state.status with
  | Open active when active == v -> state.status <- Terminal
  | Held h when h.owner == v -> state.status <- Terminal
  | Terminal when v.run.strict_stop -> invalid_arg "Core.stop: terminal view"
  | Terminal ->
      (match state.publication with
       | Empty -> ()
       | Published _ -> invalid_arg "Core.stop: terminal view")
  | _ -> invalid_arg "Core.stop: inactive view"

let publication a = a.current.publication
let reservation_kind a = match a.current.status with
  | Held h | Preparing h -> if Option.is_some h.construction then 2 else 1
  | Idle | Open _ | Terminal -> 0
let failure_reservation a =
  if a.failed_preparation then 2 else reservation_kind a
let abort a =
  (* probe only *)writable ();(* end probe only *)
  a.current.status <- Terminal
let install v h site publication prepare =
  (* probe only *)writable ();(* end probe only *)
  require_live v h;
  if site <> v.event then invalid_arg "Core.commit: site differs from event";
  let c = match h.construction with
    | Some c -> c
    | None -> invalid_arg "Core.commit: incomplete reservation"
  in
  let a = v.run and w = h.work in
  let before = a.current in
  let next =
    try
      (* The witness may inspect the live reservation and previous prefix.
         It cannot mutate the reservation or open another event. *)
      before.status <- Preparing h;
      let record = prepare () in
      let grant_w, grant_c = a.grant and total_w, total_c = before.ledger.total in
      let next_w = Nat.add total_w w and next_c = Nat.add total_c c in
      let ledger = {
        remaining = (Nat.sub_trunc grant_w next_w, Nat.sub_trunc grant_c next_c);
        total = (next_w, next_c);
        latest = (w, c);
        (* A strict account keeps its last entry alone, so a long run needs no
           more room. Nobody asks it for [prefix] or [records]. *)
        reversed_entries = (site, record) :: (if a.strict_stop then [] else before.ledger.reversed_entries)
      } in
      { ledger; publication; status = Idle }
    with exn ->
      (* Entering preparation requires a complete reservation, even for
         construction zero. Preserve that fact separately from live credit. *)
      (match publication with
       | Published _ -> a.failed_preparation <- true
       | Empty -> ());
      before.status <- Terminal;
      raise exn
  in
  (match before.status with
   | Preparing active when active == h && a.current == before -> ()
   | _ -> invalid_arg "Core: invalidated preparation");
  a.current <- next

let commit v h site prepare = install v h site Empty prepare
let publish v h site expected next record =
  require_live v h;
  if v.run.current.publication != expected then invalid_arg "Core: stale publication";
  install v h site (Published next) (fun () -> record)

(* probe only *)let probe = ref (fun (_ : string) (_ : int) (_ : string) (_ : string) (_ : int) -> ())
let current_phase = ref "admission"
let on_probe f = writable (); probe := f
let report phase slot reference operation index =
  writable ();
  reporting := true;
  match !probe phase slot reference operation index with
  | () -> reporting := false
  | exception exn -> reporting := false; raise exn
let phase p =
  if Probe_switch.enabled then begin
    writable ();
    current_phase := p;
    report p 0 "" "phase" (-1)
  end

let observe slot v operation index =
  if Probe_switch.enabled then report !current_phase slot v.reference operation index

(* end probe only *)let operand v slot =
  match slot, v.operands with
  | 1, first :: _ -> first
  | 2, _ :: second :: _ -> second
  | _ -> invalid_arg "Core: absent operand slot"

(* Every event-time elimination of protected data passes these three observation
   points. The physical array may be shared. Attribution follows the use. *)
let extract slot v =
  let a = Sys.opaque_identity v.payload in
  (* probe only *)observe slot v "extract" (-1);(* end probe only *)
  a

let length slot v a =
  let n = Array.length a in
  (* probe only *)observe slot v "length" (-1);(* end probe only *)
  n

let load slot v a index =
  let b = Array.unsafe_get a index in
  (* probe only *)observe slot v "load" index;(* end probe only *)
  b

let bit v h slot index =
  require_live v h;
  let x = operand v slot in
  if index < 0 then invalid_arg "Core.bit: negative index";
  if index >= x.header_width then false
  else
    let a = extract slot x in
    let n = length slot x a in
    if index < n then load slot x a index else false

(* probe only *)let calibration_read v slot =
  if not Probe_switch.enabled then invalid_arg "Core: calibration requires probe build";
  (match v.run.current.status with
   | Open active when active == v -> ()
   | Held h when h.owner == v -> ()
   | _ -> invalid_arg "Core.calibration: inactive view");
  let x = operand v slot in
  let a = extract slot x in
  let n = length slot x a in
  if n > 0 then ignore (Sys.opaque_identity (load slot x a 0))

(* end probe only *)let stale_control () =
  let grant = Nat.of_int 8, Nat.of_int 8 in
  let a = account grant and b = account grant in
  let one = value "1" in
  let open_event a = view a "same-event" [one; one] in
  (let _loom_order_9429_0 = (open_event a) in
   let _loom_order_9429_1 = (open_event b) in
   let u = (_loom_order_9429_0) and v = (_loom_order_9429_1) in
  (let _loom_order_9476_0 = (hold_work u Nat.one) in
   let _loom_order_9476_1 = (hold_work v Nat.one) in
   let hu = (_loom_order_9476_0) and hv = (_loom_order_9476_1) in
  let rejected f =
    try ignore (f ()); false with
    | Invalid_argument reason -> reason = "Core: inactive or foreign capability"
  in
  let read v h () = bit v h 1 0 in
  let positives = bit u hu 1 0 && bit v hv 1 0 in
  let foreign = rejected (read u hv) && rejected (read v hu) in
  release u hu;
  let released = rejected (read u hu) in
  let next = open_event a in
  let fresh = hold_work next Nat.one in
  let stale = rejected (read next hu) && rejected (read u fresh) in
  reserve next fresh Nat.one;
  let live = bit next fresh 1 0 in
  commit next fresh "same-event" (fun () -> one, Json.Null);
  let closed = rejected (read next fresh) in
  release v hv;
  positives && foreign && released && stale && live && closed))
