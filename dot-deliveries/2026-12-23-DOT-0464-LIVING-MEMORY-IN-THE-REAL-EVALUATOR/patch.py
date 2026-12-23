# Applied to regular staging of the hash-verified public program.ml.
import pathlib,sys
p=pathlib.Path(sys.argv[1]);s=p.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
rep('type body = { body_name:reference;', 'type body = { live_cells:Nat.t; body_name:reference;')
rep('let prepare_owners paid w =', 'let prepare_owners paid w cells =')
rep('let b = {body_name=name;uses=1;', 'let b = {live_cells=cells;body_name=name;uses=1;')
rep('  let phase = ref 0 in\n  let reached_site', '''  (* Distinct trial launch, not an E3 document extension. No setting means no
     live policy. The diagnostic side channel is not the canonical record. *)
  let live_trial = Sys.getenv_opt "LOOM_LIVE_PROFILE" = Some "live-room-trial" in
  let live_limit = if not live_trial then None else
    match Sys.getenv_opt "LOOM_LIVE_LIMIT" with
    | None -> None
    | Some raw -> Some (match Nat.of_decimal raw with Some n -> n | None -> invalid_arg "live limit")
  in
  if live_trial && not mixed then invalid_arg "live trial requires E3";
  let reserve_frame d =
    let rec r site =
      let args xs = List.fold_left (fun (at,best) x -> at+1,max best (at+r x)) (0,1) xs |> snd in
      match site_node d site with
      | Local _ | Literal _ -> 1
      | Call (_,xs) | Tuple xs -> args xs
      | Case (_,_,_,x) | Length x -> args [x]
      | Primitive (_,(a,b)) | Sum (a,b) | Subtract (a,b) | Get (a,b) -> args [a;b]
      | Let (a,b) -> max (r a) (1+r b)
      | Case_of (x,_,_,branches,other) ->
          List.fold_left (fun v (_,_,b) -> max v (1+r b))
            (max (r x) (Option.fold ~none:1 ~some:r other)) (Branch_map.entries branches)
      | For _ -> invalid_arg "counted loop outside live trial"
    in
    Nat.of_int (1 + List.length d.parameters + (match d.shape with
     | Plain root -> r root
     | Ruled rules -> List.fold_left (fun v rule -> max v
         (List.length (List.concat_map pattern_variables rule.patterns) + r rule.body)) 1 rules))
  in
  let live_frames = ref Nat.zero and live_peak = ref Nat.zero in
  let live_reserved = ref Nat.zero and live_candidate = ref Nat.zero in
  let live_v () = Bodies.fold (fun _ b v -> if b.uses > 0 then Nat.add v b.live_cells else v)
      (current ()).owners.bodies Nat.zero in
  let live_accept definition occurrence kind qc =
    if not live_trial then true else begin
      let d = find_definition s definition in
      let frame = if kind="entry" then reserve_frame d
        else if kind="call" && not (Hashtbl.mem jumps (definition,occurrence)) then
          (match site_node d occurrence with Call (callee,_) -> reserve_frame (definition_of s callee callee.label)
             | _ -> invalid_arg "live call site")
        else Nat.zero in
      let v = live_v () in
      let g = Nat.add frame qc in
      let need = Nat.add (Nat.add v !live_frames) g in
      live_reserved := frame; live_candidate := need;
      let ok = match live_limit with None -> true | Some l -> Nat.equal g Nat.zero || Nat.compare need l <= 0 in
      Printf.eprintf "LIVE %s %s %s %s %s %s %s\\n" definition occurrence
        (Nat.to_decimal v) (Nat.to_decimal !live_frames) (Nat.to_decimal g) (Nat.to_decimal need)
        (if ok then "fits" else "refused");
      ok
    end
  in
  let live_commit () = if live_trial then begin
    live_frames := Nat.add !live_frames !live_reserved;
    live_peak := Nat.max !live_peak !live_candidate
  end in
  let live_return callee = if live_trial then live_frames := Nat.sub_trunc !live_frames (reserve_frame callee) in
  let phase = ref 0 in
  let reached_site''')
rep('    prepare_owners paid w;', '    prepare_owners paid w (if live_trial then snd q else Nat.zero);')
rep('    Core.publish view hold site expected (E3 w) paid;','    Core.publish view hold site expected (E3 w) paid;\n    live_commit ();')
rep('    begin\n      let ready = prepare_stop definition occurrence visit q', '''    if not (live_accept definition occurrence kind qc) then refuse "live" check quoted view;
    begin
      let ready = prepare_stop definition occurrence visit q''')
rep('    let ready =\n      if not mixed then None else', '''    if live_trial && not (live_accept definition occurrence kind (Nat.of_int (Option.get plan.construction))) then
       (Core.stop view; refuse "PairCheck" "live" (Some Nat.zero));
    let ready =
      if not mixed then None else''')
rep('    let q=work,construction in\n    let ready =', '''    if not (live_accept definition occurrence operation construction) then begin
      let released = pair (Core.outstanding a) in
      Core.stop view;
      fragment "Release" ["pair",released];
      refuse "ConstructionCheck" "live" ~requested:(Some construction) ~deficits:(Nat.zero,Some Nat.zero)
        ~reached:[work_only] ~released:[released]
    end;
    let q=work,construction in
    let ready =''')
rep('    let return = if jump then env.return else fun o ->\n      leave_scope', '    let return = if jump then env.return else fun o ->\n      live_return callee;\n      leave_scope')
rep('  try execute (); finish ~ordered:true\n', '''  try execute (); finish ~ordered:true;
    if live_trial then Printf.eprintf "PEAK %s\\n" (Nat.to_decimal !live_peak)
''')
p.write_text(s)
